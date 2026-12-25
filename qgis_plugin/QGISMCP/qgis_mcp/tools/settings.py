from __future__ import annotations

from typing import Any

from qgis.core import QgsMessageLog, QgsSettings

from .base import get_iface, register_tool


GET_QGIS_SETTING_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_qgis_setting",
        "description": "读取 QgsSettings 中的配置项，支持 section/key 或完整路径。",
        "parameters": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "配置键，例如 compileExpressions 或 /qgis/core/compileExpressions"},
                "default_value": {"description": "默认值（可选）"},
                "section": {"type": "string", "description": "配置节（可选），与 key 组合使用，例如 core"},
            },
            "required": ["key"],
        },
    },
}

SET_QGIS_SETTING_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_qgis_setting",
        "description": "写入 QgsSettings 配置项，支持 section/key 或完整路径。",
        "parameters": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "配置键"},
                "value": {"description": "配置值"},
                "section": {"type": "string", "description": "配置节（可选）"},
            },
            "required": ["key", "value"],
        },
    },
}

POST_MESSAGE_BAR_SCHEMA = {
    "type": "function",
    "function": {
        "name": "post_message_bar",
        "description": "在 QGIS 消息栏推送一条提示消息。",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "消息标题，默认 KanyuToolsAI"},
                "message": {"type": "string", "description": "消息内容"},
                "level": {"type": "string", "description": "级别：info、warning、critical、success，默认 info"},
                "duration": {"type": "integer", "description": "显示时长（秒），默认 5"},
            },
            "required": ["message"],
        },
    },
}

LOG_MESSAGE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "log_message",
        "description": "写入 QgsMessageLog 日志。",
        "parameters": {
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "日志内容"},
                "tag": {"type": "string", "description": "标签，默认 KanyuToolsAI"},
                "level": {"type": "string", "description": "级别：info、warning、critical、success，默认 info"},
            },
            "required": ["message"],
        },
    },
}


def _build_key(key: str, section: str | None) -> str:
    """组合 section 与 key，section 为空时按原样返回 key。"""
    if section:
        return f"{section}/{key}"
    return key


def _qgis_level(level: str | None) -> Any:
    """将字符串级别映射为 Qgis.MessageLevel。"""
    from qgis.core import Qgis

    mapping = {
        "info": Qgis.MessageLevel.Info,
        "warning": Qgis.MessageLevel.Warning,
        "critical": Qgis.MessageLevel.Critical,
        "success": getattr(Qgis.MessageLevel, "Success", Qgis.MessageLevel.Info),
    }
    return mapping.get((level or "").lower(), Qgis.MessageLevel.Info)


@register_tool(GET_QGIS_SETTING_SCHEMA)
def get_qgis_setting(args: dict[str, Any]) -> dict[str, Any]:
    key = _build_key(args.get("key", ""), args.get("section"))
    default_value = args.get("default_value")
    settings = QgsSettings()
    if default_value is not None:
        value = settings.value(key, default_value)
    else:
        value = settings.value(key)
    return {"key": key, "value": value}


@register_tool(SET_QGIS_SETTING_SCHEMA)
def set_qgis_setting(args: dict[str, Any]) -> dict[str, Any]:
    key = _build_key(args.get("key", ""), args.get("section"))
    value = args.get("value")
    QgsSettings().setValue(key, value)
    return {"message": "设置已写入", "key": key}


@register_tool(POST_MESSAGE_BAR_SCHEMA)
def post_message_bar(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    title = args.get("title", "KanyuToolsAI")
    message = args.get("message", "")
    if not message:
        return {"error": "消息内容不能为空"}
    level = _qgis_level(args.get("level", "info"))
    duration = args.get("duration", 5)
    iface.messageBar().pushMessage(title, message, level, duration)
    return {"message": "消息已推送", "title": title}


@register_tool(LOG_MESSAGE_SCHEMA)
def log_message(args: dict[str, Any]) -> dict[str, Any]:
    message = args.get("message", "")
    if not message:
        return {"error": "日志内容不能为空"}
    tag = args.get("tag", "KanyuToolsAI")
    level = _qgis_level(args.get("level", "info"))
    QgsMessageLog.logMessage(message, tag, level)
    return {"message": "日志已写入", "tag": tag}


# ---------------------------------------------------------------------------
# Extended settings tools
# ---------------------------------------------------------------------------

CLEAR_QGIS_SETTING_SCHEMA = {
    "type": "function",
    "function": {
        "name": "clear_qgis_setting",
        "description": "清除 QgsSettings 中的指定配置项。",
        "parameters": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "配置键"},
                "section": {"type": "string", "description": "配置节（可选）"},
            },
            "required": ["key"],
        },
    },
}

GET_QGIS_VERSION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_qgis_version",
        "description": "获取当前 QGIS 版本信息。",
        "parameters": {"type": "object", "properties": {}},
    },
}

