from __future__ import annotations

import math
import re
from typing import Any

from qgis.PyQt.QtGui import QColor
from qgis import core as _qgis_core
from qgis.core import (
    Qgis,
    QgsContrastEnhancement,
    QgsPointXY,
    QgsProject,
    QgsRasterFileWriter,
    QgsRasterLayer,
    QgsRasterRange,
    QgsRasterTransparency,
    QgsSingleBandGrayRenderer,
)

from .base import _layer_by_name, register_tool


def _qgis_class(name: str, fallback: Any = None) -> Any:
    """动态获取 qgis.core 中的类；缺失时返回 fallback，避免插件加载崩溃。"""
    return getattr(_qgis_core, name, fallback)


def _raster_band_stats_all() -> Any:
    """返回 bandStatistics 的 All 统计标志。

    QGIS 3.40+ 弃用 ``bandStatistics(int, int stats)`` 重载，保留重载要求
    ``Qgis.RasterBandStatistics`` flags 类型（4.0–4.2 实测可用）；旧构建回退
    到 QgsRasterBandStats 别名类。
    """
    stats_flags = getattr(Qgis, "RasterBandStatistics", None)
    stats_enum = getattr(Qgis, "RasterBandStatistic", None)
    if stats_flags is not None and stats_enum is not None:
        try:
            return stats_flags(stats_enum.All)
        except Exception:
            pass
    if stats_enum is not None and hasattr(stats_enum, "All"):
        return stats_enum.All
    legacy = _qgis_class("QgsRasterBandStats")
    if legacy is not None and hasattr(legacy, "All"):
        return legacy.All
    return 0


def _provider_band_statistics(provider: Any, band: int) -> Any:
    """调用 provider.bandStatistics，屏蔽 SIP 绑定层的弃用误报。

    QGIS 4.x SIP 绑定优先匹配弃用的 ``int stats`` 重载，即使传入
    ``Qgis.RasterBandStatistics`` flags 类型也会发 DeprecationWarning；
    实际参数已是 QGIS 5.0 兼容类型，因此仅在本次调用内定点抑制。
    """
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        return provider.bandStatistics(band, _raster_band_stats_all())


# 部分高级栅格渲染类在 QGIS 4.x 早期构建中可能缺失。
QgsColorRampShader = _qgis_class("QgsColorRampShader")
QgsGradientColorRamp = _qgis_class("QgsGradientColorRamp")
QgsRasterShader = _qgis_class("QgsRasterShader")
QgsSingleBandPseudoColorRenderer = _qgis_class("QgsSingleBandPseudoColorRenderer")


LIST_RASTERS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_rasters",
        "description": "列出当前工程中的所有栅格图层及其基本信息。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

DESCRIBE_RASTER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "describe_raster",
        "description": "获取指定栅格图层的宽度、高度、波段数、数据类型、范围和像素大小等详细信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

ADD_RASTER_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_raster_layer",
        "description": "从文件路径或 URI 添加栅格图层到当前工程。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "栅格文件路径或 URI"},
                "name": {"type": "string", "description": "图层名称，留空使用文件名"},
            },
            "required": ["path"],
        },
    },
}

GET_RASTER_BAND_STATISTICS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_raster_band_statistics",
        "description": "计算指定栅格图层某个波段的最小值、最大值、平均值和标准差。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "band": {"type": "integer", "description": "波段编号，默认 1"},
            },
            "required": ["layer_name"],
        },
    },
}

SAMPLE_RASTER_VALUE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "sample_raster_value",
        "description": "在指定坐标 (x, y) 处查询栅格像元值，可选择波段。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "x": {"type": "number", "description": "X 坐标"},
                "y": {"type": "number", "description": "Y 坐标"},
                "band": {"type": "integer", "description": "波段编号，默认 1"},
            },
            "required": ["layer_name", "x", "y"],
        },
    },
}

EXPORT_RASTER_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "export_raster_layer",
        "description": "将栅格图层导出为新的栅格文件。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "output_path": {"type": "string", "description": "输出文件路径"},
            },
            "required": ["layer_name", "output_path"],
        },
    },
}

