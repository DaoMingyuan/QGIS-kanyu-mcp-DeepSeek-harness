from __future__ import annotations

from typing import Any

from qgis.core import (
    QgsBookmark,
    QgsCoordinateReferenceSystem,
    QgsExpressionContextUtils,
    QgsProject,
    QgsProjectMetadata,
    QgsReferencedRectangle,
)

from .base import get_iface, register_tool


GET_PROJECT_INFO_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_project_info",
        "description": "获取当前工程的基本信息（坐标系、图层数量等）。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

SET_PROJECT_CRS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_project_crs",
        "description": "设置工程的坐标参考系。",
        "parameters": {
            "type": "object",
            "properties": {
                "crs": {"type": "string", "description": "坐标系 auth ID，例如 EPSG:4326"},
            },
            "required": ["crs"],
        },
    },
}

SAVE_PROJECT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "save_project",
        "description": "保存当前 QGIS 工程。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "保存路径，留空则保存到当前文件"},
            },
            "required": [],
        },
    },
}

GET_PROJECT_CRS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_project_crs",
        "description": "获取当前工程的坐标参考系信息。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

GET_PROJECT_TITLE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_project_title",
        "description": "获取当前工程的标题。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

SET_PROJECT_TITLE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_project_title",
        "description": "设置当前工程的标题。",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "工程标题"},
            },
            "required": ["title"],
        },
    },
}

GET_PROJECT_ABSTRACT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_project_abstract",
        "description": "获取当前工程的摘要。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

SET_PROJECT_ABSTRACT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_project_abstract",
        "description": "设置当前工程的摘要。",
        "parameters": {
            "type": "object",
            "properties": {
                "abstract": {"type": "string", "description": "工程摘要"},
            },
            "required": ["abstract"],
        },
    },
}

LIST_PROJECT_BOOKMARKS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_project_bookmarks",
        "description": "列出当前工程中的所有空间书签。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

ADD_PROJECT_BOOKMARK_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_project_bookmark",
        "description": "根据当前画布范围添加空间书签。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "书签名称"},
            },
            "required": ["name"],
        },
    },
}

REMOVE_PROJECT_BOOKMARK_SCHEMA = {
    "type": "function",
    "function": {
        "name": "remove_project_bookmark",
        "description": "删除指定名称的空间书签。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "书签名称"},
            },
            "required": ["name"],
        },
    },
}

LIST_PROJECT_VARIABLES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_project_variables",
        "description": "列出当前工程的所有表达式变量。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

SET_PROJECT_VARIABLE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_project_variable",
        "description": "设置当前工程的表达式变量。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "变量名"},
                "value": {"type": "string", "description": "变量值"},
            },
            "required": ["name", "value"],
        },
    },
}


@register_tool(GET_PROJECT_INFO_SCHEMA)
def get_project_info(args: dict[str, Any]) -> dict[str, Any]:
    project = QgsProject.instance()
    crs = project.crs()
    return {
        "title": project.title() or "未命名工程",
        "crs": crs.authid(),
        "crs_description": crs.description(),
        "layer_count": len(project.mapLayers()),
        "layout_count": len(project.layoutManager().layouts()),
    }


@register_tool(SET_PROJECT_CRS_SCHEMA)
def set_project_crs(args: dict[str, Any]) -> dict[str, Any]:
    crs = QgsCoordinateReferenceSystem(args.get("crs", "EPSG:4326"))
    QgsProject.instance().setCrs(crs)
    return {"message": "工程坐标系已更新", "crs": crs.authid()}


@register_tool(SAVE_PROJECT_SCHEMA)
def save_project(args: dict[str, Any]) -> dict[str, Any]:
    project = QgsProject.instance()
    path = args.get("path", "")
    if path:
        project.write(path)
    else:
        project.write()
    return {"message": "工程已保存", "path": project.fileName()}


@register_tool(GET_PROJECT_CRS_SCHEMA)
def get_project_crs(args: dict[str, Any]) -> dict[str, Any]:
    crs = QgsProject.instance().crs()
    return {
        "authid": crs.authid(),
        "description": crs.description(),
    }


@register_tool(GET_PROJECT_TITLE_SCHEMA)
def get_project_title(args: dict[str, Any]) -> dict[str, Any]:
    return {"title": QgsProject.instance().title()}


@register_tool(SET_PROJECT_TITLE_SCHEMA)
def set_project_title(args: dict[str, Any]) -> dict[str, Any]:
    QgsProject.instance().setTitle(args.get("title", ""))
    return {"message": "工程标题已更新"}


@register_tool(GET_PROJECT_ABSTRACT_SCHEMA)
def get_project_abstract(args: dict[str, Any]) -> dict[str, Any]:
    return {"abstract": QgsProject.instance().metadata().abstract()}


@register_tool(SET_PROJECT_ABSTRACT_SCHEMA)
def set_project_abstract(args: dict[str, Any]) -> dict[str, Any]:
    project = QgsProject.instance()
    metadata = QgsProjectMetadata(project.metadata())
    metadata.setAbstract(args.get("abstract", ""))
    project.setMetadata(metadata)
    return {"message": "工程摘要已更新"}


@register_tool(LIST_PROJECT_BOOKMARKS_SCHEMA)
def list_project_bookmarks(args: dict[str, Any]) -> list[dict[str, Any]]:
    bookmarks = []
    for bm in QgsProject.instance().bookmarkManager().bookmarks():
        extent = bm.extent()
        bookmarks.append(
            {
                "name": bm.name(),
                "extent": [
                    extent.xMinimum(),
                    extent.yMinimum(),
                    extent.xMaximum(),
                    extent.yMaximum(),
                ],
                "crs": extent.crs().authid(),
            }
        )
    return bookmarks


@register_tool(ADD_PROJECT_BOOKMARK_SCHEMA)
def add_project_bookmark(args: dict[str, Any]) -> dict[str, Any]:
    iface = get_iface()
    if iface is None:
        return {"error": "iface 未初始化"}
    project = QgsProject.instance()
    name = args.get("name", "")
    bookmark = QgsBookmark()
    bookmark.setName(name)
    canvas = iface.mapCanvas()
    bookmark.setExtent(QgsReferencedRectangle(canvas.extent(), canvas.mapSettings().destinationCrs()))
    project.bookmarkManager().addBookmark(bookmark)
    return {"message": "书签已添加", "name": name}


@register_tool(REMOVE_PROJECT_BOOKMARK_SCHEMA)
def remove_project_bookmark(args: dict[str, Any]) -> dict[str, Any]:
    name = args.get("name", "")
    if QgsProject.instance().bookmarkManager().removeBookmark(name):
        return {"message": "书签已删除"}
    return {"error": "书签不存在"}


@register_tool(LIST_PROJECT_VARIABLES_SCHEMA)
def list_project_variables(args: dict[str, Any]) -> dict[str, Any]:
    scope = QgsExpressionContextUtils.projectScope(QgsProject.instance())
    return {name: scope.variable(name) for name in scope.variableNames()}


@register_tool(SET_PROJECT_VARIABLE_SCHEMA)
def set_project_variable(args: dict[str, Any]) -> dict[str, Any]:
    name = args.get("name", "")
    value = args.get("value", "")
    QgsExpressionContextUtils.setProjectVariable(QgsProject.instance(), name, value)
    return {"message": "变量已设置", "name": name}
