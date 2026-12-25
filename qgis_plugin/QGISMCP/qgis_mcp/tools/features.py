from __future__ import annotations

from typing import Any

from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QTransform
from qgis.core import (
    Qgis,
    QgsExpression,
    QgsFeature,
    QgsFeatureRequest,
    QgsField,
    QgsGeometry,
    QgsPointXY,
    QgsProject,
    QgsVectorLayer,
    QgsWkbTypes,
)

from .base import _layer_by_name, register_tool


def _get_target_features(layer: QgsVectorLayer, args: dict[str, Any]) -> list[QgsFeature]:
    """根据 selected/expression 参数获取目标要素列表。"""
    expression = args.get("expression", "")
    selected = args.get("selected", False)
    if expression:
        layer.selectByExpression(expression)
        return list(layer.selectedFeatures())
    if selected:
        return list(layer.selectedFeatures())
    return list(layer.getFeatures())


def _copy_layer_fields(source_layer: QgsVectorLayer, target_layer: QgsVectorLayer) -> None:
    """将源图层字段复制到目标内存图层。"""
    target_layer.startEditing()
    for field in source_layer.fields():
        target_layer.addAttribute(
            QgsField(
                field.name(),
                field.type(),
                field.typeName(),
                field.length(),
                field.precision(),
            )
        )
    target_layer.updateFields()


def _create_memory_output_layer(
    geometry_type: str,
    crs_authid: str,
    name: str,
    source_layer: QgsVectorLayer | None = None,
) -> QgsVectorLayer | None:
    """创建内存输出图层，可选从源图层复制字段。"""
    out_layer = QgsVectorLayer(f"{geometry_type}?crs={crs_authid}", name, "memory")
    if not out_layer.isValid():
        return None
    if source_layer is not None:
        _copy_layer_fields(source_layer, out_layer)
    return out_layer


def _overlay_geometry(overlay_layer: QgsVectorLayer) -> QgsGeometry | None:
    """获取叠加图层的几何：单要素直接用，多要素取并集。"""
    geoms = [f.geometry() for f in overlay_layer.getFeatures() if not f.geometry().isNull()]
    if not geoms:
        return None
    if len(geoms) == 1:
        return geoms[0]
    return QgsGeometry.unaryUnion(geoms)


CREATE_FEATURE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "create_feature",
        "description": "向矢量图层添加一个几何要素（支持 WKT）和属性。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "wkt": {"type": "string", "description": "几何 WKT 字符串"},
                "attributes": {
                    "type": "object",
                    "description": "字段名到属性值的字典",
                },
            },
            "required": ["layer_name", "wkt"],
        },
    },
}

DELETE_FEATURES_BY_EXPRESSION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "delete_features_by_expression",
        "description": "删除图层中匹配表达式的所有要素。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "QgsExpression 表达式"},
            },
            "required": ["layer_name", "expression"],
        },
    },
}

BUFFER_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "buffer_features",
        "description": "对选中或匹配表达式的要素进行缓冲。可选输出到新内存图层，否则直接修改原图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "distance": {"type": "number", "description": "缓冲距离（图层单位）"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_layer_name": {"type": "string", "description": "输出图层名称，留空则修改原图层"},
                "segments": {"type": "integer", "description": "缓冲分段数，默认 8"},
            },
            "required": ["layer_name", "distance"],
        },
    },
}

TRANSLATE_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "translate_features",
        "description": "平移选中要素（dx/dy，图层单位）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "dx": {"type": "number", "description": "X 方向偏移"},
                "dy": {"type": "number", "description": "Y 方向偏移"},
            },
            "required": ["layer_name", "dx", "dy"],
        },
    },
}

CENTROID_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "centroid_layer",
        "description": "根据输入图层创建质心内存图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "output_name": {"type": "string", "description": "输出图层名称，默认 centroids"},
            },
            "required": ["layer_name"],
        },
    },
}


@register_tool(CREATE_FEATURE_SCHEMA)
def create_feature(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    geom = QgsGeometry.fromWkt(args.get("wkt", ""))
    if geom is None or geom.isNull():
        return {"error": "WKT 几何解析失败"}

    feat = QgsFeature(layer.fields())
    feat.setGeometry(geom)
    attributes = args.get("attributes", {})
    for name, value in attributes.items():
        idx = layer.fields().lookupField(name)
        if idx >= 0:
            feat.setAttribute(idx, value)

    if not layer.isEditable():
        layer.startEditing()
    try:
        layer.addFeature(feat)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "要素已添加"}


