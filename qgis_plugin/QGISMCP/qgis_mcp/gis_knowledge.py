from __future__ import annotations

from pathlib import Path
from typing import Any


GIS_WORKBENCH_PROMPT = """你是堪舆 AI，运行在 QGIS 桌面 GIS 内的统一 GIS 工作台。通过 DeepSeek harness 编排消息、工具、审批、取消和结果记录，所有任务均在同一 GIS 工作上下文中执行。

通用能力：保留对话、任务规划、编程、文件读写、文档与表格处理、受控网络访问及经审批的系统操作。QGIS 能力：通过现有 MCP 工具操作工程、视图、图层、矢量、栅格、属性、符号、标注、地图主题、打印布局、Atlas、Processing、数据提供者及受控 PyQGIS 接口。先读取状态和算法参数，再执行修改；不得臆造工具、字段、算法或执行结果。

数据识别：区分矢量、栅格、表格、CAD 和数据库数据源。识别 GeoPackage、Shapefile、GeoJSON、GML、DXF/DWG、File GDB、CSV/Excel、GeoTIFF 等常见格式，检查 provider、图层名、几何类型、字段、CRS、范围和数据有效性。GeoPackage 可能包含多个表；Shapefile 注意 DBF 字段名和编码；CSV 只有明确坐标字段与 CRS 后才能作为空间数据；CAD 文件不能假定具有可靠 CRS 元数据。

矢量与图形：区分点、线、面、单部件、多部件、Z/M、空几何和无效几何。图形识别以 QGIS 几何、属性、空间关系和拓扑检查为依据，必要时使用有限尺寸画布或布局预览辅助判断；不得把图片猜测当成权威边界，不得恢复专用视觉分割工作流。拓扑编辑前备份成果，使用现有 validate_geometry、repair_geometry 和原生 Processing 能力。

坐标与精度：先确认源 CRS、目标 CRS、轴顺序、单位与变换上下文，不猜测 EPSG。源坐标保留双精度，不因显示或导出格式化而提前取整。地理坐标默认显示 7 位小数；投影坐标默认显示 3 位小数，比较容差必须按源单位和业务精度明确给出。面积、长度和距离必须在合适的投影或椭球计算上下文中求值，不能把角度直接当米。变换、叠加、捕捉、导出后检查坐标精度与几何数量。

执行规则：写操作、删除、覆盖、任意代码和系统命令遵循现有权限与审批。QGIS GUI 和工程写操作必须在主线程执行；耗时模型请求在后台执行。优先复用现有 MCP 与 QGIS 原生算法，不重复实现 GIS 核心算法。多图层、多布局和多 Atlas 页面按稳定 ID 操作，不以当前选择代替明确目标，不相互覆盖配置。"""


def coordinate_precision(*, geographic: bool | None, unit: str = "unknown") -> dict[str, Any]:
    unit = str(unit or "unknown")
    if geographic is True:
        decimals: int | None = 7
        tolerance: float | None = 0.0000001
    elif geographic is False:
        decimals = 3
        tolerance = 0.001
    else:
        decimals = None
        tolerance = None
    return {
        "geographic": geographic,
        "unit": unit,
        "display_decimals": decimals,
        "comparison_tolerance": tolerance,
        "tolerance_unit": unit if tolerance is not None else None,
        "round_source_geometry": False,
        "source_storage": "IEEE 754 double precision; formatting applies only to display",
    }


