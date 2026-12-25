---
name: qgis-plugin-builder
description: Build, test and package public QGIS 4.x plugins with PyQGIS and public QGIS APIs. Use for QGIS plugin structure, Processing algorithms, UI integration, QGIS 4.0–4.4 compatibility, installation, testing and release packaging.
---

# QGIS plugin builder

Use public QGIS APIs and the QGIS C++ runtime for GIS operations. Keep Python code responsible for UI, parameter collection, QGIS object orchestration and result presentation.

## Workflow

1. Inspect `metadata.txt`, `__init__.py`, the main plugin class, Processing providers, UI modules, tests and packaging scripts.
2. Preserve QGIS 4.x / Qt6 compatibility. Validate behavior on QGIS 4.0.3 and 4.4.0 using their actual bundled Python runtimes and report `Qgis.QGIS_VERSION`.
3. Create small, reviewable changes with tests for new behavior. Use `classFactory(iface)`, balanced `initGui()` / `unload()`, and explicit Processing parameter and output definitions.
4. Use the `QGISMCP` tools to inspect real projects and verify tool results. Do not invent algorithms, fields, geometry or execution results.
5. Test compile, unit behavior, Processing execution, plugin load/unload/reload, and real installed ZIP contents.
6. Package the plugin folder as ZIP with `metadata.txt` and `__init__.py`; exclude tests, development scripts, caches, logs, private configuration, user data and build intermediates.

## Public release rules

- Keep credentials and user files out of source, logs, fixtures and releases.
- Use public QGIS providers and APIs. Do not recreate private commercial algorithms or licensing workflows.
- Keep native algorithm decisions in QGIS or another explicitly approved native core; do not create silent Python algorithm fallbacks.
- Document installation, permissions, real supported QGIS versions, test commands and known limitations.

The `QGISMCP` companion plugin also provides public interface-reference, Processing-help and Python-toolbox tools for implementation and verification.
