from __future__ import annotations

import sqlite3
from typing import Any

from qgis.PyQt.QtCore import QVariant
from qgis.core import (
    QgsAbstractDatabaseProviderConnection,
    QgsDataSourceUri,
    QgsFeature,
    QgsField,
    QgsGeometry,
    QgsProject,
    QgsProviderRegistry,
    QgsRasterLayer,
    QgsVectorLayer,
    QgsVirtualLayerDefinition,
    QgsWkbTypes,
)

from .base import _layer_by_name, register_tool


def _database_connection(connection_uri: str, provider_key: str = "postgres") -> Any:
    """通过 QGIS Provider Metadata 创建数据库连接（C++ provider API）。"""
    metadata = QgsProviderRegistry.instance().providerMetadata(provider_key)
    if metadata is None:
        raise ValueError(f"数据源 provider 不可用: {provider_key}")
    connection = metadata.createConnection(connection_uri, {})
    if connection is None or not isinstance(connection, QgsAbstractDatabaseProviderConnection):
        raise ValueError(f"provider {provider_key} 不支持数据库连接接口")
    return connection


def _quoted_identifier(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def _sqlite_value(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, float, str, bytes)):
        return value
    return str(value)


def _materialize_sql_layer(
    name: str, sql: str, source_layers: dict[str, Any]
) -> dict[str, Any]:
    """Materialize attribute SQL when the optional virtual provider is absent.

    QGIS builds can legitimately omit the virtual layer provider.  This
    fallback still offers SELECT/JOIN/filter SQL through SQLite and exposes
    source geometries as a WKT ``geometry`` column. Spatialite functions are
    intentionally not claimed in this mode.
    """
    connection = sqlite3.connect(":memory:")
    source_crs = None
    try:
        for alias, layer_ref in source_layers.items():
            layer = QgsProject.instance().mapLayer(str(layer_ref))
            if layer is None:
                layer = _layer_by_name(str(layer_ref))
            if layer is None or not isinstance(layer, QgsVectorLayer):
                return {"error": f"源矢量图层不存在: {alias} ({layer_ref})"}
            source_crs = source_crs or layer.crs()
            field_names = [field.name() for field in layer.fields()]
            if "geometry" in {field.lower() for field in field_names}:
                return {"error": f"源图层 {alias} 已有 geometry 字段，无法启用 SQL 降级模式"}
            columns = ", ".join(_quoted_identifier(field) for field in field_names)
            if columns:
                columns += ", "
            connection.execute(
                f"CREATE TABLE {_quoted_identifier(str(alias))} "
                f"({columns}{_quoted_identifier('geometry')} TEXT)"
            )
            placeholders = ",".join("?" for _ in range(len(field_names) + 1))
            rows = []
            for feature in layer.getFeatures():
                geom = feature.geometry()
                wkt = None if geom.isNull() else geom.asWkt()
                rows.append([_sqlite_value(value) for value in feature.attributes()] + [wkt])
            if rows:
                connection.executemany(
                    f"INSERT INTO {_quoted_identifier(str(alias))} VALUES ({placeholders})",
                    rows,
                )

        cursor = connection.execute(sql)
        raw_names = [str(column[0]) for column in (cursor.description or [])]
        rows = cursor.fetchall()
        if not raw_names:
            return {"error": "SQL 未返回可物化的列"}
        geometry_index = next(
            (index for index, field in enumerate(raw_names) if field.lower() in {"geometry", "geom"}),
            None,
        )
        geometry_type = "None"
        for row in rows:
            if geometry_index is not None and row[geometry_index]:
                geometry = QgsGeometry.fromWkt(str(row[geometry_index]))
                if not geometry.isNull():
                    geometry_type = QgsWkbTypes.displayString(geometry.wkbType())
                    break
        crs_part = f"?crs={source_crs.authid()}" if source_crs and source_crs.isValid() else ""
        output = QgsVectorLayer(f"{geometry_type}{crs_part}", name, "memory")
        if not output.isValid():
            return {"error": "SQL 结果图层创建失败"}

        output_indices = [index for index in range(len(raw_names)) if index != geometry_index]
        used_names: set[str] = set()
        output_names: list[str] = []
        for index in output_indices:
            base = raw_names[index] or f"field_{index + 1}"
            candidate = base
            suffix = 2
            while candidate.lower() in used_names:
                candidate = f"{base}_{suffix}"
                suffix += 1
            used_names.add(candidate.lower())
            output_names.append(candidate)
        provider = output.dataProvider()
        for field_index, name_out in zip(output_indices, output_names):
            sample = next((row[field_index] for row in rows if row[field_index] is not None), None)
            field_type = QVariant.Int if isinstance(sample, (bool, int)) else QVariant.Double if isinstance(sample, float) else QVariant.String
            provider.addAttributes([QgsField(name_out, field_type)])
        output.updateFields()
        features = []
        for row in rows:
            feature = QgsFeature(output.fields())
            feature.setAttributes([row[index] for index in output_indices])
            if geometry_index is not None and row[geometry_index]:
                feature.setGeometry(QgsGeometry.fromWkt(str(row[geometry_index])))
            features.append(feature)
        if features:
            provider.addFeatures(features)
        output.updateExtents()
        QgsProject.instance().addMapLayer(output)
        return {
            "name": name,
            "id": output.id(),
            "feature_count": output.featureCount(),
            "provider": "memory-sqlite",
            "materialized": True,
            "notice": "QGIS virtual provider 不可用，已使用 SQLite 属性 SQL 物化结果",
        }
    except sqlite3.Error as exc:
        return {"error": f"SQL 执行失败: {exc}"}
    finally:
        connection.close()


