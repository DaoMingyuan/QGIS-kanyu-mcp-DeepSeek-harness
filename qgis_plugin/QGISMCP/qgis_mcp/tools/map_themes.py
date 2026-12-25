from __future__ import annotations

from typing import Any

from qgis.core import QgsMapThemeCollection, QgsProject

from .base import _layer_by_name, get_iface, register_tool


def _layer_tree_model(iface: Any) -> Any:
    """Return the concrete QgsLayerTreeModel, not the view proxy model."""
    view = iface.layerTreeView()
    if hasattr(view, "layerTreeModel"):
        model = view.layerTreeModel()
        if model is not None:
            return model
    model = view.model()
    # QGIS' layer tree view commonly exposes a QgsLayerTreeProxyModel from
    # model(), while map-theme APIs require QgsLayerTreeModel.
    seen: set[int] = set()
    while model is not None and hasattr(model, "sourceModel") and id(model) not in seen:
        seen.add(id(model))
        source = model.sourceModel()
        if source is None or source is model:
            break
        model = source
    return model


LIST_MAP_THEMES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_map_themes",
        "description": "列出当前工程中的所有地图主题名称。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

GET_MAP_THEME_DETAILS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_map_theme_details",
        "description": "获取指定地图主题包含的图层、样式与可见性信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "theme_name": {"type": "string", "description": "主题名称"},
            },
            "required": ["theme_name"],
        },
    },
}

CREATE_MAP_THEME_SCHEMA = {
    "type": "function",
    "function": {
        "name": "create_map_theme",
        "description": "将当前画布的图层可见性与样式状态保存为地图主题。",
        "parameters": {
            "type": "object",
            "properties": {
                "theme_name": {"type": "string", "description": "主题名称"},
            },
            "required": ["theme_name"],
        },
    },
}

APPLY_MAP_THEME_SCHEMA = {
    "type": "function",
    "function": {
        "name": "apply_map_theme",
        "description": "激活指定地图主题，应用其图层可见性与样式。",
        "parameters": {
            "type": "object",
            "properties": {
                "theme_name": {"type": "string", "description": "主题名称"},
            },
            "required": ["theme_name"],
        },
    },
}

REMOVE_MAP_THEME_SCHEMA = {
    "type": "function",
    "function": {
        "name": "remove_map_theme",
        "description": "删除指定地图主题。",
        "parameters": {
            "type": "object",
            "properties": {
                "theme_name": {"type": "string", "description": "主题名称"},
            },
            "required": ["theme_name"],
        },
    },
}


@register_tool(LIST_MAP_THEMES_SCHEMA)
def list_map_themes(args: dict[str, Any]) -> dict[str, Any]:
    collection = QgsProject.instance().mapThemeCollection()
    themes = collection.mapThemes()
    return {"themes": list(themes), "count": len(themes)}


@register_tool(GET_MAP_THEME_DETAILS_SCHEMA)
def get_map_theme_details(args: dict[str, Any]) -> dict[str, Any]:
    theme_name = args.get("theme_name", "")
    collection = QgsProject.instance().mapThemeCollection()
    if not collection.hasMapTheme(theme_name):
        return {"error": "主题不存在"}
    record = collection.mapThemeState(theme_name)
    layers = []
    for rec in record.layerRecords():
        layer = rec.layer()
        if layer is None:
            continue
        layers.append(
            {
                "layer_id": layer.id(),
                "layer_name": layer.name(),
                "style_name": rec.currentStyle,
                "using_current_style": bool(rec.usingCurrentStyle),
                "visible": bool(rec.isVisible),
                "expanded": bool(rec.expandedLayerNode),
            }
        )
    return {
        "theme_name": theme_name,
        "layers": layers,
        "layer_count": len(layers),
    }


@register_tool(CREATE_MAP_THEME_SCHEMA)
def create_map_theme(args: dict[str, Any]) -> dict[str, Any]:
    theme_name = args.get("theme_name", "")
    if not theme_name:
        return {"error": "主题名称不能为空"}
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    collection = QgsProject.instance().mapThemeCollection()
    model = _layer_tree_model(iface)
    if model is None:
        return {"error": "无法获取图层树模型"}
    root = QgsProject.instance().layerTreeRoot()
    state = QgsMapThemeCollection.createThemeFromCurrentState(root, model)
    if collection.hasMapTheme(theme_name):
        collection.update(theme_name, state)
    else:
        collection.insert(theme_name, state)
    return {"message": "主题已创建", "theme_name": theme_name}


