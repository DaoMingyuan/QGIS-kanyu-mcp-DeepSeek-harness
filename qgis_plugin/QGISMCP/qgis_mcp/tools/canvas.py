from __future__ import annotations

from pathlib import Path
from typing import Any

from qgis.core import QgsCoordinateReferenceSystem, QgsPointXY, QgsProject, QgsRectangle, QgsSettings

from .base import _layer_by_name, get_iface, register_tool
from .visual_feedback import (
    build_visual_feedback_result,
    ensure_image_suffix,
    normalize_image_format,
    visual_output_path,
)


GET_CANVAS_EXTENT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_canvas_extent",
        "description": "获取当前地图画布的范围和坐标系。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

SET_CANVAS_EXTENT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_canvas_extent",
        "description": "设置地图画布范围（按矩形或按图层）。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称（与 extent 二选一）"},
                "xmin": {"type": "number"},
                "ymin": {"type": "number"},
                "xmax": {"type": "number"},
                "ymax": {"type": "number"},
            },
            "required": [],
        },
    },
}

REFRESH_CANVAS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "refresh_canvas",
        "description": "刷新地图画布。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

TAKE_MAP_SCREENSHOT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "take_map_screenshot",
        "description": "将当前地图画布保存为图片。",
        "parameters": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string", "description": "图片保存路径，支持 .png/.jpg"},
            },
            "required": ["output_path"],
        },
    },
}

CAPTURE_MAP_CANVAS_FOR_AI_SCHEMA = {
    "type": "function",
    "function": {
        "name": "capture_map_canvas_for_ai",
        "description": "截取当前 QGIS 地图画布，返回 MCP 图片内容与范围/比例尺元数据，供 AI 查看并修正制图效果。",
        "parameters": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string", "description": "可选输出路径；留空写入系统临时目录。"},
                "format": {"type": "string", "description": "图片格式：png/jpg/webp，默认 png。"},
                "include_image": {"type": "boolean", "description": "是否在 MCP 响应中内联图片，默认 true。"},
                "max_inline_dimension": {"type": "integer", "description": "内联预览最大边长像素，默认 1600。"},
                "max_inline_bytes": {"type": "integer", "description": "内联图片最大字节数，默认 1250000。"},
                "refresh": {"type": "boolean", "description": "截图前是否刷新画布，默认 true。"},
            },
            "required": [],
        },
    },
}

SET_ACTIVE_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_active_layer",
        "description": "将指定图层设为当前活动图层。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

SET_CANVAS_ANTIALIASING_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_canvas_antialiasing",
        "description": "启用或禁用地图画布抗锯齿与平滑像素变换。",
        "parameters": {
            "type": "object",
            "properties": {
                "enabled": {"type": "boolean", "description": "是否启用"},
            },
            "required": ["enabled"],
        },
    },
}

SET_MAP_UNITS_PER_PIXEL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_map_units_per_pixel",
        "description": "按地图单位/像素设置画布比例（最佳 effort）。",
        "parameters": {
            "type": "object",
            "properties": {
                "units_per_pixel": {"type": "number", "description": "每个像素对应的地图单位"},
            },
            "required": ["units_per_pixel"],
        },
    },
}

SET_CANVAS_SCALE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_canvas_scale",
        "description": "按比例尺分母设置地图画布比例。",
        "parameters": {
            "type": "object",
            "properties": {
                "scale": {"type": "number", "description": "比例尺分母，例如 1000 表示 1:1000"},
            },
            "required": ["scale"],
        },
    },
}

SHOW_CANVAS_DECORATIONS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "show_canvas_decorations",
        "description": "切换画布装饰元素（比例尺、指北针、网格等，最佳 effort）。",
        "parameters": {
            "type": "object",
            "properties": {
                "visible": {"type": "boolean", "description": "是否显示"},
                "decorations": {
                    "type": "array",
                    "description": "装饰列表，默认全部。可选 scale_bar、north_arrow、grid。",
                    "items": {"type": "string"},
                },
            },
            "required": ["visible"],
        },
    },
}


