from pathlib import Path
import sys
from unittest.mock import MagicMock
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PluginEntryTests(unittest.TestCase):
    def test_invalid_stored_settings_show_warning_without_raising(self):
        qgis = MagicMock()
        sys.modules.update({"qgis": qgis, "qgis.core": MagicMock(), "qgis.PyQt": MagicMock(), "qgis.PyQt.QtCore": MagicMock(), "qgis.PyQt.QtWidgets": MagicMock()})
        sys.path.insert(0, str(ROOT / "qgis_plugin"))
        from QGISMCP import qgis_mcp_plugin

        qgis_mcp_plugin.load_settings = MagicMock(side_effect=ValueError("invalid port"))
        plugin = qgis_mcp_plugin.QgisMcpPlugin(MagicMock())
        self.assertEqual(plugin.start_server(), 0)
        self.assertIsNone(plugin.server)
        qgis_mcp_plugin.QMessageBox.warning.assert_called_once()

    def test_class_factory_starts_and_unloads_service_symmetrically(self):
        qgis = MagicMock()
        qtcore = MagicMock()
        qtwidgets = MagicMock()
        sys.modules.update({
            "qgis": qgis,
            "qgis.core": MagicMock(),
            "qgis.PyQt": MagicMock(),
            "qgis.PyQt.QtCore": qtcore,
            "qgis.PyQt.QtWidgets": qtwidgets,
        })
        sys.path.insert(0, str(ROOT / "qgis_plugin"))
        from QGISMCP import classFactory
        from QGISMCP import qgis_mcp_plugin

        server = MagicMock()
        server.start.return_value = 18765
        qgis_mcp_plugin.MCPServer = MagicMock(return_value=server)
        qgis_mcp_plugin.load_settings = MagicMock(
            return_value=qgis_mcp_plugin.QgisMcpSettings(enabled=True, port=18765, permission_level=1)
        )
        sys.modules["QGISMCP.qgis_mcp.main_thread"] = MagicMock(
            MainThreadToolExecutor=MagicMock(return_value=MagicMock())
        )
        sys.modules["QGISMCP.qgis_mcp.tools"] = MagicMock(
            ToolRegistry=MagicMock(return_value=MagicMock())
        )
        iface = MagicMock()
        plugin = classFactory(iface)
        plugin.initGui()
        plugin.unload()

        server.start.assert_called_once_with()
        server.stop.assert_called_once_with()
        self.assertIsNone(plugin.server)
        iface.removePluginMenu.assert_called_once()
        iface.removeToolBarIcon.assert_called_once()


if __name__ == "__main__":
    unittest.main()
