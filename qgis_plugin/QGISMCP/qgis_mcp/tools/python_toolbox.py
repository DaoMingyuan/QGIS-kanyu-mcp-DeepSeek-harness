from __future__ import annotations

from typing import Any

from ..python_toolbox import (
    create_python_toolbox,
    list_python_toolboxes,
    preview_python_toolbox,
    read_python_toolbox_script,
    render_processing_script,
    toolbox_guidelines,
    validate_processing_script_code,
)
from .base import register_tool


GET_QGIS_PYTHON_TOOLBOX_GUIDELINES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_qgis_python_toolbox_guidelines",
        "description": "读取 AI 创建 QGIS Processing Python 工具箱/脚本的安全规则、模板类型、参数类型与安装说明。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

VALIDATE_QGIS_PYTHON_TOOLBOX_SCHEMA = {
    "type": "function",
    "function": {
        "name": "validate_qgis_python_toolbox",
        "description": "校验一个 QGIS Processing Python 工具箱脚本或结构化规格，检查语法、QgsProcessingAlgorithm 继承与危险调用。",
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "可选，待校验的完整 Python 脚本代码。"},
                "spec": {"type": "object", "description": "可选，结构化工具箱规格；未提供 code 时会先渲染模板再校验。"},
            },
            "required": [],
        },
    },
}

LIST_QGIS_PYTHON_TOOLBOXES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_qgis_python_toolboxes",
        "description": "列出堪舆 Code 已生成的 QGIS Processing Python 工具箱脚本。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

GET_QGIS_PYTHON_TOOLBOX_SCRIPT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_qgis_python_toolbox_script",
        "description": "读取堪舆 Python 工具箱目录内的某个脚本内容及校验结果。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "脚本绝对路径；必须位于堪舆 Python 工具箱目录内。"},
                "toolbox_name": {"type": "string", "description": "未提供 path 时使用：工具箱名称。"},
                "tool_name": {"type": "string", "description": "未提供 path 时使用：工具名称。"},
            },
            "required": [],
        },
    },
}

CREATE_QGIS_PYTHON_TOOLBOX_SCHEMA = {
    "type": "function",
    "function": {
        "name": "create_qgis_python_toolbox",
        "description": "创建一个 QGIS Processing Python 工具箱脚本。默认写入堪舆用户目录；可选安装到 QGIS profile processing/scripts。",
        "parameters": {
            "type": "object",
            "properties": {
                "toolbox_name": {"type": "string", "description": "工具箱/分组名称，例如“堪舆 AI 工具箱”。"},
                "tool_name": {"type": "string", "description": "工具内部名称或文件名。"},
                "display_name": {"type": "string", "description": "QGIS Processing 中显示的中文名称。"},
                "description": {"type": "string", "description": "工具说明。"},
                "template": {
                    "type": "string",
                    "description": "模板：empty、processing_wrapper、layer_summary。",
                },
                "parameters": {
                    "type": "array",
                    "description": "参数定义列表，支持 source/raster/string/number/integer/boolean/enum/field/file/folder/feature_sink。",
                    "items": {"type": "object"},
                },
                "processing_algorithm_id": {
                    "type": "string",
                    "description": "template=processing_wrapper 时调用的目标 Processing 算法 ID，例如 native:buffer。",
                },
                "code": {
                    "type": "string",
                    "description": "可选：完整自定义 QgsProcessingAlgorithm 脚本；提供后优先使用并做静态校验。",
                },
                "install_to_profile": {
                    "type": "boolean",
                    "description": "是否复制到 QGIS profile 的 processing/scripts 目录。默认 false。",
                    "default": False,
                },
                "overwrite": {"type": "boolean", "description": "是否覆盖同名脚本。默认 false。", "default": False},
            },
            "required": ["toolbox_name", "tool_name"],
        },
    },
}


@register_tool(GET_QGIS_PYTHON_TOOLBOX_GUIDELINES_SCHEMA)
def _tool_get_qgis_python_toolbox_guidelines(args: dict[str, Any]) -> dict[str, Any]:
    return toolbox_guidelines()


@register_tool(VALIDATE_QGIS_PYTHON_TOOLBOX_SCHEMA)
def _tool_validate_qgis_python_toolbox(args: dict[str, Any]) -> dict[str, Any]:
    code = str(args.get("code") or "")
    if not code:
        spec = args.get("spec") if isinstance(args.get("spec"), dict) else args
        code = render_processing_script(spec)
    result = validate_processing_script_code(code)
    result["code_preview"] = code[:1600]
    return result


@register_tool(LIST_QGIS_PYTHON_TOOLBOXES_SCHEMA)
def _tool_list_qgis_python_toolboxes(args: dict[str, Any]) -> dict[str, Any]:
    return list_python_toolboxes()


@register_tool(GET_QGIS_PYTHON_TOOLBOX_SCRIPT_SCHEMA)
def _tool_get_qgis_python_toolbox_script(args: dict[str, Any]) -> dict[str, Any]:
    return read_python_toolbox_script(
        path=str(args.get("path") or "") or None,
        toolbox_name=str(args.get("toolbox_name") or "") or None,
        tool_name=str(args.get("tool_name") or "") or None,
    )


@register_tool(CREATE_QGIS_PYTHON_TOOLBOX_SCHEMA)
def _tool_create_qgis_python_toolbox(args: dict[str, Any]) -> dict[str, Any]:
    return create_python_toolbox(args)


def _preview_create_qgis_python_toolbox(args: dict[str, Any], qgis_context: dict[str, Any] | None = None) -> dict[str, Any]:
    preview = preview_python_toolbox(args)
    preview["can_undo"] = True
    preview["project_title"] = (qgis_context or {}).get("project", {}).get("title", "当前 QGIS 工程") if isinstance(qgis_context, dict) else "当前 QGIS 工程"
    return preview


_tool_create_qgis_python_toolbox.preview = _preview_create_qgis_python_toolbox  # type: ignore[attr-defined]
