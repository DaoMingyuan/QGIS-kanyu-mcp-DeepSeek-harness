from __future__ import annotations

from typing import Any

from qgis.core import QgsExpression, QgsExpressionContext, QgsExpressionContextUtils, QgsFeature, QgsStatisticalSummary

from .base import _layer_by_name, register_tool, serialize_value


LIST_FIELDS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_fields",
        "description": "列出指定图层的所有字段及其类型信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

CALCULATE_FIELD_SCHEMA = {
    "type": "function",
    "function": {
        "name": "calculate_field",
        "description": "使用 QgsExpression 计算并更新指定字段的值。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "要更新的字段名"},
                "expression": {"type": "string", "description": "QgsExpression 表达式"},
            },
            "required": ["layer_name", "field_name", "expression"],
        },
    },
}

DELETE_FIELD_SCHEMA = {
    "type": "function",
    "function": {
        "name": "delete_field",
        "description": "删除指定图层的字段。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "字段名"},
            },
            "required": ["layer_name", "field_name"],
        },
    },
}

FIELD_STATISTICS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "field_statistics",
        "description": "计算指定字段的统计信息（最小值、最大值、平均值、中位数、唯一值数量）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "字段名"},
            },
            "required": ["layer_name", "field_name"],
        },
    },
}

LIST_UNIQUE_VALUES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_unique_values",
        "description": "列出指定字段的所有唯一值。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_name": {"type": "string", "description": "字段名"},
                "limit": {"type": "integer", "description": "最大返回数量，默认 1000"},
            },
            "required": ["layer_name", "field_name"],
        },
    },
}


@register_tool(LIST_FIELDS_SCHEMA)
def list_fields(args: dict[str, Any]) -> list[dict[str, Any]]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    if not hasattr(layer, "fields"):
        return {"error": "图层没有字段"}
    return [
        {
            "name": f.name(),
            "type": f.typeName(),
            "length": f.length(),
            "precision": f.precision(),
        }
        for f in layer.fields()
    ]


@register_tool(CALCULATE_FIELD_SCHEMA)
def calculate_field(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    field_name = args.get("field_name", "")
    expression_str = args.get("expression", "")
    field_idx = layer.fields().lookupField(field_name)
    if field_idx < 0:
        return {"error": f"字段 {field_name} 不存在"}

    expr = QgsExpression(expression_str)
    if expr.hasParserError():
        return {"error": expr.parserErrorString()}

    context = QgsExpressionContext()
    context.appendScope(QgsExpressionContextUtils.globalScope())
    context.appendScope(QgsExpressionContextUtils.projectScope(layer.project()))
    context.appendScope(QgsExpressionContextUtils.layerScope(layer))
    if not expr.prepare(context):
        return {"error": expr.evalErrorString() or "表达式准备失败"}

    if not layer.isEditable():
        layer.startEditing()
    updated = 0
    try:
        for feat in layer.getFeatures():
            context.setFeature(feat)
            value = expr.evaluate(context)
            if expr.hasEvalError():
                continue
            layer.changeAttributeValue(feat.id(), field_idx, value)
            updated += 1
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "字段计算完成", "updated": updated}


@register_tool(DELETE_FIELD_SCHEMA)
def delete_field(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    field_name = args.get("field_name", "")
    field_idx = layer.fields().lookupField(field_name)
    if field_idx < 0:
        return {"error": f"字段 {field_name} 不存在"}
    if not layer.isEditable():
        layer.startEditing()
    try:
        layer.deleteAttribute(field_idx)
        layer.commitChanges()
    except Exception as exc:
        layer.rollBack()
        return {"error": str(exc)}
    return {"message": "字段已删除"}


@register_tool(FIELD_STATISTICS_SCHEMA)
def field_statistics(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    field_name = args.get("field_name", "")
    field_idx = layer.fields().lookupField(field_name)
    if field_idx < 0:
        return {"error": f"字段 {field_name} 不存在"}

    values = []
    all_values = []
    for feat in layer.getFeatures():
        v = feat.attribute(field_idx)
        all_values.append(v)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            values.append(v)

    result: dict[str, Any] = {
        "count": len(all_values),
        "unique_count": len(set(all_values)),
    }
    if values:
        sorted_values = sorted(values)
        n = len(sorted_values)
        median = (
            sorted_values[n // 2]
            if n % 2 == 1
            else (sorted_values[n // 2 - 1] + sorted_values[n // 2]) / 2
        )
        result.update(
            {
                "numeric_count": n,
                "min": min(values),
                "max": max(values),
                "mean": sum(values) / n,
                "median": median,
            }
        )
    return result


@register_tool(LIST_UNIQUE_VALUES_SCHEMA)
def list_unique_values(args: dict[str, Any]) -> list[Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    field_name = args.get("field_name", "")
    limit = args.get("limit", 1000)
    field_idx = layer.fields().lookupField(field_name)
    if field_idx < 0:
        return {"error": f"字段 {field_name} 不存在"}
    try:
        values = layer.uniqueValues(field_idx, limit=limit)
    except Exception as exc:
        return {"error": str(exc)}
    return [serialize_value(v) for v in sorted(values, key=str)]


BATCH_FIELD_STATISTICS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "batch_field_statistics",
        "description": "一次性统计图层中多个数值字段的最小值、最大值、平均值等，使用 QGIS C++ 统计接口。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "field_names": {
                    "type": "array",
                    "description": "字段名列表",
                    "items": {"type": "string"},
                },
            },
            "required": ["layer_name", "field_names"],
        },
    },
}


@register_tool(BATCH_FIELD_STATISTICS_SCHEMA)
def batch_field_statistics(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    field_names = args.get("field_names", [])
    summaries: dict[str, dict[str, Any]] = {}
    for field_name in field_names:
        field_idx = layer.fields().lookupField(field_name)
        if field_idx < 0:
            continue
        summary = QgsStatisticalSummary()
        for feat in layer.getFeatures():
            value = feat.attribute(field_idx)
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                summary.addValue(float(value))
        summary.finalize()
        count = int(summary.count())
        summaries[field_name] = {
            "total": float(summary.sum()) if count else 0.0,
            "maximum": float(summary.max()) if count else None,
            "minimum": float(summary.min()) if count else None,
            "average": float(summary.mean()) if count else None,
            "count": count,
        }
    if not summaries:
        return {"error": "没有有效的数值字段"}
    return {"fields": summaries}