SET_RASTER_STYLE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_raster_style",
        "description": "为栅格图层设置单波段灰度或伪彩色渲染样式。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "style_type": {
                    "type": "string",
                    "description": "样式类型：gray（单波段灰度）或 pseudocolor（伪彩色）",
                },
                "band": {"type": "integer", "description": "波段编号，默认 1"},
                "color_ramp": {
                    "type": "string",
                    "description": "颜色方案：viridis/plasma/spectral/reds/blues，默认 viridis",
                },
                "min_value": {"type": "number", "description": "最小值，留空自动计算"},
                "max_value": {"type": "number", "description": "最大值，留空自动计算"},
            },
            "required": ["layer_name"],
        },
    },
}


def _raster_layer_by_name(name: str) -> Any | None:
    layer = _layer_by_name(name)
    if layer is None or not isinstance(layer, QgsRasterLayer):
        return None
    return layer


def _band_statistics_from_block(layer: Any, band: int) -> dict[str, float]:
    """当 bandStatistics 统计不可用/失败时，从 raster block 计算统计信息。"""
    provider = layer.dataProvider()
    extent = layer.extent()
    width = layer.width()
    height = layer.height()
    block = provider.block(band, extent, width, height)
    values = []
    count = width * height
    for i in range(count):
        v = block.value(i)
        if v is not None and not math.isnan(v):
            values.append(v)
    if not values:
        return {"error": "波段无有效数值"}
    total = sum(values)
    mean = total / len(values)
    variance = sum((v - mean) ** 2 for v in values) / len(values)
    return {
        "min": min(values),
        "max": max(values),
        "mean": mean,
        "std": math.sqrt(variance),
    }


