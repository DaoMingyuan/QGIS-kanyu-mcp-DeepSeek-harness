from __future__ import annotations

from pathlib import Path
from typing import Any

# 权限级别：数字越大权限越高
LEVEL_READ = 1
LEVEL_WRITE = 2
LEVEL_FULL = 3

LEVEL_LABELS = {
    LEVEL_READ: "只读",
    LEVEL_WRITE: "可写/分析",
    LEVEL_FULL: "完全控制",
}

# 每个工具所需的最小权限级别
TOOL_PERMISSIONS: dict[str, int] = {
    # 只读
    "list_layers": LEVEL_READ,
    "describe_layer": LEVEL_READ,
    "get_project_info": LEVEL_READ,
    "get_layer_statistics": LEVEL_READ,
    "list_layouts": LEVEL_READ,
    "list_layout_items": LEVEL_READ,
    "get_layout_item_properties": LEVEL_READ,
    "zoom_to_layer": LEVEL_READ,
    "get_selected_features": LEVEL_READ,
    "fetch_url": LEVEL_READ,
    "web_search": LEVEL_READ,
    "read_file": LEVEL_READ,
    "list_directory": LEVEL_READ,
    "get_system_info": LEVEL_READ,
    "get_current_time": LEVEL_READ,
    "read_word_document": LEVEL_READ,
    "read_excel_workbook": LEVEL_READ,
    "get_project_crs": LEVEL_READ,
    "get_project_title": LEVEL_READ,
    "get_project_abstract": LEVEL_READ,
    "list_project_bookmarks": LEVEL_READ,
    "list_project_variables": LEVEL_READ,
    "get_layer_subset_string": LEVEL_READ,
    "count_features": LEVEL_READ,
    "copy_selected_features": LEVEL_READ,
    "list_fields": LEVEL_READ,
    "list_unique_values": LEVEL_READ,
    "field_statistics": LEVEL_READ,
    "batch_field_statistics": LEVEL_WRITE,
    "list_layer_tree": LEVEL_READ,
    "get_layer_style_xml": LEVEL_READ,
    "list_color_ramps": LEVEL_READ,
    "get_canvas_extent": LEVEL_READ,
    "capture_map_canvas_for_ai": LEVEL_READ,
    "export_layout_preview_for_ai": LEVEL_READ,
    "list_processing_providers": LEVEL_READ,
    "list_processing_algorithms": LEVEL_READ,
    "get_algorithm_help": LEVEL_READ,
    "describe_processing_algorithm": LEVEL_READ,
    "list_processing_models": LEVEL_READ,
    "list_pyqgis_methods": LEVEL_READ,
    "list_qgis_interface_references": LEVEL_READ,
    "get_qgis_interface_reference": LEVEL_READ,
    "get_qgis_python_toolbox_guidelines": LEVEL_READ,
    "validate_qgis_python_toolbox": LEVEL_READ,
    "list_qgis_python_toolboxes": LEVEL_READ,
    "get_qgis_python_toolbox_script": LEVEL_READ,
    "list_rasters": LEVEL_READ,
    "describe_raster": LEVEL_READ,
    "list_data_providers": LEVEL_READ,
    "get_layer_data_source_info": LEVEL_READ,
    "geometry_to_wkt": LEVEL_READ,
    "validate_geometry": LEVEL_READ,
    "list_map_themes": LEVEL_READ,
    "get_map_theme_details": LEVEL_READ,
    "get_qgis_setting": LEVEL_READ,
    # 可写/分析
    "run_processing_algorithm": LEVEL_WRITE,
    "load_processing_model": LEVEL_WRITE,
    "run_processing_model": LEVEL_WRITE,
    "create_processing_model": LEVEL_WRITE,
    "export_processing_model": LEVEL_WRITE,
    "batch_process": LEVEL_WRITE,
    "execute_expression": LEVEL_WRITE,
    "create_memory_layer": LEVEL_WRITE,
    "add_layout": LEVEL_WRITE,
    "add_map_to_layout": LEVEL_WRITE,
    "add_legend_to_layout": LEVEL_WRITE,
    "add_scalebar_to_layout": LEVEL_WRITE,
    "export_layout": LEVEL_WRITE,
    "remove_layout_item": LEVEL_WRITE,
    "set_layout_item_position": LEVEL_WRITE,
    "set_layout_item_size": LEVEL_WRITE,
    "set_map_item_extent": LEVEL_WRITE,
    "add_label_to_layout": LEVEL_WRITE,
    "add_north_arrow_to_layout": LEVEL_WRITE,
    "set_layout_page_size": LEVEL_WRITE,
    "duplicate_layout": LEVEL_WRITE,
    "rename_layout": LEVEL_WRITE,
    "set_layer_visibility": LEVEL_WRITE,
    "select_features_by_expression": LEVEL_WRITE,
    "update_feature_attributes": LEVEL_WRITE,
    "add_field_to_layer": LEVEL_WRITE,
    "remove_layer": LEVEL_WRITE,
    "set_project_crs": LEVEL_WRITE,
    "save_project": LEVEL_WRITE,
    "download_file": LEVEL_WRITE,
    "edit_file": LEVEL_WRITE,
    "write_excel_file": LEVEL_WRITE,
    "set_project_title": LEVEL_WRITE,
    "set_project_abstract": LEVEL_WRITE,
    "add_project_bookmark": LEVEL_WRITE,
    "remove_project_bookmark": LEVEL_WRITE,
    "set_project_variable": LEVEL_WRITE,
    "duplicate_layer": LEVEL_WRITE,
    "rename_layer": LEVEL_WRITE,
    "set_layer_crs": LEVEL_WRITE,
    "save_layer_as": LEVEL_WRITE,
    "set_layer_subset_string": LEVEL_WRITE,
    "clear_selection": LEVEL_WRITE,
    "invert_selection": LEVEL_WRITE,
    "delete_selected_features": LEVEL_WRITE,
    "calculate_field": LEVEL_WRITE,
    "delete_field": LEVEL_WRITE,
    "create_feature": LEVEL_WRITE,
    "delete_features_by_expression": LEVEL_WRITE,
    "buffer_features": LEVEL_WRITE,
    "translate_features": LEVEL_WRITE,
    "centroid_layer": LEVEL_WRITE,
    "simplify_geometry": LEVEL_WRITE,
    "densify_geometry": LEVEL_WRITE,
    "convex_hull_features": LEVEL_WRITE,
    "dissolve_features": LEVEL_WRITE,
    "intersect_features": LEVEL_WRITE,
    "union_features": LEVEL_WRITE,
    "difference_features": LEVEL_WRITE,
    "wkt_to_geometry": LEVEL_WRITE,
    "repair_geometry": LEVEL_WRITE,
    "set_layer_opacity": LEVEL_WRITE,
    "set_single_symbol_color": LEVEL_WRITE,
    "apply_categorized_renderer": LEVEL_WRITE,
    "apply_graduated_renderer": LEVEL_WRITE,
    "set_layer_style_xml": LEVEL_WRITE,
    "set_layer_labels": LEVEL_WRITE,
    "apply_rule_based_renderer": LEVEL_WRITE,
    "apply_heatmap_renderer": LEVEL_WRITE,
    "set_symbol_size_field": LEVEL_WRITE,
    "set_symbol_rotation_field": LEVEL_WRITE,
    "copy_layer_style": LEVEL_WRITE,
    "save_layer_style_to_file": LEVEL_WRITE,
    "load_layer_style_from_file": LEVEL_WRITE,
    "set_label_properties": LEVEL_WRITE,
    "set_label_scale_visibility": LEVEL_WRITE,
    "remove_labels": LEVEL_WRITE,
    "set_canvas_extent": LEVEL_WRITE,
    "refresh_canvas": LEVEL_WRITE,
    "take_map_screenshot": LEVEL_WRITE,
    "set_active_layer": LEVEL_WRITE,
    "set_canvas_antialiasing": LEVEL_WRITE,
    "set_map_units_per_pixel": LEVEL_WRITE,
    "set_canvas_scale": LEVEL_WRITE,
    "show_canvas_decorations": LEVEL_WRITE,
    "create_map_theme": LEVEL_WRITE,
    "apply_map_theme": LEVEL_WRITE,
    "remove_map_theme": LEVEL_WRITE,
    "set_qgis_setting": LEVEL_WRITE,
    "post_message_bar": LEVEL_WRITE,
    "log_message": LEVEL_WRITE,
    "remove_layout": LEVEL_WRITE,
    "add_layout_page": LEVEL_WRITE,
    "set_layout_item_property": LEVEL_WRITE,
    "export_layout_to_svg": LEVEL_WRITE,
    "add_layout_label": LEVEL_WRITE,
    "add_layout_shape": LEVEL_WRITE,
    "add_layout_arrow": LEVEL_WRITE,
    "add_layout_html": LEVEL_WRITE,
    "add_layout_table": LEVEL_WRITE,
    "update_atlas_settings": LEVEL_WRITE,
    "export_atlas": LEVEL_WRITE,
    "move_layout_item": LEVEL_WRITE,
    "add_layer_group": LEVEL_WRITE,
    "remove_layer_group": LEVEL_WRITE,
    "rename_layer_group": LEVEL_WRITE,
    "move_layer_to_group": LEVEL_WRITE,
    "set_group_visibility": LEVEL_WRITE,
    "set_group_expanded": LEVEL_WRITE,
    "add_raster_layer": LEVEL_WRITE,
    "get_raster_band_statistics": LEVEL_WRITE,
    "sample_raster_value": LEVEL_WRITE,
    "export_raster_layer": LEVEL_WRITE,
    "set_raster_style": LEVEL_WRITE,
    "create_postgis_connection_uri": LEVEL_WRITE,
    "add_vector_layer_from_uri": LEVEL_WRITE,
    "add_raster_layer_from_uri": LEVEL_WRITE,
    "refresh_layer_data_source": LEVEL_WRITE,
    # layer_tree extensions
    "set_layer_tree_node_order": LEVEL_WRITE,
    "clone_layer_group": LEVEL_WRITE,
    "set_layer_tree_node_custom_property": LEVEL_WRITE,
    "get_layer_tree_node_custom_property": LEVEL_READ,
    # rasters extensions
    "reclassify_raster": LEVEL_WRITE,
    "raster_calculator": LEVEL_WRITE,
    "build_raster_pyramid": LEVEL_WRITE,
    "get_raster_histogram": LEVEL_READ,
    "set_raster_transparency": LEVEL_WRITE,
    "set_raster_contrast_enhancement": LEVEL_WRITE,
    # data_sources extensions
    "list_database_schemas": LEVEL_READ,
    "list_database_tables": LEVEL_READ,
    "execute_sql_query": LEVEL_WRITE,
    "create_virtual_layer": LEVEL_WRITE,
    # features extensions
    "extract_vertices": LEVEL_WRITE,
    "multipart_to_singleparts": LEVEL_WRITE,
    "singlepart_to_multipart": LEVEL_WRITE,
    "offset_curve": LEVEL_WRITE,
    "rotate_features": LEVEL_WRITE,
    "scale_features": LEVEL_WRITE,
    "merge_selected_features": LEVEL_WRITE,
    "split_features_by_line": LEVEL_WRITE,
    # symbology extensions
    "set_layer_blend_mode": LEVEL_WRITE,
    "set_feature_blend_mode": LEVEL_WRITE,
    "apply_point_cluster_renderer": LEVEL_WRITE,
    "apply_inverted_renderer": LEVEL_WRITE,
    "set_geometry_generator": LEVEL_WRITE,
    "set_legend_settings": LEVEL_WRITE,
    # map_themes extensions
    "rename_map_theme": LEVEL_WRITE,
    "duplicate_map_theme": LEVEL_WRITE,
    "set_map_theme_layer_visibility": LEVEL_WRITE,
    # settings extensions
    "clear_qgis_setting": LEVEL_WRITE,
    "get_qgis_version": LEVEL_READ,
    "show_message_log": LEVEL_READ,
    "set_snapping_options": LEVEL_WRITE,
    # canvas extensions
    "set_canvas_color": LEVEL_WRITE,
    "set_canvas_full_extent": LEVEL_WRITE,
    "get_canvas_scale": LEVEL_READ,
    "pan_canvas": LEVEL_WRITE,
    "set_canvas_rotation": LEVEL_WRITE,
    "set_preview_mode": LEVEL_WRITE,
    "set_map_crs": LEVEL_WRITE,
    # layouts extensions
    "set_layout_item_rotation": LEVEL_WRITE,
    "set_layout_item_opacity": LEVEL_WRITE,
    "add_layout_grid": LEVEL_WRITE,
    "set_layout_map_scale": LEVEL_WRITE,
    "set_layout_map_layers": LEVEL_WRITE,
    "refresh_layout": LEVEL_WRITE,
    "get_layout_page_info": LEVEL_READ,
    # processing extensions
    "get_processing_history": LEVEL_READ,
    "validate_processing_parameters": LEVEL_READ,
    "cancel_processing_task": LEVEL_WRITE,
    "create_qgis_python_toolbox": LEVEL_WRITE,
    # 完全控制
    "execute_python_code": LEVEL_FULL,
    "run_shell_command": LEVEL_FULL,
    "run_pyqgis_api": LEVEL_FULL,
}

