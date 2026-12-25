from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
EXEMPT_TEXT_AUDIT = {
    "tests/test_source_boundary.py",
    "tests/test_skill_and_docs.py",
    "tests/test_release.py",
    "tests/test_toolbox_public_boundary.py",
    "scripts/audit_release.py",
    "docs/superpowers/plans/2026-12-25-qgis-kanyu-dsh.md",
    "docs/superpowers/specs/2026-12-25-qgis-kanyu-dsh-design.md",
}
FORBIDDEN_TEXT = (
    "core_bridge",
    "license_manager.py",
    "vip_config.py",
    "KANYU_LICENSE_CHECK_URL",
    "LIC-V2",
    "RCL-V1",
    "hardening_manifest.json",
    "qgis-native-release-protection",
    "qgis-ai-harness-help",
)
PRIVATE_PATHS = (
    "E:/BaiduSyncdisk",
    "E:\\BaiduSyncdisk",
    "C:/Users/Administrator",
    "C:\\Users\\Administrator",
)
BINARY_SUFFIXES = (".dll", ".so", ".pyd", ".dylib", ".exe", ".a", ".lib", ".o", ".obj", ".pdb")
SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"(?i)bearer\s+[a-z0-9._-]{16,}"),
    re.compile(r"ghp_[A-Za-z0-9]{16,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


def secret_found(text: str) -> bool:
    return any(pattern.search(text) for pattern in SECRET_PATTERNS)


def audit_text(text: str, name: str, *, include_markers: bool = True) -> list[str]:
    failures = []
    if include_markers:
        for marker in FORBIDDEN_TEXT + PRIVATE_PATHS:
            if marker in text:
                failures.append(f"forbidden text {marker!r}: {name}")
    if secret_found(text):
        failures.append(f"possible secret: {name}")
    return failures


def audit_history_paths(paths: list[str]) -> list[str]:
    failures = []
    for name in paths:
        normalized = name.strip().replace("\\", "/")
        if not normalized:
            continue
        if normalized.lower().endswith(BINARY_SUFFIXES):
            failures.append(f"binary artifact in history: {normalized}")
        elif any(part in {"core_bridge", "core_libs", "native"} for part in Path(normalized).parts):
            failures.append(f"private native path in history: {normalized}")
    return failures


def workspace_files() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=True,
    )
    return sorted(line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip())


def git_history(pathspec: str | None = None, *, names_only: bool = False) -> str:
    command = ["git", "log", "--format=", "--no-ext-diff", "--all"]
    if names_only:
        command.append("--name-only")
    else:
        command.extend(["--unified=0", "--", "."])
        for excluded in (
            "tests/test_source_boundary.py",
            "tests/test_skill_and_docs.py",
            "tests/test_release.py",
            "tests/test_toolbox_public_boundary.py",
            "scripts/audit_release.py",
            "docs/superpowers/**",
            "skills/qgis-plugin-builder/references/qgis-native-cross-platform-build.md",
            "skills/qgis-plugin-builder/references/qgis-plugin-release.md",
            "skills/qgis-plugin-builder/references/qgis-plugin-testing.md",
        ):
            command.append(f":(exclude){excluded}")
    result = subprocess.run(command, cwd=ROOT, encoding="utf-8", errors="replace", capture_output=True, check=True)
    return result.stdout


def audit_workspace() -> list[str]:
    failures = []
    for name in workspace_files():
        path = ROOT / name
        lowered = name.lower()
        if lowered.endswith(BINARY_SUFFIXES):
            failures.append(f"binary artifact: {name}")
        if any(part in {"core_bridge", "core_libs", "native"} for part in Path(name).parts):
            failures.append(f"private native path: {name}")
        if lowered.endswith((".env", ".credentials", ".credentials.yaml")):
            failures.append(f"credential file: {name}")
        if lowered.endswith(BINARY_SUFFIXES):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            failures.append(f"unexpected binary content: {name}")
            continue
        failures.extend(audit_text(text, name, include_markers=name not in EXEMPT_TEXT_AUDIT))
    failures.extend(audit_history_paths(git_history(names_only=True).splitlines()))
    failures.extend(audit_text(git_history(), "git history"))
    complete_history = subprocess.run(
        ["git", "log", "--format=", "--no-ext-diff", "--all", "--unified=0"],
        cwd=ROOT,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=True,
    ).stdout
    if secret_found(complete_history):
        failures.append("possible secret in full git history")
    return failures


def _archive_names(release_dir: Path) -> tuple[Path, Path]:
    manifest = __import__("json").loads((ROOT / "package.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    return (
        release_dir / f"qgis-kanyu-mcp-deepseek-harness-{version}.tgz",
        release_dir / f"QGISMCP-{version}.zip",
    )


def audit_archive(release_dir: Path) -> list[str]:
    failures = []
    tarball, zipball = _archive_names(release_dir)
    for artifact in (tarball, zipball):
        if not artifact.is_file():
            failures.append(f"missing release artifact: {artifact.name}")
    if failures:
        return failures

    with tarfile.open(tarball, "r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile():
                continue
            failures.extend(audit_history_paths([member.name]))
            data = archive.extractfile(member)
            if data is None:
                continue
            try:
                text = data.read().decode("utf-8")
            except UnicodeDecodeError:
                failures.append(f"unexpected binary content: {tarball.name}!{member.name}")
                continue
            failures.extend(audit_text(text, f"{tarball.name}!{member.name}"))

    with zipfile.ZipFile(zipball) as archive:
        for member in archive.infolist():
            if member.is_dir():
                continue
            if not member.filename.startswith("QGISMCP/"):
                failures.append(f"unexpected ZIP root: {member.filename}")
            failures.extend(audit_history_paths([member.filename]))
            try:
                text = archive.read(member).decode("utf-8")
            except UnicodeDecodeError:
                failures.append(f"unexpected binary content: {zipball.name}!{member.filename}")
                continue
            failures.extend(audit_text(text, f"{zipball.name}!{member.filename}"))
    return failures


def audit(release_dir: Path | None = None) -> list[str]:
    return [*audit_workspace(), *audit_archive(release_dir or ROOT / "releases")]


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit source, history and release artifacts")
    parser.add_argument("--release-dir", type=Path, default=ROOT / "releases")
    args = parser.parse_args()
    failures = audit(args.release_dir)
    if failures:
        for failure in failures:
            print(f"ERROR: {failure}")
        return 1
    print(f"Release audit passed: {len(workspace_files())} source files, Git history, tarball and QGIS ZIP are clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
