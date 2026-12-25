from __future__ import annotations

from typing import Any

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor
from qgis.core import (
    Qgis,
    QgsCategorizedSymbolRenderer,
    QgsGraduatedSymbolRenderer,
    QgsGradientColorRamp,
    QgsHeatmapRenderer,
    QgsMapLayerStyle,
    QgsPalLayerSettings,
    QgsPainting,
    QgsProject,
    QgsProperty,
    QgsRendererCategory,
    QgsRuleBasedRenderer,
    QgsSingleSymbolRenderer,
    QgsStyle,
    QgsSymbol,
    QgsSymbolLayer,
    QgsTextFormat,
    QgsUnitTypes,
    QgsVectorLayer,
    QgsVectorLayerSimpleLabeling,
    QgsWkbTypes,
)

from .base import _layer_by_name, register_tool, serialize_value


SET_LAYER_OPACITY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_opacity",
        "description": "设置图层的整体透明度（0-1）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "opacity": {"type": "number", "description": "透明度，0 为完全透明，1 为不透明"},
            },
            "required": ["layer_name", "opacity"],
        },
    },
}

SET_SINGLE_SYMBOL_COLOR_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_single_symbol_color",
        "description": "将矢量图层设置为单一符号渲染，并指定颜色。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "color": {"type": "string", "description": "颜色，例如 #ff0000 或 red"},
            },
            "required": ["layer_name", "color"],
        },
    },
}

APPLY_CATEGORIZED_RENDERER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "apply_categorized_renderer",
        "description": "按字段对矢量图层进行分类渲染。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "分类字段"},
                "color_ramp": {
                    "type": "string",
                    "description": "颜色方案名称（random/viridis/plasma），默认 random",
                },
            },
            "required": ["layer_name", "field_name"],
        },
    },
}

APPLY_GRADUATED_RENDERER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "apply_graduated_renderer",
        "description": "按数值字段对矢量图层进行分级渲染。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "数值字段"},
                "classes": {"type": "integer", "description": "分类数，默认 5"},
                "start_color": {"type": "string", "description": "起始颜色，默认 #ffffcc"},
                "end_color": {"type": "string", "description": "结束颜色，默认 #800026"},
            },
            "required": ["layer_name", "field_name"],
        },
    },
}

GET_LAYER_STYLE_XML_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_layer_style_xml",
        "description": "导出图层的 QML 样式为 XML 字符串。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

SET_LAYER_STYLE_XML_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_style_xml",
        "description": "从 QML XML 字符串设置图层样式。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "xml": {"type": "string", "description": "QML XML 字符串"},
            },
            "required": ["layer_name", "xml"],
        },
    },
}

SET_LAYER_LABELS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_labels",
        "description": "启用图层标注，使用指定字段作为标签。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "标签字段"},
                "enabled": {"type": "boolean", "description": "是否启用，默认 true"},
            },
            "required": ["layer_name", "field_name"],
        },
    },
}


