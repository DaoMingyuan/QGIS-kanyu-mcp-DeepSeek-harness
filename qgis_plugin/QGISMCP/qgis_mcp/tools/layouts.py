from __future__ import annotations

from pathlib import Path
from typing import Any

from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtGui import QColor
from qgis import core as _qgis_core
from qgis.core import (
    QgsFillSymbol,
    QgsLayoutExporter,
    QgsLayoutPoint,
    QgsLayoutSize,
    QgsLineSymbol,
    QgsPrintLayout,
    QgsProject,
    QgsRectangle,
    QgsUnitTypes,
)

from .base import _layer_by_name, _layout_by_name, _layout_item_info, get_iface, register_tool
from .visual_feedback import (
    build_visual_feedback_result,
    ensure_image_suffix,
    normalize_image_format,
    visual_output_path,
)


DEFAULT_LAYOUT_EXPORT_DPI = 600
DEFAULT_LAYOUT_PREVIEW_DPI = 600


def _layout_export_dpi(value: Any, default: int = DEFAULT_LAYOUT_EXPORT_DPI) -> float:
    try:
        dpi = float(value)
    except Exception:
        dpi = float(default)
    if dpi <= 0:
        dpi = float(default)
    return max(72.0, min(2400.0, dpi))


def _set_layout_export_dpi(settings: Any, dpi: float) -> None:
    try:
        if hasattr(settings, "setDpi"):
            settings.setDpi(dpi)
        elif hasattr(settings, "dpi"):
            settings.dpi = dpi
    except Exception:
        pass


def _qgis_class(name: str, fallback: Any = None) -> Any:
    """动态获取 qgis.core 中的类；缺失时返回 fallback，避免插件加载崩溃。"""
    return getattr(_qgis_core, name, fallback)


# 在 QGIS 4.x 早期构建中，部分高级布局项类可能缺失；使用动态导入并保留工具注册。
QgsLayoutItemArrow = _qgis_class("QgsLayoutItemArrow")
QgsLayoutItemAttributeTable = _qgis_class("QgsLayoutItemAttributeTable")
QgsLayoutFrame = _qgis_class("QgsLayoutFrame")
QgsLayoutItemHtml = _qgis_class("QgsLayoutItemHtml")
QgsLayoutItemLabel = _qgis_class("QgsLayoutItemLabel")
QgsLayoutItemLegend = _qgis_class("QgsLayoutItemLegend")
QgsLayoutItemMap = _qgis_class("QgsLayoutItemMap")
QgsLayoutItemPage = _qgis_class("QgsLayoutItemPage")
QgsLayoutItemPicture = _qgis_class("QgsLayoutItemPicture")
QgsLayoutItemScaleBar = _qgis_class("QgsLayoutItemScaleBar")
QgsLayoutItemShape = _qgis_class("QgsLayoutItemShape")


LIST_LAYOUTS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_layouts",
        "description": "列出当前工程中的所有布局。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

ADD_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layout",
        "description": "创建一个新的布局。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "布局名称"},
                "page_width_mm": {"type": "number", "description": "页面宽度（毫米）"},
                "page_height_mm": {"type": "number", "description": "页面高度（毫米）"},
            },
            "required": ["name"],
        },
    },
}

ADD_MAP_TO_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_map_to_layout",
        "description": "在指定布局中添加地图项。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "x": {"type": "number", "description": "左上角 X（毫米）"},
                "y": {"type": "number", "description": "左上角 Y（毫米）"},
                "width": {"type": "number", "description": "宽度（毫米）"},
                "height": {"type": "number", "description": "高度（毫米）"},
            },
            "required": ["layout_name"],
        },
    },
}

ADD_LEGEND_TO_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_legend_to_layout",
        "description": "在指定布局中添加图例。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "x": {"type": "number"},
                "y": {"type": "number"},
            },
            "required": ["layout_name"],
        },
    },
}

ADD_SCALEBAR_TO_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_scalebar_to_layout",
        "description": "在指定布局中添加比例尺（需先存在地图项）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "x": {"type": "number"},
                "y": {"type": "number"},
            },
            "required": ["layout_name"],
        },
    },
}

EXPORT_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "export_layout",
        "description": "将布局导出为图片或 PDF。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "output_path": {"type": "string", "description": "输出文件路径，支持 .png/.jpg/.pdf"},
                "dpi": {"type": "number", "description": "DPI，默认 600"},
            },
            "required": ["layout_name", "output_path"],
        },
    },
}

EXPORT_LAYOUT_PREVIEW_FOR_AI_SCHEMA = {
    "type": "function",
    "function": {
        "name": "export_layout_preview_for_ai",
        "description": "将 QGIS 布局导出为图片预览，返回 MCP 图片内容与页面/布局项元数据，供 AI 综合检查制图情况并提出修正。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "output_path": {"type": "string", "description": "可选输出图片路径；留空写入系统临时目录。"},
                "format": {"type": "string", "description": "图片格式：png/jpg/webp，默认 png。"},
                "dpi": {"type": "number", "description": "导出 DPI，默认 600，用于 AI 原图尺寸预览。"},
                "include_image": {"type": "boolean", "description": "是否在 MCP 响应中内联图片，默认 true。"},
                "max_inline_dimension": {"type": "integer", "description": "内联预览最大边长像素，默认 1800。"},
                "max_inline_bytes": {"type": "integer", "description": "内联图片最大字节数，默认 1250000。"},
            },
            "required": ["layout_name"],
        },
    },
}

LIST_LAYOUT_ITEMS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_layout_items",
        "description": "列出指定布局中的所有项（地图、图例、比例尺、文字、指北针等）及其位置和类型。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
            },
            "required": ["layout_name"],
        },
    },
}

REMOVE_LAYOUT_ITEM_SCHEMA = {
    "type": "function",
    "function": {
        "name": "remove_layout_item",
        "description": "删除布局中指定 ID 或类型的项。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "项 UUID"},
            },
            "required": ["layout_name", "item_id"],
        },
    },
}

SET_LAYOUT_ITEM_POSITION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layout_item_position",
        "description": "设置布局项的位置（毫米）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "项 UUID"},
                "x": {"type": "number", "description": "X 坐标（毫米）"},
                "y": {"type": "number", "description": "Y 坐标（毫米）"},
            },
            "required": ["layout_name", "item_id", "x", "y"],
        },
    },
}

