from __future__ import annotations

from typing import Any

from qgis import core as _qgis_core
from qgis.core import (
    Qgis,
    QgsApplication,
    QgsExpression,
    QgsExpressionContext,
    QgsExpressionContextUtils,
    QgsMapLayer,
    QgsProcessingRegistry,
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
)

from .base import register_tool, serialize_value
from ..public_processing import PUBLIC_PROVIDER_IDS, is_public_algorithm, require_public_algorithm


def _qgis_class(name: str, fallback: Any = None) -> Any:
    """动态获取 qgis.core 中的类；缺失时返回 fallback，避免插件加载崩溃。"""
    return getattr(_qgis_core, name, fallback)


# 部分 Processing 类在 QGIS 4.x 早期构建中可能缺失或重命名。
QgsProcessingContext = _qgis_class("QgsProcessingContext")
QgsProcessingFeedback = _qgis_class("QgsProcessingFeedback")
QgsProcessingModelAlgorithm = _qgis_class("QgsProcessingModelAlgorithm")


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
LIST_PROCESSING_PROVIDERS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_processing_providers",
        "description": "列出所有 QGIS Processing 算法提供方（provider）的 ID 与名称。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

LIST_PROCESSING_ALGORITHMS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_processing_algorithms",
        "description": "列出可用的 QGIS Processing 算法及其 ID、显示名称与分组。",
        "parameters": {
            "type": "object",
            "properties": {
                "provider": {"type": "string", "description": "可选的 provider ID，例如 native、gdal、qgis"},
                "filter": {"type": "string", "description": "可选的关键字过滤"},
                "limit": {"type": "integer", "description": "最大返回数量，默认 200"},
            },
            "required": [],
        },
    },
}

GET_ALGORITHM_HELP_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_algorithm_help",
        "description": "获取指定 Processing 算法的参数与输出定义帮助信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "algorithm_id": {"type": "string", "description": "算法 ID，例如 native:buffer"},
            },
            "required": ["algorithm_id"],
        },
    },
}

RUN_PROCESSING_ALGORITHM_SCHEMA = {
    "type": "function",
    "function": {
        "name": "run_processing_algorithm",
        "description": "运行指定的 QGIS Processing 算法，并可选将输出结果加载为地图图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "algorithm": {"type": "string", "description": "算法 ID，例如 native:buffer"},
                "parameters": {
                    "type": "object",
                    "description": "算法参数字典，使用 JSON 对象表示",
                },
                "load_output_layers": {
                    "type": "boolean",
                    "description": "是否将输出结果加载为地图图层，默认 true",
                },
            },
            "required": ["algorithm", "parameters"],
        },
    },
}

LIST_PROCESSING_MODELS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_processing_models",
        "description": "列出当前工程或模型提供方中已加载的 Processing 模型。",
        "parameters": {
            "type": "object",
            "properties": {
                "source": {
                    "type": "string",
                    "description": "模型来源：project（工程模型管理器）或 provider（模型提供方），默认 project；仅用于枚举，不允许执行复合模型",
                },
            },
            "required": [],
        },
    },
}

LOAD_PROCESSING_MODEL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "load_processing_model",
        "description": "从 .model3 文件加载一个 Processing 模型到工程或模型提供方。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": ".model3 模型文件路径"},
                "target": {
                    "type": "string",
                    "description": "加载目标：project（工程）或 provider（模型提供方），默认 project",
                },
            },
            "required": ["path"],
        },
    },
}

RUN_PROCESSING_MODEL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "run_processing_model",
        "description": "按名称运行一个已加载的 Processing 模型。",
        "parameters": {
            "type": "object",
            "properties": {
                "model": {"type": "string", "description": "模型名称或 ID"},
                "parameters": {
                    "type": "object",
                    "description": "模型参数字典",
                },
            },
            "required": ["model"],
        },
    },
}

CREATE_PROCESSING_MODEL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "create_processing_model",
        "description": "创建一个空的 Processing 模型并添加到工程管理器或保存到文件。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "模型名称"},
                "group": {"type": "string", "description": "模型分组"},
                "path": {
                    "type": "string",
                    "description": "可选的保存路径，提供则保存为 .model3 文件而不添加到工程",
                },
            },
            "required": ["name"],
        },
    },
}