@register_tool(LIST_RASTERS_SCHEMA)
def list_rasters(args: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for layer in QgsProject.instance().mapLayers().values():
        if isinstance(layer, QgsRasterLayer):
            result.append({
                "name": layer.name(),
                "band_count": layer.bandCount(),
                "size": f"{layer.width()}x{layer.height()}",
                "crs": layer.crs().authid(),
                "provider": layer.dataProvider().name(),
            })
    return result


@register_tool(DESCRIBE_RASTER_SCHEMA)
def describe_raster(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    provider = layer.dataProvider()
    band_count = layer.bandCount()
    data_type = None
    if band_count > 0 and hasattr(provider, "dataType"):
        try:
            data_type = str(provider.dataType(1))
        except Exception:
            data_type = None
    extent = layer.extent()
    width = layer.width()
    height = layer.height()
    pixel_x = layer.rasterUnitsPerPixelX() if hasattr(layer, "rasterUnitsPerPixelX") else None
    pixel_y = layer.rasterUnitsPerPixelY() if hasattr(layer, "rasterUnitsPerPixelY") else None
    if pixel_x is None and width > 0:
        pixel_x = (extent.xMaximum() - extent.xMinimum()) / width
    if pixel_y is None and height > 0:
        pixel_y = (extent.yMaximum() - extent.yMinimum()) / height
    return {
        "name": layer.name(),
        "width": width,
        "height": height,
        "band_count": band_count,
        "data_type": data_type,
        "extent": [
            extent.xMinimum(),
            extent.yMinimum(),
            extent.xMaximum(),
            extent.yMaximum(),
        ],
        "crs": layer.crs().authid(),
        "pixel_size": {"x": pixel_x, "y": pixel_y},
    }


@register_tool(ADD_RASTER_LAYER_SCHEMA)
def add_raster_layer(args: dict[str, Any]) -> dict[str, Any]:
    path = args.get("path", "")
    if not path:
        return {"error": "路径为空"}
    name = args.get("name", "")
    if not name:
        import os

        name = os.path.splitext(os.path.basename(path))[0]
    layer = QgsRasterLayer(path, name)
    if not layer.isValid():
        return {"error": "栅格图层无效或无法加载"}
    QgsProject.instance().addMapLayer(layer)
    return {"name": layer.name(), "id": layer.id()}


@register_tool(GET_RASTER_BAND_STATISTICS_SCHEMA)
def get_raster_band_statistics(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    band = args.get("band", 1)
    if band < 1 or band > layer.bandCount():
        return {"error": f"波段 {band} 超出范围"}
    provider = layer.dataProvider()
    try:
        stats = _provider_band_statistics(provider, band)
        return {
            "min": getattr(stats, "minimumValue", None),
            "max": getattr(stats, "maximumValue", None),
            "mean": getattr(stats, "meanValue", None),
            "std": getattr(stats, "stdDev", None),
        }
    except Exception:
        result = _band_statistics_from_block(layer, band)
        return result


@register_tool(SAMPLE_RASTER_VALUE_SCHEMA)
def sample_raster_value(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    try:
        x = float(args.get("x", 0))
        y = float(args.get("y", 0))
    except (TypeError, ValueError):
        return {"error": "坐标无效"}
    band = args.get("band", 1)
    if band < 1 or band > layer.bandCount():
        return {"error": f"波段 {band} 超出范围"}
    provider = layer.dataProvider()
    ok, value = provider.sample(QgsPointXY(x, y), band)
    if not ok:
        return {"error": "采样失败，坐标可能超出范围"}
    return {"value": value}


@register_tool(EXPORT_RASTER_LAYER_SCHEMA)
def export_raster_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    output_path = args.get("output_path", "")
    if not output_path:
        return {"error": "输出路径为空"}
    writer = QgsRasterFileWriter(output_path)
    error = writer.writeRaster(
        layer.pipe(),
        layer.width(),
        layer.height(),
        layer.extent(),
        layer.crs(),
        QgsProject.instance().transformContext(),
    )
    if error != 0:
        return {"error": f"导出失败，错误码：{error}"}
    return {"message": "栅格已导出", "output_path": output_path}


@register_tool(SET_RASTER_STYLE_SCHEMA)
def set_raster_style(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    band = args.get("band", 1)
    if band < 1 or band > layer.bandCount():
        return {"error": f"波段 {band} 超出范围"}
    style_type = args.get("style_type", "gray")
    provider = layer.dataProvider()

    if style_type == "gray":
        renderer = QgsSingleBandGrayRenderer(provider, band)
        layer.setRenderer(renderer)
        layer.triggerRepaint()
        return {"message": "已应用单波段灰度样式", "band": band}

    if style_type == "pseudocolor":
        if None in (QgsColorRampShader, QgsRasterShader, QgsSingleBandPseudoColorRenderer):
            return {"error": "当前 QGIS 版本不支持伪彩色渲染"}
        min_value = args.get("min_value")
        max_value = args.get("max_value")
        if min_value is None or max_value is None:
            try:
                stats = _provider_band_statistics(provider, band)
                min_value = min_value if min_value is not None else getattr(stats, "minimumValue", 0)
                max_value = max_value if max_value is not None else getattr(stats, "maximumValue", 1)
            except Exception:
                if min_value is None:
                    min_value = 0
                if max_value is None:
                    max_value = 1
        color_ramp = args.get("color_ramp", "viridis")
        ramp_map = {
            "viridis": ["#440154", "#31688e", "#35b779", "#fde725"],
            "plasma": ["#0d0887", "#b83289", "#fca636", "#f0f921"],
            "spectral": ["#d53e4f", "#fdae61", "#ffffbf", "#abdda4", "#3288bd"],
            "reds": ["#fee0d2", "#fc9272", "#de2d26"],
            "blues": ["#f7fbff", "#9ecae1", "#08519c"],
        }
        colors = ramp_map.get(color_ramp, ramp_map["viridis"])
        items = []
        for i, color in enumerate(colors):
            value = min_value + (max_value - min_value) * i / max(1, len(colors) - 1)
            items.append(QgsColorRampShader.ColorRampItem(value, QColor(color), str(round(value, 4))))
        ramp_shader = QgsColorRampShader(min_value, max_value)
        ramp_shader.setColorRampItemList(items)
        ramp_shader.setColorRampType(QgsColorRampShader.Interpolated)
        raster_shader = QgsRasterShader()
        raster_shader.setRasterShaderFunction(ramp_shader)
        renderer = QgsSingleBandPseudoColorRenderer(provider, band, raster_shader)
        layer.setRenderer(renderer)
        layer.triggerRepaint()
        return {
            "message": "已应用伪彩色样式",
            "band": band,
            "min_value": min_value,
            "max_value": max_value,
        }

    return {"error": f"不支持的样式类型：{style_type}"}


# ---------------------------------------------------------------------------
# Extended raster tools
# ---------------------------------------------------------------------------

RECLASSIFY_RASTER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "reclassify_raster",
        "description": "使用重分类表对栅格图层进行重分类，输出到内存或文件。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "band": {"type": "integer", "description": "波段编号，默认 1"},
                "rules": {
                    "type": "array",
                    "description": "重分类规则列表，每项为 {min, max, new_value}",
                    "items": {"type": "object"},
                },
                "output_path": {"type": "string", "description": "输出路径，留空则创建内存图层"},
                "no_data_value": {"type": "number", "description": "不匹配规则时的输出值，默认 NoData"},
                "range_boundaries": {
                    "type": "integer",
                    "description": "边界规则：0=min<值<=max，1=min<=值<max，2=双闭，3=双开；默认 1",
                },
            },
            "required": ["layer_name", "rules"],
        },
    },
}

RASTER_CALCULATOR_SCHEMA = {
    "type": "function",
    "function": {
        "name": "raster_calculator",
        "description": "执行栅格计算器表达式（使用 GDAL 语法），输出到文件。",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "计算器表达式，如 A*B"},
                "layers": {
                    "type": "object",
                    "description": "变量到图层名称（或 {layer_name, band}）的映射，最多 6 个",
                },
                "output_path": {"type": "string", "description": "输出文件路径"},
                "crs": {"type": "string", "description": "输出坐标系，留空使用第一个图层"},
            },
            "required": ["expression", "layers", "output_path"],
        },
    },
}

