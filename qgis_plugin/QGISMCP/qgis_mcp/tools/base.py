from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal
from typing import Any, Callable

from qgis.core import (
    QgsAbstractGeometry,
    QgsCoordinateReferenceSystem,
    QgsFeature,
    QgsField,
    QgsGeometry,
    QgsLayout,
    QgsLayoutItem,
    QgsMapLayer,
    QgsPoint,
    QgsPointXY,
    QgsProject,
    QgsRectangle,
)

# 在 QGIS 4.x 早期构建中，部分高级布局项类可能被移除或重命名；
# 使用动态导入避免插件加载时崩溃。
try:
    from qgis.core import QgsLayoutItemLegend
except ImportError:
    QgsLayoutItemLegend = None  # type: ignore[misc,assignment]
try:
    from qgis.core import QgsLayoutItemMap
except ImportError:
    QgsLayoutItemMap = None  # type: ignore[misc,assignment]
try:
    from qgis.core import QgsLayoutItemScaleBar
except ImportError:
    QgsLayoutItemScaleBar = None  # type: ignore[misc,assignment]


def _layer_by_name(name: str) -> Any | None:
    project = QgsProject.instance()
    for layer in project.mapLayers().values():
        if layer.name() == name:
            return layer
    return None


def _get_layers_summary() -> list[dict[str, Any]]:
    result = []
    for layer in QgsProject.instance().mapLayers().values():
        info = {
            "id": layer.id(),
            "name": layer.name(),
            "type": layer.type().name if hasattr(layer.type(), "name") else str(layer.type()),
            "crs": layer.crs().authid(),
        }
        if hasattr(layer, "featureCount"):
            info["feature_count"] = layer.featureCount()
        if hasattr(layer, "fields"):
            info["field_count"] = len(layer.fields())
        result.append(info)
    return result


def _layout_by_name(name: str) -> Any | None:
    return QgsProject.instance().layoutManager().layoutByName(name)


def _layout_item_info(item: Any) -> dict[str, Any]:
    """提取布局项的通用信息。"""
    info: dict[str, Any] = {
        "id": str(item.uuid()),
        "type": type(item).__name__,
    }
    if hasattr(item, "displayName"):
        info["name"] = item.displayName()
    try:
        rect = item.sceneBoundingRect()
        info["position"] = {"x": rect.x(), "y": rect.y()}
        info["size"] = {"width": rect.width(), "height": rect.height()}
    except Exception:
        pass
    if QgsLayoutItemMap is not None and isinstance(item, QgsLayoutItemMap):
        info["map"] = {
            "scale": item.scale(),
            "crs": item.crs().authid() if item.crs() else None,
        }
    if QgsLayoutItemLegend is not None and isinstance(item, QgsLayoutItemLegend):
        info["legend"] = {"title": item.title()}
    if QgsLayoutItemScaleBar is not None and isinstance(item, QgsLayoutItemScaleBar):
        info["scalebar"] = {
            "units": item.units() if hasattr(item, "units") else None,
            "segments": item.numberOfSegments(),
        }
    return info


def serialize_value(value: Any) -> Any:
    """将常见 QGIS/PyQt 对象转换为 JSON 可序列化的 Python 类型。"""
    if value is None:
        return None
    # 处理 MagicMock 等测试替身（必须在基本类型检查之前）
    from unittest.mock import MagicMock
    if isinstance(value, MagicMock):
        return str(value)
    if isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple, set)):
        return [serialize_value(v) for v in value]
    if isinstance(value, dict):
        return {str(k): serialize_value(v) for k, v in value.items()}
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")

    # QGIS 对象
    if isinstance(value, QgsRectangle):
        return [value.xMinimum(), value.yMinimum(), value.xMaximum(), value.yMaximum()]
    if isinstance(value, QgsCoordinateReferenceSystem):
        return {"authid": value.authid(), "description": value.description()}
    if isinstance(value, QgsFeature):
        attrs: dict[str, Any] = {}
        fields = value.fields()
        if fields:
            for field in fields:
                attrs[field.name()] = serialize_value(value.attribute(field.name()))
        return {
            "id": value.id(),
            "attributes": attrs,
            "geometry": serialize_value(value.geometry()),
        }
    if isinstance(value, QgsGeometry):
        return value.asWkt() if not value.isNull() else None
    if isinstance(value, QgsAbstractGeometry):
        return value.asWkt()
    if isinstance(value, QgsField):
        return {
            "name": value.name(),
            "type": value.typeName(),
            "length": value.length(),
            "precision": value.precision(),
        }
    if isinstance(value, QgsMapLayer):
        return {
            "id": value.id(),
            "name": value.name(),
            "type": type(value).__name__,
            "crs": value.crs().authid() if value.crs() else None,
        }
    if isinstance(value, QgsLayout):
        return {"name": value.name(), "page_count": value.pageCollection().pageCount()}
    if isinstance(value, QgsLayoutItem):
        info = {"id": str(value.uuid()), "type": type(value).__name__}
        if hasattr(value, "displayName"):
            info["name"] = value.displayName()
        return info
    if isinstance(value, (QgsPointXY, QgsPoint)):
        return {"x": value.x(), "y": value.y()}

    # 枚举值
    if hasattr(value, "name") and not isinstance(value, (str, bytes)):
        try:
            name = value.name
            if isinstance(name, (str, int, float, bool)):
                return name
            return str(name)
        except Exception:
            pass

    # 未知类型安全降级
    return str(value)


