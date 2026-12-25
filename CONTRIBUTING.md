# Contributing

## Development setup

Use Node `^24.22.3` or `>=26.13.1`, Python 3.13, and QGIS 4.0.3/4.4.0 for runtime validation. Keep the original commercial KanyuTools repository and its private configuration out of this project.

```bash
npm ci --ignore-scripts
python -m unittest discover -s tests -p 'test_*.py'
npm test
node scripts/check-config.mjs
```

For QGIS integration, run `tests/qgis_mcp_integration.py` and `tests/qgis_processing_integration.py` through both QGIS versions' `python-qgis.bat`. Use a disposable QGIS4 profile and DSH_HOME for desktop work.

## Change rules

- Add regression tests for behavior changes and run them before implementation.
- Preserve all 230 public tool names and schema order unless a documented migration requires a change.
- Keep the service loopback-only and read-only by default. Use the QGIS main thread for GUI and project mutations.
- Use only public QGIS Processing providers. Do not add commercial authorization, licensing, encryption, obfuscation, private native bridges, binaries, user databases or private paths.
- Update user documentation, `CHANGELOG.md`, tests and third-party notices with the change.

## Release

```bash
python scripts/audit_release.py
node scripts/package-release.mjs
```

Publish only after Python/Node tests, both QGIS runtimes, DSH profile checks and real MCP integration pass. Include the DSH tarball, QGISMCP ZIP and SHA-256 checksums.