@register_tool(SET_LAYER_OPACITY_SCHEMA)
def set_layer_opacity(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    opacity = max(0.0, min(1.0, float(args.get("opacity", 1.0))))
    if hasattr(layer, "setOpacity"):
        layer.setOpacity(opacity)
        layer.triggerRepaint()
        return {"message": "图层透明度已更新", "opacity": opacity}
    return {"error": "该图层不支持设置透明度"}


@register_tool(SET_SINGLE_SYMBOL_COLOR_SCHEMA)
def set_single_symbol_color(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    color = QColor(args.get("color", "#000000"))
    if not color.isValid():
        return {"error": "颜色格式无效"}
    symbol = QgsSymbol.defaultSymbol(layer.geometryType())
    if symbol is None:
        return {"error": "无法创建默认符号"}
    symbol.setColor(color)
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    layer.triggerRepaint()
    return {"message": "单一符号颜色已设置"}


@register_tool(APPLY_CATEGORIZED_RENDERER_SCHEMA)
def apply_categorized_renderer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    field_name = args.get("field_name", "")
    field_idx = layer.fields().lookupField(field_name)
    if field_idx < 0:
        return {"error": f"字段 {field_name} 不存在"}

    color_ramp = args.get("color_ramp", "random")
    base_colors: dict[str, list[str]] = {
        "viridis": ["#440154", "#31688e", "#35b779", "#fde725"],
        "plasma": ["#0d0887", "#b83289", "#fca636", "#f0f921"],
    }
    palette = base_colors.get(color_ramp, ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00", "#ffff33"])

    values = layer.uniqueValues(field_idx, limit=1000)
    categories = []
    symbol = QgsSymbol.defaultSymbol(layer.geometryType())
    if symbol is None:
        return {"error": "无法创建默认符号"}
    for i, value in enumerate(sorted(values, key=str)):
        cat_symbol = symbol.clone()
        cat_symbol.setColor(QColor(palette[i % len(palette)]))
        categories.append(QgsRendererCategory(value, cat_symbol, str(value)))
    renderer = QgsCategorizedSymbolRenderer(field_name, categories)
    layer.setRenderer(renderer)
    layer.triggerRepaint()
    return {"message": "分类渲染已应用", "categories": len(categories)}


@register_tool(APPLY_GRADUATED_RENDERER_SCHEMA)
def apply_graduated_renderer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    field_name = args.get("field_name", "")
    field_idx = layer.fields().lookupField(field_name)
    if field_idx < 0:
        return {"error": f"字段 {field_name} 不存在"}

    classes = max(2, int(args.get("classes", 5)))
    start_color = QColor(args.get("start_color", "#ffffcc"))
    end_color = QColor(args.get("end_color", "#800026"))

    renderer = QgsGraduatedSymbolRenderer(field_name)
    renderer.setClassAttribute(field_name)
    renderer.setMode(QgsGraduatedSymbolRenderer.EqualInterval)
    renderer.updateClasses(layer, QgsGraduatedSymbolRenderer.EqualInterval, classes)
    renderer.setSourceColorRamp(QgsGradientColorRamp(start_color, end_color))
    renderer.updateColorRamp()
    layer.setRenderer(renderer)
    layer.triggerRepaint()
    return {"message": "分级渲染已应用", "classes": classes}


@register_tool(GET_LAYER_STYLE_XML_SCHEMA)
def get_layer_style_xml(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    try:
        from qgis.PyQt.QtXml import QDomDocument

        doc = QDomDocument("qgis")
        ok, error = layer.exportNamedStyle(doc)
        if not ok:
            return {"error": error or "导出样式失败"}
        return {"xml": doc.toString()}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_LAYER_STYLE_XML_SCHEMA)
def set_layer_style_xml(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    xml_string = args.get("xml", "")
    if not xml_string:
        return {"error": "XML 内容为空"}
    try:
        from qgis.PyQt.QtXml import QDomDocument

        doc = QDomDocument()
        doc.setContent(xml_string)
        ok, error = layer.importNamedStyle(doc)
        if not ok:
            return {"error": error or "导入样式失败"}
        layer.triggerRepaint()
        return {"message": "样式已应用"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_LAYER_LABELS_SCHEMA)
def set_layer_labels(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    field_name = args.get("field_name", "")
    field_idx = layer.fields().lookupField(field_name)
    if field_idx < 0:
        return {"error": f"字段 {field_name} 不存在"}
    enabled = args.get("enabled", True)
    layer.setLabelsEnabled(enabled)
    if enabled:
        settings = QgsPalLayerSettings()
        settings.fieldName = field_name
        settings.isExpression = False
        settings.placement = QgsPalLayerSettings.AroundPoint
        layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.triggerRepaint()
    return {"message": "标签设置已更新", "enabled": enabled}


APPLY_RULE_BASED_RENDERER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "apply_rule_based_renderer",
        "description": "为矢量图层应用基于规则的渲染器。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "rules": {
                    "type": "array",
                    "description": "规则列表，每项包含 label、expression、color，可选 width/size",
                    "items": {"type": "object"},
                },
            },
            "required": ["layer_name", "rules"],
        },
    },
}

APPLY_HEATMAP_RENDERER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "apply_heatmap_renderer",
        "description": "为点图层应用热力图渲染器。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "radius": {"type": "number", "description": "热力半径，默认 20"},
                "color_ramp": {"type": "string", "description": "颜色方案名称，默认 YlOrRd"},
            },
            "required": ["layer_name"],
        },
    },
}

SET_SYMBOL_SIZE_FIELD_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_symbol_size_field",
        "description": "按字段设置矢量图层符号的大小或线宽。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "字段名称"},
            },
            "required": ["layer_name", "field_name"],
        },
    },
}

