from __future__ import annotations

from typing import Any

from qgis.PyQt.QtWidgets import QAction, QMessageBox

from .qgis_mcp.mcp_server import MCPServer
from .qgis_mcp.settings import QgisMcpSettings, load_settings, save_settings


class QgisMcpPlugin:
    def __init__(self, iface: Any) -> None:
        self.iface = iface
        self.action: QAction | None = None
        self.registry: Any = None
        self.executor: Any = None
        self.server: MCPServer | None = None
        self.port = 0

    def initGui(self) -> None:
        if self.action is None:
            self.action = QAction("QGISMCP 设置…", self.iface.mainWindow())
            self.action.triggered.connect(self.show_settings)
            self.iface.addPluginToMenu("&QGISMCP", self.action)
            self.iface.addToolBarIcon(self.action)
        self.start_server()

    def start_server(self) -> int:
        if self.server is not None:
            return self.port
        try:
            config = load_settings()
        except (TypeError, ValueError) as exc:
            QMessageBox.warning(
                self.iface.mainWindow(),
                "QGISMCP 设置无效",
                f"无法读取 QGISMCP 设置：{exc}",
            )
            return 0
        if not config.enabled:
            return 0
        from .qgis_mcp.main_thread import MainThreadToolExecutor
        from .qgis_mcp.tools import ToolRegistry

        self.registry = ToolRegistry(self.iface, permission_level=config.permission_level)
        self.executor = MainThreadToolExecutor(self.registry)
        server = MCPServer(self.registry, port=config.port, tool_executor=self.executor.call)
        try:
            self.port = server.start()
        except Exception as exc:
            self.executor.close()
            self.executor = None
            self.registry = None
            self.port = 0
            QMessageBox.warning(
                self.iface.mainWindow(),
                "QGISMCP 服务启动失败",
                f"无法监听 127.0.0.1:{config.port}。\n{exc}",
            )
            return 0
        self.server = server
        return self.port

    def stop_server(self) -> None:
        if self.executor is not None:
            self.executor.close()
        if self.server is not None:
            self.server.stop()
        self.server = None
        self.executor = None
        self.registry = None
        self.port = 0

    def show_settings(self) -> None:
        from qgis.PyQt.QtWidgets import (
            QCheckBox,
            QComboBox,
            QDialog,
            QDialogButtonBox,
            QFormLayout,
            QLabel,
            QSpinBox,
            QVBoxLayout,
        )

        current = load_settings()
        dialog = QDialog(self.iface.mainWindow())
        dialog.setWindowTitle("QGISMCP 设置")
        layout = QVBoxLayout(dialog)
        form = QFormLayout()
        enabled = QCheckBox("启动本机 MCP 服务", dialog)
        enabled.setChecked(current.enabled)
        port = QSpinBox(dialog)
        port.setRange(0, 65535)
        port.setSpecialValueText("自动分配")
        port.setValue(current.port)
        permission = QComboBox(dialog)
        permission.addItem("只读", 1)
        permission.addItem("可写/分析", 2)
        permission.addItem("完全控制", 3)
        permission.setCurrentIndex(permission.findData(current.permission_level))
        form.addRow("服务", enabled)
        form.addRow("端口", port)
        form.addRow("权限", permission)
        layout.addLayout(form)
        endpoint = f"当前地址：http://127.0.0.1:{self.port}/mcp" if self.server else "服务未启动"
        layout.addWidget(QLabel(endpoint, dialog))
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel,
            parent=dialog,
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        config = QgisMcpSettings(
            enabled=enabled.isChecked(),
            port=port.value(),
            permission_level=int(permission.currentData()),
        )
        save_settings(None, config)
        self.stop_server()
        if config.enabled:
            self.start_server()

    def show_status(self) -> None:
        running = self.server is not None
        endpoint = f"http://127.0.0.1:{self.port}/mcp" if running else "stopped"
        QMessageBox.information(self.iface.mainWindow(), "QGISMCP", f"Service: {endpoint}")

    def unload(self) -> None:
        self.stop_server()
        if self.action is not None:
            self.iface.removePluginMenu("&QGISMCP", self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action.deleteLater()
            self.action = None