EXPORT_PROCESSING_MODEL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "export_processing_model",
        "description": "将已加载的 Processing 模型导出为 .model3 文件。",
        "parameters": {
            "type": "object",
            "properties": {
                "model": {"type": "string", "description": "模型名称或 ID"},
                "path": {"type": "string", "description": "导出的 .model3 文件路径"},
            },
            "required": ["model", "path"],
        },
    },
}

BATCH_PROCESS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "batch_process",
        "description": "对多个输入依次运行同一个 Processing 算法并收集输出结果。",
        "parameters": {
            "type": "object",
            "properties": {
                "algorithm": {"type": "string", "description": "算法 ID"},
                "inputs": {
                    "type": "array",
                    "description": "参数字典列表，每个字典对应一次算法运行",
                    "items": {"type": "object"},
                },
                "load_output_layers": {
                    "type": "boolean",
                    "description": "是否将输出结果加载为地图图层，默认 false",
                },
            },
            "required": ["algorithm", "inputs"],
        },
    },
}

EXECUTE_EXPRESSION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "execute_expression",
        "description": "执行 QgsExpression 表达式并返回结果。",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "QgsExpression 表达式字符串"},
            },
            "required": ["expression"],
        },
    },
}

DESCRIBE_PROCESSING_ALGORITHM_SCHEMA = {
    "type": "function",
    "function": {
        "name": "describe_processing_algorithm",
        "description": "获取指定 Processing 算法的参数与帮助信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "algorithm_id": {"type": "string", "description": "算法 ID，例如 native:buffer"},
            },
            "required": ["algorithm_id"],
        },
    },
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _get_processing_registry() -> Any:
    """返回 QgsProcessingRegistry 实例。"""
    if hasattr(QgsApplication, "processingRegistry"):
        return QgsApplication.processingRegistry()
    return QgsProcessingRegistry()


def _get_model_manager(prefer_project: bool = True) -> Any:
    """返回模型管理器：优先工程级 QgsProcessingModelManager，否则回退到模型 provider。"""
    project = QgsProject.instance()
    if prefer_project and project and hasattr(project, "processingModelManager"):
        return project.processingModelManager()
    registry = _get_processing_registry()
    return registry.providerById("model")


def _is_map_layer(value: Any) -> bool:
    """判断值是否为 QgsMapLayer（兼容 mock 环境）。"""
    try:
        return isinstance(value, QgsMapLayer)
    except Exception:
        return False


def _load_output_layer(value: Any, name: str, context: Any = None) -> dict[str, Any] | None:
    """尝试将算法输出加载为地图图层。"""
    project = QgsProject.instance()
    if _is_map_layer(value):
        project.addMapLayer(value)
        return {
            "output": name,
            "layer_id": value.id() if hasattr(value, "id") else None,
            "layer_name": value.name() if hasattr(value, "name") else name,
        }

    if isinstance(value, str):
        if context is not None and hasattr(context, "getMapLayer"):
            temporary = context.getMapLayer(value)
            if temporary is not None:
                project.addMapLayer(temporary)
                return {
                    "output": name,
                    "layer_id": temporary.id(),
                    "layer_name": temporary.name(),
                }
        # 尝试矢量
        layer = QgsVectorLayer(value, name, "ogr")
        if hasattr(layer, "isValid") and layer.isValid():
            project.addMapLayer(layer)
            return {
                "output": name,
                "layer_id": layer.id() if hasattr(layer, "id") else None,
                "layer_name": layer.name() if hasattr(layer, "name") else name,
            }
        # 尝试栅格
        layer = QgsRasterLayer(value, name)
        if hasattr(layer, "isValid") and layer.isValid():
            project.addMapLayer(layer)
            return {
                "output": name,
                "layer_id": layer.id() if hasattr(layer, "id") else None,
                "layer_name": layer.name() if hasattr(layer, "name") else name,
            }
    return None