SET_SYMBOL_ROTATION_FIELD_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_symbol_rotation_field",
        "description": "按字段设置点图层符号的旋转角度。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "字段名称"},
            },
            "required": ["layer_name", "field_name"],
        },
    },
}

COPY_LAYER_STYLE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "copy_layer_style",
        "description": "将源图层的渲染器/样式复制到目标图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "source_layer_name": {"type": "string", "description": "源图层名称"},
                "target_layer_name": {"type": "string", "description": "目标图层名称"},
            },
            "required": ["source_layer_name", "target_layer_name"],
        },
    },
}

SAVE_LAYER_STYLE_TO_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "save_layer_style_to_file",
        "description": "将图层样式保存为 QML 或 SLD 文件。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "file_path": {"type": "string", "description": "保存路径，.sld 保存为 SLD，其他为 QML"},
            },
            "required": ["layer_name", "file_path"],
        },
    },
}

LOAD_LAYER_STYLE_FROM_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "load_layer_style_from_file",
        "description": "从 QML 或 SLD 文件加载样式到图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "file_path": {"type": "string", "description": "样式文件路径"},
            },
            "required": ["layer_name", "file_path"],
        },
    },
}

LIST_COLOR_RAMPS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_color_ramps",
        "description": "列出 QGIS 默认样式中可用的颜色方案名称。",
        "parameters": {"type": "object", "properties": {}},
    },
}

SET_LABEL_PROPERTIES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_label_properties",
        "description": "配置图层标注属性，包括缓冲区、 Placement、比例尺可见性和表达式。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "标签字段"},
                "expression": {"type": "string", "description": "标签表达式，提供时优先使用"},
                "buffer_size": {"type": "number", "description": "缓冲大小"},
                "buffer_color": {"type": "string", "description": "缓冲颜色"},
                "placement": {
                    "type": "string",
                    "description": "Placement 模式：around_point/over_point/line/curved/horizontal",
                },
                "scale_min": {"type": "number", "description": "最小可见比例尺"},
                "scale_max": {"type": "number", "description": "最大可见比例尺"},
                "enabled": {"type": "boolean", "description": "是否启用标签，默认 true"},
            },
            "required": ["layer_name"],
        },
    },
}

SET_LABEL_SCALE_VISIBILITY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_label_scale_visibility",
        "description": "设置图层标注的比例尺可见范围。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "scale_min": {"type": "number", "description": "最小可见比例尺"},
                "scale_max": {"type": "number", "description": "最大可见比例尺"},
            },
            "required": ["layer_name"],
        },
    },
}

REMOVE_LABELS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "remove_labels",
        "description": "禁用图层标注。",
        "parameters": {
            "type": "object",
            "properties": {"layer_name": {"type": "string", "description": "图层名称"}},
            "required": ["layer_name"],
        },
    },
}


_PLACEMENT_MAP = {
    "around_point": QgsPalLayerSettings.AroundPoint,
    "over_point": QgsPalLayerSettings.OverPoint,
    "line": QgsPalLayerSettings.Line,
    "curved": QgsPalLayerSettings.Curved,
    "horizontal": QgsPalLayerSettings.Horizontal,
}


@register_tool(APPLY_RULE_BASED_RENDERER_SCHEMA)
def apply_rule_based_renderer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    rules = args.get("rules", [])
    if not isinstance(rules, list) or not rules:
        return {"error": "rules 参数为空或格式不正确"}
    symbol = QgsSymbol.defaultSymbol(layer.geometryType())
    if symbol is None:
        return {"error": "无法创建默认符号"}
    root_rule = QgsRuleBasedRenderer.Rule(symbol)
    for rule_def in rules:
        label = rule_def.get("label", "")
        expression = rule_def.get("expression", "")
        color = QColor(rule_def.get("color", "#000000"))
        if not color.isValid():
            color = QColor("#000000")
        rule_symbol = symbol.clone()
        rule_symbol.setColor(color)
        width = rule_def.get("width")
        size = rule_def.get("size")
        if width is not None and hasattr(rule_symbol, "setWidth"):
            rule_symbol.setWidth(float(width))
        if size is not None and hasattr(rule_symbol, "setSize"):
            rule_symbol.setSize(float(size))
        child = QgsRuleBasedRenderer.Rule(rule_symbol, 0, 0, expression, label)
        root_rule.appendChild(child)
    renderer = QgsRuleBasedRenderer(root_rule)
    layer.setRenderer(renderer)
    layer.triggerRepaint()
    return {"message": "规则渲染已应用", "rules": len(rules)}