SET_LAYOUT_ITEM_SIZE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layout_item_size",
        "description": "设置布局项的大小（毫米）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "项 UUID"},
                "width": {"type": "number", "description": "宽度（毫米）"},
                "height": {"type": "number", "description": "高度（毫米）"},
            },
            "required": ["layout_name", "item_id", "width", "height"],
        },
    },
}

SET_MAP_ITEM_EXTENT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_map_item_extent",
        "description": "设置布局中地图项的显示范围为指定图层或矩形范围。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "地图项 UUID"},
                "layer_name": {"type": "string", "description": "要缩放的图层名称（与 extent 二选一）"},
                "xmin": {"type": "number"},
                "ymin": {"type": "number"},
                "xmax": {"type": "number"},
                "ymax": {"type": "number"},
            },
            "required": ["layout_name", "item_id"],
        },
    },
}

ADD_LABEL_TO_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_label_to_layout",
        "description": "在布局中添加文字标签。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "text": {"type": "string", "description": "标签文字"},
                "x": {"type": "number", "description": "X 坐标（毫米）"},
                "y": {"type": "number", "description": "Y 坐标（毫米）"},
                "font_size": {"type": "number", "description": "字号（点），默认 12"},
            },
            "required": ["layout_name", "text", "x", "y"],
        },
    },
}

ADD_NORTH_ARROW_TO_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_north_arrow_to_layout",
        "description": "在布局中添加指北针图片项。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "x": {"type": "number", "description": "X 坐标（毫米）"},
                "y": {"type": "number", "description": "Y 坐标（毫米）"},
                "width": {"type": "number", "description": "宽度（毫米），默认 20"},
                "height": {"type": "number", "description": "高度（毫米），默认 20"},
            },
            "required": ["layout_name", "x", "y"],
        },
    },
}

SET_LAYOUT_PAGE_SIZE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layout_page_size",
        "description": "设置布局页面大小（毫米）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "width_mm": {"type": "number", "description": "页面宽度（毫米）"},
                "height_mm": {"type": "number", "description": "页面高度（毫米）"},
            },
            "required": ["layout_name", "width_mm", "height_mm"],
        },
    },
}

DUPLICATE_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "duplicate_layout",
        "description": "复制一个布局。",
        "parameters": {
            "type": "object",
            "properties": {
                "source_name": {"type": "string", "description": "源布局名称"},
                "target_name": {"type": "string", "description": "新布局名称"},
            },
            "required": ["source_name", "target_name"],
        },
    },
}

RENAME_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "rename_layout",
        "description": "重命名布局。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "原布局名称"},
                "new_name": {"type": "string", "description": "新布局名称"},
            },
            "required": ["layout_name", "new_name"],
        },
    },
}

REMOVE_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "remove_layout",
        "description": "删除指定布局。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
            },
            "required": ["layout_name"],
        },
    },
}

ADD_LAYOUT_PAGE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layout_page",
        "description": "为布局添加新页面。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "width_mm": {"type": "number", "description": "页面宽度（毫米），默认 297"},
                "height_mm": {"type": "number", "description": "页面高度（毫米），默认 210"},
            },
            "required": ["layout_name"],
        },
    },
}

SET_LAYOUT_ITEM_PROPERTY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layout_item_property",
        "description": "设置布局项的属性（标签文字/字体大小、图例标题、地图比例尺等）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "项 UUID"},
                "property_name": {"type": "string", "description": "属性名：text/title/font_size/scale/alignment"},
                "value": {"type": "string", "description": "属性值"},
            },
            "required": ["layout_name", "item_id", "property_name", "value"],
        },
    },
}

EXPORT_LAYOUT_TO_SVG_SCHEMA = {
    "type": "function",
    "function": {
        "name": "export_layout_to_svg",
        "description": "将布局导出为 SVG 文件。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "output_path": {"type": "string", "description": "输出 SVG 路径"},
            },
            "required": ["layout_name", "output_path"],
        },
    },
}


GET_LAYOUT_ITEM_PROPERTIES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_layout_item_properties",
        "description": "获取布局项的通用属性（边框、背景、位置、大小、透明度等）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "项 UUID"},
            },
            "required": ["layout_name", "item_id"],
        },
    },
}

ADD_LAYOUT_LABEL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layout_label",
        "description": "在布局中添加文字标签，可指定字体、颜色等。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "text": {"type": "string", "description": "标签文字"},
                "x": {"type": "number", "description": "X 坐标（毫米）"},
                "y": {"type": "number", "description": "Y 坐标（毫米）"},
                "width": {"type": "number", "description": "宽度（毫米）"},
                "height": {"type": "number", "description": "高度（毫米）"},
                "font_size": {"type": "number", "description": "字号（点），默认 12"},
                "font_family": {"type": "string", "description": "字体名称"},
                "bold": {"type": "boolean", "description": "是否加粗"},
                "italic": {"type": "boolean", "description": "是否斜体"},
                "color": {"type": "string", "description": "字体颜色，如 #000000"},
            },
            "required": ["layout_name", "text", "x", "y"],
        },
    },
}

ADD_LAYOUT_SHAPE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layout_shape",
        "description": "在布局中添加矩形、椭圆或三角形形状。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "shape_type": {
                    "type": "string",
                    "description": "形状类型：rectangle / ellipse / triangle",
                },
                "x": {"type": "number", "description": "X 坐标（毫米）"},
                "y": {"type": "number", "description": "Y 坐标（毫米）"},
                "width": {"type": "number", "description": "宽度（毫米）"},
                "height": {"type": "number", "description": "高度（毫米）"},
                "fill_color": {"type": "string", "description": "填充颜色，如 #ff0000"},
                "stroke_color": {"type": "string", "description": "边框颜色"},
                "stroke_width": {"type": "number", "description": "边框宽度（毫米）"},
            },
            "required": ["layout_name", "shape_type", "x", "y", "width", "height"],
        },
    },
}