@register_tool(GET_CANVAS_EXTENT_SCHEMA)
def get_canvas_extent(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    canvas = iface.mapCanvas()
    extent = canvas.extent()
    crs = canvas.mapSettings().destinationCrs()
    return {
        "extent": [
            extent.xMinimum(),
            extent.yMinimum(),
            extent.xMaximum(),
            extent.yMaximum(),
        ],
        "crs": crs.authid(),
        "crs_description": crs.description(),
    }


@register_tool(SET_CANVAS_EXTENT_SCHEMA)
def set_canvas_extent(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    canvas = iface.mapCanvas()
    layer_name = args.get("layer_name", "")
    if layer_name:
        layer = _layer_by_name(layer_name)
        if layer is None:
            return {"error": "图层不存在"}
        canvas.setExtent(layer.extent())
    else:
        rect = QgsRectangle(
            args.get("xmin", 0),
            args.get("ymin", 0),
            args.get("xmax", 0),
            args.get("ymax", 0),
        )
        canvas.setExtent(rect)
    canvas.refresh()
    return {"message": "画布范围已更新"}


@register_tool(REFRESH_CANVAS_SCHEMA)
def refresh_canvas(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    iface.mapCanvas().refresh()
    return {"message": "画布已刷新"}


@register_tool(TAKE_MAP_SCREENSHOT_SCHEMA)
def take_map_screenshot(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    output_path = args.get("output_path", "")
    if not output_path:
        return {"error": "输出路径为空"}
    try:
        iface.mapCanvas().saveAsImage(output_path)
        return {"output_path": output_path, "message": "截图已保存"}
    except Exception as exc:
        return {"error": str(exc)}


def _canvas_visual_metadata(canvas: Any, image_path: str) -> dict[str, Any]:
    extent = canvas.extent()
    map_settings = canvas.mapSettings()
    try:
        crs = map_settings.destinationCrs()
        crs_authid = crs.authid()
        crs_description = crs.description()
    except Exception:
        project_crs = QgsProject.instance().crs()
        crs_authid = project_crs.authid()
        crs_description = project_crs.description()
    try:
        layers = [
            {"id": layer.id(), "name": layer.name(), "visible": True}
            for layer in canvas.layers()
        ]
    except Exception:
        layers = []
    metadata: dict[str, Any] = {
        "source": "qgis_canvas",
        "image_path": image_path,
        "extent": [
            float(extent.xMinimum()),
            float(extent.yMinimum()),
            float(extent.xMaximum()),
            float(extent.yMaximum()),
        ],
        "crs": crs_authid,
        "crs_description": crs_description,
        "layers": layers,
    }
    for key, method_name in (
        ("scale", "scale"),
        ("rotation", "rotation"),
        ("width", "width"),
        ("height", "height"),
    ):
        try:
            metadata[key] = float(getattr(canvas, method_name)())
        except Exception:
            pass
    return metadata


@register_tool(CAPTURE_MAP_CANVAS_FOR_AI_SCHEMA)
def capture_map_canvas_for_ai(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    image_format = normalize_image_format(args.get("format", "png"))
    output_path = str(args.get("output_path") or "").strip()
    path = ensure_image_suffix(output_path, image_format) if output_path else visual_output_path("canvas", "current", image_format)
    canvas = iface.mapCanvas()
    if bool(args.get("refresh", True)):
        try:
            canvas.refresh()
        except Exception:
            pass
    saved = False
    try:
        pixmap = canvas.grab()
        saved = bool(pixmap.save(path))
    except Exception:
        saved = False
    if not saved:
        try:
            canvas.saveAsImage(path)
            saved = True
        except Exception as exc:
            return {"error": f"画布截图失败：{exc}"}
    if not Path(path).exists():
        return {"error": "画布截图未生成输出文件", "output_path": path}
    metadata = _canvas_visual_metadata(canvas, path)
    result = build_visual_feedback_result(
        path,
        kind="map_canvas",
        title="当前 QGIS 地图画布",
        metadata=metadata,
        include_image=bool(args.get("include_image", True)),
        max_inline_bytes=int(args.get("max_inline_bytes") or 1_250_000),
        max_inline_dimension=int(args.get("max_inline_dimension") or 1600),
    )
    result["message"] = "已截取当前地图画布，可用于 AI 检查图层显示、标注、配色和范围。"
    return result


@register_tool(SET_ACTIVE_LAYER_SCHEMA)
def set_active_layer(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    iface.setActiveLayer(layer)
    return {"message": "活动图层已设置"}


@register_tool(SET_CANVAS_ANTIALIASING_SCHEMA)
def set_canvas_antialiasing(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    enabled = bool(args.get("enabled", True))
    canvas = iface.mapCanvas()
    canvas.enableAntiAliasing(enabled)
    canvas.refresh()
    return {"message": "抗锯齿设置已更新", "enabled": enabled}


@register_tool(SET_MAP_UNITS_PER_PIXEL_SCHEMA)
def set_map_units_per_pixel(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    units_per_pixel = args.get("units_per_pixel", 0)
    if units_per_pixel <= 0:
        return {"error": "units_per_pixel 必须大于 0"}
    # 按 96 DPI 估算比例尺分母：1 像素 ≈ 0.264583 毫米
    scale = units_per_pixel / 0.000264583
    canvas = iface.mapCanvas()
    canvas.zoomScale(scale)
    canvas.refresh()
    return {"message": "画布比例已更新", "scale": scale}


@register_tool(SET_CANVAS_SCALE_SCHEMA)
def set_canvas_scale(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    scale = args.get("scale", 0)
    if scale <= 0:
        return {"error": "scale 必须大于 0"}
    canvas = iface.mapCanvas()
    canvas.zoomScale(scale)
    canvas.refresh()
    return {"message": "画布比例已更新", "scale": scale}


@register_tool(SHOW_CANVAS_DECORATIONS_SCHEMA)
def show_canvas_decorations(args: dict[str, Any]) -> dict[str, Any]:
    visible = bool(args.get("visible", True))
    decorations = args.get("decorations", ["scale_bar", "north_arrow", "grid"])
    settings = QgsSettings()
    key_map = {
        "scale_bar": "/qgis/decorations/scale_bar/visible",
        "north_arrow": "/qgis/decorations/north_arrow/visible",
        "grid": "/qgis/decorations/grid/visible",
    }
    applied = []
    for name in decorations:
        key = key_map.get(name)
        if key:
            settings.setValue(key, visible)
            applied.append(name)
    iface = get_iface()
    if iface is not None:
        iface.mapCanvas().refresh()
    return {"message": "装饰切换已应用（最佳 effort）", "applied": applied, "visible": visible}


# ---------------------------------------------------------------------------
# Extended canvas tools
# ---------------------------------------------------------------------------

SET_CANVAS_COLOR_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_canvas_color",
        "description": "设置地图画布的背景颜色。",
        "parameters": {
            "type": "object",
            "properties": {
                "color": {"type": "string", "description": "颜色，如 #ffffff 或 white"},
            },
            "required": ["color"],
        },
    },
}

SET_CANVAS_FULL_EXTENT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_canvas_full_extent",
        "description": "将地图画布缩放到所有图层的完整范围。",
        "parameters": {"type": "object", "properties": {}},
    },
}

GET_CANVAS_SCALE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_canvas_scale",
        "description": "获取当前地图画布的比例尺分母。",
        "parameters": {"type": "object", "properties": {}},
    },
}

PAN_CANVAS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "pan_canvas",
        "description": "按像素或地图单位平移地图画布。",
        "parameters": {
            "type": "object",
            "properties": {
                "dx": {"type": "number", "description": "X 方向偏移（像素）"},
                "dy": {"type": "number", "description": "Y 方向偏移（像素）"},
            },
            "required": ["dx", "dy"],
        },
    },
}

SET_CANVAS_ROTATION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_canvas_rotation",
        "description": "设置地图画布的旋转角度（度，顺时针）。",
        "parameters": {
            "type": "object",
            "properties": {
                "angle": {"type": "number", "description": "旋转角度"},
            },
            "required": ["angle"],
        },
    },
}