@register_tool(APPLY_HEATMAP_RENDERER_SCHEMA)
def apply_heatmap_renderer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    if layer.geometryType() != QgsWkbTypes.PointGeometry:
        return {"error": "热力图仅支持点图层"}
    radius = float(args.get("radius", 20))
    ramp_name = args.get("color_ramp", "YlOrRd")
    ramp = QgsStyle.defaultStyle().colorRamp(ramp_name)
    if ramp is None:
        ramp = QgsGradientColorRamp(QColor("#0000ff"), QColor("#ff0000"))
    renderer = QgsHeatmapRenderer()
    renderer.setRadius(radius)
    renderer.setColorRamp(ramp)
    layer.setRenderer(renderer)
    layer.triggerRepaint()
    return {"message": "热力图渲染已应用", "radius": radius, "color_ramp": ramp_name}


@register_tool(SET_SYMBOL_SIZE_FIELD_SCHEMA)
def set_symbol_size_field(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    field_name = args.get("field_name", "")
    if layer.fields().lookupField(field_name) < 0:
        return {"error": f"字段 {field_name} 不存在"}
    symbol = QgsSymbol.defaultSymbol(layer.geometryType())
    if symbol is None:
        return {"error": "无法创建默认符号"}
    prop = QgsProperty.fromField(field_name)
    if layer.geometryType() == QgsWkbTypes.PointGeometry:
        if hasattr(symbol, "setDataDefinedSize"):
            symbol.setDataDefinedSize(prop)
        else:
            symbol.symbolLayers()[0].setDataDefinedProperty(QgsSymbolLayer.PropertySize, prop)
    else:
        for sl in symbol.symbolLayers():
            sl.setDataDefinedProperty(QgsSymbolLayer.PropertyStrokeWidth, prop)
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    layer.triggerRepaint()
    return {"message": "符号大小/宽度字段已设置", "field": field_name}


@register_tool(SET_SYMBOL_ROTATION_FIELD_SCHEMA)
def set_symbol_rotation_field(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    field_name = args.get("field_name", "")
    if layer.fields().lookupField(field_name) < 0:
        return {"error": f"字段 {field_name} 不存在"}
    if layer.geometryType() != QgsWkbTypes.PointGeometry:
        return {"error": "仅支持点图层的符号旋转"}
    symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.PointGeometry)
    if symbol is None:
        return {"error": "无法创建默认符号"}
    prop = QgsProperty.fromField(field_name)
    if hasattr(symbol, "setDataDefinedAngle"):
        symbol.setDataDefinedAngle(prop)
    else:
        symbol.symbolLayers()[0].setDataDefinedProperty(QgsSymbolLayer.PropertyAngle, prop)
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    layer.triggerRepaint()
    return {"message": "符号旋转字段已设置", "field": field_name}


@register_tool(COPY_LAYER_STYLE_SCHEMA)
def copy_layer_style(args: dict[str, Any]) -> dict[str, Any]:
    source = _layer_by_name(args.get("source_layer_name", ""))
    target = _layer_by_name(args.get("target_layer_name", ""))
    if source is None or target is None:
        return {"error": "源图层或目标图层不存在"}
    try:
        if isinstance(source, QgsVectorLayer) and isinstance(target, QgsVectorLayer):
            target.setRenderer(source.renderer().clone())
            if source.labeling() is not None:
                target.setLabeling(source.labeling().clone())
        else:
            source_manager = source.styleManager()
            style_xml = source_manager.style(source_manager.currentStyle())
            target_manager = target.styleManager()
            target_manager.setStyle(target_manager.currentStyle(), style_xml)
        target.triggerRepaint()
        return {"message": "图层样式已复制", "source": source.name(), "target": target.name()}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SAVE_LAYER_STYLE_TO_FILE_SCHEMA)