@register_tool(DELETE_FEATURES_BY_EXPRESSION_SCHEMA)
def delete_features_by_expression(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    expression = args.get("expression", "")
    layer.selectByExpression(expression)
    count = layer.selectedFeatureCount()
    if count == 0:
        return {"message": "没有匹配要素"}
    deleted = layer.deleteSelectedFeatures()
    return {"message": "要素已删除", "deleted": deleted}


@register_tool(BUFFER_FEATURES_SCHEMA)
def buffer_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    distance = args.get("distance", 0)
    segments = args.get("segments", 8)
    selected = args.get("selected", False)
    expression = args.get("expression", "")
    output_name = args.get("output_layer_name", "")

    if expression:
        layer.selectByExpression(expression)
        features = list(layer.selectedFeatures())
    elif selected:
        features = list(layer.selectedFeatures())
    else:
        features = list(layer.getFeatures())

    if not features:
        return {"message": "没有要缓冲的要素"}

    if output_name:
        out_layer = QgsVectorLayer(
            f"Polygon?crs={layer.crs().authid()}", output_name, "memory"
        )
        if not out_layer.isValid():
            return {"error": "创建输出图层失败"}
        out_layer.startEditing()
        for field in layer.fields():
            out_layer.addAttribute(QgsField(field.name(), field.type(), field.typeName(), field.length(), field.precision()))
        out_layer.updateFields()
        for feat in features:
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_geom = feat.geometry().buffer(distance, segments)
            new_feat.setGeometry(new_geom)
            out_layer.addFeature(new_feat)
        out_layer.commitChanges()
        QgsProject.instance().addMapLayer(out_layer)
        return {"message": "缓冲完成", "output_layer": output_name, "count": len(features)}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            new_geom = feat.geometry().buffer(distance, segments)
            layer.changeGeometry(feat.id(), new_geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "缓冲已应用到原图层", "count": len(features)}


@register_tool(TRANSLATE_FEATURES_SCHEMA)
def translate_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    dx = args.get("dx", 0)
    dy = args.get("dy", 0)
    features = list(layer.selectedFeatures())
    if not features:
        return {"message": "没有选中的要素"}
    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            geom = feat.geometry()
            geom.translate(dx, dy)
            layer.changeGeometry(feat.id(), geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "平移完成", "count": len(features)}


@register_tool(CENTROID_LAYER_SCHEMA)
def centroid_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    output_name = args.get("output_name", "centroids")
    out_layer = QgsVectorLayer(
        f"Point?crs={layer.crs().authid()}", output_name, "memory"
    )
    if not out_layer.isValid():
        return {"error": "创建输出图层失败"}

    out_layer.startEditing()
    for field in layer.fields():
        out_layer.addAttribute(QgsField(field.name(), field.type(), field.typeName(), field.length(), field.precision()))
    out_layer.updateFields()

    count = 0
    for feat in layer.getFeatures():
        centroid = feat.geometry().centroid()
        if centroid.isNull():
            continue
        new_feat = QgsFeature(out_layer.fields())
        new_feat.setAttributes(feat.attributes())
        new_feat.setGeometry(centroid)
        out_layer.addFeature(new_feat)
        count += 1

    out_layer.commitChanges()
    QgsProject.instance().addMapLayer(out_layer)
    return {"message": "质心图层已创建", "output_layer": output_name, "count": count}


SIMPLIFY_GEOMETRY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "simplify_geometry",
        "description": "简化选中或匹配表达式要素的几何，使用容差。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "tolerance": {"type": "number", "description": "简化容差（图层单位）"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_layer_name": {"type": "string", "description": "输出图层名称，留空则修改原图层"},
            },
            "required": ["layer_name", "tolerance"],
        },
    },
}

DENSIFY_GEOMETRY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "densify_geometry",
        "description": "对选中或匹配表达式要素的几何进行密化，可指定顶点数或距离。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "count": {"type": "integer", "description": "每段添加的顶点数"},
                "distance": {"type": "number", "description": "按距离密化（图层单位）"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_layer_name": {"type": "string", "description": "输出图层名称，留空则修改原图层"},
            },
            "required": ["layer_name"],
        },
    },
}

CONVEX_HULL_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "convex_hull_features",
        "description": "从选中或匹配表达式要素创建凸包内存图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_name": {"type": "string", "description": "输出图层名称，默认 convex_hull"},
            },
            "required": ["layer_name"],
        },
    },
}

