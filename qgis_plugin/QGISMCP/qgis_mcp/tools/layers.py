from __future__ import annotations

from typing import Any

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsExpression,
    QgsFeature,
    QgsFeatureRequest,
    QgsField,
    QgsProject,
    QgsVectorFileWriter,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import QVariant

from .base import _get_layers_summary, _layer_by_name, get_iface, register_tool
from ..gis_knowledge import geospatial_layer_profile


LIST_LAYERS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_layers",
        "description": "列出当前 QGIS 工程中的所有图层及其基本信息。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

DESCRIBE_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "describe_layer",
        "description": "获取指定图层的字段、范围和几何类型等详细信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

GET_LAYER_STATISTICS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_layer_statistics",
        "description": "计算指定数值字段的基本统计信息（最小值、最大值、平均值等）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "数值字段名"},
            },
            "required": ["layer_name", "field_name"],
        },
    },
}

CREATE_MEMORY_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "create_memory_layer",
        "description": "创建一个内存图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "图层名称"},
                "geometry_type": {
                    "type": "string",
                    "description": "几何类型：Point、LineString、Polygon、NoGeometry",
                },
                "crs": {"type": "string", "description": "坐标系 auth ID，例如 EPSG:4326"},
                "fields": {
                    "type": "array",
                    "description": "字段定义列表，每项为 {name, type}",
                    "items": {"type": "object"},
                },
            },
            "required": ["name", "geometry_type"],
        },
    },
}

SET_LAYER_VISIBILITY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_visibility",
        "description": "设置图层在地图画布中的可见性。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "visible": {"type": "boolean", "description": "是否可见"},
            },
            "required": ["layer_name", "visible"],
        },
    },
}

ZOOM_TO_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "zoom_to_layer",
        "description": "将地图画布缩放到指定图层的范围。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

SELECT_FEATURES_BY_EXPRESSION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "select_features_by_expression",
        "description": "使用 QgsExpression 选中图层中匹配的要素。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "表达式，例如 \"population > 1000\""},
            },
            "required": ["layer_name", "expression"],
        },
    },
}

GET_SELECTED_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_selected_features",
        "description": "获取指定图层当前选中要素的属性列表。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "limit": {"type": "integer", "description": "最大返回条数，默认 50"},
            },
            "required": ["layer_name"],
        },
    },
}

UPDATE_FEATURE_ATTRIBUTES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "update_feature_attributes",
        "description": "更新指定图层中选中要素的属性值。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "attributes": {
                    "type": "object",
                    "description": "要更新的属性字典，例如 {\"status\": \"done\"}",
                },
            },
            "required": ["layer_name", "attributes"],
        },
    },
}

ADD_FIELD_TO_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_field_to_layer",
        "description": "向指定矢量图层添加字段。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "字段名"},
                "field_type": {"type": "string", "description": "类型：string/int/double/bool"},
            },
            "required": ["layer_name", "field_name", "field_type"],
        },
    },
}

REMOVE_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "remove_layer",
        "description": "从工程中移除指定图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

DUPLICATE_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "duplicate_layer",
        "description": "复制指定图层并添加到工程。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "源图层名称"},
                "new_name": {"type": "string", "description": "新图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

RENAME_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "rename_layer",
        "description": "重命名指定图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "原图层名称"},
                "new_name": {"type": "string", "description": "新图层名称"},
            },
            "required": ["layer_name", "new_name"],
        },
    },
}

SET_LAYER_CRS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_crs",
        "description": "设置图层的坐标参考系。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "crs": {"type": "string", "description": "坐标系 auth ID，例如 EPSG:4326"},
            },
            "required": ["layer_name", "crs"],
        },
    },
}

SAVE_LAYER_AS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "save_layer_as",
        "description": "将矢量图层导出为 GeoPackage、Shapefile 或 GeoJSON。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "output_path": {"type": "string", "description": "输出文件路径"},
                "driver": {"type": "string", "description": "驱动名称，如 GPKG/ESRI Shapefile/GeoJSON，留空自动推断"},
            },
            "required": ["layer_name", "output_path"],
        },
    },
}

SET_LAYER_SUBSET_STRING_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_subset_string",
        "description": "为图层设置子集过滤器（SQL WHERE 子句）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "subset": {"type": "string", "description": "子集过滤字符串，留空清除"},
            },
            "required": ["layer_name"],
        },
    },
}

GET_LAYER_SUBSET_STRING_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_layer_subset_string",
        "description": "获取图层的当前子集过滤器。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

COUNT_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "count_features",
        "description": "统计要素数量，可附加表达式筛选。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "expression": {"type": "string", "description": "可选的 QgsExpression 筛选表达式"},
            },
            "required": ["layer_name"],
        },
    },
}

CLEAR_SELECTION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "clear_selection",
        "description": "清除图层的选中状态。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