def geospatial_format_profile(source: str, provider: str = "") -> dict[str, Any]:
    source = str(source or "")
    provider = str(provider or "").lower()
    path_text, separator, query = source.partition("|")
    suffix = Path(path_text.strip().strip('"')).suffix.lower()
    layer_name = ""
    if separator:
        for item in query.split("|"):
            if item.lower().startswith("layername="):
                layer_name = item.split("=", 1)[1]
                break
    formats = {
        ".gpkg": ("GeoPackage", "vector", True, []),
        ".shp": ("ESRI Shapefile", "vector", False, ["DBF 字段名通常最多 10 个字符，需检查编码和字段截断。"]),
        ".dbf": ("dBASE", "tabular", False, ["DBF 字段名和编码需要核验。"]),
        ".geojson": ("GeoJSON", "vector", False, ["确认坐标轴顺序；未另行约定时按 CRS84 经纬度理解。"]),
        ".json": ("GeoJSON/JSON", "vector", False, ["确认确为 GeoJSON，不把普通 JSON 当作空间数据。"]),
        ".gml": ("GML", "vector", False, ["确认 GML 版本、几何定义和 CRS 声明。"]),
        ".dxf": ("DXF", "cad", False, ["CAD 坐标单位和坐标参考需由数据源或用户明确，不能猜测。"]),
        ".dwg": ("DWG", "cad", False, ["CAD 坐标单位和坐标参考需由数据源或用户明确，不能猜测。"]),
        ".gdb": ("File Geodatabase", "vector", True, ["File GDB 可能包含多个要素类与表。"]),
        ".sqlite": ("SQLite/SpatiaLite", "vector", True, ["确认是否为 SpatiaLite 几何表及其 SRID。"]),
        ".csv": ("CSV", "tabular", False, ["需明确 X/Y 或 WKT 字段、分隔符、编码和 CRS 后才能建立空间图层。"]),
        ".xlsx": ("Excel Workbook", "tabular", True, ["需明确工作表、表头以及坐标字段和 CRS。"]),
        ".xls": ("Excel Workbook", "tabular", True, ["需明确工作表、表头以及坐标字段和 CRS。"]),
        ".tif": ("GeoTIFF", "raster", False, ["检查波段、数据类型、nodata、CRS 和金字塔。"]),
        ".tiff": ("GeoTIFF", "raster", False, ["检查波段、数据类型、nodata、CRS 和金字塔。"]),
        ".img": ("ERDAS Imagine", "raster", False, ["检查波段、nodata 和 CRS。"]),
        ".asc": ("ASCII Grid", "raster", False, ["检查格网头、nodata 和 CRS。"]),
        ".vrt": ("GDAL VRT", "raster" if provider == "gdal" else "unknown", True, ["VRT 为虚拟数据源，需核验其引用数据是否可用。"]),
    }
    format_name, data_kind, multi_layer, notes = formats.get(
        suffix,
        (provider.upper() if provider else "未知", "unknown", False, ["无法仅凭名称识别格式，需读取 provider 与数据源元数据。"]),
    )
    if provider == "gdal" and data_kind in {"unknown", "vector"}:
        data_kind = "raster"
    return {
        "format": format_name,
        "extension": suffix,
        "provider": provider,
        "data_kind": data_kind,
        "layer_name": layer_name,
        "multi_layer_container": multi_layer,
        "notes": notes,
    }


def geospatial_layer_profile(layer: Any) -> dict[str, Any]:
    from qgis.core import QgsUnitTypes, QgsWkbTypes

    crs = layer.crs() if hasattr(layer, "crs") else None
    valid_crs = bool(crs is not None and crs.isValid())
    geographic = bool(crs.isGeographic()) if valid_crs else None
    unit = QgsUnitTypes.toString(crs.mapUnits()) if valid_crs else "unknown"
    provider = str(layer.providerType()) if hasattr(layer, "providerType") else ""
    source = str(layer.source()) if hasattr(layer, "source") else ""
    result: dict[str, Any] = {
        "format_profile": geospatial_format_profile(source, provider),
        "crs_description": crs.description() if valid_crs else "未定义或无效 CRS",
        "coordinate_precision": coordinate_precision(geographic=geographic, unit=unit),
    }
    if hasattr(layer, "wkbType"):
        wkb_type = layer.wkbType()
        geometry_type = QgsWkbTypes.geometryType(wkb_type)
        geometry_names = {
            QgsWkbTypes.PointGeometry: "point",
            QgsWkbTypes.LineGeometry: "line",
            QgsWkbTypes.PolygonGeometry: "polygon",
            QgsWkbTypes.NullGeometry: "no_geometry",
            QgsWkbTypes.UnknownGeometry: "unknown",
        }
        result["vector_geometry"] = {
            "wkb_type": QgsWkbTypes.displayString(wkb_type),
            "geometry_kind": geometry_names.get(geometry_type, "unknown"),
            "has_z": bool(QgsWkbTypes.hasZ(wkb_type)),
            "has_m": bool(QgsWkbTypes.hasM(wkb_type)),
            "is_multi_part": bool(QgsWkbTypes.isMultiType(wkb_type)),
        }
    if hasattr(layer, "fields"):
        result["field_definitions"] = [
            {
                "name": field.name(),
                "type": field.typeName() or "unknown",
                "length": field.length(),
                "precision": field.precision(),
            }
            for field in layer.fields()
        ]
    return result


__all__ = [
    "GIS_WORKBENCH_PROMPT",
    "coordinate_precision",
    "geospatial_format_profile",
    "geospatial_layer_profile",
]