def save_layer_style_to_file(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    file_path = args.get("file_path", "")
    if not file_path:
        return {"error": "文件路径为空"}
    try:
        if file_path.lower().endswith(".sld"):
            ok, msg = layer.saveSldStyle(file_path)
        else:
            ok, msg = layer.saveNamedStyle(file_path)
        if not ok:
            return {"error": msg or "保存样式失败"}
        return {"message": "图层样式已保存", "file_path": file_path}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(LOAD_LAYER_STYLE_FROM_FILE_SCHEMA)
def load_layer_style_from_file(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    file_path = args.get("file_path", "")
    if not file_path:
        return {"error": "文件路径为空"}
    try:
        if file_path.lower().endswith(".sld"):
            ok, msg = layer.loadSldStyle(file_path)
        else:
            ok, msg = layer.loadNamedStyle(file_path)
        if not ok:
            return {"error": msg or "加载样式失败"}
        layer.triggerRepaint()
        return {"message": "图层样式已加载", "file_path": file_path}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(LIST_COLOR_RAMPS_SCHEMA)
def list_color_ramps(args: dict[str, Any]) -> dict[str, Any]:
    try:
        style = QgsStyle.defaultStyle()
        names = style.colorRampNames()
        return {"color_ramps": list(names)}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_LABEL_PROPERTIES_SCHEMA)
def set_label_properties(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    field_name = args.get("field_name", "")
    expression = args.get("expression", "")
    if expression:
        settings = QgsPalLayerSettings()
        settings.fieldName = expression
        settings.isExpression = True
    elif field_name:
        if layer.fields().lookupField(field_name) < 0:
            return {"error": f"字段 {field_name} 不存在"}
        settings = QgsPalLayerSettings()
        settings.fieldName = field_name
        settings.isExpression = False
    else:
        return {"error": "必须提供 field_name 或 expression"}
    placement = args.get("placement")
    if placement:
        mode = _PLACEMENT_MAP.get(placement)
        if mode is not None:
            settings.placement = mode
    buffer_size = args.get("buffer_size")
    buffer_color = args.get("buffer_color")
    if buffer_size is not None or buffer_color:
        fmt = settings.format()
        buf = fmt.buffer()
        buf.setEnabled(True)
        if buffer_size is not None:
            buf.setSize(float(buffer_size))
        if buffer_color:
            color = QColor(buffer_color)
            if color.isValid():
                buf.setColor(color)
        fmt.setBufferSettings(buf)
        settings.setFormat(fmt)
    scale_min = args.get("scale_min")
    scale_max = args.get("scale_max")
    if scale_min is not None or scale_max is not None:
        settings.scaleVisibility = True
        if scale_min is not None:
            settings.minimumScale = float(scale_min)
        if scale_max is not None:
            settings.maximumScale = float(scale_max)
    enabled = args.get("enabled", True)
    layer.setLabelsEnabled(enabled)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.triggerRepaint()
    return {"message": "标签属性已设置", "enabled": enabled}


@register_tool(SET_LABEL_SCALE_VISIBILITY_SCHEMA)
def set_label_scale_visibility(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    labeling = layer.labeling()
    if labeling is None or not hasattr(labeling, "settings"):
        return {"error": "图层尚未配置标签"}
    settings = labeling.settings().clone()
    settings.scaleVisibility = True
    scale_min = args.get("scale_min")
    scale_max = args.get("scale_max")
    if scale_min is not None:
        settings.minimumScale = float(scale_min)
    if scale_max is not None:
        settings.maximumScale = float(scale_max)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.setLabelsEnabled(True)
    layer.triggerRepaint()
    return {"message": "标签比例尺可见性已设置", "minimum_scale": scale_min, "maximum_scale": scale_max}


@register_tool(REMOVE_LABELS_SCHEMA)
def remove_labels(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    layer.setLabelsEnabled(False)
    layer.triggerRepaint()
    return {"message": "标签已禁用"}


# ---------------------------------------------------------------------------
# Extended symbology tools
# ---------------------------------------------------------------------------

SET_LAYER_BLEND_MODE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_blend_mode",
        "description": "设置图层的混合模式（如 Multiply、Screen、Overlay 等）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "blend_mode": {
                    "type": "string",
                    "description": "混合模式：Normal/Multiply/Screen/Overlay/Darken/Lighten/ColorBurn/ColorDodge",
                },
            },
            "required": ["layer_name", "blend_mode"],
        },
    },
}