BUILD_RASTER_PYRAMID_SCHEMA = {
    "type": "function",
    "function": {
        "name": "build_raster_pyramid",
        "description": "为栅格图层构建金字塔（概览），加速大尺度显示。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "levels": {
                    "type": "array",
                    "description": "概览级别列表，如 [2, 4, 8, 16]，默认自动",
                    "items": {"type": "integer"},
                },
                "resampling": {
                    "type": "string",
                    "description": "重采样方法：nearest/average/gauss/cubic，默认 nearest",
                },
            },
            "required": ["layer_name"],
        },
    },
}

GET_RASTER_HISTOGRAM_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_raster_histogram",
        "description": "获取指定栅格波段的分箱直方图数据。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "band": {"type": "integer", "description": "波段编号，默认 1"},
                "bin_count": {"type": "integer", "description": "分箱数，默认 256"},
            },
            "required": ["layer_name"],
        },
    },
}

SET_RASTER_TRANSPARENCY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_raster_transparency",
        "description": "设置栅格图层的透明像素值或 NoData 值。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "no_data_value": {"type": "number", "description": "NoData 值"},
                "transparent_values": {
                    "type": "array",
                    "description": "透明像素值列表",
                    "items": {"type": "number"},
                },
            },
            "required": ["layer_name"],
        },
    },
}

SET_RASTER_CONTRAST_ENHANCEMENT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_raster_contrast_enhancement",
        "description": "设置栅格图层的对比度增强方法（StretchToMinMax/ClipToExtent/etc）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "栅格图层名称"},
                "contrast_enhancement": {
                    "type": "string",
                    "description": "增强方法：NoEnhancement/StretchToMinMax/StretchAndClipTo2StdDev/ClipToMinMax",
                },
                "min_value": {"type": "number", "description": "最小值（可选）"},
                "max_value": {"type": "number", "description": "最大值（可选）"},
            },
            "required": ["layer_name", "contrast_enhancement"],
        },
    },
}