@dataclass(frozen=True)
class ToolDef:
    schema: dict[str, Any]
    handler: Callable[..., Any]
    name: str


_REGISTERED_TOOLS: list[ToolDef] = []


def register_tool(schema: dict[str, Any]) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """将结构有效且名称唯一的工具注册到全局工具列表。

    工具 schema 在模块导入阶段即校验。这样新增服务若缺少名称、输入 schema
    不完整或与现有服务重名，会直接阻止插件加载测试通过，而不会悄悄出现在
    MCP 服务列表中。
    """

    function = schema.get("function")
    if schema.get("type") != "function" or not isinstance(function, dict):
        raise ValueError("MCP 工具 schema 必须是 type=function")
    name = function.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("MCP 工具 schema 缺少有效名称")
    parameters = function.get("parameters", {"type": "object", "properties": {}})
    if not isinstance(parameters, dict) or parameters.get("type") != "object":
        raise ValueError(f"MCP 工具 {name} 的 parameters 必须是 object schema")
    properties = parameters.get("properties", {})
    required = parameters.get("required", [])
    if not isinstance(properties, dict) or not isinstance(required, list):
        raise ValueError(f"MCP 工具 {name} 的 properties/required 格式无效")
    unknown_required = [key for key in required if key not in properties]
    if unknown_required:
        raise ValueError(f"MCP 工具 {name} 的必填参数未声明: {unknown_required}")
    if any(tool.name == name for tool in _REGISTERED_TOOLS):
        raise ValueError(f"MCP 工具名称重复: {name}")

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        _REGISTERED_TOOLS.append(ToolDef(schema=schema, handler=func, name=name))
        return func

    return decorator