ADD_LAYOUT_ARROW_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layout_arrow",
        "description": "在布局中添加箭头（指向线）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "x": {"type": "number", "description": "起点 X（毫米）"},
                "y": {"type": "number", "description": "起点 Y（毫米）"},
                "end_x": {"type": "number", "description": "终点 X（毫米）"},
                "end_y": {"type": "number", "description": "终点 Y（毫米）"},
                "line_width": {"type": "number", "description": "线宽（毫米），默认 0.5"},
                "color": {"type": "string", "description": "箭头颜色，如 #000000"},
            },
            "required": ["layout_name", "x", "y", "end_x", "end_y"],
        },
    },
}

ADD_LAYOUT_HTML_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layout_html",
        "description": "在布局中添加 HTML 内容（支持 URL 或 HTML 字符串）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "html": {"type": "string", "description": "HTML 字符串"},
                "url": {"type": "string", "description": "URL 地址"},
                "x": {"type": "number", "description": "X 坐标（毫米）"},
                "y": {"type": "number", "description": "Y 坐标（毫米）"},
                "width": {"type": "number", "description": "宽度（毫米），默认 100"},
                "height": {"type": "number", "description": "高度（毫米），默认 50"},
            },
            "required": ["layout_name"],
        },
    },
}

ADD_LAYOUT_TABLE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layout_table",
        "description": "在布局中添加属性表，绑定到矢量图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "layer_name": {"type": "string", "description": "矢量图层名称"},
                "x": {"type": "number", "description": "X 坐标（毫米）"},
                "y": {"type": "number", "description": "Y 坐标（毫米）"},
                "width": {"type": "number", "description": "宽度（毫米），默认 100"},
                "height": {"type": "number", "description": "高度（毫米），默认 60"},
                "max_rows": {"type": "number", "description": "最大行数，默认 0 表示不限制"},
            },
            "required": ["layout_name", "layer_name", "x", "y"],
        },
    },
}

UPDATE_ATLAS_SETTINGS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "update_atlas_settings",
        "description": "读取或配置布局 Atlas 的覆盖图层与导出设置。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "coverage_layer_name": {"type": "string", "description": "覆盖图层名称"},
                "enabled": {"type": "boolean", "description": "是否启用 Atlas"},
                "filename_expression": {"type": "string", "description": "文件名表达式"},
            },
            "required": ["layout_name"],
        },
    },
}

EXPORT_ATLAS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "export_atlas",
        "description": "将 Atlas 导出为图片、PDF 或 SVG。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "output_pattern": {"type": "string", "description": "输出路径模板，如 /tmp/map_{}.png"},
                "format": {"type": "string", "description": "输出格式：png / jpg / pdf / svg"},
                "dpi": {"type": "number", "description": "DPI，默认 600"},
            },
            "required": ["layout_name", "output_pattern"],
        },
    },
}

MOVE_LAYOUT_ITEM_SCHEMA = {
    "type": "function",
    "function": {
        "name": "move_layout_item",
        "description": "移动或调整布局项大小（毫米）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "项 UUID"},
                "x": {"type": "number", "description": "X 坐标（毫米）"},
                "y": {"type": "number", "description": "Y 坐标（毫米）"},
                "width": {"type": "number", "description": "宽度（毫米）"},
                "height": {"type": "number", "description": "高度（毫米）"},
            },
            "required": ["layout_name", "item_id"],
        },
    },
}

@register_tool(LIST_LAYOUTS_SCHEMA)
def list_layouts(args: dict[str, Any]) -> list[str]:
    return [layout.name() for layout in QgsProject.instance().layoutManager().layouts()]


@register_tool(ADD_LAYOUT_SCHEMA)
def add_layout(args: dict[str, Any]) -> dict[str, Any]:
    name = args.get("name", "Layout")
    width = args.get("page_width_mm", 297)
    height = args.get("page_height_mm", 210)
    project = QgsProject.instance()
    manager = project.layoutManager()
    layout = manager.layoutByName(name)
    if layout is not None:
        return {"name": name, "message": "布局已存在"}
    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName(name)
    pages = layout.pageCollection()
    pages.beginPageSizeChange()
    page = pages.pages()[0]
    page.setPageSize(QgsLayoutSize(width, height, QgsUnitTypes.LayoutMillimeters))
    pages.endPageSizeChange()
    manager.addLayout(layout)
    return {"name": name, "message": "布局已创建"}