SET_FEATURE_BLEND_MODE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_feature_blend_mode",
        "description": "设置矢量图层的要素级混合模式。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "blend_mode": {
                    "type": "string",
                    "description": "混合模式：Normal/Multiply/Screen/Overlay/Darken/Lighten/ColorBurn/ColorDodge",
                },
            },
            "required": ["layer_name", "blend_mode"],
        },
    },
}

APPLY_POINT_CLUSTER_RENDERER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "apply_point_cluster_renderer",
        "description": "为点图层应用点聚类渲染器。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "点图层名称"},
                "distance": {"type": "number", "description": "聚类距离（像素），默认 50"},
                "color": {"type": "string", "description": "聚类符号颜色，默认 #ff0000"},
            },
            "required": ["layer_name"],
        },
    },
}

APPLY_INVERTED_RENDERER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "apply_inverted_renderer",
        "description": "为面图层应用反转多边形渲染器（填充外部区域）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "面图层名称"},
                "color": {"type": "string", "description": "填充颜色，默认 #000000"},
                "opacity": {"type": "number", "description": "不透明度 0-1，默认 0.5"},
            },
            "required": ["layer_name"],
        },
    },
}

SET_GEOMETRY_GENERATOR_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_geometry_generator",
        "description": "为矢量图层设置几何生成器符号，通过表达式动态生成几何。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "几何生成器表达式，如 buffer($geometry, 100)"},
                "output_geometry_type": {
                    "type": "string",
                    "description": "输出几何类型：Point/LineString/Polygon",
                },
                "color": {"type": "string", "description": "符号颜色，默认 #00ff00"},
            },
            "required": ["layer_name", "expression"],
        },
    },
}

SET_LEGEND_SETTINGS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_legend_settings",
        "description": "设置图层的图例设置（如分类标题、分组等）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "title": {"type": "string", "description": "图例标题"},
                "show_feature_count": {"type": "boolean", "description": "是否在图层树图例中显示要素数"},
            },
            "required": ["layer_name"],
        },
    },
}


def _blend_mode(name: str):
    """Resolve blend modes lazily enough for older QGIS/test stubs."""
    modes = getattr(Qgis, "BlendMode", None)
    if modes is None:
        return None
    return getattr(modes, name, getattr(modes, "Normal", None))


_BLEND_MODE_MAP = {
    "normal": _blend_mode("Normal"),
    "multiply": _blend_mode("Multiply"),
    "screen": _blend_mode("Screen"),
    "overlay": _blend_mode("Overlay"),
    "darken": _blend_mode("Darken"),
    "lighten": _blend_mode("Lighten"),
    "colorburn": _blend_mode("Burn"),
    "burn": _blend_mode("Burn"),
    "colordodge": _blend_mode("Dodge"),
    "dodge": _blend_mode("Dodge"),
    "hardlight": _blend_mode("HardLight"),
    "softlight": _blend_mode("SoftLight"),
    "difference": _blend_mode("Difference"),
    "addition": _blend_mode("Addition"),
    "subtract": _blend_mode("Subtract"),
}


@register_tool(SET_LAYER_BLEND_MODE_SCHEMA)
def set_layer_blend_mode(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    blend_mode = args.get("blend_mode", "normal").lower()
    if blend_mode not in _BLEND_MODE_MAP:
        return {"error": f"未知混合模式: {blend_mode}"}
    mode = QgsPainting.getCompositionMode(_BLEND_MODE_MAP[blend_mode])
    try:
        if hasattr(layer, "setBlendMode"):
            layer.setBlendMode(mode)
        layer.triggerRepaint()
        return {"message": "图层混合模式已设置", "blend_mode": blend_mode}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_FEATURE_BLEND_MODE_SCHEMA)