INVERT_SELECTION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "invert_selection",
        "description": "反转图层的当前选择。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

DELETE_SELECTED_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "delete_selected_features",
        "description": "删除图层中的选中要素。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

COPY_SELECTED_FEATURES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "copy_selected_features",
        "description": "复制选中要素的属性与几何信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "limit": {"type": "integer", "description": "最大返回数量，默认 50"},
            },
            "required": ["layer_name"],
        },
    },
}


@register_tool(LIST_LAYERS_SCHEMA)
def list_layers(args: dict[str, Any]) -> list[dict[str, Any]]:
    return _get_layers_summary()


@register_tool(DESCRIBE_LAYER_SCHEMA)
def describe_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    info: dict[str, Any] = {
        "name": layer.name(),
        "crs": layer.crs().authid(),
        "type": str(layer.type()),
    }
    if hasattr(layer, "fields"):
        info["fields"] = [
            {"name": f.name(), "type": f.typeName() or "unknown"}
            for f in layer.fields()
        ]
    if hasattr(layer, "extent"):
        ext = layer.extent()
        info["extent"] = [ext.xMinimum(), ext.yMinimum(), ext.xMaximum(), ext.yMaximum()]
    if hasattr(layer, "wkbType"):
        info["geometry_type"] = str(layer.wkbType())
    if hasattr(layer, "featureCount"):
        info["feature_count"] = layer.featureCount()
    info.update(geospatial_layer_profile(layer))
    return info