def _algorithm_help(alg: Any) -> dict[str, Any]:
    """抽取算法的参数与输出定义。"""
    parameters = []
    for param in alg.parameterDefinitions():
        parameters.append(
            {
                "name": param.name(),
                "description": param.description(),
                "type": param.type(),
                "default_value": serialize_value(param.defaultValue()),
                "optional": bool(param.flags() & Qgis.ProcessingParameterFlag.Optional),
            }
        )

    outputs = []
    if hasattr(alg, "outputDefinitions"):
        for output in alg.outputDefinitions():
            outputs.append(
                {
                    "name": output.name(),
                    "description": output.description(),
                    "type": output.type(),
                }
            )

    # QGIS 3.40+ 起 helpString() 已弃用（5.0 移除），优先 shortHelpString()；
    # 仅在短帮助为空时回退到 helpString() 以兼容仅实现 helpString 的算法。
    help_text = alg.shortHelpString() or alg.helpString()

    return {
        "id": alg.id(),
        "name": alg.displayName(),
        "help": help_text,
        "group": alg.group(),
        "parameters": parameters,
        "outputs": outputs,
    }


def _find_model(model_name: str) -> Any:
    """按名称或 ID 查找已加载的模型。"""
    manager = _get_model_manager()
    if manager and hasattr(manager, "model"):
        try:
            model = manager.model(model_name)
            if model:
                return model
        except Exception:
            pass

    registry = _get_processing_registry()
    model_provider = registry.providerById("model")
    if not model_provider:
        return None

    candidates = [f"model:{model_name}", model_name]
    if hasattr(model_provider, "algorithmById"):
        for candidate in candidates:
            model = model_provider.algorithmById(candidate)
            if model:
                return model
    if hasattr(model_provider, "algorithms"):
        for alg in model_provider.algorithms():
            if (alg.name() == model_name) or (alg.id() == model_name):
                return alg
    return None


# ---------------------------------------------------------------------------
# Tool handlers
# ---------------------------------------------------------------------------
@register_tool(LIST_PROCESSING_PROVIDERS_SCHEMA)
def list_processing_providers(args: dict[str, Any]) -> list[dict[str, str]]:
    registry = _get_processing_registry()
    providers = []
    for provider in registry.providers():
        if provider.id() not in PUBLIC_PROVIDER_IDS:
            continue
        providers.append(
            {
                "id": provider.id(),
                "name": provider.name(),
            }
        )
    return providers


@register_tool(LIST_PROCESSING_ALGORITHMS_SCHEMA)
def list_processing_algorithms(args: dict[str, Any]) -> list[dict[str, str]] | dict[str, Any]:
    registry = _get_processing_registry()
    provider_id = args.get("provider")
    filter_text = args.get("filter", "").lower()
    limit = args.get("limit", 200)

    if provider_id:
        denied = require_public_algorithm(f"{provider_id}:")
        if denied is not None:
            return denied
        provider = registry.providerById(provider_id)
        if provider is None:
            return {"error": f"未找到 provider: {provider_id}"}
        algorithms = provider.algorithms()
    else:
        algorithms = registry.algorithms()

    results = []
    for alg in algorithms:
        if not is_public_algorithm(alg.id(), alg):
            continue
        text = f"{alg.id()} {alg.displayName()} {alg.group()}".lower()
        if filter_text and filter_text not in text:
            continue
        results.append(
            {
                "id": alg.id(),
                "name": alg.displayName(),
                "group": alg.group(),
            }
        )
        if len(results) >= limit:
            break
    return results


@register_tool(GET_ALGORITHM_HELP_SCHEMA)
def get_algorithm_help(args: dict[str, Any]) -> dict[str, Any]:
    algorithm_id = args.get("algorithm_id", "")
    registry = _get_processing_registry()
    alg = registry.algorithmById(algorithm_id)
    if alg is None:
        return {"error": "算法不存在"}
    denied = require_public_algorithm(algorithm_id, alg)
    if denied is not None:
        return denied
    return _algorithm_help(alg)


@register_tool(DESCRIBE_PROCESSING_ALGORITHM_SCHEMA)
def describe_processing_algorithm(args: dict[str, Any]) -> dict[str, Any]:
    """与 get_algorithm_help 保持兼容的别名工具。"""
    return get_algorithm_help(args)