@register_tool(ADD_MAP_TO_LAYOUT_SCHEMA)
def add_map_to_layout(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemMap is None:
        return {"error": "当前 QGIS 版本不支持添加地图项"}
    layout_name = args.get("layout_name", "")
    x = args.get("x", 10)
    y = args.get("y", 10)
    width = args.get("width", 277)
    height = args.get("height", 170)
    layout = QgsProject.instance().layoutManager().layoutByName(layout_name)
    if layout is None:
        return {"error": "布局不存在"}
    map_item = QgsLayoutItemMap(layout)
    map_item.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    map_item.attemptResize(QgsLayoutSize(width, height, QgsUnitTypes.LayoutMillimeters))
    map_item.setCrs(QgsProject.instance().crs())
    map_item.zoomToExtent(get_iface().mapCanvas().extent())
    map_item.refresh()
    layout.addLayoutItem(map_item)
    return {"message": "地图已添加到布局", "item_id": str(map_item.uuid())}


@register_tool(ADD_LEGEND_TO_LAYOUT_SCHEMA)
def add_legend_to_layout(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemLegend is None:
        return {"error": "当前 QGIS 版本不支持添加图例"}
    layout_name = args.get("layout_name", "")
    x = args.get("x", 10)
    y = args.get("y", 10)
    layout = QgsProject.instance().layoutManager().layoutByName(layout_name)
    if layout is None:
        return {"error": "布局不存在"}
    legend = QgsLayoutItemLegend(layout)
    legend.setTitle("图例")
    legend.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(legend)
    return {"message": "图例已添加"}


@register_tool(ADD_SCALEBAR_TO_LAYOUT_SCHEMA)
def add_scalebar_to_layout(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemScaleBar is None:
        return {"error": "当前 QGIS 版本不支持添加比例尺"}
    layout_name = args.get("layout_name", "")
    x = args.get("x", 10)
    y = args.get("y", 10)
    layout = QgsProject.instance().layoutManager().layoutByName(layout_name)
    if layout is None:
        return {"error": "布局不存在"}
    scalebar = QgsLayoutItemScaleBar(layout)
    scalebar.setStyle("Single Box")
    scalebar.setUnits(QgsUnitTypes.DistanceMeters)
    scalebar.setNumberOfSegments(4)
    scalebar.setUnitsPerSegment(1000)
    linked = False
    for item in layout.items():
        if QgsLayoutItemMap is not None and isinstance(item, QgsLayoutItemMap):
            scalebar.setLinkedMap(item)
            linked = True
            break
    scalebar.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(scalebar)
    if not linked:
        return {"message": "比例尺已添加，但未关联地图项", "item_id": str(scalebar.uuid())}
    return {"message": "比例尺已添加", "item_id": str(scalebar.uuid())}


@register_tool(EXPORT_LAYOUT_SCHEMA)
def export_layout(args: dict[str, Any]) -> dict[str, Any]:
    layout_name = args.get("layout_name", "")
    output_path = args.get("output_path", "")
    dpi = _layout_export_dpi(args.get("dpi", DEFAULT_LAYOUT_EXPORT_DPI))
    layout = QgsProject.instance().layoutManager().layoutByName(layout_name)
    if layout is None:
        return {"error": "布局不存在"}
    exporter = QgsLayoutExporter(layout)
    if output_path.lower().endswith(".pdf"):
        pdf_settings = QgsLayoutExporter.PdfExportSettings()
        _set_layout_export_dpi(pdf_settings, dpi)
        result = exporter.exportToPdf(output_path, pdf_settings)
    else:
        image_settings = QgsLayoutExporter.ImageExportSettings()
        _set_layout_export_dpi(image_settings, dpi)
        result = exporter.exportToImage(output_path, image_settings)
    return {"output_path": output_path, "export_result": int(result), "dpi": dpi}


def _export_result_code(value: Any) -> int:
    try:
        return int(value)
    except Exception:
        try:
            return int(getattr(value, "value"))
        except Exception:
            return 0 if str(value).lower().endswith("success") else -1


def _exported_layout_images(path: str) -> list[str]:
    target = Path(path)
    if target.exists():
        return [str(target)]
    pattern = f"{target.stem}*{target.suffix}"
    return [str(item) for item in sorted(target.parent.glob(pattern)) if item.is_file()]


def _layout_visual_metadata(layout: Any, image_paths: list[str], dpi: float) -> dict[str, Any]:
    page_count = 0
    page_sizes: list[dict[str, Any]] = []
    try:
        pages = layout.pageCollection()
        page_count = int(pages.pageCount())
        for index in range(page_count):
            try:
                page = pages.page(index)
            except Exception:
                page = pages.pages()[index]
            size = page.pageSize()
            page_sizes.append({"index": index, "width": float(size.width()), "height": float(size.height())})
    except Exception:
        pass
    items = []
    try:
        items = [_layout_item_info(item) for item in layout.items()]
    except Exception:
        items = []
    return {
        "source": "qgis_layout",
        "layout_name": layout.name(),
        "page_count": page_count,
        "page_sizes_mm": page_sizes,
        "dpi": dpi,
        "exported_images": image_paths,
        "layout_items": items[:120],
        "layout_item_count": len(items),
    }


@register_tool(EXPORT_LAYOUT_PREVIEW_FOR_AI_SCHEMA)
def export_layout_preview_for_ai(args: dict[str, Any]) -> dict[str, Any]:
    layout_name = str(args.get("layout_name") or "").strip()
    if not layout_name:
        return {"error": "布局名称为空"}
    layout = QgsProject.instance().layoutManager().layoutByName(layout_name)
    if layout is None:
        return {"error": "布局不存在"}
    image_format = normalize_image_format(args.get("format", "png"))
    output_path = str(args.get("output_path") or "").strip()
    path = ensure_image_suffix(output_path, image_format) if output_path else visual_output_path("layout", layout_name, image_format)
    dpi = _layout_export_dpi(args.get("dpi", DEFAULT_LAYOUT_PREVIEW_DPI), DEFAULT_LAYOUT_PREVIEW_DPI)
    try:
        layout.refresh()
    except Exception:
        pass
    exporter = QgsLayoutExporter(layout)
    image_settings = QgsLayoutExporter.ImageExportSettings()
    _set_layout_export_dpi(image_settings, dpi)
    result = exporter.exportToImage(path, image_settings)
    result_code = _export_result_code(result)
    image_paths = _exported_layout_images(path)
    if result_code != 0 and not image_paths:
        return {"error": "布局图片导出失败", "layout_name": layout_name, "export_result": result_code, "output_path": path}
    if not image_paths:
        return {"error": "布局图片导出未生成文件", "layout_name": layout_name, "export_result": result_code, "output_path": path}
    metadata = _layout_visual_metadata(layout, image_paths, dpi)
    result_payload = build_visual_feedback_result(
        image_paths[0],
        kind="layout_preview",
        title=f"QGIS 布局预览：{layout_name}",
        metadata=metadata,
        include_image=bool(args.get("include_image", True)),
        max_inline_bytes=int(args.get("max_inline_bytes") or 1_250_000),
        max_inline_dimension=int(args.get("max_inline_dimension") or 1800),
    )
    result_payload["layout_name"] = layout_name
    result_payload["output_path"] = image_paths[0]
    result_payload["all_output_paths"] = image_paths
    result_payload["export_result"] = result_code
    result_payload["message"] = "已导出布局预览，可用于 AI 检查标题、图例、比例尺、指北针、标注、留白和整体版式。"
    return result_payload


@register_tool(LIST_LAYOUT_ITEMS_SCHEMA)
def list_layout_items(args: dict[str, Any]) -> list[dict[str, Any]]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    return [_layout_item_info(item) for item in layout.items()]


@register_tool(REMOVE_LAYOUT_ITEM_SCHEMA)
def remove_layout_item(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    for item in layout.items():
        if str(item.uuid()) == item_id:
            layout.removeLayoutItem(item)
            return {"message": "项已删除"}
    return {"error": "未找到指定项"}


@register_tool(SET_LAYOUT_ITEM_POSITION_SCHEMA)
def set_layout_item_position(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    x = args.get("x", 0)
    y = args.get("y", 0)
    for item in layout.items():
        if str(item.uuid()) == item_id:
            item.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
            return {"message": "位置已更新"}
    return {"error": "未找到指定项"}


@register_tool(SET_LAYOUT_ITEM_SIZE_SCHEMA)
def set_layout_item_size(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    width = args.get("width", 50)
    height = args.get("height", 50)
    for item in layout.items():
        if str(item.uuid()) == item_id:
            item.attemptResize(QgsLayoutSize(width, height, QgsUnitTypes.LayoutMillimeters))
            return {"message": "大小已更新"}
    return {"error": "未找到指定项"}


@register_tool(SET_MAP_ITEM_EXTENT_SCHEMA)
def set_map_item_extent(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    for item in layout.items():
        if str(item.uuid()) != item_id:
            continue
        if QgsLayoutItemMap is None or not isinstance(item, QgsLayoutItemMap):
            return {"error": "指定项不是地图项"}
        layer_name = args.get("layer_name", "")
        if layer_name:
            from .base import _layer_by_name

            layer = _layer_by_name(layer_name)
            if layer is None:
                return {"error": "图层不存在"}
            item.zoomToExtent(layer.extent())
        else:
            rect = QgsRectangle(
                args.get("xmin", 0),
                args.get("ymin", 0),
                args.get("xmax", 0),
                args.get("ymax", 0),
            )
            item.zoomToExtent(rect)
        item.refresh()
        return {"message": "地图范围已更新"}
    return {"error": "未找到指定项"}


@register_tool(ADD_LABEL_TO_LAYOUT_SCHEMA)
def add_label_to_layout(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemLabel is None:
        return {"error": "当前 QGIS 版本不支持添加标签"}
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    label = QgsLayoutItemLabel(layout)
    label.setText(args.get("text", ""))
    font = label.font()
    font.setPointSizeF(args.get("font_size", 12))
    label.setFont(font)
    label.attemptMove(
        QgsLayoutPoint(args.get("x", 0), args.get("y", 0), QgsUnitTypes.LayoutMillimeters)
    )
    layout.addLayoutItem(label)
    return {"message": "标签已添加", "item_id": str(label.uuid())}


@register_tool(ADD_NORTH_ARROW_TO_LAYOUT_SCHEMA)
def add_north_arrow_to_layout(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemPicture is None:
        return {"error": "当前 QGIS 版本不支持添加指北针"}
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    picture = QgsLayoutItemPicture(layout)
    svg_candidates = [
        ":/images/north_arrows/NorthArrow.svg",
        ":/images/north_arrows/NorthArrow_7.svg",
        ":/images/north_arrows/NorthArrow_04.svg",
    ]
    valid_path = ""
    for path in svg_candidates:
        try:
            picture.setPicturePath(path)
            valid_path = path
            break
        except Exception:
            continue
    if not valid_path:
        return {"error": "未找到可用的内置指北针 SVG"}
    picture.attemptMove(
        QgsLayoutPoint(args.get("x", 0), args.get("y", 0), QgsUnitTypes.LayoutMillimeters)
    )
    picture.attemptResize(
        QgsLayoutSize(
            args.get("width", 20),
            args.get("height", 20),
            QgsUnitTypes.LayoutMillimeters,
        )
    )
    layout.addLayoutItem(picture)
    return {"message": "指北针已添加", "item_id": str(picture.uuid()), "path": valid_path}


@register_tool(SET_LAYOUT_PAGE_SIZE_SCHEMA)
def set_layout_page_size(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    pages = layout.pageCollection()
    pages.beginPageSizeChange()
    page = pages.pages()[0]
    page.setPageSize(
        QgsLayoutSize(
            args.get("width_mm", 297),
            args.get("height_mm", 210),
            QgsUnitTypes.LayoutMillimeters,
        )
    )
    pages.endPageSizeChange()
    return {"message": "页面尺寸已更新"}


@register_tool(DUPLICATE_LAYOUT_SCHEMA)
def duplicate_layout(args: dict[str, Any]) -> dict[str, Any]:
    source = _layout_by_name(args.get("source_name", ""))
    if source is None:
        return {"error": "源布局不存在"}
    target_name = args.get("target_name", "")
    manager = QgsProject.instance().layoutManager()
    if manager.layoutByName(target_name):
        return {"error": "目标布局已存在"}
    new_layout = manager.duplicateLayout(source, target_name)
    return {"name": new_layout.name(), "message": "布局已复制"}


@register_tool(RENAME_LAYOUT_SCHEMA)
def rename_layout(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    new_name = args.get("new_name", "")
    manager = QgsProject.instance().layoutManager()
    if manager.layoutByName(new_name):
        return {"error": "目标名称已存在"}
    layout.setName(new_name)
    return {"message": "布局已重命名"}


@register_tool(REMOVE_LAYOUT_SCHEMA)
def remove_layout(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    QgsProject.instance().layoutManager().removeLayout(layout)
    return {"message": "布局已删除"}


@register_tool(ADD_LAYOUT_PAGE_SCHEMA)
def add_layout_page(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemPage is None:
        return {"error": "当前 QGIS 版本不支持添加布局页面"}
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    page = QgsLayoutItemPage(layout)
    page.setPageSize(
        QgsLayoutSize(
            args.get("width_mm", 297),
            args.get("height_mm", 210),
            QgsUnitTypes.LayoutMillimeters,
        )
    )
    layout.pageCollection().addPage(page)
    return {"message": "页面已添加"}


@register_tool(SET_LAYOUT_ITEM_PROPERTY_SCHEMA)
def set_layout_item_property(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    property_name = args.get("property_name", "")
    value = args.get("value", "")
    for item in layout.items():
        if str(item.uuid()) != item_id:
            continue
        try:
            if QgsLayoutItemLabel is not None and isinstance(item, QgsLayoutItemLabel):
                if property_name == "text":
                    item.setText(value)
                elif property_name == "font_size":
                    font = item.font()
                    font.setPointSizeF(float(value))
                    item.setFont(font)
                elif property_name == "alignment":
                    alignment = value.lower()
                    h_align = {
                        "left": Qt.AlignLeft,
                        "center": Qt.AlignHCenter,
                        "right": Qt.AlignRight,
                    }.get(alignment, Qt.AlignLeft)
                    item.setHAlign(h_align)
                else:
                    return {"error": "标签不支持的属性"}
            elif QgsLayoutItemLegend is not None and isinstance(item, QgsLayoutItemLegend):
                if property_name == "title":
                    item.setTitle(value)
                else:
                    return {"error": "图例不支持的属性"}
            elif QgsLayoutItemMap is not None and isinstance(item, QgsLayoutItemMap):
                if property_name == "scale":
                    item.setScale(float(value))
                    item.refresh()
                else:
                    return {"error": "地图不支持的属性"}
            else:
                return {"error": "不支持的布局项类型"}
            return {"message": "属性已更新"}
        except Exception as exc:
            return {"error": str(exc)}
    return {"error": "未找到指定项"}


@register_tool(EXPORT_LAYOUT_TO_SVG_SCHEMA)
def export_layout_to_svg(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    output_path = args.get("output_path", "")
    if not output_path:
        return {"error": "输出路径为空"}
    exporter = QgsLayoutExporter(layout)
    result = exporter.exportToSvg(output_path, QgsLayoutExporter.SvgExportSettings())
    return {"output_path": output_path, "export_result": int(result)}


def _find_layout_item(layout: Any, item_id: str) -> Any | None:
    for item in layout.items():
        if str(item.uuid()) == item_id:
            return item
    return None


def _build_item_properties(item: Any) -> dict[str, Any]:
    info = _layout_item_info(item)
    try:
        pos = item.positionWithUnits()
        info["position_mm"] = {
            "x": pos.x(),
            "y": pos.y(),
            "units": str(pos.units()) if hasattr(pos, "units") else None,
        }
    except Exception:
        pass
    try:
        size = item.sizeWithUnits()
        info["size_mm"] = {
            "width": size.width(),
            "height": size.height(),
            "units": str(size.units()) if hasattr(size, "units") else None,
        }
    except Exception:
        pass
    for attr in ("frameEnabled", "backgroundEnabled", "opacity", "positionLock", "blendMode"):
        if hasattr(item, attr):
            try:
                info[attr] = getattr(item, attr)()
            except Exception:
                pass
    if hasattr(item, "frameStrokeColor"):
        try:
            info["frame_stroke_color"] = item.frameStrokeColor().name()
        except Exception:
            pass
    if hasattr(item, "frameStrokeWidth"):
        try:
            info["frame_stroke_width"] = item.frameStrokeWidth().length()
        except Exception:
            pass
    if hasattr(item, "backgroundColor"):
        try:
            info["background_color"] = item.backgroundColor().name()
        except Exception:
            pass
    return info


@register_tool(GET_LAYOUT_ITEM_PROPERTIES_SCHEMA)
def get_layout_item_properties(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item = _find_layout_item(layout, args.get("item_id", ""))
    if item is None:
        return {"error": "未找到指定项"}
    return {"item_id": str(item.uuid()), "properties": _build_item_properties(item)}


@register_tool(ADD_LAYOUT_LABEL_SCHEMA)
def add_layout_label(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemLabel is None:
        return {"error": "当前 QGIS 版本不支持添加标签"}
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    label = QgsLayoutItemLabel(layout)
    label.setText(args.get("text", ""))
    font = label.font()
    font_size = args.get("font_size", 12)
    font.setPointSizeF(float(font_size))
    if args.get("font_family"):
        font.setFamily(args["font_family"])
    if args.get("bold"):
        font.setBold(True)
    if args.get("italic"):
        font.setItalic(True)
    label.setFont(font)
    if args.get("color"):
        label.setFontColor(QColor(args["color"]))
    label.attemptMove(
        QgsLayoutPoint(args.get("x", 0), args.get("y", 0), QgsUnitTypes.LayoutMillimeters)
    )
    width = args.get("width")
    height = args.get("height")
    if width is not None and height is not None:
        label.attemptResize(
            QgsLayoutSize(width, height, QgsUnitTypes.LayoutMillimeters)
        )
    layout.addLayoutItem(label)
    return {"message": "标签已添加", "item_id": str(label.uuid())}


@register_tool(ADD_LAYOUT_SHAPE_SCHEMA)
def add_layout_shape(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemShape is None:
        return {"error": "当前 QGIS 版本不支持添加形状"}
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    shape = QgsLayoutItemShape(layout)
    shape_type_name = args.get("shape_type", "rectangle").lower()
    shape_type_map = {
        "rectangle": QgsLayoutItemShape.Shape.Rectangle,
        "ellipse": QgsLayoutItemShape.Shape.Ellipse,
        "triangle": QgsLayoutItemShape.Shape.Triangle,
    }
    shape_type = shape_type_map.get(shape_type_name, QgsLayoutItemShape.Shape.Rectangle)
    shape.setShapeType(shape_type)
    symbol_props = {
        "color": args.get("fill_color") or "transparent",
        "outline_color": args.get("stroke_color") or "black",
        "outline_width": str(args.get("stroke_width", 0.3)),
    }
    shape.setSymbol(QgsFillSymbol.createSimple(symbol_props))
    shape.attemptMove(
        QgsLayoutPoint(args.get("x", 0), args.get("y", 0), QgsUnitTypes.LayoutMillimeters)
    )
    shape.attemptResize(
        QgsLayoutSize(
            args.get("width", 50),
            args.get("height", 50),
            QgsUnitTypes.LayoutMillimeters,
        )
    )
    layout.addLayoutItem(shape)
    return {"message": "形状已添加", "item_id": str(shape.uuid())}


@register_tool(ADD_LAYOUT_ARROW_SCHEMA)
def add_layout_arrow(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemArrow is None:
        return {"error": "当前 QGIS 版本不支持添加箭头项"}
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    arrow = QgsLayoutItemArrow(layout)
    x = args.get("x", 0)
    y = args.get("y", 0)
    end_x = args.get("end_x", x + 50)
    end_y = args.get("end_y", y)
    arrow.setStartPoint(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    arrow.setEndPoint(QgsLayoutPoint(end_x, end_y, QgsUnitTypes.LayoutMillimeters))
    line_symbol = QgsLineSymbol.createSimple(
        {
            "color": args.get("color") or "black",
            "width": str(args.get("line_width", 0.5)),
        }
    )
    arrow.setLineSymbol(line_symbol)
    layout.addLayoutItem(arrow)
    return {"message": "箭头已添加", "item_id": str(arrow.uuid())}


@register_tool(ADD_LAYOUT_HTML_SCHEMA)
def add_layout_html(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemHtml is None or QgsLayoutFrame is None:
        return {"error": "当前 QGIS 版本不支持添加 HTML 内容"}
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    html = QgsLayoutItemHtml(layout)
    if args.get("url"):
        html.setUrl(QUrl(args["url"]))
    if args.get("html"):
        html.setHtml(args["html"])
    x = args.get("x", 0)
    y = args.get("y", 0)
    width = args.get("width", 100)
    height = args.get("height", 50)
    frame = QgsLayoutFrame(layout, html)
    frame.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    frame.attemptResize(QgsLayoutSize(width, height, QgsUnitTypes.LayoutMillimeters))
    layout.addMultiFrame(html)
    layout.addLayoutItem(frame)
    return {"message": "HTML 内容已添加", "item_id": str(frame.uuid())}


@register_tool(ADD_LAYOUT_TABLE_SCHEMA)
def add_layout_table(args: dict[str, Any]) -> dict[str, Any]:
    if QgsLayoutItemAttributeTable is None:
        return {"error": "当前 QGIS 版本不支持添加属性表"}
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    layer_name = args.get("layer_name", "")
    layer = _layer_by_name(layer_name)
    if layer is None:
        return {"error": "图层不存在"}
    table = QgsLayoutItemAttributeTable(layout)
    table.setVectorLayer(layer)
    max_rows = args.get("max_rows", 0)
    if max_rows is not None and max_rows > 0 and hasattr(table, "setMaximumNumberOfFeatures"):
        table.setMaximumNumberOfFeatures(int(max_rows))
    table.attemptMove(
        QgsLayoutPoint(args.get("x", 0), args.get("y", 0), QgsUnitTypes.LayoutMillimeters)
    )
    table.attemptResize(
        QgsLayoutSize(
            args.get("width", 100),
            args.get("height", 60),
            QgsUnitTypes.LayoutMillimeters,
        )
    )
    layout.addLayoutItem(table)
    return {"message": "属性表已添加", "item_id": str(table.uuid())}


@register_tool(UPDATE_ATLAS_SETTINGS_SCHEMA)
def update_atlas_settings(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    atlas = layout.atlas()
    result: dict[str, Any] = {
        "enabled": atlas.enabled(),
        "coverage_layer": None,
        "filename_expression": atlas.filenameExpression(),
    }
    coverage_layer = atlas.coverageLayer()
    if coverage_layer is not None:
        try:
            result["coverage_layer"] = coverage_layer.name()
        except Exception:
            result["coverage_layer"] = str(coverage_layer)
    coverage_layer_name = args.get("coverage_layer_name")
    if coverage_layer_name:
        layer = _layer_by_name(coverage_layer_name)
        if layer is None:
            return {"error": "覆盖图层不存在"}
        atlas.setCoverageLayer(layer)
        if hasattr(atlas, "updateFeatures"):
            atlas.updateFeatures()
    if "enabled" in args:
        atlas.setEnabled(bool(args["enabled"]))
    if "filename_expression" in args:
        atlas.setFilenameExpression(args["filename_expression"])
    result["enabled"] = atlas.enabled()
    coverage_layer = atlas.coverageLayer()
    if coverage_layer is not None:
        try:
            result["coverage_layer"] = coverage_layer.name()
        except Exception:
            result["coverage_layer"] = str(coverage_layer)
    result["filename_expression"] = atlas.filenameExpression()
    if hasattr(atlas, "featureCount"):
        try:
            result["feature_count"] = atlas.featureCount()
        except Exception:
            pass
    return result


@register_tool(EXPORT_ATLAS_SCHEMA)
def export_atlas(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    atlas = layout.atlas()
    if not atlas.enabled():
        return {"error": "Atlas 未启用"}
    output_pattern = args.get("output_pattern", "")
    if not output_pattern:
        return {"error": "输出模板为空"}
    fmt = (args.get("format") or "").lower()
    dpi = _layout_export_dpi(args.get("dpi", DEFAULT_LAYOUT_EXPORT_DPI))
    exporter = QgsLayoutExporter(layout)
    image_settings = QgsLayoutExporter.ImageExportSettings()
    _set_layout_export_dpi(image_settings, dpi)
    exported: list[dict[str, Any]] = []
    atlas.beginRender()
    while atlas.next():
        feature = atlas.currentFeature() if hasattr(atlas, "currentFeature") else None
        if feature is not None:
            layout.reportContext().setFeature(feature)
        page = atlas.currentFeatureNumber() + 1
        output_path = output_pattern.format(page)
        if fmt == "pdf" or output_path.lower().endswith(".pdf"):
            pdf_settings = QgsLayoutExporter.PdfExportSettings()
            _set_layout_export_dpi(pdf_settings, dpi)
            result = exporter.exportToPdf(output_path, pdf_settings)
        elif fmt == "svg" or output_path.lower().endswith(".svg"):
            result = exporter.exportToSvg(output_path, QgsLayoutExporter.SvgExportSettings())
        else:
            result = exporter.exportToImage(output_path, image_settings)
        exported.append({"path": output_path, "export_result": int(result)})
    atlas.endRender()
    return {"exported": exported, "count": len(exported), "dpi": dpi}


@register_tool(MOVE_LAYOUT_ITEM_SCHEMA)
def move_layout_item(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    item = _find_layout_item(layout, item_id)
    if item is None:
        return {"error": "未找到指定项"}
    x = args.get("x")
    y = args.get("y")
    if x is not None and y is not None:
        item.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    width = args.get("width")
    height = args.get("height")
    if width is not None and height is not None:
        item.attemptResize(QgsLayoutSize(width, height, QgsUnitTypes.LayoutMillimeters))
    return {"message": "布局项已更新", "item_id": item_id}


# ---------------------------------------------------------------------------
# Extended layout tools
# ---------------------------------------------------------------------------

SET_LAYOUT_ITEM_ROTATION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layout_item_rotation",
        "description": "设置布局项的旋转角度（度）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "项 UUID"},
                "angle": {"type": "number", "description": "旋转角度"},
            },
            "required": ["layout_name", "item_id", "angle"],
        },
    },
}

SET_LAYOUT_ITEM_OPACITY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layout_item_opacity",
        "description": "设置布局项的不透明度（0-100）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "项 UUID"},
                "opacity": {"type": "number", "description": "不透明度 0-100"},
            },
            "required": ["layout_name", "item_id", "opacity"],
        },
    },
}

ADD_LAYOUT_GRID_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layout_grid",
        "description": "为布局中的地图项添加网格（坐标格网）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "地图项 UUID"},
                "interval_x": {"type": "number", "description": "X 方向间隔（地图单位），默认 1000"},
                "interval_y": {"type": "number", "description": "Y 方向间隔（地图单位），默认 1000"},
                "color": {"type": "string", "description": "网格线颜色，默认 #888888"},
            },
            "required": ["layout_name", "item_id"],
        },
    },
}

SET_LAYOUT_MAP_SCALE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layout_map_scale",
        "description": "设置布局中地图项的显示比例尺。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "地图项 UUID"},
                "scale": {"type": "number", "description": "比例尺分母"},
            },
            "required": ["layout_name", "item_id", "scale"],
        },
    },
}

SET_LAYOUT_MAP_LAYERS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layout_map_layers",
        "description": "设置布局地图项中可见的图层列表。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
                "item_id": {"type": "string", "description": "地图项 UUID"},
                "layer_names": {
                    "type": "array",
                    "description": "可见图层名称列表，空列表表示全部可见",
                    "items": {"type": "string"},
                },
            },
            "required": ["layout_name", "item_id"],
        },
    },
}

REFRESH_LAYOUT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "refresh_layout",
        "description": "刷新指定布局的内容。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
            },
            "required": ["layout_name"],
        },
    },
}

