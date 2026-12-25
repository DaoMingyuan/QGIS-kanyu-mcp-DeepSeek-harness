from __future__ import annotations

from .mcp_server import MCPServer
from .permissions import level_label

__all__ = ["MCPServer", "ToolRegistry", "level_label"]


def __getattr__(name: str):
    if name == "ToolRegistry":
        from .tools import ToolRegistry

        globals()[name] = ToolRegistry
        return ToolRegistry
    raise AttributeError(name)