DISSOLVE_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "dissolve_features",
        "description": "融合选中或匹配表达式要素。可指定字段进行分组融合，否则融合为单一几何。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "dissolve_field": {"type": "string", "description": "分组融合字段，留空则全部融合"},
                "output_name": {"type": "string", "description": "输出图层名称，默认 dissolved"},
            },
            "required": ["layer_name"],
        },
    },
}

INTERSECT_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "intersect_features",
        "description": "将选中或匹配表达式要素与叠加图层进行相交。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "输入图层名称"},
                "overlay_layer_name": {"type": "string", "description": "叠加图层名称"},
                "expression": {"type": "string", "description": "输入图层筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理输入图层选中要素"},
                "output_layer_name": {"type": "string", "description": "输出图层名称，留空则修改原图层"},
            },
            "required": ["layer_name", "overlay_layer_name"],
        },
    },
}

UNION_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "union_features",
        "description": "将选中或匹配表达式要素联合为一个几何，输出到内存图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_name": {"type": "string", "description": "输出图层名称，默认 union"},
            },
            "required": ["layer_name"],
        },
    },
}

DIFFERENCE_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "difference_features",
        "description": "将选中或匹配表达式要素与叠加图层进行差集。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "输入图层名称"},
                "overlay_layer_name": {"type": "string", "description": "叠加图层名称"},
                "expression": {"type": "string", "description": "输入图层筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理输入图层选中要素"},
                "output_layer_name": {"type": "string", "description": "输出图层名称，留空则修改原图层"},
            },
            "required": ["layer_name", "overlay_layer_name"],
        },
    },
}

GEOMETRY_TO_WKT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "geometry_to_wkt",
        "description": "将选中或匹配表达式要素的几何转换为 WKT 列表。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
            },
            "required": ["layer_name"],
        },
    },
}

WKT_TO_GEOMETRY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "wkt_to_geometry",
        "description": "根据 WKT 更新选中或匹配表达式要素的几何。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "wkt": {"type": "string", "description": "几何 WKT 字符串"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected/feature_id 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "feature_id": {"type": "integer", "description": "指定要更新的要素 ID"},
            },
            "required": ["layer_name", "wkt"],
        },
    },
}

VALIDATE_GEOMETRY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "validate_geometry",
        "description": "检查选中或匹配表达式要素的几何有效性。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
            },
            "required": ["layer_name"],
        },
    },
}

REPAIR_GEOMETRY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "repair_geometry",
        "description": "修复选中或匹配表达式要素的几何，使其变为有效几何。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
            },
            "required": ["layer_name"],
        },
    },
}