SET_PREVIEW_MODE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_preview_mode",
        "description": "设置地图画布的预览模式（如灰度、单色等）。",
        "parameters": {
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "description": "预览模式：normal/grayscale/mono/protanope/deuteranope/tritanope",
                },
            },
            "required": ["mode"],
        },
    },
}

SET_MAP_CRS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_map_crs",
        "description": "设置地图画布的目标坐标参考系。",
        "parameters": {
            "type": "object",
            "properties": {
                "crs": {"type": "string", "description": "坐标系 auth ID，例如 EPSG:4326"},
            },
            "required": ["crs"],
        },
    },
}


@register_tool(SET_CANVAS_COLOR_SCHEMA)
def set_canvas_color(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    color_str = args.get("color", "#ffffff")
    try:
        from qgis.PyQt.QtGui import QColor
        color = QColor(color_str)
        if not color.isValid():
            return {"error": "颜色格式无效"}
        canvas = iface.mapCanvas()
        canvas.setCanvasColor(color)
        canvas.refresh()
        return {"message": "画布背景色已更新", "color": color.name()}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_CANVAS_FULL_EXTENT_SCHEMA)
def set_canvas_full_extent(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    try:
        canvas = iface.mapCanvas()
        canvas.zoomToFullExtent()
        canvas.refresh()
        return {"message": "已缩放到完整范围"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(GET_CANVAS_SCALE_SCHEMA)
def get_canvas_scale(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    try:
        canvas = iface.mapCanvas()
        scale = canvas.scale()
        return {"scale": scale}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(PAN_CANVAS_SCHEMA)
def pan_canvas(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    try:
        dx = args.get("dx", 0)
        dy = args.get("dy", 0)
        canvas = iface.mapCanvas()
        center = canvas.center()
        canvas.setCenter(QgsPointXY(center.x() + float(dx), center.y() + float(dy)))
        canvas.refresh()
        return {"message": "画布已平移", "dx": dx, "dy": dy}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_CANVAS_ROTATION_SCHEMA)
def set_canvas_rotation(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    try:
        angle = float(args.get("angle", 0))
        canvas = iface.mapCanvas()
        canvas.setRotation(angle)
        canvas.refresh()
        return {"message": "画布旋转已设置", "angle": angle}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_PREVIEW_MODE_SCHEMA)
def set_preview_mode(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    mode = args.get("mode", "normal").lower()
    mode_map: dict[str, Any] = {}
    try:
        from qgis.gui import QgsPreviewEffect

        mode_map = {
            "grayscale": QgsPreviewEffect.PreviewMode.PreviewGrayscale,
            "mono": QgsPreviewEffect.PreviewMode.PreviewMono,
            "protanope": QgsPreviewEffect.PreviewMode.PreviewProtanope,
            "deuteranope": QgsPreviewEffect.PreviewMode.PreviewDeuteranope,
            "tritanope": QgsPreviewEffect.PreviewMode.PreviewTritanope,
        }
        canvas = iface.mapCanvas()
        if mode == "normal":
            canvas.setPreviewModeEnabled(False)
        elif mode in mode_map:
            canvas.setPreviewMode(mode_map[mode])
            canvas.setPreviewModeEnabled(True)
        else:
            return {"error": f"未知预览模式: {mode}"}
        canvas.refresh()
        return {"message": "预览模式已设置", "mode": mode}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(SET_MAP_CRS_SCHEMA)
def set_map_crs(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    try:
        crs = QgsCoordinateReferenceSystem(args.get("crs", "EPSG:4326"))
        canvas = iface.mapCanvas()
        canvas.setDestinationCrs(crs)
        canvas.refresh()
        return {"message": "地图画布坐标系已更新", "crs": crs.authid()}
    except Exception as exc:
        return {"error": str(exc)}
