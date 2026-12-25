from __future__ import annotations

import ast
import hashlib
import os
import re
import shutil
import textwrap
import time
from pathlib import Path
from typing import Any

from .public_processing import require_public_algorithm


TOOLBOX_ROOT_ENV = "KANYUTOOLS_PYTHON_TOOLBOX_ROOT"

_DENIED_IMPORT_ROOTS = {
    "subprocess",
    "socket",
    "requests",
    "urllib",
    "http",
    "ftplib",
    "paramiko",
    "telnetlib",
    "webbrowser",
    "os",
}
_DENIED_CALLS = {"eval", "exec", "compile", "open", "input", "__import__"}


def toolbox_root() -> Path:
    """Return the plugin-managed user workspace for generated Python toolboxes."""

    configured = os.environ.get(TOOLBOX_ROOT_ENV, "").strip()
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".kanyu_tools" / "python_toolboxes"


def sanitize_identifier(value: Any, fallback: str = "tool") -> str:
    """Create a stable ASCII identifier accepted by Python/QGIS script names."""

    text = str(value or "").strip().lower()
    text = re.sub(r"[^0-9a-zA-Z_]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    if not text:
        digest = hashlib.md5(str(value or fallback).encode("utf-8", errors="ignore")).hexdigest()[:8]
        text = f"{fallback}_{digest}"
    if text[0].isdigit():
        text = f"t_{text}"
    return text


def sanitize_class_name(value: Any, fallback: str = "KanyuGeneratedAlgorithm") -> str:
    parts = re.split(r"[^0-9A-Za-z]+", str(value or ""))
    name = "".join(part[:1].upper() + part[1:] for part in parts if part)
    if not name:
        name = fallback
    if name[0].isdigit():
        name = f"Kanyu{name}"
    if not name.endswith("Algorithm"):
        name = f"{name}Algorithm"
    return name


def sanitize_label(value: Any, fallback: str = "堪舆工具") -> str:
    text = str(value or "").strip()
    text = re.sub(r"[\r\n\t]+", " ", text)
    return text[:120] or fallback


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def normalize_parameters(parameters: Any) -> list[dict[str, Any]]:
    """Normalize loose JSON parameter specs into a compact supported subset."""

    result: list[dict[str, Any]] = []
    for raw in _as_list(parameters):
        if not isinstance(raw, dict):
            continue
        name = sanitize_identifier(raw.get("name") or raw.get("id") or raw.get("key"), "param").upper()
        kind = str(raw.get("type") or raw.get("kind") or "string").strip().lower()
        label = sanitize_label(raw.get("label") or raw.get("description") or name, name)
        optional = bool(raw.get("optional", False))
        default = raw.get("default")
        options = raw.get("options") if isinstance(raw.get("options"), list) else []
        result.append(
            {
                "name": name,
                "type": kind,
                "label": label,
                "optional": optional,
                "default": default,
                "options": [str(item) for item in options],
            }
        )
    return result


def _parameter_imports(parameters: list[dict[str, Any]]) -> set[str]:
    imports = {
        "QgsProcessing",
        "QgsProcessingAlgorithm",
        "QgsProcessingException",
        "QgsProcessingOutputString",
    }
    for param in parameters:
        kind = param["type"]
        if kind in {"source", "vector", "feature_source", "layer"}:
            imports.add("QgsProcessingParameterFeatureSource")
        elif kind in {"raster", "raster_layer"}:
            imports.add("QgsProcessingParameterRasterLayer")
        elif kind in {"number", "float", "double"}:
            imports.add("QgsProcessingParameterNumber")
        elif kind in {"integer", "int"}:
            imports.add("QgsProcessingParameterNumber")
        elif kind in {"boolean", "bool"}:
            imports.add("QgsProcessingParameterBoolean")
        elif kind in {"enum", "choice"}:
            imports.add("QgsProcessingParameterEnum")
        elif kind in {"field"}:
            imports.add("QgsProcessingParameterField")
        elif kind in {"file"}:
            imports.add("QgsProcessingParameterFile")
        elif kind in {"folder"}:
            imports.add("QgsProcessingParameterFile")
        elif kind in {"sink", "feature_sink", "output_vector"}:
            imports.add("QgsProcessingParameterFeatureSink")
        else:
            imports.add("QgsProcessingParameterString")
    return imports


def _python_literal(value: Any) -> str:
    return repr(value)


def _render_parameter_line(param: dict[str, Any]) -> str:
    name = param["name"]
    label = _python_literal(param["label"])
    optional = "True" if param.get("optional") else "False"
    default = param.get("default")
    kind = param["type"]
    if kind in {"source", "vector", "feature_source", "layer"}:
        return f"self.addParameter(QgsProcessingParameterFeatureSource(self.{name}, {label}, [QgsProcessing.TypeVectorAnyGeometry], optional={optional}))"
    if kind in {"raster", "raster_layer"}:
        return f"self.addParameter(QgsProcessingParameterRasterLayer(self.{name}, {label}, optional={optional}))"
    if kind in {"number", "float", "double"}:
        default_arg = "" if default in (None, "") else f", defaultValue={_python_literal(default)}"
        return f"self.addParameter(QgsProcessingParameterNumber(self.{name}, {label}, QgsProcessingParameterNumber.Double, optional={optional}{default_arg}))"
    if kind in {"integer", "int"}:
        default_arg = "" if default in (None, "") else f", defaultValue={_python_literal(default)}"
        return f"self.addParameter(QgsProcessingParameterNumber(self.{name}, {label}, QgsProcessingParameterNumber.Integer, optional={optional}{default_arg}))"
    if kind in {"boolean", "bool"}:
        default_arg = "False" if default in (None, "") else _python_literal(bool(default))
        return f"self.addParameter(QgsProcessingParameterBoolean(self.{name}, {label}, defaultValue={default_arg}, optional={optional}))"
    if kind in {"enum", "choice"}:
        options = param.get("options") or ["选项一", "选项二"]
        return f"self.addParameter(QgsProcessingParameterEnum(self.{name}, {label}, options={_python_literal(options)}, optional={optional}))"
    if kind == "field":
        return f"self.addParameter(QgsProcessingParameterField(self.{name}, {label}, parentLayerParameterName='INPUT', optional={optional}))"
    if kind == "file":
        return f"self.addParameter(QgsProcessingParameterFile(self.{name}, {label}, optional={optional}))"
    if kind == "folder":
        return f"self.addParameter(QgsProcessingParameterFile(self.{name}, {label}, behavior=QgsProcessingParameterFile.Folder, optional={optional}))"
    if kind in {"sink", "feature_sink", "output_vector"}:
        return f"self.addParameter(QgsProcessingParameterFeatureSink(self.{name}, {label}, optional={optional}))"
    default_arg = "" if default in (None, "") else f", defaultValue={_python_literal(default)}"
    return f"self.addParameter(QgsProcessingParameterString(self.{name}, {label}, optional={optional}{default_arg}))"


def _render_value_getter(param: dict[str, Any]) -> str:
    name = param["name"]
    kind = param["type"]
    if kind in {"source", "vector", "feature_source", "layer"}:
        return f"source = self.parameterAsSource(parameters, self.{name}, context)"
    if kind in {"raster", "raster_layer"}:
        return f"raster = self.parameterAsRasterLayer(parameters, self.{name}, context)"
    if kind in {"number", "float", "double"}:
        return f"{name.lower()} = self.parameterAsDouble(parameters, self.{name}, context)"
    if kind in {"integer", "int", "enum", "choice"}:
        return f"{name.lower()} = self.parameterAsInt(parameters, self.{name}, context)"
    if kind in {"boolean", "bool"}:
        return f"{name.lower()} = self.parameterAsBool(parameters, self.{name}, context)"
    if kind in {"sink", "feature_sink", "output_vector"}:
        return f"{name.lower()} = parameters.get(self.{name})"
    return f"{name.lower()} = self.parameterAsString(parameters, self.{name}, context)"


def _render_processing_wrapper_body(algorithm_id: str, parameters: list[dict[str, Any]]) -> str:
    target = (algorithm_id or "").strip()
    if not target:
        target = "native:buffer"
    denied = require_public_algorithm(target)
    if denied is not None:
        raise ValueError(f"{denied['code']}: {denied['error']}")
    param_lines = []
    for param in parameters:
        param_lines.append(f"            {param['name']!r}: parameters.get(self.{param['name']}),")
    params_block = "\n".join(param_lines) or "            # 在这里填入目标 Processing 算法参数\n"
    return f"""        import processing

        child_params = {{
{params_block}
        }}
        feedback.pushInfo('正在调用 Processing 算法：{target}')
        result = processing.run(
            {target!r},
            child_params,
            context=context,
            feedback=feedback,
            is_child_algorithm=True,
        )
        return result
"""


def _render_layer_summary_body(parameters: list[dict[str, Any]]) -> str:
    input_name = next(
        (param["name"] for param in parameters if param["type"] in {"source", "vector", "feature_source", "layer"}),
        "INPUT",
    )
    return f"""        source = self.parameterAsSource(parameters, self.{input_name}, context)
        if source is None:
            raise QgsProcessingException('输入图层无效。')
        fields = [field.name() for field in source.fields()]
        count = source.featureCount()
        report = f'要素数：{{count}}；字段：{{", ".join(fields)}}'
        feedback.pushInfo(report)
        return {{self.REPORT: report}}
"""


def _render_empty_body(parameters: list[dict[str, Any]]) -> str:
    getter_lines = "\n".join(f"        {_render_value_getter(param)}" for param in parameters)
    return f"""{getter_lines}
        feedback.pushInfo('工具已运行。请在 processAlgorithm 中接入 QGIS Processing 或 C++/ctypes 核心。')
        return {{self.REPORT: '工具已运行'}}
"""


def render_processing_script(spec: dict[str, Any]) -> str:
    """Render a safe QGIS Processing Python script from a structured spec."""

    tool_name = sanitize_identifier(spec.get("tool_name") or spec.get("name"), "kanyu_tool")
    class_name = sanitize_class_name(tool_name)
    display_name = sanitize_label(spec.get("display_name") or spec.get("tool_label") or spec.get("tool_name"), "堪舆工具")
    group = sanitize_label(spec.get("group") or spec.get("toolbox_name"), "堪舆 AI 工具箱")
    group_id = sanitize_identifier(spec.get("group_id") or spec.get("toolbox_name") or group, "kanyu_ai_toolbox")
    description = sanitize_label(spec.get("description"), "由堪舆 Code 生成的 QGIS Processing Python 工具。")
    parameters = normalize_parameters(spec.get("parameters"))
    if not parameters:
        parameters = [{"name": "INPUT", "type": "source", "label": "输入图层", "optional": False, "default": None, "options": []}]
    output_name = sanitize_identifier(spec.get("report_output") or "REPORT", "REPORT").upper()

    imports = ",\n    ".join(sorted(_parameter_imports(parameters)))
    constants = "\n".join(f"    {param['name']} = {param['name']!r}" for param in parameters)
    parameter_lines = "\n".join(f"        {_render_parameter_line(param)}" for param in parameters)
    template = str(spec.get("template") or "empty").strip().lower()
    if template in {"processing_wrapper", "processing", "wrapper"}:
        body = _render_processing_wrapper_body(str(spec.get("processing_algorithm_id") or ""), parameters)
    elif template in {"layer_summary", "summary"}:
        body = _render_layer_summary_body(parameters)
    else:
        body = _render_empty_body(parameters)
    body = textwrap.indent(textwrap.dedent(body).rstrip(), "        ")

    code = f'''# -*- coding: utf-8 -*-
"""
{description}

此文件由堪舆 Code 生成，用于 QGIS Processing Python 脚本工具箱。
核心 GIS 算法不要在此处用 Python fallback 重写；应调用公开 QGIS Processing
算法或公开 QGIS C++ API。
"""

from qgis.core import (
    {imports}
)


class {class_name}(QgsProcessingAlgorithm):
{constants}
    REPORT = {output_name!r}

    def name(self):
        return {tool_name!r}

    def displayName(self):
        return {display_name!r}

    def group(self):
        return {group!r}

    def groupId(self):
        return {group_id!r}

    def shortHelpString(self):
        return {description!r}

    def createInstance(self):
        return {class_name}()

    def initAlgorithm(self, config=None):
{parameter_lines}
        self.addOutput(QgsProcessingOutputString(self.REPORT, '执行报告'))

    def processAlgorithm(self, parameters, context, feedback):
{body}
'''
    return code


def validate_processing_script_code(code: str) -> dict[str, Any]:
    """Compile and statically check a generated QGIS Processing script."""

    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(code, str) or not code.strip():
        return {"ok": False, "errors": ["脚本内容为空。"], "warnings": warnings}
    if len(code) > 120_000:
        errors.append("脚本过长，超过 120000 字符。")
    try:
        tree = ast.parse(code)
        compile(code, "<qgis_python_toolbox>", "exec")
    except SyntaxError as exc:
        errors.append(f"语法错误：第 {exc.lineno} 行 {exc.msg}")
        tree = None
    except Exception as exc:
        errors.append(f"编译失败：{exc}")
        tree = None
    if tree is not None:
        has_processing_algorithm = False
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".", 1)[0]
                    if root in _DENIED_IMPORT_ROOTS:
                        errors.append(f"禁止导入模块：{alias.name}")
            elif isinstance(node, ast.ImportFrom):
                root = (node.module or "").split(".", 1)[0]
                if root in _DENIED_IMPORT_ROOTS:
                    errors.append(f"禁止导入模块：{node.module}")
            elif isinstance(node, ast.Call):
                target = node.func
                if isinstance(target, ast.Name) and target.id in _DENIED_CALLS:
                    errors.append(f"禁止调用：{target.id}()")
                elif isinstance(target, ast.Attribute) and target.attr in {"system", "popen", "remove", "unlink", "rmdir"}:
                    warnings.append(f"检测到敏感调用：{target.attr}()，请确认是否必要。")
                if (
                    isinstance(target, ast.Attribute)
                    and target.attr == "run"
                    and isinstance(target.value, ast.Name)
                    and target.value.id == "processing"
                    and node.args
                    and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)
                ):
                    denied = require_public_algorithm(node.args[0].value)
                    if denied is not None:
                        errors.append(f"{denied['code']}: {denied['error']}")
            elif isinstance(node, ast.ClassDef):
                for base in node.bases:
                    name = ""
                    if isinstance(base, ast.Name):
                        name = base.id
                    elif isinstance(base, ast.Attribute):
                        name = base.attr
                    if name == "QgsProcessingAlgorithm":
                        has_processing_algorithm = True
        if not has_processing_algorithm:
            errors.append("未找到继承 QgsProcessingAlgorithm 的算法类。")
    unique_errors = list(dict.fromkeys(errors))
    return {"ok": not unique_errors, "errors": unique_errors, "warnings": list(dict.fromkeys(warnings))}