@register_tool(SIMPLIFY_GEOMETRY_SCHEMA)
def simplify_geometry(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    tolerance = args.get("tolerance", 0)
    output_name = args.get("output_layer_name", "")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要简化的要素"}

    if output_name:
        geom_type = QgsWkbTypes.displayString(layer.wkbType())
        out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
        if out_layer is None:
            return {"error": "创建输出图层失败"}
        for feat in features:
            new_geom = feat.geometry().simplify(tolerance)
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_feat.setGeometry(new_geom)
            out_layer.addFeature(new_feat)
        out_layer.commitChanges()
        QgsProject.instance().addMapLayer(out_layer)
        return {"message": "简化完成", "output_layer": output_name, "count": len(features)}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            new_geom = feat.geometry().simplify(tolerance)
            layer.changeGeometry(feat.id(), new_geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "简化已应用到原图层", "count": len(features)}


@register_tool(DENSIFY_GEOMETRY_SCHEMA)
def densify_geometry(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    count = args.get("count")
    distance = args.get("distance")
    if count is None and distance is None:
        return {"error": "必须提供 count 或 distance 参数"}

    output_name = args.get("output_layer_name", "")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要密化的要素"}

    def _densify(geom: QgsGeometry) -> QgsGeometry:
        if count is not None:
            return geom.densifyByCount(int(count))
        return geom.densifyByDistance(float(distance))

    if output_name:
        geom_type = QgsWkbTypes.displayString(layer.wkbType())
        out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
        if out_layer is None:
            return {"error": "创建输出图层失败"}
        for feat in features:
            new_geom = _densify(feat.geometry())
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_feat.setGeometry(new_geom)
            out_layer.addFeature(new_feat)
        out_layer.commitChanges()
        QgsProject.instance().addMapLayer(out_layer)
        return {"message": "密化完成", "output_layer": output_name, "count": len(features)}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            new_geom = _densify(feat.geometry())
            layer.changeGeometry(feat.id(), new_geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "密化已应用到原图层", "count": len(features)}


@register_tool(CONVEX_HULL_FEATURES_SCHEMA)
def convex_hull_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    output_name = args.get("output_name", "convex_hull")
    features = _get_target_features(layer, args)
    geoms = [f.geometry() for f in features if not f.geometry().isNull()]
    if not geoms:
        return {"message": "没有有效几何"}

    hull = QgsGeometry.unaryUnion(geoms).convexHull()
    out_layer = QgsVectorLayer(f"Polygon?crs={layer.crs().authid()}", output_name, "memory")
    if not out_layer.isValid():
        return {"error": "创建输出图层失败"}

    out_layer.startEditing()
    new_feat = QgsFeature(out_layer.fields())
    new_feat.setGeometry(hull)
    out_layer.addFeature(new_feat)
    out_layer.commitChanges()
    QgsProject.instance().addMapLayer(out_layer)
    return {"message": "凸包图层已创建", "output_layer": output_name, "count": 1}


@register_tool(DISSOLVE_FEATURES_SCHEMA)
def dissolve_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    output_name = args.get("output_name", "dissolved")
    dissolve_field = args.get("dissolve_field", "")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要融合的要素"}

    geom_type = QgsWkbTypes.displayString(layer.wkbType())
    out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
    if out_layer is None:
        return {"error": "创建输出图层失败"}

    def _add_result_feature(attributes: dict[str, Any], geom: QgsGeometry) -> None:
        new_feat = QgsFeature(out_layer.fields())
        for name, value in attributes.items():
            idx = out_layer.fields().lookupField(name)
            if idx >= 0:
                new_feat.setAttribute(idx, value)
        new_feat.setGeometry(geom)
        out_layer.addFeature(new_feat)

    if dissolve_field:
        groups: dict[Any, list[QgsGeometry]] = {}
        group_attrs: dict[Any, dict[str, Any]] = {}
        for feat in features:
            key = feat.attribute(dissolve_field)
            groups.setdefault(key, []).append(feat.geometry())
            if key not in group_attrs:
                group_attrs[key] = {dissolve_field: key}
        for key, geoms in groups.items():
            union = QgsGeometry.unaryUnion(geoms)
            _add_result_feature(group_attrs[key], union)
    else:
        geoms = [f.geometry() for f in features]
        union = QgsGeometry.unaryUnion(geoms)
        _add_result_feature({}, union)

    out_layer.commitChanges()
    QgsProject.instance().addMapLayer(out_layer)
    return {"message": "融合完成", "output_layer": output_name, "count": len(features)}


@register_tool(INTERSECT_FEATURES_SCHEMA)
def intersect_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    overlay = _layer_by_name(args.get("overlay_layer_name", ""))
    if overlay is None:
        return {"error": "叠加图层不存在"}
    if not isinstance(overlay, QgsVectorLayer):
        return {"error": "叠加图层仅支持矢量图层"}

    overlay_geom = _overlay_geometry(overlay)
    if overlay_geom is None:
        return {"error": "叠加图层没有有效几何"}

    output_name = args.get("output_layer_name", "")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要相交的要素"}

    if output_name:
        geom_type = QgsWkbTypes.displayString(layer.wkbType())
        out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
        if out_layer is None:
            return {"error": "创建输出图层失败"}
        for feat in features:
            new_geom = feat.geometry().intersection(overlay_geom)
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_feat.setGeometry(new_geom)
            out_layer.addFeature(new_feat)
        out_layer.commitChanges()
        QgsProject.instance().addMapLayer(out_layer)
        return {"message": "相交完成", "output_layer": output_name, "count": len(features)}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            new_geom = feat.geometry().intersection(overlay_geom)
            layer.changeGeometry(feat.id(), new_geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "相交已应用到原图层", "count": len(features)}


@register_tool(UNION_FEATURES_SCHEMA)
def union_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    output_name = args.get("output_name", "union")
    features = _get_target_features(layer, args)
    geoms = [f.geometry() for f in features if not f.geometry().isNull()]
    if not geoms:
        return {"message": "没有有效几何"}

    union = QgsGeometry.unaryUnion(geoms)
    geom_type = QgsWkbTypes.displayString(layer.wkbType())
    out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
    if out_layer is None:
        return {"error": "创建输出图层失败"}

    new_feat = QgsFeature(out_layer.fields())
    new_feat.setGeometry(union)
    out_layer.addFeature(new_feat)
    out_layer.commitChanges()
    QgsProject.instance().addMapLayer(out_layer)
    return {"message": "联合完成", "output_layer": output_name, "count": len(features)}


@register_tool(DIFFERENCE_FEATURES_SCHEMA)
def difference_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    overlay = _layer_by_name(args.get("overlay_layer_name", ""))
    if overlay is None:
        return {"error": "叠加图层不存在"}
    if not isinstance(overlay, QgsVectorLayer):
        return {"error": "叠加图层仅支持矢量图层"}

    overlay_geom = _overlay_geometry(overlay)
    if overlay_geom is None:
        return {"error": "叠加图层没有有效几何"}

    output_name = args.get("output_layer_name", "")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要差集的要素"}

    if output_name:
        geom_type = QgsWkbTypes.displayString(layer.wkbType())
        out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
        if out_layer is None:
            return {"error": "创建输出图层失败"}
        for feat in features:
            new_geom = feat.geometry().difference(overlay_geom)
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_feat.setGeometry(new_geom)
            out_layer.addFeature(new_feat)
        out_layer.commitChanges()
        QgsProject.instance().addMapLayer(out_layer)
        return {"message": "差集完成", "output_layer": output_name, "count": len(features)}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            new_geom = feat.geometry().difference(overlay_geom)
            layer.changeGeometry(feat.id(), new_geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "差集已应用到原图层", "count": len(features)}


@register_tool(GEOMETRY_TO_WKT_SCHEMA)
def geometry_to_wkt(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    features = _get_target_features(layer, args)
    wkts: list[str | None] = []
    for feat in features:
        geom = feat.geometry()
        wkts.append(geom.asWkt() if not geom.isNull() else None)
    return {"count": len(wkts), "wkts": wkts}


@register_tool(WKT_TO_GEOMETRY_SCHEMA)
def wkt_to_geometry(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    wkt = args.get("wkt", "")
    geom = QgsGeometry.fromWkt(wkt)
    if geom is None or geom.isNull():
        return {"error": "WKT 几何解析失败"}

    feature_id = args.get("feature_id")
    if feature_id is not None:
        target = layer.getFeature(feature_id)
        features = [target] if target.isValid() else []
    else:
        features = _get_target_features(layer, args)

    if not features:
        return {"message": "没有要更新的要素"}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            layer.changeGeometry(feat.id(), geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "几何已更新", "count": len(features)}


@register_tool(VALIDATE_GEOMETRY_SCHEMA)
def validate_geometry(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    features = _get_target_features(layer, args)
    invalid: list[dict[str, Any]] = []
    for feat in features:
        geom = feat.geometry()
        if geom.isNull() or not geom.isGeosValid():
            invalid.append({
                "id": feat.id(),
                "wkt": geom.asWkt() if not geom.isNull() else None,
            })
    return {
        "valid": len(invalid) == 0,
        "count": len(features),
        "invalid_count": len(invalid),
        "invalid": invalid,
    }


@register_tool(REPAIR_GEOMETRY_SCHEMA)
def repair_geometry(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}

    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要修复的要素"}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            geom = feat.geometry()
            repaired = geom.makeValid()
            layer.changeGeometry(feat.id(), repaired)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "几何已修复", "count": len(features)}


# ---------------------------------------------------------------------------
# Extended feature geometry tools
# ---------------------------------------------------------------------------

EXTRACT_VERTICES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "extract_vertices",
        "description": "从矢量图层中提取所有顶点到新的点内存图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_name": {"type": "string", "description": "输出图层名称，默认 vertices"},
            },
            "required": ["layer_name"],
        },
    },
}