# 需要二次确认的工具（完全控制权限会自动跳过）
CONFIRM_REQUIRED_TOOLS = {
    "execute_python_code",
    "run_shell_command",
    "run_processing_algorithm",
    "load_processing_model",
    "run_processing_model",
    "create_processing_model",
    "export_processing_model",
    "batch_process",
    "read_file",
    "list_directory",
    "download_file",
    "edit_file",
    "write_excel_file",
    "remove_layer",
    "update_feature_attributes",
    "remove_layout_item",
    "save_layer_as",
    "delete_selected_features",
    "delete_field",
    "delete_features_by_expression",
    "buffer_features",
    "translate_features",
    "create_feature",
    "simplify_geometry",
    "densify_geometry",
    "repair_geometry",
    "intersect_features",
    "difference_features",
    "union_features",
    "dissolve_features",
    "convex_hull_features",
    "wkt_to_geometry",
    "calculate_field",
    "set_layer_subset_string",
    "set_layer_crs",
    "rename_layer",
    "remove_project_bookmark",
    "remove_layout",
    "set_layout_item_property",
    "export_layout_to_svg",
    "add_layout_label",
    "add_layout_shape",
    "add_layout_arrow",
    "add_layout_html",
    "add_layout_table",
    "update_atlas_settings",
    "export_atlas",
    "move_layout_item",
    "take_map_screenshot",
    "set_canvas_scale",
    "show_canvas_decorations",
    "create_map_theme",
    "apply_map_theme",
    "remove_map_theme",
    "set_qgis_setting",
    "post_message_bar",
    "set_layer_style_xml",
    "apply_rule_based_renderer",
    "apply_heatmap_renderer",
    "copy_layer_style",
    "save_layer_style_to_file",
    "load_layer_style_from_file",
    "set_label_properties",
    "remove_labels",
    "set_symbol_size_field",
    "set_symbol_rotation_field",
    "remove_layer_group",
    "move_layer_to_group",
    "export_raster_layer",
    "refresh_layer_data_source",
    "add_raster_layer",
    "add_raster_layer_from_uri",
    "add_vector_layer_from_uri",
    "create_qgis_python_toolbox",
}