def qgis_scripts_dir() -> Path | None:
    """Best-effort QGIS Processing scripts directory detection."""

    try:
        from qgis.core import QgsApplication  # type: ignore

        settings_dir = str(QgsApplication.qgisSettingsDirPath())
        if settings_dir:
            return Path(settings_dir).expanduser() / "processing" / "scripts"
    except Exception:
        pass

    candidates = [
        Path.home() / "Library" / "Application Support" / "QGIS" / "QGIS3" / "profiles" / "default" / "processing" / "scripts",
        Path.home() / ".local" / "share" / "QGIS" / "QGIS3" / "profiles" / "default" / "processing" / "scripts",
        Path.home() / "AppData" / "Roaming" / "QGIS" / "QGIS3" / "profiles" / "default" / "processing" / "scripts",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def toolbox_guidelines() -> dict[str, Any]:
    """Reader-facing rules for AI-created QGIS Python toolboxes."""

    return {
        "title": "QGIS Python 工具箱生成规则",
        "summary": "生成 QGIS Processing Python 脚本工具；用于编排、封装和调用 QGIS/native 算法，不承载受保护核心算法。",
        "principles": [
            "优先生成 QgsProcessingAlgorithm 脚本，便于出现在 QGIS Processing 工具箱。",
            "核心 GIS 算法必须调用公开 QGIS Processing 或 QGIS C++ API，不在 Python 中重复实现。",
            "脚本不得硬编码 API Key、token、个人路径或外部网络调用。",
            "先调用 validate_qgis_python_toolbox，再调用 create_qgis_python_toolbox。",
            "生成脚本默认存放在插件用户目录；安装到 QGIS profile scripts 目录需要用户确认。",
        ],
        "root": str(toolbox_root()),
        "qgis_scripts_dir": str(qgis_scripts_dir() or ""),
        "templates": ["empty", "processing_wrapper", "layer_summary"],
        "parameter_types": [
            "source",
            "raster",
            "string",
            "number",
            "integer",
            "boolean",
            "enum",
            "field",
            "file",
            "folder",
            "feature_sink",
        ],
    }


def _toolbox_paths(toolbox_name: Any, tool_name: Any) -> tuple[Path, Path]:
    folder = toolbox_root() / sanitize_identifier(toolbox_name, "kanyu_ai_toolbox")
    script = folder / f"{sanitize_identifier(tool_name, 'kanyu_tool')}.py"
    return folder, script


def preview_python_toolbox(spec: dict[str, Any]) -> dict[str, Any]:
    toolbox_name = sanitize_label(spec.get("toolbox_name") or spec.get("group") or "堪舆 AI 工具箱")
    tool_name = sanitize_label(spec.get("tool_name") or spec.get("name") or "ai_generated_tool")
    folder, script = _toolbox_paths(toolbox_name, tool_name)
    code = str(spec.get("code") or "") or render_processing_script(spec)
    validation = validate_processing_script_code(code)
    return {
        "summary": f"生成 QGIS Python 工具箱脚本：{toolbox_name} / {tool_name}",
        "domain": "python_toolbox",
        "read_only": False,
        "subjects": [str(script)],
        "target_folder": str(folder),
        "script_path": str(script),
        "install_to_profile": bool(spec.get("install_to_profile", False)),
        "validation": validation,
        "code_preview": code[:1600],
    }


def create_python_toolbox(spec: dict[str, Any]) -> dict[str, Any]:
    """Create a QGIS Processing Python toolbox script from spec or validated code."""

    spec = dict(spec or {})
    toolbox_name = sanitize_label(spec.get("toolbox_name") or spec.get("group") or "堪舆 AI 工具箱")
    tool_name = sanitize_label(spec.get("tool_name") or spec.get("name") or "ai_generated_tool")
    folder, script = _toolbox_paths(toolbox_name, tool_name)
    overwrite = bool(spec.get("overwrite", False))
    code = str(spec.get("code") or "") or render_processing_script(spec)
    validation = validate_processing_script_code(code)
    if not validation["ok"]:
        return {"error": "脚本校验未通过。", "validation": validation, "script_path": str(script)}
    if script.exists() and not overwrite:
        return {"error": f"脚本已存在：{script}；如需覆盖请设置 overwrite=true。", "script_path": str(script)}
    folder.mkdir(parents=True, exist_ok=True)
    script.write_text(code, encoding="utf-8")
    readme = folder / "README.md"
    if not readme.exists():
        readme.write_text(
            "# QGIS Python 工具箱\n\n"
            "本目录由堪舆 Code 生成，用于存放 QGIS Processing Python 脚本。\n\n"
            "- 脚本应作为公开 QGIS Processing 或公开 QGIS C++ API 的编排层。\n"
            "- 核心 GIS 算法不要在 Python 中重复实现。\n",
            encoding="utf-8",
        )

    installed_path = ""
    if bool(spec.get("install_to_profile", False)):
        target_dir = qgis_scripts_dir()
        if target_dir is not None:
            target_dir.mkdir(parents=True, exist_ok=True)
            target = target_dir / script.name
            if target.exists() and not overwrite:
                return {
                    "error": f"QGIS profile scripts 目录中已存在：{target}",
                    "script_path": str(script),
                    "validation": validation,
                }
            shutil.copy2(script, target)
            installed_path = str(target)

    return {
        "toolbox_name": toolbox_name,
        "tool_name": tool_name,
        "script_path": str(script),
        "folder": str(folder),
        "installed_path": installed_path,
        "validation": validation,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "how_to_load": [
            "打开 QGIS Processing 工具箱。",
            "在 Processing 设置中确认 Scripts 文件夹包含该脚本所在目录，或将脚本复制到 profile 的 processing/scripts 目录。",
            "刷新 Processing 工具箱后，在脚本分组中运行生成的算法。",
        ],
    }


def list_python_toolboxes() -> dict[str, Any]:
    root = toolbox_root()
    rows: list[dict[str, Any]] = []
    if root.exists():
        for path in sorted(root.glob("*/*.py")):
            try:
                stat = path.stat()
                size = stat.st_size
                modified = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(stat.st_mtime))
            except Exception:
                size = 0
                modified = ""
            rows.append(
                {
                    "toolbox": path.parent.name,
                    "name": path.stem,
                    "path": str(path),
                    "size": size,
                    "modified": modified,
                }
            )
    return {"root": str(root), "count": len(rows), "toolboxes": rows}


def read_python_toolbox_script(path: str | None = None, toolbox_name: str | None = None, tool_name: str | None = None) -> dict[str, Any]:
    if path:
        script = Path(path).expanduser()
    else:
        _, script = _toolbox_paths(toolbox_name or "kanyu_ai_toolbox", tool_name or "kanyu_tool")
    root = toolbox_root().resolve()
    try:
        resolved = script.resolve()
    except Exception:
        return {"error": f"脚本路径无效：{script}"}
    if root not in resolved.parents and resolved != root:
        return {"error": "只能读取堪舆 Python 工具箱目录内的脚本。", "root": str(root)}
    if not resolved.exists():
        return {"error": f"脚本不存在：{resolved}"}
    text = resolved.read_text(encoding="utf-8", errors="replace")
    return {"path": str(resolved), "code": text, "validation": validate_processing_script_code(text)}