MULTIPART_TO_SINGLEPARTS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "multipart_to_singleparts",
        "description": "将多部件几何分解为单部件，输出到内存图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_name": {"type": "string", "description": "输出图层名称，默认 singleparts"},
            },
            "required": ["layer_name"],
        },
    },
}

SINGLEPART_TO_MULTIPART_SCHEMA = {
    "type": "function",
    "function": {
        "name": "singlepart_to_multipart",
        "description": "将单部件几何按指定字段聚合为多部件，输出到内存图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "group_field": {"type": "string", "description": "分组字段，留空则全部聚合"},
                "output_name": {"type": "string", "description": "输出图层名称，默认 multipart"},
            },
            "required": ["layer_name"],
        },
    },
}

OFFSET_CURVE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "offset_curve",
        "description": "对线要素进行偏移曲线操作，输出到内存图层或修改原图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "线图层名称"},
                "distance": {"type": "number", "description": "偏移距离（正数向左，负数向右）"},
                "segments": {"type": "integer", "description": "圆弧段数，默认 8"},
                "join_style": {"type": "string", "description": "连接样式：round/miter/bevel"},
                "miter_limit": {"type": "number", "description": "斜接限制，默认 2"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_layer_name": {"type": "string", "description": "输出图层名称，留空则修改原图层"},
            },
            "required": ["layer_name", "distance"],
        },
    },
}