@register_tool(GET_LAYER_STATISTICS_SCHEMA)
def get_layer_statistics(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    field_name = args.get("field_name", "")
    if layer is None:
        return {"error": "图层不存在"}
    field_idx = layer.fields().lookupField(field_name)
    if field_idx < 0:
        return {"error": f"字段 {field_name} 不存在"}
    values = []
    for f in layer.getFeatures():
        v = f.attribute(field_idx)
        if isinstance(v, (int, float)):
            values.append(v)
    if not values:
        return {"error": "无有效数值"}
    return {
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "mean": sum(values) / len(values),
    }


@register_tool(CREATE_MEMORY_LAYER_SCHEMA)
def create_memory_layer(args: dict[str, Any]) -> dict[str, Any]:
    name = args.get("name", "memory")
    geometry_type = args.get("geometry_type", "Point")
    crs = args.get("crs", "EPSG:4326")
    fields = args.get("fields", [])
    uri = f"{geometry_type}?crs={crs}"
    layer = QgsVectorLayer(uri, name, "memory")
    if not layer.isValid():
        return {"error": "创建内存图层失败"}
    for f in fields:
        fname = f.get("name", "field")
        ftype = f.get("type", "string")
        type_map = {
            "string": QVariant.String,
            "int": QVariant.Int,
            "integer": QVariant.Int,
            "double": QVariant.Double,
            "bool": QVariant.Bool,
        }
        layer.dataProvider().addAttributes(
            [QgsField(fname, type_map.get(ftype, QVariant.String))]
        )
    layer.updateFields()
    QgsProject.instance().addMapLayer(layer)
    return {"name": name, "id": layer.id(), "feature_count": 0}


@register_tool(SET_LAYER_VISIBILITY_SCHEMA)
def set_layer_visibility(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    node = QgsProject.instance().layerTreeRoot().findLayer(layer.id())
    if node is None:
        return {"error": "图层树节点不存在"}
    node.setItemVisibilityChecked(args.get("visible", True))
    return {"message": "图层可见性已更新"}


@register_tool(ZOOM_TO_LAYER_SCHEMA)
def zoom_to_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    get_iface().setActiveLayer(layer)
    get_iface().zoomToActiveLayer()
    return {"message": "已缩放到图层范围"}


@register_tool(SELECT_FEATURES_BY_EXPRESSION_SCHEMA)
def select_features_by_expression(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    expression = args.get("expression", "")
    layer.selectByExpression(expression)
    return {"count": layer.selectedFeatureCount()}


@register_tool(GET_SELECTED_FEATURES_SCHEMA)
def get_selected_features(args: dict[str, Any]) -> list[dict[str, Any]]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    limit = args.get("limit", 50)
    fields = [f.name() for f in layer.fields()]
    results = []
    for i, feat in enumerate(layer.selectedFeatures()):
        if i >= limit:
            break
        results.append({name: feat.attribute(name) for name in fields})
    return results


@register_tool(UPDATE_FEATURE_ATTRIBUTES_SCHEMA)
def update_feature_attributes(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not layer.isEditable():
        layer.startEditing()
    attributes = args.get("attributes", {})
    for feat in layer.selectedFeatures():
        for name, value in attributes.items():
            layer.changeAttributeValue(feat.id(), layer.fields().lookupField(name), value)
    layer.commitChanges()
    return {"message": "属性已更新"}


@register_tool(ADD_FIELD_TO_LAYER_SCHEMA)
def add_field_to_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    field_name = args.get("field_name", "")
    field_type = args.get("field_type", "string")
    type_map = {
        "string": QVariant.String,
        "int": QVariant.Int,
        "integer": QVariant.Int,
        "double": QVariant.Double,
        "bool": QVariant.Bool,
    }
    if not layer.isEditable():
        layer.startEditing()
    layer.addAttribute(QgsField(field_name, type_map.get(field_type, QVariant.String)))
    layer.commitChanges()
    return {"message": "字段已添加"}


@register_tool(REMOVE_LAYER_SCHEMA)
def remove_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    QgsProject.instance().removeMapLayer(layer.id())
    return {"message": "图层已移除"}


@register_tool(DUPLICATE_LAYER_SCHEMA)
def duplicate_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    new_layer = layer.clone()
    new_name = args.get("new_name") or f"{layer.name()} 副本"
    new_layer.setName(new_name)
    QgsProject.instance().addMapLayer(new_layer)
    return {"name": new_layer.name(), "id": new_layer.id()}


@register_tool(RENAME_LAYER_SCHEMA)
def rename_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    layer.setName(args.get("new_name", ""))
    return {"message": "图层已重命名", "name": layer.name()}


@register_tool(SET_LAYER_CRS_SCHEMA)
def set_layer_crs(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    crs = QgsCoordinateReferenceSystem(args.get("crs", "EPSG:4326"))
    layer.setCrs(crs)
    layer.triggerRepaint()
    return {"message": "图层坐标系已更新", "crs": crs.authid()}


@register_tool(SAVE_LAYER_AS_SCHEMA)
def save_layer_as(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    output_path = args.get("output_path", "")
    driver = args.get("driver", "")
    if not output_path:
        return {"error": "输出路径为空"}

    extension = output_path.lower().split(".")[-1] if "." in output_path else ""
    driver_map = {
        "gpkg": "GPKG",
        "shp": "ESRI Shapefile",
        "geojson": "GeoJSON",
        "kml": "KML",
        "dxf": "DXF",
    }
    driver_name = driver or driver_map.get(extension, "")
    if not driver_name:
        return {"error": "无法推断驱动，请提供 driver 参数"}

    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = driver_name
    options.fileEncoding = "UTF-8"
    options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteFile

    try:
        error, error_message, _, _ = QgsVectorFileWriter.writeAsVectorFormatV3(
            layer,
            output_path,
            QgsProject.instance().transformContext(),
            options,
        )
        if error != QgsVectorFileWriter.NoError:
            return {"error": error_message or "导出失败"}
        return {"message": "图层已导出", "output_path": output_path}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_LAYER_SUBSET_STRING_SCHEMA)
def set_layer_subset_string(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    subset = args.get("subset", "")
    if not layer.setSubsetString(subset):
        return {"error": "设置子集过滤器失败"}
    return {"message": "子集过滤器已更新", "subset": subset}


@register_tool(GET_LAYER_SUBSET_STRING_SCHEMA)
def get_layer_subset_string(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    return {"subset": layer.subsetString()}


@register_tool(COUNT_FEATURES_SCHEMA)
def count_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    expression = args.get("expression", "")
    if expression:
        request = QgsFeatureRequest(QgsExpression(expression))
        count = sum(1 for _ in layer.getFeatures(request))
    else:
        count = layer.featureCount()
    return {"count": count}


@register_tool(CLEAR_SELECTION_SCHEMA)
def clear_selection(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    layer.removeSelection()
    return {"message": "选择已清除"}


@register_tool(INVERT_SELECTION_SCHEMA)
def invert_selection(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    layer.invertSelection()
    return {"count": layer.selectedFeatureCount()}


@register_tool(DELETE_SELECTED_FEATURES_SCHEMA)
def delete_selected_features(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not isinstance(layer, QgsVectorLayer):
        return {"error": "仅支持矢量图层"}
    count = layer.selectedFeatureCount()
    if count == 0:
        return {"message": "没有选中要素"}
    deleted = layer.deleteSelectedFeatures()
    return {"message": "选中要素已删除", "deleted": deleted}


@register_tool(COPY_SELECTED_FEATURES_SCHEMA)
def copy_selected_features(args: dict[str, Any]) -> list[dict[str, Any]]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    limit = args.get("limit", 50)
    results = []
    fields = [f.name() for f in layer.fields()]
    for i, feat in enumerate(layer.selectedFeatures()):
        if i >= limit:
            break
        item: dict[str, Any] = {name: feat.attribute(name) for name in fields}
        geom = feat.geometry()
        item["geometry"] = geom.asWkt() if not geom.isNull() else None
        results.append(item)
    return results
