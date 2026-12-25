# Changelog

## 0.1.0 — 2026-12-25

### Added

- `QGIS 堪舆` DeepSeek Harness Agent preset with native conversation, approval, attachment and tool-trace integration.
- Automatic `QGISMCP` Streamable HTTP registration with on-demand tools and reconnect support.
- QGIS 4.x companion plugin with 230 public QGIS tools, 65 read-only tools, settings and symmetric lifecycle.
- Public Processing provider filtering, QGIS C++ statistics, main-thread execution and bounded local JSON-RPC service.
- Public `qgis-plugin-builder` skill with plugin, Processing, UI, migration, API, test and packaging references.
- QGIS4 and DSH installers, release tarball/ZIP, CI, security policy and community index.

### Verified

- DeepSeek Harness Desktop `0.3.0-rc.5`: real plugin installation and mode selection; a real QGIS conversation returned project JSON.
- DeepSeek Harness `0.3.0-rc.4` and `0.4.0-alpha.1`: isolated profile composition and authenticated Web startup.
- QGIS `4.0.3` and `4.4.0`: plugin load/unload/reload, HTTP tools, Processing and statistics.
- Python and Node test suites, release artifact structure and Git history sensitive-content audit.

### Security

- Starts in read-only mode with 65 tools. Write and full-control capabilities require explicit user permission.
- Loopback-only HTTP, Host/Content-Type checks, bounded requests and bounded method history.
- No commercial authorization, licensing, encryption or obfuscation implementation, private native bridge, private binary, user database or private configuration is included.