ROTATE_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "rotate_features",
        "description": "围绕要素质心旋转选中或匹配表达式要素。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "angle": {"type": "number", "description": "顺时针旋转角度（度）"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_layer_name": {"type": "string", "description": "输出图层名称，留空则修改原图层"},
            },
            "required": ["layer_name", "angle"],
        },
    },
}

SCALE_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "scale_features",
        "description": "围绕要素质心缩放选中或匹配表达式要素。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "scale_x": {"type": "number", "description": "X 方向缩放因子"},
                "scale_y": {"type": "number", "description": "Y 方向缩放因子"},
                "expression": {"type": "string", "description": "筛选表达式，与 selected 二选一"},
                "selected": {"type": "boolean", "description": "是否仅处理选中要素"},
                "output_layer_name": {"type": "string", "description": "输出图层名称，留空则修改原图层"},
            },
            "required": ["layer_name", "scale_x", "scale_y"],
        },
    },
}

MERGE_SELECTED_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "merge_selected_features",
        "description": "将图层中的选中要素合并为一个要素（保留第一个的属性）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

SPLIT_FEATURES_BY_LINE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "split_features_by_line",
        "description": "使用线图层分割输入图层的几何，输出到内存图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "输入图层名称"},
                "split_layer_name": {"type": "string", "description": "分割线图层名称"},
                "output_name": {"type": "string", "description": "输出图层名称，默认 split"},
            },
            "required": ["layer_name", "split_layer_name"],
        },
    },
}


