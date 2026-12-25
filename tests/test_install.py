from pathlib import Path
import importlib.util
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("install_qgis_plugin", ROOT / "scripts" / "install-qgis-plugin.py")
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


class QgisInstallTests(unittest.TestCase):
    def test_install_is_idempotent_and_uses_qgis4_profile(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory) / "QGIS4"
            first = installer.install_plugin(qgis4_home=home, profile="default")
            second = installer.install_plugin(qgis4_home=home, profile="default")
            self.assertEqual(first, second)
            self.assertEqual(first, home / "profiles" / "default" / "python" / "plugins" / "QGISMCP")
            self.assertTrue((first / "metadata.txt").is_file())
            self.assertTrue((first / "qgis_mcp_plugin.py").is_file())
            files = sorted(path.relative_to(first) for path in first.rglob("*") if path.is_file())
            installer.install_plugin(qgis4_home=home, profile="default")
            self.assertEqual(sorted(path.relative_to(first) for path in first.rglob("*") if path.is_file()), files)
            self.assertNotIn("QGIS3", str(first))

    def test_profile_name_cannot_escape_profile_root(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                installer.install_plugin(qgis4_home=Path(directory), profile="../outside")


if __name__ == "__main__":
    unittest.main()
