from __future__ import annotations

import importlib
import inspect
from typing import Any

from ..qgis_api_reference import get_qgis_interface_reference, list_qgis_interface_references
from .base import register_tool, serialize_value


def _resolve_target(target: str) -> Any:
    """解析形如 qgis.core.QgsProject.instance 的目标路径。"""
    parts = target.split(".")
    if not parts:
        raise ValueError("target 为空")
    # 逐级导入模块/属性
    module_name = parts[0]
    obj = importlib.import_module(module_name)
    for part in parts[1:]:
        obj = getattr(obj, part)
    return obj


@register_tool(
    {
        "type": "function",
        "function": {
            "name": "run_pyqgis_api",
            "description": "调用任意 PyQGIS API。target 为点分路径，如 qgis.core.QgsProject.instance、qgis.core.QgsVectorFileWriter.writeAsVectorFormatV3 等；args/kwargs 为 JSON 可序列化的位置/关键字参数。",
            "parameters": {
                "type": "object",
                "properties": {
                    "target": {
                        "type": "string",
                        "description": "目标点分路径，例如 qgis.core.QgsProject.instance",
                    },
                    "args": {
                        "type": "array",
                        "description": "位置参数列表",
                        "default": [],
                    },
                    "kwargs": {
                        "type": "object",
                        "description": "关键字参数字典",
                        "default": {},
                    },
                },
                "required": ["target"],
            },
        },
    }
)
def _tool_run_pyqgis_api(args: dict[str, Any]) -> dict[str, Any]:
    target = args.get("target", "")
    if not target:
        return {"error": "target 为空"}
    try:
        obj = _resolve_target(target)
    except Exception as exc:
        return {"error": f"无法解析目标 {target}: {exc}"}

    if not callable(obj):
        # 如果目标不是 callable，作为属性值直接返回
        return {"value": serialize_value(obj)}

    call_args = args.get("args", [])
    call_kwargs = args.get("kwargs", {})
    try:
        result = obj(*call_args, **call_kwargs)
        return {"value": serialize_value(result)}
    except Exception as exc:
        return {"error": f"调用失败：{exc}"}


@register_tool(
    {
        "type": "function",
        "function": {
            "name": "list_pyqgis_methods",
            "description": "列出指定 PyQGIS 类或模块的公开方法/类，用于发现可用接口。",
            "parameters": {
                "type": "object",
                "properties": {
                    "module": {
                        "type": "string",
                        "description": "模块名，例如 qgis.core",
                    },
                    "class_name": {
                        "type": "string",
                        "description": "类名，留空则列出模块内的类",
                    },
                },
                "required": ["module"],
            },
        },
    }
)
def _tool_list_pyqgis_methods(args: dict[str, Any]) -> dict[str, Any]:
    module_name = args.get("module", "")
    class_name = args.get("class_name", "")
    if not module_name:
        return {"error": "module 为空"}
    try:
        mod = importlib.import_module(module_name)
    except Exception as exc:
        return {"error": f"无法导入模块 {module_name}: {exc}"}

    if class_name:
        cls = getattr(mod, class_name, None)
        if cls is None:
            return {"error": f"模块 {module_name} 中未找到类 {class_name}"}
        items = []
        for name, member in inspect.getmembers(cls):
            if name.startswith("_"):
                continue
            doc = inspect.getdoc(member)
            sig = ""
            if callable(member):
                try:
                    sig = str(inspect.signature(member))
                except Exception:
                    pass
            items.append({"name": name, "signature": sig, "doc": (doc or "")[:200]})
        return {"module": module_name, "class": class_name, "methods": items}

    classes = []
    for name, member in inspect.getmembers(mod):
        if name.startswith("_"):
            continue
        if inspect.isclass(member):
            doc = inspect.getdoc(member)
            classes.append({"name": name, "doc": (doc or "")[:200]})
    return {"module": module_name, "classes": classes}


@register_tool(
    {
        "type": "function",
        "function": {
            "name": "list_qgis_interface_references",
            "description": "列出根据 QGIS 官方源码与 PyQGIS 文档沉淀的接口参考主题，用于指导堪舆 AI 调用 QGIS/MCP 能力。",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "可选过滤词，例如 processing、layout、canvas、QgsProject。",
                    }
                },
                "required": [],
            },
        },
    }
)
def _tool_list_qgis_interface_references(args: dict[str, Any]) -> dict[str, Any]:
    rows = list_qgis_interface_references(str(args.get("topic") or ""))
    return {
        "count": len(rows),
        "references": rows,
        "note": "参考来源为 qgis/QGIS、qgis/QGIS-Documentation 与 PyQGIS Developer Cookbook；用于提示和工具选择，不替代真实 QGIS 运行时验证。",
    }


@register_tool(
    {
        "type": "function",
        "function": {
            "name": "get_qgis_interface_reference",
            "description": "读取一个 QGIS 接口参考主题详情，包含相关类、常用方法、MCP/技能使用边界与官方来源。",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "主题 ID 或关键词，例如 plugin_lifecycle、project_layers、processing、tasks、layouts。",
                    }
                },
                "required": ["topic"],
            },
        },
    }
)
def _tool_get_qgis_interface_reference(args: dict[str, Any]) -> dict[str, Any]:
    return get_qgis_interface_reference(str(args.get("topic") or ""))
