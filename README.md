# QGIS kanyu mcp DeepSeek harness

An open-source DeepSeek Harness conversation mode and QGIS 4.x companion plugin for AI-assisted GIS workflows.

[简体中文](README.zh.md)

## Components

- **QGIS 堪舆 conversation mode** for DeepSeek Harness Desktop and Web.
- **QGISMCP** local MCP service with 230 public QGIS tools.
- **qgis-plugin-builder** skill for creating, testing and packaging public QGIS plugins.

The service listens on `127.0.0.1:18765` and starts in read-only mode. QGIS must be running with the companion plugin enabled before QGIS tools can be called.

## Repository status

The implementation is being validated against QGIS 4.0.3 and 4.4.0, and the DeepSeek Harness npm latest and alpha releases. Installation and release instructions are finalized with the verified release.

## License

MIT. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
