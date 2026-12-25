from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qgis_plugin"))

from QGISMCP.qgis_mcp.settings import QgisMcpSettings, load_settings, save_settings


class SettingsTests(unittest.TestCase):
    def test_defaults_and_validated_round_trip(self):
        store = MagicMock()
        store.value.side_effect = lambda key, default: default
        defaults = load_settings(store)
        self.assertEqual(defaults, QgisMcpSettings(enabled=True, port=18765, permission_level=1))

        save_settings(store, QgisMcpSettings(enabled=False, port=0, permission_level=3))
        store.setValue.assert_any_call("QGISMCP/enabled", False)
        store.setValue.assert_any_call("QGISMCP/port", 0)
        store.setValue.assert_any_call("QGISMCP/permission_level", 3)

    def test_save_settings_creates_default_qgs_settings(self):
        qgis_core = MagicMock()
        sys.modules["qgis.core"] = qgis_core
        save_settings(None, QgisMcpSettings(enabled=True, port=18765, permission_level=2))
        qgis_core.QgsSettings.return_value.setValue.assert_any_call("QGISMCP/port", 18765)
        qgis_core.QgsSettings.return_value.setValue.assert_any_call("QGISMCP/permission_level", 2)
        qgis_core.QgsSettings.return_value.sync.assert_called_once_with()

    def test_invalid_values_are_rejected(self):
        for config in (
            QgisMcpSettings(port=-1),
            QgisMcpSettings(port=65536),
            QgisMcpSettings(permission_level=0),
            QgisMcpSettings(permission_level=4),
        ):
            with self.subTest(config=config):
                with self.assertRaises(ValueError):
                    config.validate()


if __name__ == "__main__":
    unittest.main()