GET_LAYOUT_PAGE_INFO_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_layout_page_info",
        "description": "获取布局的页面信息（尺寸、页数、边距）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layout_name": {"type": "string", "description": "布局名称"},
            },
            "required": ["layout_name"],
        },
    },
}


@register_tool(SET_LAYOUT_ITEM_ROTATION_SCHEMA)
def set_layout_item_rotation(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    angle = args.get("angle", 0)
    item = _find_layout_item(layout, item_id)
    if item is None:
        return {"error": "未找到指定项"}
    try:
        if hasattr(item, "setItemRotation"):
            item.setItemRotation(float(angle))
        elif hasattr(item, "attemptSetSceneRect"):
            # Best effort: some items don't support rotation directly
            pass
        return {"message": "旋转已设置", "angle": angle}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_LAYOUT_ITEM_OPACITY_SCHEMA)
def set_layout_item_opacity(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    opacity = max(0.0, min(100.0, float(args.get("opacity", 100))))
    item = _find_layout_item(layout, item_id)
    if item is None:
        return {"error": "未找到指定项"}
    try:
        if hasattr(item, "setItemOpacity"):
            item.setItemOpacity(opacity / 100.0)
        else:
            item.setOpacity(opacity / 100.0)
        return {"message": "不透明度已设置", "opacity": opacity}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(ADD_LAYOUT_GRID_SCHEMA)
def add_layout_grid(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    item = _find_layout_item(layout, item_id)
    if item is None:
        return {"error": "未找到指定项"}
    if QgsLayoutItemMap is None or not isinstance(item, QgsLayoutItemMap):
        return {"error": "指定项不是地图项"}
    try:
        from qgis.core import QgsLayoutItemMapGrid
        grid = QgsLayoutItemMapGrid("Grid", item)
        grid.setIntervalX(args.get("interval_x", 1000))
        grid.setIntervalY(args.get("interval_y", 1000))
        color = QColor(args.get("color", "#888888"))
        if hasattr(grid, "setLineSymbol"):
            line_sym = grid.lineSymbol()
            if line_sym is not None:
                line_sym.setColor(color)
        item.grids().addGrid(grid)
        return {"message": "网格已添加", "grid_name": grid.id()}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_LAYOUT_MAP_SCALE_SCHEMA)
def set_layout_map_scale(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    scale = args.get("scale", 0)
    item = _find_layout_item(layout, item_id)
    if item is None:
        return {"error": "未找到指定项"}
    if QgsLayoutItemMap is None or not isinstance(item, QgsLayoutItemMap):
        return {"error": "指定项不是地图项"}
    try:
        item.setScale(float(scale))
        item.refresh()
        return {"message": "地图比例已设置", "scale": scale}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_LAYOUT_MAP_LAYERS_SCHEMA)
def set_layout_map_layers(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    item_id = args.get("item_id", "")
    layer_names = args.get("layer_names", [])
    item = _find_layout_item(layout, item_id)
    if item is None:
        return {"error": "未找到指定项"}
    if QgsLayoutItemMap is None or not isinstance(item, QgsLayoutItemMap):
        return {"error": "指定项不是地图项"}
    try:
        if not layer_names:
            # Show all layers
            item.setLayers(list(QgsProject.instance().mapLayers().values()))
        else:
            layers = []
            for name in layer_names:
                lyr = _layer_by_name(name)
                if lyr is not None:
                    layers.append(lyr)
            item.setLayers(layers)
        item.refresh()
        return {"message": "地图可见图层已设置", "layers": layer_names}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(REFRESH_LAYOUT_SCHEMA)
def refresh_layout(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    try:
        layout.refresh()
        return {"message": "布局已刷新"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(GET_LAYOUT_PAGE_INFO_SCHEMA)
def get_layout_page_info(args: dict[str, Any]) -> dict[str, Any]:
    layout = _layout_by_name(args.get("layout_name", ""))
    if layout is None:
        return {"error": "布局不存在"}
    try:
        pages = layout.pageCollection()
        page_list = []
        for page in pages.pages():
            size = page.pageSize()
            page_list.append({
                "width_mm": size.width(),
                "height_mm": size.height(),
                "units": str(size.units()) if hasattr(size, "units") else None,
            })
        return {
            "page_count": len(page_list),
            "pages": page_list,
        }
    except Exception as exc:
        return {"error": str(exc)}