SHOW_MESSAGE_LOG_SCHEMA = {
    "type": "function",
    "function": {
        "name": "show_message_log",
        "description": "显示 QGIS 消息日志面板。",
        "parameters": {"type": "object", "properties": {}},
    },
}

SET_SNAPPING_OPTIONS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_snapping_options",
        "description": "设置工程的捕捉选项（模式、容差、单位等）。",
        "parameters": {
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "description": "捕捉图层模式：all_layers/active_layer/advanced",
                },
                "snap_type": {
                    "type": "string",
                    "description": "捕捉类型：off/vertex/segment/vertex_and_segment",
                },
                "tolerance": {"type": "number", "description": "捕捉容差"},
                "units": {"type": "string", "description": "单位：pixel/project/layer，默认 pixel"},
                "enabled": {"type": "boolean", "description": "是否启用捕捉"},
            },
            "required": [],
        },
    },
}


@register_tool(CLEAR_QGIS_SETTING_SCHEMA)
def clear_qgis_setting(args: dict[str, Any]) -> dict[str, Any]:
    key = _build_key(args.get("key", ""), args.get("section"))
    settings = QgsSettings()
    if settings.contains(key):
        settings.remove(key)
        return {"message": "设置已清除", "key": key}
    return {"message": "键不存在，无需清除", "key": key}


@register_tool(GET_QGIS_VERSION_SCHEMA)
def get_qgis_version(args: dict[str, Any]) -> dict[str, Any]:
    from qgis.core import Qgis

    version = str(Qgis.QGIS_VERSION)
    int_version = int(getattr(Qgis, "QGIS_VERSION_INT", 0))
    release_name = str(getattr(Qgis, "QGIS_RELEASE_NAME", "unknown"))
    return {
        "version": version,
        "version_int": int_version,
        "release_name": release_name,
    }


@register_tool(SHOW_MESSAGE_LOG_SCHEMA)
def show_message_log(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    try:
        action = getattr(iface, "actionShowMessageLog", lambda: None)()
        if action is not None:
            action.trigger()
            return {"message": "消息日志面板已打开"}

        from qgis.PyQt.QtGui import QAction

        for candidate in iface.mainWindow().findChildren(QAction):
            text = candidate.text().lower()
            if "message log" in text or "消息日志" in text:
                candidate.trigger()
                return {"message": "消息日志面板已打开"}
        return {"error": "当前 QGIS 界面未暴露消息日志动作"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_SNAPPING_OPTIONS_SCHEMA)
def set_snapping_options(args: dict[str, Any]) -> dict[str, Any]:
    from qgis.core import Qgis, QgsProject

    project = QgsProject.instance()
    snap_config = project.snappingConfig()
    mode_map = {
        "all_layers": Qgis.SnappingMode.AllLayers,
        "active_layer": Qgis.SnappingMode.ActiveLayer,
        "advanced": Qgis.SnappingMode.AdvancedConfiguration,
    }
    mode_str = str(args.get("mode", "")).lower()
    # 兼容早期把捕捉类型误放在 mode 字段中的调用。
    legacy_types = {"off", "vertex", "segment", "vertex_and_segment"}
    snap_type = str(args.get("snap_type", mode_str if mode_str in legacy_types else "")).lower()
    if mode_str:
        if mode_str in mode_map:
            snap_config.setMode(mode_map[mode_str])
        elif mode_str not in legacy_types:
            return {"error": f"未知捕捉图层模式: {mode_str}"}
    type_map = {
        "vertex": Qgis.SnappingType.Vertex,
        "segment": Qgis.SnappingType.Segment,
        "vertex_and_segment": Qgis.SnappingType.Vertex | Qgis.SnappingType.Segment,
    }
    if snap_type:
        if snap_type == "off":
            snap_config.setEnabled(False)
        elif snap_type in type_map:
            snap_config.setTypeFlag(type_map[snap_type])
        else:
            return {"error": f"未知捕捉类型: {snap_type}"}
    tolerance = args.get("tolerance")
    if tolerance is not None:
        snap_config.setTolerance(float(tolerance))
    units = args.get("units", "")
    unit_map = {
        "pixel": Qgis.MapToolUnit.Pixels,
        "project": Qgis.MapToolUnit.Project,
        "layer": Qgis.MapToolUnit.Layer,
    }
    if units:
        if units not in unit_map:
            return {"error": f"未知捕捉单位: {units}"}
        snap_config.setUnits(unit_map[units])
    enabled = args.get("enabled")
    if enabled is not None:
        snap_config.setEnabled(bool(enabled))
    project.setSnappingConfig(snap_config)
    return {
        "message": "捕捉选项已更新",
        "mode": mode_str or snap_config.mode().name,
        "snap_type": snap_type or str(snap_config.typeFlag()),
        "tolerance": snap_config.tolerance(),
        "units": units or snap_config.units().name,
        "enabled": snap_config.enabled(),
    }
