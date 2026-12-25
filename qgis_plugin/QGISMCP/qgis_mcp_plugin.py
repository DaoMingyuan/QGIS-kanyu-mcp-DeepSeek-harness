from __future__ import annotations

from typing import Any

from qgis.PyQt.QtWidgets import QAction, QMessageBox

from .qgis_mcp.mcp_server import MCPServer


class QgisMcpPlugin:
    def __init__(self, iface: Any) -> None:
        self.iface = iface
        self.action: QAction | None = None
        self.registry: Any = None
        self.server: MCPServer | None = None
        self.port = 0

    def initGui(self) -> None:
        if self.action is None:
            self.action = QAction("QGISMCP", self.iface.mainWindow())
            self.action.triggered.connect(self.show_status)
            self.iface.addPluginToMenu("&QGISMCP", self.action)
            self.iface.addToolBarIcon(self.action)
        if self.server is None:
            from .qgis_mcp.tools import ToolRegistry

            self.registry = ToolRegistry(self.iface, permission_level=1)
            self.server = MCPServer(self.registry, port=8765)
            try:
                self.port = self.server.start()
            except Exception:
                self.server = None
                self.registry = None
                raise

    def show_status(self) -> None:
        running = self.server is not None
        endpoint = f"http://127.0.0.1:{self.port}/mcp" if running else "stopped"
        QMessageBox.information(
            self.iface.mainWindow(),
            "QGISMCP",
            f"Service: {endpoint}\nPermission: read-only",
        )

    def unload(self) -> None:
        if self.server is not None:
            self.server.stop()
            self.server = None
        self.registry = None
        self.port = 0
        if self.action is not None:
            self.iface.removePluginMenu("&QGISMCP", self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action.deleteLater()
            self.action = None
