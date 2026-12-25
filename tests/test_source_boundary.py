from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "qgis_plugin" / "QGISMCP"


class SourceBoundaryTests(unittest.TestCase):
    def test_plugin_contains_no_private_or_binary_artifacts(self):
        forbidden_suffixes = {".dll", ".so", ".pyd", ".dylib", ".exe", ".rar"}
        forbidden_names = {"core_bridge", "core_libs", "native", "license_manager.py", "vip_config.py"}
        offenders = [
            path.relative_to(ROOT).as_posix()
            for path in ROOT.rglob("*")
            if ".git" not in path.parts
            and ".superpowers" not in path.parts
            and path.is_file()
            and (path.suffix.lower() in forbidden_suffixes or any(part in forbidden_names for part in path.parts))
        ]
        self.assertEqual(offenders, [])

    def test_plugin_metadata_requires_verified_qgis_minimum(self):
        metadata = (PLUGIN / "metadata.txt").read_text(encoding="utf-8")
        self.assertIn("qgisMinimumVersion=4.0.3", metadata)

    def test_plugin_has_no_private_runtime_dependencies(self):
        forbidden = (
            "core_bridge",
            "license_manager",
            "vip_config",
            "LIC-V2",
            "RCL-V1",
            "KANYU_LICENSE",
            "hardening_manifest",
            "E:/BaiduSyncdisk",
            "C:/Users/Administrator",
        )
        failures = []
        for path in PLUGIN.rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            for marker in forbidden:
                if marker in text:
                    failures.append(f"{path.relative_to(ROOT)}: {marker}")
        self.assertEqual(failures, [])


if __name__ == "__main__":
    unittest.main()