@register_tool(RECLASSIFY_RASTER_SCHEMA)
def reclassify_raster(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    band = args.get("band", 1)
    if band < 1 or band > layer.bandCount():
        return {"error": f"波段 {band} 超出范围"}
    rules = args.get("rules", [])
    if not rules:
        return {"error": "rules 不能为空"}
    no_data = args.get("no_data_value")
    output_path = args.get("output_path", "")
    # Use processing for reclassification if available
    try:
        from qgis import processing

        params = {
            "INPUT_RASTER": layer.source(),
            "RASTER_BAND": band,
            "TABLE": [
                value
                for rule in rules
                for value in (rule.get("min"), rule.get("max"), rule.get("new_value"))
            ],
            "NO_DATA": no_data if no_data is not None else -9999,
            "RANGE_BOUNDARIES": int(args.get("range_boundaries", 1)),
            "OUTPUT": output_path or "TEMPORARY_OUTPUT",
        }
        result = processing.run("native:reclassifybytable", params)
        if not output_path:
            output_layer = QgsRasterLayer(result["OUTPUT"], f"{layer.name()}_reclassified")
            if output_layer.isValid():
                QgsProject.instance().addMapLayer(output_layer)
        return {"message": "重分类完成", "output": result.get("OUTPUT")}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(RASTER_CALCULATOR_SCHEMA)
def raster_calculator(args: dict[str, Any]) -> dict[str, Any]:
    expression = args.get("expression", "")
    layers = args.get("layers", {})
    output_path = args.get("output_path", "")
    if not expression or not layers or not output_path:
        return {"error": "expression、layers 和 output_path 不能为空"}
    try:
        # QgsRasterCalculator is the Python binding for QGIS' in-process C++
        # calculator.  It avoids shelling out to gdal_calc.py, which is not
        # present in every packaged QGIS distribution.
        from pathlib import Path
        from qgis.analysis import QgsRasterCalculator, QgsRasterCalculatorEntry

        if len(layers) > 6:
            return {"error": "栅格计算器最多支持 6 个输入图层（A-F）"}
        formula = expression
        used_letters: set[str] = set()
        entries = []
        reference_layer = None
        for var, layer_spec in layers.items():
            if isinstance(layer_spec, dict):
                layer_name = str(layer_spec.get("layer_name", ""))
                band = int(layer_spec.get("band", 1))
            else:
                layer_name = str(layer_spec)
                band = 1
            lyr = _raster_layer_by_name(layer_name)
            if lyr is None:
                return {"error": f"图层 {layer_name} 不存在"}
            if band < 1 or band > lyr.bandCount():
                return {"error": f"图层 {layer_name} 的波段 {band} 超出范围"}
            preferred = str(var).upper()
            if preferred in "ABCDEF" and len(preferred) == 1 and preferred not in used_letters:
                letter = preferred
            else:
                letter = next(letter for letter in "ABCDEF" if letter not in used_letters)
            used_letters.add(letter)
            entry = QgsRasterCalculatorEntry()
            entry.ref = f"{letter}@{band}"
            entry.raster = lyr
            entry.bandNumber = band
            entries.append(entry)
            formula = re.sub(
                rf"(?<![\w@\"]){re.escape(str(var))}(?![\w@])",
                f'"{entry.ref}"',
                formula,
            )
            if reference_layer is None:
                reference_layer = lyr

        if reference_layer is None:
            return {"error": "没有有效的输入栅格"}
        suffix = Path(output_path).suffix.lower()
        output_format = {
            ".tif": "GTiff",
            ".tiff": "GTiff",
            ".img": "HFA",
            ".vrt": "VRT",
        }.get(suffix, "GTiff")
        calculator = QgsRasterCalculator(
            formula,
            output_path,
            output_format,
            reference_layer.extent(),
            reference_layer.crs(),
            reference_layer.width(),
            reference_layer.height(),
            entries,
            QgsProject.instance().transformContext(),
        )
        result = calculator.processCalculation()
        if result != QgsRasterCalculator.Result.Success:
            detail = calculator.lastError() or getattr(result, "name", str(result))
            return {"error": f"栅格计算失败: {detail}"}
        return {"message": "栅格计算完成", "output": output_path, "formula": formula}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(BUILD_RASTER_PYRAMID_SCHEMA)
def build_raster_pyramid(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    provider = layer.dataProvider()
    levels = args.get("levels", [])
    if not levels:
        # Auto-generate levels up to 1/16th
        levels = [2, 4, 8, 16]
    resampling = args.get("resampling", "nearest")
    resampling_map = {
        "nearest": "NEAREST",
        "average": "AVERAGE",
        "gauss": "GAUSS",
        "cubic": "CUBIC",
    }
    try:
        if hasattr(provider, "buildPyramidList") and hasattr(provider, "buildPyramids"):
            requested = {int(level) for level in levels}
            pyramid_list = provider.buildPyramidList(sorted(requested))
            found: set[int] = set()
            for pyramid in pyramid_list:
                level = int(pyramid.level)
                if level in requested:
                    found.add(level)
                    pyramid.setBuild(not bool(pyramid.exists))
            missing = sorted(requested - found)
            if missing:
                return {"error": f"数据源不支持以下金字塔级别: {missing}"}
            error = provider.buildPyramids(
                pyramid_list,
                resampling_map.get(resampling, "NEAREST"),
                Qgis.RasterPyramidFormat.Internal,
            )
            if error:
                return {"error": str(error)}
            layer.triggerRepaint()
            return {"message": "金字塔构建完成", "levels": levels}
        return {"error": "当前数据源不支持构建金字塔"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(GET_RASTER_HISTOGRAM_SCHEMA)
def get_raster_histogram(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    band = args.get("band", 1)
    if band < 1 or band > layer.bandCount():
        return {"error": f"波段 {band} 超出范围"}
    bin_count = args.get("bin_count", 256)
    try:
        provider = layer.dataProvider()
        stats = _provider_band_statistics(provider, band)
        min_val = getattr(stats, "minimumValue", 0)
        max_val = getattr(stats, "maximumValue", 1)
        if hasattr(provider, "histogram"):
            hist = provider.histogram(band, bin_count, min_val, max_val)
            counts = list(getattr(hist, "counts", []) or [])
            if bool(getattr(hist, "valid", False)) and counts:
                return {
                    "band": band,
                    "bin_count": int(getattr(hist, "binCount", bin_count)),
                    "min": float(getattr(hist, "minimum", min_val)),
                    "max": float(getattr(hist, "maximum", max_val)),
                    "counts": counts[:bin_count],
                }
        # Fallback: compute histogram from block
        extent = layer.extent()
        width = layer.width()
        height = layer.height()
        block = provider.block(band, extent, width, height)
        values = []
        for i in range(width * height):
            v = block.value(i)
            if v is not None and not math.isnan(v):
                values.append(v)
        if not values:
            return {"error": "波段无有效数值"}
        min_val = min(values)
        max_val = max(values)
        bin_width = (max_val - min_val) / max(1, bin_count)
        counts = [0] * bin_count
        for v in values:
            idx = int((v - min_val) / bin_width) if bin_width > 0 else 0
            idx = max(0, min(idx, bin_count - 1))
            counts[idx] += 1
        return {
            "band": band,
            "bin_count": bin_count,
            "min": min_val,
            "max": max_val,
            "counts": counts,
        }
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_RASTER_TRANSPARENCY_SCHEMA)
def set_raster_transparency(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    no_data = args.get("no_data_value")
    transparent_values = args.get("transparent_values", [])
    try:
        if no_data is not None:
            layer.dataProvider().setUserNoDataValue(
                1, [QgsRasterRange(float(no_data), float(no_data))]
            )
        if transparent_values:
            trans = QgsRasterTransparency()
            pixels = []
            for value in transparent_values:
                pixel = QgsRasterTransparency.TransparentSingleValuePixel()
                pixel.min = float(value)
                pixel.max = float(value)
                pixel.opacity = 0.0
                pixel.percentTransparent = 100.0
                pixels.append(pixel)
            trans.setTransparentSingleValuePixelList(pixels)
            if hasattr(layer.renderer(), "setRasterTransparency"):
                layer.renderer().setRasterTransparency(trans)
        layer.triggerRepaint()
        return {"message": "透明度设置已更新"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_RASTER_CONTRAST_ENHANCEMENT_SCHEMA)
def set_raster_contrast_enhancement(args: dict[str, Any]) -> dict[str, Any]:
    layer = _raster_layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "栅格图层不存在"}
    enhancement = args.get("contrast_enhancement", "NoEnhancement")
    enhancement_map = {
        "NoEnhancement": QgsContrastEnhancement.ContrastEnhancementAlgorithm.NoEnhancement,
        "StretchToMinMax": QgsContrastEnhancement.ContrastEnhancementAlgorithm.StretchToMinimumMaximum,
        "StretchAndClipTo2StdDev": QgsContrastEnhancement.ContrastEnhancementAlgorithm.StretchAndClipToMinimumMaximum,
        "ClipToMinMax": QgsContrastEnhancement.ContrastEnhancementAlgorithm.ClipToMinimumMaximum,
    }
    if enhancement not in enhancement_map:
        return {"error": f"未知对比度增强方法: {enhancement}"}
    mode = enhancement_map[enhancement]
    try:
        renderer = layer.renderer()
        if renderer is None:
            return {"error": "无法获取渲染器"}
        if hasattr(renderer, "contrastEnhancement"):
            ce = renderer.contrastEnhancement()
            if ce is not None and hasattr(ce, "setContrastEnhancementAlgorithm"):
                ce.setContrastEnhancementAlgorithm(mode)
                min_val = args.get("min_value")
                max_val = args.get("max_value")
                if min_val is not None and max_val is not None:
                    ce.setMinimumValue(min_val)
                    ce.setMaximumValue(max_val)
        layer.triggerRepaint()
        return {"message": "对比度增强已设置", "mode": enhancement}
    except Exception as exc:
        return {"error": str(exc)}