def set_feature_blend_mode(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    blend_mode = args.get("blend_mode", "normal").lower()
    if blend_mode not in _BLEND_MODE_MAP:
        return {"error": f"未知混合模式: {blend_mode}"}
    mode = QgsPainting.getCompositionMode(_BLEND_MODE_MAP[blend_mode])
    try:
        if not hasattr(layer, "setFeatureBlendMode"):
            return {"error": "当前 QGIS 版本不支持要素混合模式"}
        layer.setFeatureBlendMode(mode)
        layer.triggerRepaint()
        return {"message": "要素混合模式已设置", "blend_mode": blend_mode}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(APPLY_POINT_CLUSTER_RENDERER_SCHEMA)
def apply_point_cluster_renderer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    if layer.geometryType() != QgsWkbTypes.PointGeometry:
        return {"error": "仅支持点图层"}
    distance = float(args.get("distance", 50))
    color = QColor(args.get("color", "#ff0000"))
    try:
        from qgis.core import QgsPointClusterRenderer
        renderer = QgsPointClusterRenderer()
        renderer.setTolerance(distance)
        renderer.setToleranceUnit(Qgis.RenderUnit.Pixels)
        point_symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.PointGeometry)
        if point_symbol is not None:
            renderer.setEmbeddedRenderer(QgsSingleSymbolRenderer(point_symbol))
        cluster_symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.PointGeometry)
        if cluster_symbol is not None:
            cluster_symbol.setColor(color)
            renderer.setClusterSymbol(cluster_symbol)
        layer.setRenderer(renderer)
        layer.triggerRepaint()
        return {"message": "点聚类渲染已应用", "distance": distance}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(APPLY_INVERTED_RENDERER_SCHEMA)
def apply_inverted_renderer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    if layer.geometryType() != QgsWkbTypes.PolygonGeometry:
        return {"error": "仅支持面图层"}
    color = QColor(args.get("color", "#000000"))
    opacity = max(0.0, min(1.0, float(args.get("opacity", 0.5))))
    try:
        from qgis.core import QgsInvertedPolygonRenderer
        symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.PolygonGeometry)
        if symbol is None:
            return {"error": "无法创建默认符号"}
        symbol.setColor(color)
        symbol.setOpacity(opacity)
        renderer = QgsInvertedPolygonRenderer(QgsSingleSymbolRenderer(symbol))
        layer.setRenderer(renderer)
        layer.triggerRepaint()
        return {"message": "反转多边形渲染已应用"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_GEOMETRY_GENERATOR_SCHEMA)
def set_geometry_generator(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    expression = args.get("expression", "")
    output_type = args.get("output_geometry_type", "Polygon")
    color = QColor(args.get("color", "#00ff00"))
    try:
        from qgis.core import QgsGeometryGeneratorSymbolLayer
        geom_type_map = {
            "point": (Qgis.GeometryType.Point, Qgis.SymbolType.Marker),
            "linestring": (Qgis.GeometryType.Line, Qgis.SymbolType.Line),
            "polygon": (Qgis.GeometryType.Polygon, Qgis.SymbolType.Fill),
        }
        output_geom, symbol_type = geom_type_map.get(
            output_type.lower(), geom_type_map["polygon"]
        )
        gen_layer = QgsGeometryGeneratorSymbolLayer.create(
            {"geometryExpression": expression}
        )
        if gen_layer is None:
            return {"error": "无法创建几何生成器符号层"}
        gen_layer.setGeometryExpression(expression)
        gen_layer.setSymbolType(symbol_type)
        sub_symbol = QgsSymbol.defaultSymbol(output_geom)
        if sub_symbol is None:
            return {"error": "无法创建几何生成器子符号"}
        sub_symbol.setColor(color)
        gen_layer.setSubSymbol(sub_symbol)
        base_symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        if base_symbol is None:
            return {"error": "无法创建默认符号"}
        base_symbol.changeSymbolLayer(0, gen_layer)
        layer.setRenderer(QgsSingleSymbolRenderer(base_symbol))
        layer.triggerRepaint()
        return {"message": "几何生成器已设置", "expression": expression}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_LEGEND_SETTINGS_SCHEMA)
def set_legend_settings(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    title = args.get("title")
    show_feature_count = args.get("show_feature_count")
    try:
        node = QgsProject.instance().layerTreeRoot().findLayer(layer.id())
        if node is None:
            return {"error": "图层树节点不存在"}
        if title is not None:
            node.setCustomProperty("legend/title-label", str(title))
        if show_feature_count is not None:
            node.setCustomProperty("showFeatureCount", bool(show_feature_count))
        layer.triggerRepaint()
        return {
            "message": "图例设置已更新",
            "title": title,
            "show_feature_count": show_feature_count,
        }
    except Exception as exc:
        return {"error": str(exc)}