@register_tool(RUN_PROCESSING_ALGORITHM_SCHEMA)
def run_processing_algorithm(args: dict[str, Any]) -> dict[str, Any]:
    if QgsProcessingContext is None or QgsProcessingFeedback is None:
        return {"error": "当前 QGIS 版本不支持运行 Processing 算法"}
    algorithm = args.get("algorithm", "")
    parameters = args.get("parameters", {})
    load_output_layers = args.get("load_output_layers", True)
    denied = require_public_algorithm(algorithm)
    if denied is not None:
        return denied

    try:
        from qgis import processing

        context = QgsProcessingContext()
        context.setProject(QgsProject.instance())
        feedback = QgsProcessingFeedback()
        result = processing.run(algorithm, parameters, context=context, feedback=feedback)

        loaded = []
        if load_output_layers and isinstance(result, dict):
            for key, value in result.items():
                info = _load_output_layer(value, key, context)
                if info:
                    loaded.append(info)

        return {"algorithm": algorithm, "result": serialize_value(result), "loaded_layers": loaded}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(LIST_PROCESSING_MODELS_SCHEMA)
def list_processing_models(args: dict[str, Any]) -> list[dict[str, Any]] | dict[str, Any]:
    source = args.get("source", "project")
    manager = _get_model_manager(prefer_project=(source == "project"))
    if manager is None:
        return {"error": "无法获取模型管理器"}

    models = []
    if source == "project" and hasattr(manager, "modelNames"):
        for name in manager.modelNames():
            model = manager.model(name)
            models.append(
                {
                    "name": name,
                    "display_name": model.displayName() if hasattr(model, "displayName") else name,
                }
            )
    elif hasattr(manager, "algorithms"):
        for alg in manager.algorithms():
            models.append(
                {
                    "name": alg.name(),
                    "id": alg.id(),
                    "group": alg.group(),
                }
            )
    else:
        return {"error": "模型管理器不支持枚举模型"}

    return models


@register_tool(LOAD_PROCESSING_MODEL_SCHEMA)
def load_processing_model(args: dict[str, Any]) -> dict[str, Any]:
    if QgsProcessingModelAlgorithm is None:
        return {"error": "当前 QGIS 版本不支持 Processing 模型"}
    path = args.get("path", "")
    target = args.get("target", "project")

    try:
        model = QgsProcessingModelAlgorithm()
        if hasattr(model, "fromFile") and not model.fromFile(path):
            return {"error": f"无法加载模型文件: {path}"}

        if target == "project":
            manager = _get_model_manager(prefer_project=True)
            if manager and hasattr(manager, "addModel"):
                manager.addModel(model)
            else:
                return {"error": "工程模型管理器不可用"}
        else:
            registry = _get_processing_registry()
            model_provider = registry.providerById("model")
            if model_provider and hasattr(model_provider, "addAlgorithm"):
                model_provider.addAlgorithm(model)
            else:
                return {"error": "模型 provider 不可用"}

        return {
            "name": model.displayName() if hasattr(model, "displayName") else "",
            "id": model.id() if hasattr(model, "id") else "",
            "loaded": True,
        }
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(RUN_PROCESSING_MODEL_SCHEMA)
def run_processing_model(args: dict[str, Any]) -> dict[str, Any]:
    if QgsProcessingContext is None or QgsProcessingFeedback is None:
        return {"error": "当前 QGIS 版本不支持运行 Processing 模型"}
    model_name = args.get("model", "")
    parameters = args.get("parameters", {})

    try:
        model = _find_model(model_name)
        if model is None:
            return {"error": f"未找到模型: {model_name}"}

        from qgis import processing

        context = QgsProcessingContext()
        context.setProject(QgsProject.instance())
        feedback = QgsProcessingFeedback()
        algorithm_id = model.id() if hasattr(model, "id") else model_name
        denied = require_public_algorithm(algorithm_id, model)
        if denied is not None:
            return denied
        result = processing.run(algorithm_id, parameters, context=context, feedback=feedback)
        return {"model": model_name, "result": serialize_value(result)}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(CREATE_PROCESSING_MODEL_SCHEMA)
