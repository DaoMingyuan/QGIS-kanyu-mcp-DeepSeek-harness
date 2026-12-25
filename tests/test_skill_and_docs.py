from pathlib import Path
import json
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_FILES = [
    ROOT / "README.md",
    ROOT / "README.zh.md",
    ROOT / "docs" / "installation.md",
    ROOT / "docs" / "usage.md",
    ROOT / "docs" / "architecture.md",
    ROOT / "docs" / "security.md",
    ROOT / "skills" / "qgis-plugin-builder" / "SKILL.md",
]


class SkillAndDocsTests(unittest.TestCase):
    maxDiff = None
    def test_public_skill_frontmatter_and_reference_links(self):
        skill = ROOT / "skills" / "qgis-plugin-builder" / "SKILL.md"
        text = skill.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("\nname: qgis-plugin-builder\n", text)
        self.assertIn("\ndescription: ", text)
        self.assertIn("QGISMCP", text)
        self.assertIn("4.0.3", text)
        self.assertIn("4.4.0", text)

        markdown_files = list((ROOT / "docs").glob("*.md")) + list((ROOT / "skills" / "qgis-plugin-builder").rglob("*.md")) + [ROOT / "README.md", ROOT / "README.zh.md"]
        missing = []
        for document in markdown_files:
            content = document.read_text(encoding="utf-8")
            for target in re.findall(r"(?<!\!)\[[^\]]+\]\(([^)\s]+)\)", content):
                if "://" in target or target.startswith("#") or target.startswith("mailto:"):
                    continue
                clean = target.split("#", 1)[0]
                if clean and not (document.parent / clean).resolve().exists():
                    missing.append(f"{document.relative_to(ROOT)}: {target}")
        self.assertEqual(missing, [])

        missing_reference_paths = []
        for document in (ROOT / "skills" / "qgis-plugin-builder").rglob("*.md"):
            for target in re.findall(r"`(references/[^`]+)`", document.read_text(encoding="utf-8")):
                if not (ROOT / "skills" / "qgis-plugin-builder" / target).exists():
                    missing_reference_paths.append(f"{document.relative_to(ROOT)}: {target}")
        self.assertEqual(missing_reference_paths, [])

    def test_public_docs_and_skill_have_no_private_runtime_material(self):
        forbidden = (
            "LIC-V2", "RCL-V1", "KANYU_LICENSE", "license_manager", "vip_config",
            "core_bridge", "audit_kanyutools", "package_kanyutools", "源码保护",
            "license/status checks", "protected algorithms",
            "user-history", "docs/internal", "E:/BaiduSyncdisk", "C:/Users/Administrator",
            "qgis-native-release-protection", "qgis-ai-harness-help",
        )
        failures = []
        documents = PUBLIC_FILES + list((ROOT / "skills" / "qgis-plugin-builder" / "references").rglob("*.md"))
        for document in documents:
            text = document.read_text(encoding="utf-8")
            for marker in forbidden:
                if marker in text:
                    failures.append(f"{document.relative_to(ROOT)}: {marker}")
            if re.search(r"sk-[A-Za-z0-9_-]{20,}", text):
                failures.append(f"{document.relative_to(ROOT)}: possible API key")
        self.assertEqual(failures, [])

    def test_installation_names_service_and_desktop_limits(self):
        installation = (ROOT / "docs" / "installation.md").read_text(encoding="utf-8")
        for marker in ("QGISMCP", "18765", "QGIS 堪舆", "0.3.0-rc.5", "0.4.0-alpha.1", "desktop"):
            self.assertIn(marker, installation)
        self.assertIn("dsh plugin --profile web add", installation)
        self.assertIn("dsh plugin --profile desktop", installation)
        for readme in (ROOT / "README.md", ROOT / "README.zh.md"):
            self.assertIn("QGISMCP", readme.read_text(encoding="utf-8"))

    def test_marketplace_index_is_valid_and_matches_package(self):
        manifest = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        index = json.loads((ROOT / "marketplace" / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(index["format"], 1)
        plugin = index["plugins"][0]
        self.assertEqual(plugin["name"], manifest["name"])
        self.assertIn("en", index["title"])
        self.assertIn("zh", index["title"])
        self.assertEqual(plugin["versions"][0]["version"], manifest["version"])
        self.assertEqual(plugin["versions"][0]["source"]["type"], "git")
        self.assertRegex(plugin["versions"][0]["source"]["commit"], r"^[0-9a-f]{40}$")
        self.assertNotEqual(plugin["versions"][0]["source"]["commit"], "0" * 40)
        self.assertTrue((ROOT / "marketplace" / plugin["icon"]).resolve().is_file())


if __name__ == "__main__":
    unittest.main()