@register_tool(APPLY_MAP_THEME_SCHEMA)
def apply_map_theme(args: dict[str, Any]) -> dict[str, Any]:
    theme_name = args.get("theme_name", "")
    collection = QgsProject.instance().mapThemeCollection()
    if not collection.hasMapTheme(theme_name):
        return {"error": "主题不存在"}
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    model = _layer_tree_model(iface)
    if model is None:
        return {"error": "无法获取图层树模型"}
    collection.applyTheme(theme_name, QgsProject.instance().layerTreeRoot(), model)
    iface.mapCanvas().refresh()
    return {"message": "主题已应用", "theme_name": theme_name}


@register_tool(REMOVE_MAP_THEME_SCHEMA)
def remove_map_theme(args: dict[str, Any]) -> dict[str, Any]:
    theme_name = args.get("theme_name", "")
    collection = QgsProject.instance().mapThemeCollection()
    if not collection.hasMapTheme(theme_name):
        return {"error": "主题不存在"}
    collection.removeMapTheme(theme_name)
    return {"message": "主题已删除", "theme_name": theme_name}


# ---------------------------------------------------------------------------
# Extended map theme tools
# ---------------------------------------------------------------------------

RENAME_MAP_THEME_SCHEMA = {
    "type": "function",
    "function": {
        "name": "rename_map_theme",
        "description": "重命名地图主题。",
        "parameters": {
            "type": "object",
            "properties": {
                "theme_name": {"type": "string", "description": "原主题名称"},
                "new_name": {"type": "string", "description": "新主题名称"},
            },
            "required": ["theme_name", "new_name"],
        },
    },
}

DUPLICATE_MAP_THEME_SCHEMA = {
    "type": "function",
    "function": {
        "name": "duplicate_map_theme",
        "description": "复制地图主题。",
        "parameters": {
            "type": "object",
            "properties": {
                "theme_name": {"type": "string", "description": "源主题名称"},
                "new_name": {"type": "string", "description": "新主题名称"},
            },
            "required": ["theme_name", "new_name"],
        },
    },
}

SET_MAP_THEME_LAYER_VISIBILITY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_map_theme_layer_visibility",
        "description": "设置地图主题中指定图层的可见性。",
        "parameters": {
            "type": "object",
            "properties": {
                "theme_name": {"type": "string", "description": "主题名称"},
                "layer_name": {"type": "string", "description": "图层名称"},
                "visible": {"type": "boolean", "description": "是否可见"},
            },
            "required": ["theme_name", "layer_name", "visible"],
        },
    },
}


@register_tool(RENAME_MAP_THEME_SCHEMA)
def rename_map_theme(args: dict[str, Any]) -> dict[str, Any]:
    theme_name = args.get("theme_name", "")
    new_name = args.get("new_name", "")
    collection = QgsProject.instance().mapThemeCollection()
    if not collection.hasMapTheme(theme_name):
        return {"error": "主题不存在"}
    if collection.hasMapTheme(new_name):
        return {"error": "新主题名称已存在"}
    try:
        if not collection.renameMapTheme(theme_name, new_name):
            return {"error": "主题重命名失败"}
        return {"message": "主题已重命名", "new_name": new_name}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(DUPLICATE_MAP_THEME_SCHEMA)
def duplicate_map_theme(args: dict[str, Any]) -> dict[str, Any]:
    theme_name = args.get("theme_name", "")
    new_name = args.get("new_name", "")
    collection = QgsProject.instance().mapThemeCollection()
    if not collection.hasMapTheme(theme_name):
        return {"error": "主题不存在"}
    if collection.hasMapTheme(new_name):
        return {"error": "新主题名称已存在"}
    try:
        state = collection.mapThemeState(theme_name)
        collection.insert(new_name, state)
        return {"message": "主题已复制", "new_name": new_name}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_MAP_THEME_LAYER_VISIBILITY_SCHEMA)
def set_map_theme_layer_visibility(args: dict[str, Any]) -> dict[str, Any]:
    theme_name = args.get("theme_name", "")
    layer_name = args.get("layer_name", "")
    visible = bool(args.get("visible", True))
    collection = QgsProject.instance().mapThemeCollection()
    if not collection.hasMapTheme(theme_name):
        return {"error": "主题不存在"}
    layer = _layer_by_name(layer_name)
    if layer is None:
        return {"error": "图层不存在"}
    try:
        state = collection.mapThemeState(theme_name)
        existing = any(rec.layer() is layer for rec in state.layerRecords())
        if visible and not existing:
            state.addLayerRecord(QgsMapThemeCollection.MapThemeLayerRecord(layer))
        elif not visible and existing:
            state.removeLayerRecord(layer)
        collection.update(theme_name, state)
        return {"message": "主题图层可见性已更新", "layer": layer_name, "visible": visible}
    except Exception as exc:
        return {"error": str(exc)}