LIST_DATA_PROVIDERS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_data_providers",
        "description": "列出当前 QGIS 环境中可用的数据提供者（provider）键。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

CREATE_POSTGIS_CONNECTION_URI_SCHEMA = {
    "type": "function",
    "function": {
        "name": "create_postgis_connection_uri",
        "description": "构建 PostGIS 数据源 URI，支持 service 方式或 host/db/user/password 方式。",
        "parameters": {
            "type": "object",
            "properties": {
                "service": {"type": "string", "description": "PostgreSQL service 名称，提供时优先使用"},
                "host": {"type": "string", "description": "数据库主机"},
                "port": {"type": "integer", "description": "端口，默认 5432"},
                "dbname": {"type": "string", "description": "数据库名"},
                "user": {"type": "string", "description": "用户名"},
                "password": {"type": "string", "description": "密码"},
                "sslmode": {
                    "type": "string",
                    "description": "SSL 模式，默认 disable",
                },
            },
            "required": [],
        },
    },
}

ADD_VECTOR_LAYER_FROM_URI_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_vector_layer_from_uri",
        "description": "从数据源 URI 和提供者名称添加矢量图层到工程。",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "数据源 URI"},
                "provider": {"type": "string", "description": "提供者名称，例如 ogr、postgres、spatialite"},
                "name": {"type": "string", "description": "图层名称"},
            },
            "required": ["uri", "provider", "name"],
        },
    },
}

ADD_RASTER_LAYER_FROM_URI_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_raster_layer_from_uri",
        "description": "从数据源 URI 和提供者名称添加栅格图层到工程。",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "数据源 URI"},
                "provider": {"type": "string", "description": "提供者名称，例如 gdal、wms、postgisraster"},
                "name": {"type": "string", "description": "图层名称"},
            },
            "required": ["uri", "provider", "name"],
        },
    },
}

REFRESH_LAYER_DATA_SOURCE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "refresh_layer_data_source",
        "description": "重新加载指定图层的数据源。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}

GET_LAYER_DATA_SOURCE_INFO_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_layer_data_source_info",
        "description": "获取图层的数据源信息，包括提供者名称、数据源 URI 和子集过滤器。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
            },
            "required": ["layer_name"],
        },
    },
}


@register_tool(LIST_DATA_PROVIDERS_SCHEMA)
def list_data_providers(args: dict[str, Any]) -> list[str]:
    registry = QgsProviderRegistry.instance()
    providers = registry.providerList()
    return [str(p) for p in providers]


@register_tool(CREATE_POSTGIS_CONNECTION_URI_SCHEMA)
def create_postgis_connection_uri(args: dict[str, Any]) -> str:
    service = args.get("service", "")
    if service:
        return f"service='{service}'"

    host = args.get("host", "")
    dbname = args.get("dbname", "")
    user = args.get("user", "")
    if not host or not dbname or not user:
        return {"error": "host、dbname 和 user 不能为空"}

    port = args.get("port", 5432)
    password = args.get("password", "")
    sslmode = args.get("sslmode", "disable")

    uri = QgsDataSourceUri()
    uri.setConnection(host, str(port), dbname, user, password, sslmode)
    return {"uri": uri.uri()}