# 保持与原 tools.py 一致的 schema 输出顺序
_TOOL_ORDER = [
    "list_layers",
    "describe_layer",
    "get_project_info",
    "get_layer_statistics",
    "run_processing_algorithm",
    "execute_expression",
    "create_memory_layer",
    "list_layouts",
    "add_layout",
    "add_map_to_layout",
    "add_legend_to_layout",
    "add_scalebar_to_layout",
    "export_layout",
    "export_layout_preview_for_ai",
    "fetch_url",
    "web_search",
    "read_file",
    "list_directory",
    "execute_python_code",
    "run_shell_command",
    "list_layout_items",
    "remove_layout_item",
    "set_layout_item_position",
    "set_layout_item_size",
    "set_map_item_extent",
    "add_label_to_layout",
    "add_north_arrow_to_layout",
    "set_layout_page_size",
    "duplicate_layout",
    "rename_layout",
    "set_layer_visibility",
    "zoom_to_layer",
    "select_features_by_expression",
    "get_selected_features",
    "update_feature_attributes",
    "add_field_to_layer",
    "remove_layer",
    "set_project_crs",
    "save_project",
    "download_file",
    "get_system_info",
    "get_current_time",
    "edit_file",
    "read_word_document",
    "read_excel_workbook",
    "write_excel_file",
    "list_rasters",
    "describe_raster",
    "add_raster_layer",
    "get_raster_band_statistics",
    "sample_raster_value",
    "export_raster_layer",
    "set_raster_style",
    "list_data_providers",
    "create_postgis_connection_uri",
    "add_vector_layer_from_uri",
    "add_raster_layer_from_uri",
    "refresh_layer_data_source",
    "get_layer_data_source_info",
    "simplify_geometry",
    "densify_geometry",
    "convex_hull_features",
    "dissolve_features",
    "intersect_features",
    "union_features",
    "difference_features",
    "geometry_to_wkt",
    "wkt_to_geometry",
    "validate_geometry",
    "repair_geometry",
    "apply_rule_based_renderer",
    "apply_heatmap_renderer",
    "set_symbol_size_field",
    "set_symbol_rotation_field",
    "copy_layer_style",
    "save_layer_style_to_file",
    "load_layer_style_from_file",
    "list_color_ramps",
    "set_label_properties",
    "set_label_scale_visibility",
    "remove_labels",
    "list_map_themes",
    "get_map_theme_details",
    "create_map_theme",
    "apply_map_theme",
    "remove_map_theme",
    "get_qgis_setting",
    "set_qgis_setting",
    "post_message_bar",
    "log_message",
    "set_canvas_antialiasing",
    "set_map_units_per_pixel",
    "set_canvas_scale",
    "show_canvas_decorations",
    "capture_map_canvas_for_ai",
    "get_layout_item_properties",
    "add_layout_label",
    "add_layout_shape",
    "add_layout_arrow",
    "add_layout_html",
    "add_layout_table",
    "update_atlas_settings",
    "export_atlas",
    "move_layout_item",
    "list_processing_providers",
    "list_processing_algorithms",
    "get_algorithm_help",
    "list_processing_models",
    "load_processing_model",
    "run_processing_model",
    "create_processing_model",
    "export_processing_model",
    "batch_process",
    # layer_tree extensions
    "set_layer_tree_node_order",
    "clone_layer_group",
    "set_layer_tree_node_custom_property",
    "get_layer_tree_node_custom_property",
    # rasters extensions
    "reclassify_raster",
    "raster_calculator",
    "build_raster_pyramid",
    "get_raster_histogram",
    "set_raster_transparency",
    "set_raster_contrast_enhancement",
    # data_sources extensions
    "list_database_schemas",
    "list_database_tables",
    "execute_sql_query",
    "create_virtual_layer",
    # features extensions
    "extract_vertices",
    "multipart_to_singleparts",
    "singlepart_to_multipart",
    "offset_curve",
    "rotate_features",
    "scale_features",
    "merge_selected_features",
    "split_features_by_line",
    # symbology extensions
    "set_layer_blend_mode",
    "set_feature_blend_mode",
    "apply_point_cluster_renderer",
    "apply_inverted_renderer",
    "set_geometry_generator",
    "set_legend_settings",
    # map_themes extensions
    "rename_map_theme",
    "duplicate_map_theme",
    "set_map_theme_layer_visibility",
    # settings extensions
    "clear_qgis_setting",
    "get_qgis_version",
    "show_message_log",
    "set_snapping_options",
    # canvas extensions
    "set_canvas_color",
    "set_canvas_full_extent",
    "get_canvas_scale",
    "pan_canvas",
    "set_canvas_rotation",
    "set_preview_mode",
    "set_map_crs",
    # layouts extensions
    "set_layout_item_rotation",
    "set_layout_item_opacity",
    "add_layout_grid",
    "set_layout_map_scale",
    "set_layout_map_layers",
    "refresh_layout",
    "get_layout_page_info",
    # processing extensions
    "get_processing_history",
    "validate_processing_parameters",
    "cancel_processing_task",
    # legacy and supplemental project/layer tools
    "get_project_crs",
    "get_project_title",
    "set_project_title",
    "get_project_abstract",
    "set_project_abstract",
    "list_project_variables",
    "set_project_variable",
    "list_project_bookmarks",
    "add_project_bookmark",
    "remove_project_bookmark",
    "set_active_layer",
    "rename_layer",
    "duplicate_layer",
    "save_layer_as",
    "set_layer_crs",
    "set_layer_opacity",
    "get_layer_subset_string",
    "set_layer_subset_string",
    "get_layer_style_xml",
    "set_layer_style_xml",
    # legacy and supplemental layer tree tools
    "list_layer_tree",
    "add_layer_group",
    "remove_layer_group",
    "rename_layer_group",
    "move_layer_to_group",
    "set_group_visibility",
    "set_group_expanded",
    # legacy and supplemental feature/attribute tools
    "list_fields",
    "count_features",
    "create_feature",
    "delete_selected_features",
    "delete_features_by_expression",
    "copy_selected_features",
    "clear_selection",
    "invert_selection",
    "list_unique_values",
    "calculate_field",
    "delete_field",
    "field_statistics",
    "batch_field_statistics",
    "buffer_features",
    "centroid_layer",
    "translate_features",
    # legacy and supplemental symbology tools
    "set_single_symbol_color",
    "apply_categorized_renderer",
    "apply_graduated_renderer",
    "set_layer_labels",
    # legacy and supplemental canvas/layout/tools
    "get_canvas_extent",
    "set_canvas_extent",
    "refresh_canvas",
    "take_map_screenshot",
    "remove_layout",
    "add_layout_page",
    "set_layout_item_property",
    "export_layout_to_svg",
    # PyQGIS and processing helper tools
    "list_qgis_interface_references",
    "get_qgis_interface_reference",
    "list_pyqgis_methods",
    "run_pyqgis_api",
    "describe_processing_algorithm",
    "get_qgis_python_toolbox_guidelines",
    "validate_qgis_python_toolbox",
    "list_qgis_python_toolboxes",
    "get_qgis_python_toolbox_script",
    "create_qgis_python_toolbox",
]

# 当前 iface 的全局引用（ToolRegistry 初始化时设置）
_iface: Any = None


def set_iface(iface: Any) -> None:
    global _iface
    _iface = iface


def get_iface() -> Any:
    return _iface