def create_processing_model(args: dict[str, Any]) -> dict[str, Any]:
    if QgsProcessingModelAlgorithm is None:
        return {"error": "当前 QGIS 版本不支持创建 Processing 模型"}
    name = args.get("name", "")
    group = args.get("group", "")
    path = args.get("path", "")

    try:
        model = QgsProcessingModelAlgorithm()
        if hasattr(model, "setName"):
            model.setName(name)
        if group and hasattr(model, "setGroup"):
            model.setGroup(group)

        if path:
            if hasattr(model, "toFile") and not model.toFile(path):
                return {"error": f"无法保存模型到: {path}"}
            return {"name": name, "path": path, "created": True}

        manager = _get_model_manager(prefer_project=True)
        if manager and hasattr(manager, "addModel"):
            manager.addModel(model)
        else:
            registry = _get_processing_registry()
            model_provider = registry.providerById("model")
            if model_provider and hasattr(model_provider, "addAlgorithm"):
                model_provider.addAlgorithm(model)
            else:
                return {"error": "无法将模型添加到管理器"}

        return {
            "name": name,
            "id": model.id() if hasattr(model, "id") else "",
            "created": True,
        }
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(EXPORT_PROCESSING_MODEL_SCHEMA)
def export_processing_model(args: dict[str, Any]) -> dict[str, Any]:
    model_name = args.get("model", "")
    path = args.get("path", "")

    try:
        model = _find_model(model_name)
        if model is None:
            return {"error": f"未找到模型: {model_name}"}

        if hasattr(model, "toFile") and not model.toFile(path):
            return {"error": f"无法导出模型到: {path}"}

        return {"model": model_name, "path": path, "exported": True}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(BATCH_PROCESS_SCHEMA)
def batch_process(args: dict[str, Any]) -> dict[str, Any]:
    if QgsProcessingContext is None or QgsProcessingFeedback is None:
        return {"error": "当前 QGIS 版本不支持批量 Processing"}
    algorithm = args.get("algorithm", "")
    inputs = args.get("inputs", [])
    load_output_layers = args.get("load_output_layers", False)

    if not isinstance(inputs, list):
        return {"error": "inputs 必须是参数字典列表"}
    denied = require_public_algorithm(algorithm)
    if denied is not None:
        return denied

    try:
        from qgis import processing

        results = []
        for params in inputs:
            context = QgsProcessingContext()
            context.setProject(QgsProject.instance())
            feedback = QgsProcessingFeedback()
            result = processing.run(algorithm, params, context=context, feedback=feedback)

            loaded = []
            if load_output_layers and isinstance(result, dict):
                for key, value in result.items():
                    info = _load_output_layer(value, key, context)
                    if info:
                        loaded.append(info)

            results.append(
                {
                    "parameters": params,
                    "result": serialize_value(result),
                    "loaded_layers": loaded,
                }
            )

        return {"algorithm": algorithm, "count": len(results), "results": results}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(EXECUTE_EXPRESSION_SCHEMA)
def execute_expression(args: dict[str, Any]) -> Any:
    expression_str = args.get("expression", "")
    expr = QgsExpression(expression_str)
    if expr.hasParserError():
        return {"error": expr.parserErrorString()}
    context = QgsExpressionContext()
    context.appendScope(QgsExpressionContextUtils.globalScope())
    context.appendScope(QgsExpressionContextUtils.projectScope(QgsProject.instance()))
    value = expr.evaluate(context)
    return serialize_value(value)


# ---------------------------------------------------------------------------
# Extended processing tools
# ---------------------------------------------------------------------------

GET_PROCESSING_HISTORY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_processing_history",
        "description": "获取最近执行的 Processing 算法历史记录。",
        "parameters": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "最大返回数量，默认 20"},
            },
        },
    },
}

VALIDATE_PROCESSING_PARAMETERS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "validate_processing_parameters",
        "description": "验证 Processing 算法的参数是否合法，返回错误列表。",
        "parameters": {
            "type": "object",
            "properties": {
                "algorithm": {"type": "string", "description": "算法 ID"},
                "parameters": {"type": "object", "description": "待验证的参数字典"},
            },
            "required": ["algorithm", "parameters"],
        },
    },
}