@register_tool(ADD_VECTOR_LAYER_FROM_URI_SCHEMA)
def add_vector_layer_from_uri(args: dict[str, Any]) -> dict[str, Any]:
    uri = args.get("uri", "")
    provider = args.get("provider", "")
    name = args.get("name", "")
    if not uri or not provider or not name:
        return {"error": "uri、provider 和 name 不能为空"}
    layer = QgsVectorLayer(uri, name, provider)
    if not layer.isValid():
        return {"error": "矢量图层无效或无法加载"}
    QgsProject.instance().addMapLayer(layer)
    return {"name": layer.name(), "id": layer.id()}


@register_tool(ADD_RASTER_LAYER_FROM_URI_SCHEMA)
def add_raster_layer_from_uri(args: dict[str, Any]) -> dict[str, Any]:
    uri = args.get("uri", "")
    provider = args.get("provider", "")
    name = args.get("name", "")
    if not uri or not provider or not name:
        return {"error": "uri、provider 和 name 不能为空"}
    layer = QgsRasterLayer(uri, name, provider)
    if not layer.isValid():
        return {"error": "栅格图层无效或无法加载"}
    QgsProject.instance().addMapLayer(layer)
    return {"name": layer.name(), "id": layer.id()}


@register_tool(REFRESH_LAYER_DATA_SOURCE_SCHEMA)
def refresh_layer_data_source(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    provider = layer.dataProvider()
    if provider is not None and hasattr(provider, "reloadData"):
        provider.reloadData()
    layer.triggerRepaint()
    return {"message": "数据源已刷新"}


@register_tool(GET_LAYER_DATA_SOURCE_INFO_SCHEMA)
def get_layer_data_source_info(args: dict[str, Any]) -> dict[str, Any]:
    layer = _layer_by_name(args.get("layer_name", ""))
    if layer is None:
        return {"error": "图层不存在"}
    provider = layer.dataProvider()
    subset = None
    if hasattr(layer, "subsetString"):
        try:
            subset = layer.subsetString()
        except Exception:
            subset = None
    return {
        "name": layer.name(),
        "provider": provider.name() if provider else None,
        "source": layer.source(),
        "subset_string": subset,
    }


# ---------------------------------------------------------------------------
# Extended data source tools
# ---------------------------------------------------------------------------

LIST_DATABASE_SCHEMAS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_database_schemas",
        "description": "列出 PostGIS 数据库中的所有模式（schema）。",
        "parameters": {
            "type": "object",
            "properties": {
                "connection_uri": {"type": "string", "description": "数据库连接 URI 或数据源名称"},
                "provider": {"type": "string", "description": "数据库 provider，默认 postgres"},
            },
            "required": ["connection_uri"],
        },
    },
}

LIST_DATABASE_TABLES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_database_tables",
        "description": "列出指定数据库模式中的所有表和视图。",
        "parameters": {
            "type": "object",
            "properties": {
                "connection_uri": {"type": "string", "description": "数据库连接 URI"},
                "schema": {"type": "string", "description": "模式名称，默认 public"},
                "provider": {"type": "string", "description": "数据库 provider，默认 postgres"},
            },
            "required": ["connection_uri"],
        },
    },
}

EXECUTE_SQL_QUERY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "execute_sql_query",
        "description": "在数据库连接上执行 SQL 查询并返回结果（通过虚拟图层或 OGR）。",
        "parameters": {
            "type": "object",
            "properties": {
                "connection_uri": {"type": "string", "description": "数据库连接 URI"},
                "sql": {"type": "string", "description": "SQL 查询语句"},
                "load_as_layer": {"type": "boolean", "description": "是否加载为虚拟图层，默认 true"},
                "layer_name": {"type": "string", "description": "加载时的图层名称"},
                "provider": {"type": "string", "description": "数据库 provider，默认 postgres"},
                "limit": {"type": "integer", "description": "仅返回结果时的最大行数，默认 1000"},
            },
            "required": ["connection_uri", "sql"],
        },
    },
}

CREATE_VIRTUAL_LAYER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "create_virtual_layer",
        "description": "根据 SQL 查询创建 QGIS 虚拟图层（Virtual Layer）。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "虚拟图层名称"},
                "sql": {"type": "string", "description": "SQL 查询语句"},
                "source_layers": {
                    "type": "object",
                    "description": "引用的源图层名称到图层 ID 的映射",
                },
            },
            "required": ["name", "sql"],
        },
    },
}