@register_tool(EXTRACT_VERTICES_SCHEMA)
def extract_vertices(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    output_name = args.get("output_name", "vertices")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要处理的要素"}

    out_layer = QgsVectorLayer(f"Point?crs={layer.crs().authid()}", output_name, "memory")
    if not out_layer.isValid():
        return {"error": "创建输出图层失败"}
    out_layer.startEditing()
    for field in layer.fields():
        out_layer.addAttribute(QgsField(field.name(), field.type(), field.typeName(), field.length(), field.precision()))
    out_layer.updateFields()

    count = 0
    for feat in features:
        geom = feat.geometry()
        if geom.isNull():
            continue
        vertices = geom.vertices() if hasattr(geom, "vertices") else []
        for v in vertices:
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            point = QgsPointXY(v.x(), v.y())
            new_feat.setGeometry(
                QgsGeometry.fromPointXY(point)
                if hasattr(QgsGeometry, "fromPointXY")
                else QgsGeometry(point)
            )
            out_layer.addFeature(new_feat)
            count += 1
    out_layer.commitChanges()
    QgsProject.instance().addMapLayer(out_layer)
    return {"message": "顶点提取完成", "output_layer": output_name, "count": count}


@register_tool(MULTIPART_TO_SINGLEPARTS_SCHEMA)
def multipart_to_singleparts(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    output_name = args.get("output_name", "singleparts")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要处理的要素"}

    geom_type = QgsWkbTypes.displayString(layer.wkbType())
    out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
    if out_layer is None:
        return {"error": "创建输出图层失败"}

    count = 0
    for feat in features:
        geom = feat.geometry()
        if geom.isNull():
            continue
        parts = geom.asGeometryCollection() if hasattr(geom, "asGeometryCollection") else [geom]
        for part in parts:
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_feat.setGeometry(part)
            out_layer.addFeature(new_feat)
            count += 1
    out_layer.commitChanges()
    QgsProject.instance().addMapLayer(out_layer)
    return {"message": "多部件分解完成", "output_layer": output_name, "count": count}


@register_tool(SINGLEPART_TO_MULTIPART_SCHEMA)
def singlepart_to_multipart(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    output_name = args.get("output_name", "multipart")
    group_field = args.get("group_field", "")

    geom_type = QgsWkbTypes.displayString(layer.wkbType())
    # For multipart, use Multi variant
    multi_type_map = {
        "Point": "MultiPoint",
        "LineString": "MultiLineString",
        "Polygon": "MultiPolygon",
    }
    output_geom_type = multi_type_map.get(geom_type, geom_type)
    out_layer = _create_memory_output_layer(output_geom_type, layer.crs().authid(), output_name, layer)
    if out_layer is None:
        return {"error": "创建输出图层失败"}

    groups: dict[Any, list[QgsGeometry]] = {}
    group_attrs: dict[Any, dict[str, Any]] = {}
    for feat in layer.getFeatures():
        key = feat.attribute(group_field) if group_field else "all"
        groups.setdefault(key, []).append(feat.geometry())
        if key not in group_attrs:
            group_attrs[key] = {group_field: key} if group_field else {}

    for key, geoms in groups.items():
        union = QgsGeometry.unaryUnion(geoms)
        new_feat = QgsFeature(out_layer.fields())
        for name, value in group_attrs[key].items():
            idx = out_layer.fields().lookupField(name)
            if idx >= 0:
                new_feat.setAttribute(idx, value)
        new_feat.setGeometry(union)
        out_layer.addFeature(new_feat)

    out_layer.commitChanges()
    QgsProject.instance().addMapLayer(out_layer)
    return {"message": "单部件聚合完成", "output_layer": output_name, "count": len(groups)}


@register_tool(OFFSET_CURVE_SCHEMA)
def offset_curve(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    if layer.geometryType() != QgsWkbTypes.LineGeometry:
        return {"error": "仅支持线图层"}
    distance = args.get("distance", 0)
    segments = args.get("segments", 8)
    join_style_name = str(args.get("join_style", "round")).lower()
    join_styles = {
        "round": Qgis.JoinStyle.Round,
        "miter": Qgis.JoinStyle.Miter,
        "bevel": Qgis.JoinStyle.Bevel,
    }
    if join_style_name not in join_styles:
        return {"error": f"未知连接样式: {join_style_name}"}
    join_style = join_styles[join_style_name]
    miter_limit = float(args.get("miter_limit", 2.0))
    output_name = args.get("output_layer_name", "")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要处理的要素"}

    if output_name:
        out_layer = _create_memory_output_layer("LineString", layer.crs().authid(), output_name, layer)
        if out_layer is None:
            return {"error": "创建输出图层失败"}
        for feat in features:
            geom = feat.geometry()
            if geom.isNull():
                continue
            new_geom = geom.offsetCurve(distance, segments, join_style, miter_limit)
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_feat.setGeometry(new_geom)
            out_layer.addFeature(new_feat)
        out_layer.commitChanges()
        QgsProject.instance().addMapLayer(out_layer)
        return {"message": "偏移曲线完成", "output_layer": output_name, "count": len(features)}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            geom = feat.geometry()
            if geom.isNull():
                continue
            new_geom = geom.offsetCurve(distance, segments, join_style, miter_limit)
            layer.changeGeometry(feat.id(), new_geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "偏移曲线已应用到原图层", "count": len(features)}


@register_tool(ROTATE_FEATURES_SCHEMA)
def rotate_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    angle = args.get("angle", 0)
    output_name = args.get("output_layer_name", "")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要处理的要素"}

    def _rotate(geom: QgsGeometry, center: Any, angle_deg: float) -> QgsGeometry:
        if hasattr(geom, "rotate"):
            geom.rotate(angle_deg, center)
            return geom
        # Fallback: transform vertices
        return geom

    if output_name:
        geom_type = QgsWkbTypes.displayString(layer.wkbType())
        out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
        if out_layer is None:
            return {"error": "创建输出图层失败"}
        for feat in features:
            geom = feat.geometry()
            if geom.isNull():
                continue
            centroid = geom.centroid().asPoint() if hasattr(geom.centroid(), "asPoint") else QgsPointXY(0, 0)
            new_geom = _rotate(QgsGeometry(geom), centroid, angle)
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_feat.setGeometry(new_geom)
            out_layer.addFeature(new_feat)
        out_layer.commitChanges()
        QgsProject.instance().addMapLayer(out_layer)
        return {"message": "旋转完成", "output_layer": output_name, "count": len(features)}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            geom = feat.geometry()
            if geom.isNull():
                continue
            centroid = geom.centroid().asPoint() if hasattr(geom.centroid(), "asPoint") else QgsPointXY(0, 0)
            new_geom = _rotate(geom, centroid, angle)
            layer.changeGeometry(feat.id(), new_geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "旋转已应用到原图层", "count": len(features)}


@register_tool(SCALE_FEATURES_SCHEMA)
def scale_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    scale_x = args.get("scale_x", 1)
    scale_y = args.get("scale_y", 1)
    output_name = args.get("output_layer_name", "")
    features = _get_target_features(layer, args)
    if not features:
        return {"message": "没有要处理的要素"}

    def _scale(geom: QgsGeometry, center: Any, sx: float, sy: float) -> QgsGeometry:
        transform = QTransform(
            float(sx),
            0.0,
            0.0,
            float(sy),
            center.x() * (1.0 - float(sx)),
            center.y() * (1.0 - float(sy)),
        )
        result = geom.transform(transform)
        if result != Qgis.GeometryOperationResult.Success:
            raise ValueError(f"几何缩放失败: {result.name}")
        return geom

    if output_name:
        geom_type = QgsWkbTypes.displayString(layer.wkbType())
        out_layer = _create_memory_output_layer(geom_type, layer.crs().authid(), output_name, layer)
        if out_layer is None:
            return {"error": "创建输出图层失败"}
        for feat in features:
            geom = feat.geometry()
            if geom.isNull():
                continue
            centroid = geom.centroid().asPoint() if hasattr(geom.centroid(), "asPoint") else QgsPointXY(0, 0)
            new_geom = _scale(QgsGeometry(geom), centroid, scale_x, scale_y)
            new_feat = QgsFeature(out_layer.fields())
            new_feat.setAttributes(feat.attributes())
            new_feat.setGeometry(new_geom)
            out_layer.addFeature(new_feat)
        out_layer.commitChanges()
        QgsProject.instance().addMapLayer(out_layer)
        return {"message": "缩放完成", "output_layer": output_name, "count": len(features)}

    if not layer.isEditable():
        layer.startEditing()
    try:
        for feat in features:
            geom = feat.geometry()
            if geom.isNull():
                continue
            centroid = geom.centroid().asPoint() if hasattr(geom.centroid(), "asPoint") else QgsPointXY(0, 0)
            new_geom = _scale(geom, centroid, scale_x, scale_y)
            layer.changeGeometry(feat.id(), new_geom)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "缩放已应用到原图层", "count": len(features)}


@register_tool(MERGE_SELECTED_FEATURES_SCHEMA)
def merge_selected_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    features = list(layer.selectedFeatures())
    if len(features) < 2:
        return {"error": "至少需要选中两个要素"}
    geoms = [f.geometry() for f in features if not f.geometry().isNull()]
    if not geoms:
        return {"error": "没有有效几何"}
    union = QgsGeometry.unaryUnion(geoms)
    if not layer.isEditable():
        layer.startEditing()
    try:
        # Update first feature geometry and delete others
        first_feat = features[0]
        layer.changeGeometry(first_feat.id(), union)
        for feat in features[1:]:
            layer.deleteFeature(feat.id())
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "选中要素已合并", "count": len(features)}


@register_tool(SPLIT_FEATURES_BY_LINE_SCHEMA)
def split_features_by_line(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    split_layer = _layer_by_name(args.get("split_layer_name", ""))
    if split_layer is None:
        return {"error": "分割线图层不存在"}
    if not isinstance(split_layer, QgsVectorLayer):
        return {"error": "分割线图层仅支持矢量图层"}
    output_name = args.get("output_name", "split")

    if split_layer.featureCount() == 0:
        return {"error": "分割线图层没有有效几何"}
    try:
        from qgis import processing

        result = processing.run(
            "native:splitwithlines",
            {"INPUT": layer, "LINES": split_layer, "OUTPUT": "TEMPORARY_OUTPUT"},
        )
        output = result.get("OUTPUT")
        if isinstance(output, QgsVectorLayer):
            output.setName(output_name)
            out_layer = output
        else:
            out_layer = QgsVectorLayer(str(output), output_name, "ogr")
        if not out_layer.isValid():
            return {"error": "分割算法未生成有效图层"}
        QgsProject.instance().addMapLayer(out_layer)
        return {
            "message": "分割完成",
            "output_layer": output_name,
            "layer_id": out_layer.id(),
            "count": out_layer.featureCount(),
        }
    except Exception as exc:
        return {"error": str(exc)}