CANCEL_PROCESSING_TASK_SCHEMA = {
    "type": "function",
    "function": {
        "name": "cancel_processing_task",
        "description": "取消正在运行的 Processing 任务（最佳 effort）。",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {"type": "string", "description": "任务 ID（可选）"},
            },
        },
    },
}


@register_tool(GET_PROCESSING_HISTORY_SCHEMA)
def get_processing_history(args: dict[str, Any]) -> dict[str, Any]:
    limit = args.get("limit", 20)
    try:
        from qgis.PyQt.QtCore import QDateTime
        from qgis.gui import QgsGui

        entries = QgsGui.historyProviderRegistry().queryEntries(
            QDateTime(), QDateTime(), "processing"
        )
        entries = sorted(entries, key=lambda entry: entry.timestamp, reverse=True)[:limit]
        history = []
        for entry in entries:
            payload = dict(entry.entry)
            if not is_public_algorithm(payload.get("algorithm_id", "")):
                continue
            history.append(
                {
                    "id": entry.id,
                    "timestamp": entry.timestamp.toString("yyyy-MM-ddTHH:mm:ss"),
                    "algorithm_id": payload.get("algorithm_id", ""),
                    "python_command": payload.get("python_command", ""),
                    "command": payload.get("command", ""),
                }
            )
        return {"history": history, "count": len(history)}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(VALIDATE_PROCESSING_PARAMETERS_SCHEMA)
def validate_processing_parameters(args: dict[str, Any]) -> dict[str, Any]:
    algorithm = args.get("algorithm", "")
    parameters = args.get("parameters", {})
    if not algorithm:
        return {"error": "algorithm 不能为空"}
    try:
        registry = _get_processing_registry()
        alg = registry.algorithmById(algorithm)
        if alg is None:
            return {"error": "算法不存在"}
        denied = require_public_algorithm(algorithm, alg)
        if denied is not None:
            return denied
        context = QgsProcessingContext() if QgsProcessingContext is not None else None
        if context is not None and hasattr(context, "setProject"):
            try:
                context.setProject(QgsProject.instance())
            except Exception:
                pass
        if hasattr(alg, "checkParameterValues") and context is not None:
            ok, message = alg.checkParameterValues(parameters, context)
            if ok:
                return {"valid": True, "errors": []}
            return {"valid": False, "errors": [message or "参数无效"]}

        errors = []
        for param in alg.parameterDefinitions():
            name = param.name()
            has_default = False
            try:
                has_default = param.defaultValue() is not None
            except Exception:
                has_default = False
            if name not in parameters and not (
                param.flags() & Qgis.ProcessingParameterFlag.Optional
            ) and not has_default:
                errors.append(f"缺少必需参数: {name}")
            elif name in parameters:
                value = parameters[name]
                if hasattr(param, "checkValueIsAcceptable"):
                    ok = bool(param.checkValueIsAcceptable(value, context))
                    if not ok:
                        errors.append(f"参数 {name} 无效")
        return {"valid": len(errors) == 0, "errors": errors}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(CANCEL_PROCESSING_TASK_SCHEMA)
def cancel_processing_task(args: dict[str, Any]) -> dict[str, Any]:
    task_id = str(args.get("task_id", "")).strip()
    if not task_id:
        return {"error": "必须明确指定 task_id，不能批量取消任务", "code": "TASK_ID_REQUIRED"}
    try:
        from qgis.core import QgsApplication
        task_manager = QgsApplication.taskManager()
        if task_manager is None:
            return {"error": "任务管理器不可用"}
        cancelled = 0
        for task in task_manager.tasks():
            current_id = str(task.taskId()) if hasattr(task, "taskId") else ""
            description = task.description() if hasattr(task, "description") else ""
            if not task_id or task_id == current_id or task_id in description:
                if hasattr(task, "cancel"):
                    task.cancel()
                    cancelled += 1
        return {"message": f"已请求取消 {cancelled} 个任务"}
    except Exception as exc:
        return {"error": str(exc)}
