# QGIS kanyu mcp DeepSeek harness

An open-source DeepSeek Harness conversation mode and QGIS 4.x companion plugin for AI-assisted GIS workflows.

[简体中文](README.zh.md) · [Installation](docs/installation.md) · [Usage](docs/usage.md) · [Architecture](docs/architecture.md) · [Security](docs/security.md)

## Components

- **QGIS 堪舆 conversation mode** for DeepSeek Harness Desktop and Web.
- **QGISMCP** local MCP service with 230 public QGIS tools, automatically registered when the bundle is installed.
- **qgis-plugin-builder** skill for creating, testing and packaging public QGIS plugins.

The service listens on `127.0.0.1:18765` and starts in read-only mode. QGIS must be running with the companion plugin enabled before QGIS tools can be called.

## Quick start

1. Install `QGISMCP-0.1.0.zip` in QGIS and enable `QGISMCP`.
2. In DeepSeek Harness Desktop, open **Plugins → Add plugin**, enter this repository URL or local directory, then install and enable it.
3. Start a new conversation and select **QGIS 堪舆**.
4. Ask the agent to inspect the current project with `mcp__QGISMCP__load_tools` and `get_project_info`.

For Web/CLI:

```bash
dsh plugin --profile web add github:DaoMingyuan/QGIS-kanyu-mcp-DeepSeek-harness
```

The Desktop profile is managed exclusively by Electron. Do not use `dsh plugin --profile desktop add`; install through the Desktop plugin manager.

## Verified compatibility

| Runtime | Verification |
|---|---|
| DeepSeek Harness Desktop 0.3.0-rc.5 | Real plugin installation, enabled components, QGIS 堪舆 mode and real QGIS tool result |
| DeepSeek Harness 0.3.0-rc.4 | Isolated web profile install and `--dump-config` |
| DeepSeek Harness 0.4.0-alpha.1 | Isolated web profile install, authenticated startup and QGISMCP discovery |
| QGIS 4.0.3 | Plugin lifecycle, 65 read-only/230 full tools, HTTP and public Processing |
| QGIS 4.4.0 | Same integration tests plus real Desktop conversation |

See [verification notes](docs/architecture.md) for test entry points. Release artifacts include the DSH tarball, QGISMCP ZIP and SHA-256 checksums.

## License

MIT. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