@register_tool(LIST_DATABASE_SCHEMAS_SCHEMA)
def list_database_schemas(args: dict[str, Any]) -> dict[str, Any]:
    connection_uri = args.get("connection_uri", "")
    if not connection_uri:
        return {"error": "连接 URI 为空"}
    try:
        connection = _database_connection(connection_uri, args.get("provider", "postgres"))
        schemas = [str(name) for name in connection.schemas()]
        return {"schemas": schemas, "count": len(schemas)}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(LIST_DATABASE_TABLES_SCHEMA)
def list_database_tables(args: dict[str, Any]) -> dict[str, Any]:
    connection_uri = args.get("connection_uri", "")
    schema = args.get("schema", "public")
    if not connection_uri:
        return {"error": "连接 URI 为空"}
    try:
        connection = _database_connection(connection_uri, args.get("provider", "postgres"))
        tables = []
        for table in connection.tables(schema):
            tables.append(
                {
                    "schema": table.schema(),
                    "name": table.tableName(),
                    "flags": str(table.flags()),
                    "geometry_column": table.geometryColumn(),
                    "geometry_column_count": table.geometryColumnCount(),
                    "primary_key_columns": list(table.primaryKeyColumns()),
                    "comment": table.comment(),
                }
            )
        return {"schema": schema, "tables": tables, "count": len(tables)}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(EXECUTE_SQL_QUERY_SCHEMA)
def execute_sql_query(args: dict[str, Any]) -> dict[str, Any]:
    connection_uri = args.get("connection_uri", "")
    sql = args.get("sql", "")
    load_as_layer = args.get("load_as_layer", True)
    layer_name = args.get("layer_name", "query_result")
    provider_key = args.get("provider", "postgres")
    if not connection_uri or not sql:
        return {"error": "connection_uri 和 sql 不能为空"}
    try:
        connection = _database_connection(connection_uri, provider_key)
        if load_as_layer:
            options = QgsAbstractDatabaseProviderConnection.SqlVectorLayerOptions()
            options.sql = sql
            options.layerName = layer_name
            sql_layer = connection.createSqlVectorLayer(options)
            if sql_layer is None or not sql_layer.isValid():
                return {"error": "SQL 图层创建失败；请确认查询包含可识别的主键/几何列"}
            QgsProject.instance().addMapLayer(sql_layer)
            return {
                "message": "SQL 查询已执行并加载",
                "layer_id": sql_layer.id(),
                "feature_count": sql_layer.featureCount(),
            }

        result = connection.execSql(sql)
        columns = list(result.columns())
        limit = max(1, min(int(args.get("limit", 1000)), 10000))
        rows = []
        while result.hasNextRow() and len(rows) < limit:
            row = result.nextRow()
            rows.append({columns[i] if i < len(columns) else str(i): value for i, value in enumerate(row)})
        return {
            "columns": columns,
            "rows": rows,
            "row_count": result.rowCount(),
            "truncated": result.hasNextRow(),
            "query_execution_time_ms": result.queryExecutionTime(),
        }
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(CREATE_VIRTUAL_LAYER_SCHEMA)
def create_virtual_layer(args: dict[str, Any]) -> dict[str, Any]:
    name = args.get("name", "")
    sql = args.get("sql", "")
    source_layers = args.get("source_layers", {})
    if not name or not sql:
        return {"error": "name 和 sql 不能为空"}
    if "virtual" not in QgsProviderRegistry.instance().providerList():
        return _materialize_sql_layer(name, sql, source_layers)
    try:
        definition = QgsVirtualLayerDefinition()
        for src_name, layer_id in source_layers.items():
            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is None:
                return {"error": f"源图层不存在: {src_name} ({layer_id})"}
            definition.addSource(str(src_name), layer.id())
        definition.setQuery(sql)
        vlayer = QgsVectorLayer(definition.toString(), name, "virtual")
        if not vlayer.isValid():
            return {"error": "虚拟图层创建失败，请检查 SQL 语法和源图层"}
        QgsProject.instance().addMapLayer(vlayer)
        return {"name": name, "id": vlayer.id(), "feature_count": vlayer.featureCount()}
    except Exception as exc:
        return {"error": str(exc)}