# 成果保护工具：在非免审模式下需要用户确认。
# 这类工具会删除、移除、清空或可执行任意代码，误调用时最容易导致成果丢失。
RESULT_PROTECTED_TOOLS = {
    "execute_python_code",
    "run_shell_command",
    "run_pyqgis_api",
    "remove_layer",
    "remove_layout_item",
    "remove_project_bookmark",
    "remove_layout",
    "remove_map_theme",
    "remove_labels",
    "remove_layer_group",
    "delete_selected_features",
    "delete_features_by_expression",
    "delete_field",
    "clear_qgis_setting",
    "edit_file",
}

OVERWRITE_RISK_TOOLS = {
    "download_file",
    "write_excel_file",
    "save_layer_as",
    "export_processing_model",
    "capture_map_canvas_for_ai",
    "export_layout",
    "export_layout_preview_for_ai",
    "export_layout_to_svg",
    "export_atlas",
    "export_raster_layer",
    "create_qgis_python_toolbox",
}

LOSSY_ARGUMENT_KEYS = {
    "overwrite",
    "force",
    "replace",
    "delete",
    "remove",
    "drop",
    "clear",
    "truncate",
    "purge",
}

OUTPUT_PATH_KEYS = {
    "path",
    "file",
    "filename",
    "output",
    "output_path",
    "destination",
    "target",
}

