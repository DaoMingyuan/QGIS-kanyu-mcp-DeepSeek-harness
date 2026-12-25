from __future__ import annotations

import threading
from copy import deepcopy
from typing import Any, Callable

from .base import (
    _REGISTERED_TOOLS,
    _TOOL_ORDER,
    get_iface,
    serialize_value,
    set_iface,
)
from ..permissions import can_execute
from ..approval import build_tool_preview, is_read_only_tool, tool_domain

# 导入子模块，触发装饰器注册工具
from . import project
from . import layers
from . import layouts
from . import processing
from . import system
from . import attributes
from . import features
from . import symbology
from . import canvas
from . import generic
from . import layer_tree
from . import rasters
from . import data_sources
from . import map_themes
from . import settings
from . import python_toolbox


def _tool_sort_key(tool_def: Any) -> int:
    try:
        return _TOOL_ORDER.index(tool_def.name)
    except ValueError:
        return len(_TOOL_ORDER)


TOOL_SCHEMAS: list[dict[str, Any]] = [
    tool.schema for tool in sorted(_REGISTERED_TOOLS, key=_tool_sort_key)
]


class ToolRegistry:
    """QGIS 工具注册器，负责执行 AI 请求的工具调用。"""

    def __init__(self, iface: Any, permission_level: int) -> None:
        self.iface = iface
        self.permission_level = permission_level
        self._tool_providers: list[Any] = []
        self._provider_lock = threading.RLock()
        set_iface(iface)

    @classmethod
    def registered_tools(cls) -> list[Any]:
        """返回内部注册的工具定义列表，供测试使用。"""
        return list(_REGISTERED_TOOLS)

    def add_tool_provider(self, provider: Any) -> Callable[[], None]:
        for method in ("list_tools", "tool_metadata", "preview", "call"):
            if not callable(getattr(provider, method, None)):
                raise ValueError(f"Dynamic tool provider is missing {method}()")
        with self._provider_lock:
            if provider not in self._tool_providers:
                self._tool_providers.append(provider)

        def dispose() -> None:
            with self._provider_lock:
                if provider in self._tool_providers:
                    self._tool_providers.remove(provider)

        return dispose

    def _providers(self) -> list[Any]:
        with self._provider_lock:
            return list(self._tool_providers)

    def _dynamic_owner(self, name: str) -> Any | None:
        owners = []
        for provider in self._providers():
            metadata = provider.tool_metadata(name)
            if isinstance(metadata, dict) and metadata:
                owners.append(provider)
        if len(owners) > 1:
            raise ValueError(f"duplicate dynamic tool name: {name}")
        return owners[0] if owners else None

    def _dynamic_schemas(self) -> list[dict[str, Any]]:
        schemas = []
        seen = {schema["function"]["name"] for schema in TOOL_SCHEMAS}
        for provider in self._providers():
            rows = provider.list_tools()
            if not isinstance(rows, list):
                raise ValueError("Dynamic provider list_tools() must return a list")
            for schema in rows:
                function = schema.get("function", {}) if isinstance(schema, dict) else {}
                name = function.get("name") if isinstance(function, dict) else None
                parameters = function.get("parameters") if isinstance(function, dict) else None
                if schema.get("type") != "function" or not isinstance(name, str) or not name.strip():
                    raise ValueError("Dynamic tool schema must have a function name")
                if not isinstance(parameters, dict) or parameters.get("type") != "object":
                    raise ValueError(f"Dynamic tool {name} parameters must be an object schema")
                if name in seen:
                    raise ValueError(f"duplicate tool name: {name}")
                seen.add(name)
                schemas.append(deepcopy(schema))
        return schemas

    def can_execute(self, name: str) -> bool:
        """判断当前权限是否允许执行指定工具。"""
        owner = self._dynamic_owner(name)
        if owner is not None:
            metadata = owner.tool_metadata(name)
            try:
                required = int(metadata.get("permission_level", 3))
            except (TypeError, ValueError):
                required = 3
            return self.permission_level >= required
        return can_execute(name, self.permission_level)

    def list_tools(self, skill_filter: list[str] | None = None) -> list[dict[str, Any]]:
        """返回当前权限允许的工具 schema 列表。"""
        skill_tools: set[str] | None = None
        if skill_filter:
            from ..skills import get_skill

            skill_tools = set()
            for skill_name in skill_filter:
                skill_tools.update(get_skill(skill_name).get("tools", []))
        allowed: list[dict[str, Any]] = []
        for schema in [*TOOL_SCHEMAS, *self._dynamic_schemas()]:
            name = schema["function"]["name"]
            if self.can_execute(name) and (skill_tools is None or name in skill_tools):
                allowed.append(deepcopy(schema))
        return allowed

    def tool_catalog(self) -> list[dict[str, Any]]:
        """返回设置页和 MCP `/catalog` 使用的可读工具目录。"""
        catalog: list[dict[str, Any]] = []
        for tool in sorted(_REGISTERED_TOOLS, key=_tool_sort_key):
            function = tool.schema["function"]
            metadata = self.tool_metadata(tool.name)
            catalog.append(
                {
                    "name": tool.name,
                    "description": function.get("description", ""),
                    "module": tool.handler.__module__.rsplit(".", 1)[-1],
                    "allowed": self.can_execute(tool.name),
                    "read_only": metadata["read_only"],
                    "permission_level": metadata["permission_level"],
                    "permission_label": metadata["permission_label"],
                    "domain": metadata["domain"],
                    "supports_preview": metadata["supports_preview"],
                }
            )
        for schema in self._dynamic_schemas():
            function = schema["function"]
            metadata = self.tool_metadata(function["name"])
            catalog.append(
                {
                    "name": function["name"],
                    "description": function.get("description", ""),
                    "module": metadata.get("module", "connector"),
                    "allowed": self.can_execute(function["name"]),
                    "read_only": metadata["read_only"],
                    "permission_level": metadata["permission_level"],
                    "permission_label": metadata["permission_label"],
                    "domain": metadata["domain"],
                    "supports_preview": metadata["supports_preview"],
                    "server_name": metadata.get("server_name", ""),
                    "original_name": metadata.get("original_name", ""),
                }
            )
        return catalog

    def tool_metadata(self, name: str) -> dict[str, Any]:
        """Return Reasonix-style metadata for one registered tool."""
        from ..permissions import TOOL_PERMISSIONS, level_label

        owner = self._dynamic_owner(name)
        if owner is not None:
            supplied = deepcopy(owner.tool_metadata(name))
            try:
                required = int(supplied.get("permission_level", 3))
            except (TypeError, ValueError):
                required = 3
            return {
                "name": name,
                "description": str(supplied.get("description") or ""),
                "module": str(supplied.get("module") or "connector"),
                "read_only": bool(supplied.get("read_only", required == 1)),
                "permission_level": required,
                "permission_label": str(supplied.get("permission_label") or level_label(required)),
                "domain": str(supplied.get("domain") or "connector"),
                "supports_preview": bool(supplied.get("supports_preview", True)),
                "allowed": self.permission_level >= required,
                **{key: value for key, value in supplied.items() if key not in {"name", "permission_level", "allowed"}},
            }
        for tool in _REGISTERED_TOOLS:
            if tool.name == name:
                function = tool.schema["function"]
                required = TOOL_PERMISSIONS.get(name, 3)
                return {
                    "name": name,
                    "description": function.get("description", ""),
                    "module": tool.handler.__module__.rsplit(".", 1)[-1],
                    "read_only": is_read_only_tool(name),
                    "permission_level": required,
                    "permission_label": level_label(required),
                    "domain": tool_domain(name),
                    "supports_preview": hasattr(tool.handler, "preview"),
                    "allowed": self.can_execute(name),
                }
        return {
            "name": name,
            "description": "",
            "module": "",
            "read_only": is_read_only_tool(name),
            "permission_level": 3,
            "permission_label": "完全控制",
            "domain": tool_domain(name),
            "supports_preview": False,
            "allowed": False,
        }

    def preview(self, name: str, arguments: dict[str, Any], qgis_context: dict[str, Any] | None = None) -> dict[str, Any]:
        """Return a non-mutating preview for approval UI."""
        owner = self._dynamic_owner(name)
        if owner is not None:
            try:
                return serialize_value(owner.preview(name, arguments, qgis_context))
            except Exception as exc:
                return {"tool": name, "error": str(exc), "summary": f"{name} 预览失败"}
        for tool in _REGISTERED_TOOLS:
            if tool.name == name:
                previewer = getattr(tool.handler, "preview", None)
                if callable(previewer):
                    try:
                        return serialize_value(previewer(arguments, qgis_context))
                    except Exception as exc:
                        return {"tool": name, "error": str(exc), "summary": f"{name} 预览失败"}
                return build_tool_preview(name, arguments, qgis_context)
        return {"tool": name, "error": f"未知工具：{name}", "summary": f"未知工具 {name}"}

    def call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """执行工具并返回结果。"""
        if not self.can_execute(name):
            return {"error": f"权限不足，当前级别无法执行 {name}"}
        owner = self._dynamic_owner(name)
        if owner is not None:
            try:
                result = owner.call(name, arguments)
                if isinstance(result, dict):
                    return serialize_value(result)
                return {"result": serialize_value(result)}
            except Exception as exc:
                return {"error": str(exc)}
        for tool in _REGISTERED_TOOLS:
            if tool.name == name:
                try:
                    result = tool.handler(arguments)
                    if isinstance(result, dict) and "error" in result:
                        error_result = {"error": str(result["error"])}
                        code = result.get("code")
                        if isinstance(code, str) and code:
                            error_result["code"] = code
                        return error_result
                    return {"result": serialize_value(result)}
                except Exception as exc:
                    return {"error": str(exc)}
        return {"error": f"未知工具：{name}"}


__all__ = ["ToolRegistry", "TOOL_SCHEMAS"]
