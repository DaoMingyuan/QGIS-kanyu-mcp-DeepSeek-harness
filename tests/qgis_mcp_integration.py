from __future__ import annotations

import http.client
import json
from pathlib import Path
import sys
import threading
import time

from qgis.core import Qgis, QgsApplication, QgsSettings
from qgis.PyQt.QtCore import QCoreApplication
from qgis.PyQt.QtWidgets import QMainWindow


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qgis_plugin"))

from QGISMCP.qgis_mcp_plugin import QgisMcpPlugin
from QGISMCP.qgis_mcp.settings import QgisMcpSettings, load_settings, save_settings


class Iface:
    def __init__(self):
        self.window = QMainWindow()
        self.menu_actions = []
        self.toolbar_actions = []

    def mainWindow(self):
        return self.window

    def addPluginToMenu(self, menu, action):
        self.menu_actions.append(action)

    def addToolBarIcon(self, action):
        self.toolbar_actions.append(action)

    def removePluginMenu(self, menu, action):
        self.menu_actions.remove(action)

    def removeToolBarIcon(self, action):
        self.toolbar_actions.remove(action)


def rpc(port, method, params=None, request_id=1):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
    body = json.dumps({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params or {}})
    connection.request("POST", "/mcp", body=body, headers={"Content-Type": "application/json"})
    response = connection.getresponse()
    raw = response.read()
    connection.close()
    print(f"RPC {method}: status={response.status} bytes={len(raw)}", flush=True)
    assert response.status == 200, (response.status, raw)
    payload = json.loads(raw)
    assert "error" not in payload, payload
    return payload["result"]


def rpc_app(app, *args):
    result = []
    errors = []

    def request():
        try:
            result.append(rpc(*args))
        except Exception as exc:
            errors.append(exc)

    thread = threading.Thread(target=request)
    thread.start()
    while thread.is_alive():
        app.processEvents()
        time.sleep(0.005)
    thread.join()
    if errors:
        raise errors[0]
    return result[0]


def main():
    print(f"QGIS_VERSION={Qgis.QGIS_VERSION}", flush=True)
    QCoreApplication.setOrganizationName("QGISMCPTest")
    QCoreApplication.setApplicationName("Integration")
    app = QgsApplication([], False)
    settings = QgsSettings()
    plugin = QgisMcpPlugin(Iface())
    try:
        settings.setValue("QGISMCP/enabled", True)
        settings.setValue("QGISMCP/port", 0)
        settings.setValue("QGISMCP/permission_level", 1)
        settings.sync()
        save_settings(None, QgisMcpSettings(enabled=True, port=0, permission_level=1))
        assert load_settings().port == 0
        plugin.initGui()
        try:
            assert plugin.port > 0
            print(f"QGISMCP actual port: {plugin.port}", flush=True)
            initialized = rpc_app(app, plugin.port, "initialize", {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "integration", "version": "1"}})
            assert initialized["serverInfo"]["name"] == "QGISMCP", initialized
            tools = rpc_app(app, plugin.port, "tools/list")
            assert len(tools["tools"]) == 65, len(tools["tools"])
            project = rpc_app(app, plugin.port, "tools/call", {"name": "get_project_info", "arguments": {}})
            assert project["isError"] is False, project
            assert "crs" in project["structuredContent"], project
            plugin.stop_server()
            settings.setValue("QGISMCP/permission_level", 3)
            settings.sync()
            plugin.start_server()
            full_tools = rpc_app(app, plugin.port, "tools/list")
            assert len(full_tools["tools"]) == 230, len(full_tools["tools"])
        finally:
            plugin.unload()
        assert plugin.server is None
        plugin.initGui()
        plugin.unload()
    finally:
        plugin.unload()
        settings.clear()
        settings.sync()
        app.exitQgis()
    print("QGISMCP lifecycle and HTTP integration: OK", flush=True)


if __name__ == "__main__":
    main()