DESTRUCTIVE_PROCESSING_TOKENS = (
    "delete",
    "remove",
    "drop",
    "truncate",
    "clear",
    "overwrite",
    "replace",
)


def level_label(level: int) -> str:
    return LEVEL_LABELS.get(level, "未知")


def can_execute(tool_name: str, current_level: int) -> bool:
    """判断当前权限是否允许执行指定工具。"""
    required = TOOL_PERMISSIONS.get(tool_name, LEVEL_FULL)
    return current_level >= required


def requires_confirmation(tool_name: str, current_level: int) -> bool:
    """判断工具执行前是否需要弹窗确认。

    完全控制权限（LEVEL_FULL）下不需要二次确认；成果保护在非免审模式中
    由审批策略处理，在完全控制 + 不用审批时只作为提示词约束。
    """
    if current_level >= LEVEL_FULL:
        return False
    if is_result_protected_tool(tool_name):
        return True
    return tool_name in CONFIRM_REQUIRED_TOOLS


def _truthy_lossy_value(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    text = str(value or "").strip().lower()
    return text not in {"", "false", "0", "no", "none", "null", "off"}


def _walk_arguments(value: Any, key_path: str = "") -> list[tuple[str, Any]]:
    items: list[tuple[str, Any]] = []
    if isinstance(value, dict):
        for key, child in value.items():
            child_key = f"{key_path}.{key}" if key_path else str(key)
            items.extend(_walk_arguments(child, child_key))
    elif isinstance(value, list):
        for index, child in enumerate(value[:50]):
            child_key = f"{key_path}[{index}]"
            items.extend(_walk_arguments(child, child_key))
    else:
        items.append((key_path, value))
    return items


def _arguments_have_lossy_intent(arguments: dict[str, Any] | None) -> bool:
    if not isinstance(arguments, dict):
        return False
    for key_path, value in _walk_arguments(arguments):
        key = key_path.rsplit(".", 1)[-1].split("[", 1)[0].lower()
        if any(token in key for token in LOSSY_ARGUMENT_KEYS) and _truthy_lossy_value(value):
            return True
    return False


def _processing_algorithm_is_destructive(arguments: dict[str, Any] | None) -> bool:
    if not isinstance(arguments, dict):
        return False
    algorithm = str(arguments.get("algorithm") or arguments.get("algorithm_id") or "").lower()
    return any(token in algorithm for token in DESTRUCTIVE_PROCESSING_TOKENS)


def _targets_existing_path(arguments: dict[str, Any] | None) -> bool:
    if not isinstance(arguments, dict):
        return False
    for key_path, value in _walk_arguments(arguments):
        key = key_path.rsplit(".", 1)[-1].split("[", 1)[0].lower()
        if key not in OUTPUT_PATH_KEYS or not isinstance(value, str) or not value.strip():
            continue
        text = value.strip()
        if text.lower().startswith(("memory:", "temporary_output", "temp:")):
            continue
        try:
            if Path(text).expanduser().exists():
                return True
        except Exception:
            continue
    return False


def is_result_protected_tool(tool_name: str, arguments: dict[str, Any] | None = None) -> bool:
    """Return True when a tool may delete, clear, remove or overwrite user results."""
    if tool_name in RESULT_PROTECTED_TOOLS:
        return True
    if tool_name in {"run_processing_algorithm", "batch_process"}:
        return _processing_algorithm_is_destructive(arguments) or _arguments_have_lossy_intent(arguments)
    if tool_name == "run_processing_model":
        return _arguments_have_lossy_intent(arguments)
    if tool_name in OVERWRITE_RISK_TOOLS:
        return _arguments_have_lossy_intent(arguments) or _targets_existing_path(arguments)
    return _arguments_have_lossy_intent(arguments)


def check_tool(tool_name: str, current_level: int) -> dict[str, Any]:
    """返回工具权限检查结果。"""
    allowed = can_execute(tool_name, current_level)
    required = TOOL_PERMISSIONS.get(tool_name, LEVEL_FULL)
    return {
        "allowed": allowed,
        "required": required,
        "required_label": level_label(required),
        "current": current_level,
        "current_label": level_label(current_level),
    }
