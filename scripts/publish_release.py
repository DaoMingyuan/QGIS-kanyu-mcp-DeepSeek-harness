from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.error
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"


def git_credentials() -> tuple[str, str]:
    result = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        text=True,
        capture_output=True,
        check=True,
    )
    fields = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    if not fields.get("username") or not fields.get("password"):
        raise RuntimeError("No GitHub credential is available through git credential fill")
    return fields["username"], fields["password"]


def request(method: str, url: str, auth: str, *, payload=None, content=None, content_type="application/json", authenticated=True):
    if payload is not None:
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Accept": "application/vnd.github+json", "Content-Type": content_type}
    if authenticated:
        headers["Authorization"] = auth
    return urllib.request.urlopen(urllib.request.Request(url, data=content, headers=headers, method=method), timeout=120)


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish the audited release through GitHub's API")
    parser.add_argument("--repository", default="DaoMingyuan/QGIS-kanyu-mcp-DeepSeek-harness")
    parser.add_argument("--version", default="0.1.0")
    args = parser.parse_args()
    username, password = git_credentials()
    auth = "Basic " + base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    topics_url = f"{API}/repos/{args.repository}/topics"
    request("PUT", topics_url, auth, payload={"names": ["dsh-plugin", "qgis", "deepseek-harness", "mcp", "gis"]}).read()

    releases_url = f"{API}/repos/{args.repository}/releases"
    releases = json.load(request("GET", releases_url, auth))
    tag = f"v{args.version}"
    release = next((item for item in releases if item.get("tag_name") == tag), None)
    if release is None:
        release = json.load(request("POST", releases_url, auth, payload={
            "tag_name": tag,
            "target_commitish": "main",
            "name": f"QGIS kanyu mcp DeepSeek harness {tag}",
            "body": "首个开源版本。\n\n- QGIS 堪舆 DeepSeek Harness 对话模式。\n- 自动注册 QGISMCP 服务。\n- 230 个公开 QGIS 工具，默认只读 65 个。\n- 公开 qgis-plugin-builder 技能。\n- 已在 Desktop 0.3.0-rc.5、DSH 0.3.0-rc.4/0.4.0-alpha.1 和 QGIS 4.0.3/4.4.0 验证。\n- 不包含商业授权、VIP、加密、混淆、私有原生桥接或用户配置。",
            "draft": False,
            "prerelease": False,
        }))

    artifact_dir = ROOT / "releases"
    artifacts = [
        (artifact_dir / f"qgis-kanyu-mcp-deepseek-harness-{args.version}.tgz", "application/gzip"),
        (artifact_dir / f"QGISMCP-{args.version}.zip", "application/zip"),
        (artifact_dir / "SHA256SUMS.txt", "text/plain"),
    ]
    uploaded = {asset["name"]: asset for asset in release.get("assets", [])}
    for artifact, content_type in artifacts:
        if artifact.name in uploaded:
            continue
        upload_url = release["upload_url"].split("{", 1)[0]
        with request(
            "POST",
            f"{upload_url}?name={artifact.name}",
            auth,
            content=artifact.read_bytes(),
            content_type=content_type,
        ) as response:
            uploaded[artifact.name] = json.load(response)

    public_release = json.load(request("GET", f"{API}/repos/{args.repository}/releases/tags/{tag}", "", authenticated=False))
    for artifact, _ in artifacts:
        download = urllib.request.urlopen(uploaded[artifact.name]["browser_download_url"], timeout=120).read()
        if hashlib.sha256(download).hexdigest() != hashlib.sha256(artifact.read_bytes()).hexdigest():
            raise RuntimeError(f"Downloaded artifact differs from the audited file: {artifact.name}")
    print(json.dumps({"release": public_release["html_url"], "assets": sorted(uploaded), "topics": ["dsh-plugin", "qgis", "deepseek-harness", "mcp", "gis"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as exc:
        detail = exc.read(1000).decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API request failed with HTTP {exc.code}: {detail}") from None
