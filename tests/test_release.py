from pathlib import Path
import hashlib
import json
import subprocess
import tarfile
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(["node", "scripts/package-release.mjs"], cwd=ROOT, check=True, capture_output=True, text=True, timeout=120)
        manifest = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        cls.tarball = ROOT / "releases" / f"qgis-kanyu-mcp-deepseek-harness-{manifest['version']}.tgz"
        cls.zipball = ROOT / "releases" / f"QGISMCP-{manifest['version']}.zip"

    def test_qgis_zip_matches_public_workspace(self):
        forbidden_suffixes = {".dll", ".so", ".pyd", ".dylib", ".exe", ".pyc"}
        with zipfile.ZipFile(self.zipball) as archive:
            names = archive.namelist()
            self.assertTrue(names)
            self.assertTrue(all(name.startswith("QGISMCP/") for name in names))
            self.assertIn("QGISMCP/metadata.txt", names)
            self.assertIn("QGISMCP/qgis_mcp_plugin.py", names)
            self.assertFalse(any("/tests/" in name or "/scripts/" in name or "/docs/superpowers/" in name for name in names))
            self.assertFalse(any(name.endswith(tuple(forbidden_suffixes)) for name in names))
            self.assertFalse(any("__pycache__" in name or ".git/" in name for name in names))
            for name in names:
                if "/qgis_mcp/tools/" in name and name.endswith(".py"):
                    source = ROOT / "qgis_plugin" / name
                    self.assertTrue(source.is_file(), name)
                    self.assertEqual(archive.read(name), source.read_bytes(), name)

    def test_dsh_tarball_contains_runtime_and_public_skill(self):
        with tarfile.open(self.tarball, "r:gz") as archive:
            names = archive.getnames()
            for required in (
                "package/package.json",
                "package/cordis.patch.yml",
                "package/skills/qgis-plugin-builder/SKILL.md",
                "package/skills/qgis-plugin-builder/references/qgis-4.4-migration.md",
                "package/assets/icon.svg",
                "package/docs/installation.md",
                "package/docs/architecture.md",
                "package/LICENSE",
            ):
                self.assertIn(required, names)
            self.assertFalse(any("qgis-native-release-protection" in name or "qgis-ai-harness-help" in name for name in names))
            self.assertFalse(any(name.endswith((".dll", ".so", ".pyd", ".dylib", ".exe")) for name in names))

    def test_release_audit_passes(self):
        result = subprocess.run(
            ["python", "scripts/audit_release.py"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Release audit passed", result.stdout)

    def test_checksums_cover_both_artifacts(self):
        checksums = {}
        for line in (ROOT / "releases" / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            digest, name = line.split(None, 1)
            checksums[name.strip()] = digest
        for artifact in (self.tarball, self.zipball):
            digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
            self.assertEqual(checksums.get(artifact.name), digest)

    def test_audit_rejects_untracked_sensitive_file(self):
        target = ROOT / "qgis_plugin" / "QGISMCP" / "untracked-audit-note.txt"
        target.write_text("private path: E:/BaiduSyncdisk/private.txt", encoding="utf-8")
        try:
            result = subprocess.run(["python", "scripts/audit_release.py"], cwd=ROOT, text=True, capture_output=True, timeout=60)
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        finally:
            target.unlink(missing_ok=True)

    def test_audit_scans_actual_archive_members(self):
        manifest = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            release_dir = Path(directory)
            for artifact in (self.tarball, self.zipball):
                (release_dir / artifact.name).write_bytes(artifact.read_bytes())
            with zipfile.ZipFile(release_dir / self.zipball.name, "a") as archive:
                secret = "sk-" + "1234567890abcdef1234567890"
                archive.writestr("QGISMCP/private_note.txt", f"token = '{secret}'")
            result = subprocess.run(
                ["python", "scripts/audit_release.py", "--release-dir", str(release_dir)],
                cwd=ROOT,
                text=True,
                capture_output=True,
                timeout=60,
            )
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_history_binary_paths_and_secret_patterns(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("audit_release", ROOT / "scripts" / "audit_release.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        failures = module.audit_history_paths(["core_bridge/private.dll", "native/encrypted.pyd"])
        self.assertEqual(len(failures), 2)
        for secret in (
            "ghp_" + "1234567890abcdefghij",
            "github_pat_" + "1234567890ABCDEFGHIJ",
            "AKIA" + "1234567890ABCDEF",
            "-----BEGIN " + "PRIVATE KEY-----",
        ):
            with self.subTest(secret=secret):
                self.assertTrue(module.secret_found(secret))


if __name__ == "__main__":
    unittest.main()
