---
name: qgis-plugin-builder
description: Build, extend, review, test and package public QGIS 4.x plugins with PyQGIS, Qt6 and public native APIs. Use for plugin structure, Processing algorithms, UI integration, QGIS 4.0–4.4 migration, ArcGIS-to-QGIS conversion, installation, testing and release packaging.
---

# QGIS plugin builder

Use public QGIS APIs and the QGIS C++ runtime for GIS operations. Keep Python responsible for UI, parameter collection, QGIS object orchestration and result presentation. Do not create private commercial algorithms, licensing workflows, or silent Python fallbacks for protected native code.

## Required workflow

1. **Inspect before editing.** Read `metadata.txt`, `__init__.py`, main plugin class, Processing provider, UI modules, tests and packaging scripts. Identify the existing architecture and supported QGIS versions.
2. **Define behavior and tests first.** Pin the user-visible tool, inputs, outputs, permissions and failure behavior. Add focused regression tests before implementation.
3. **Preserve QGIS 4.x / Qt6 compatibility.** Use QGIS 4.0.3 as the minimum validation runtime and 4.4.0 as the current baseline. Print the actual `Qgis.QGIS_VERSION` and process exit codes.
4. **Use stable plugin lifecycle.** Implement `classFactory(iface)`, balanced `initGui()` / `unload()`, explicit Processing parameters/outputs, and QGIS main-thread GUI/project mutations.
5. **Verify through real tools.** Use `QGISMCP` for project inspection, Processing help, real tool results, canvas/layout previews and interface references. Never invent algorithms, fields, geometry or results.
6. **Package only after checks pass.** Run compile, unit tests, Processing execution, plugin load/unload/reload, and installed-ZIP verification. The ZIP root is the plugin folder with `metadata.txt` and `__init__.py`; exclude tests, development scripts, caches, logs, private configuration, user data and build intermediates.

## Choose references by task

| Task | Read |
|---|---|
| QGIS 4.4 migration | `references/qgis-4.4-migration.md`; also `references/qgis-4.2-migration.md` |
| Plugin structure, UI entry points and execution model | `references/qgis-plugin-tool-creation-wizard.md`, `references/qgis-plugin-ui-locations.md`, `references/api/qgis-plugin-structure.md` |
| Processing parameters and context | `references/api/qgis-processing-parameters.md`, `references/api/qgis-processing-context.md`, `references/api/qgis-processing-algorithm.md` |
| Environment, profile paths and headless setup | `references/qgis-environment-management.md` |
| Testing and release | `references/qgis-plugin-testing.md`, `references/qgis-plugin-release.md` |
| ArcGIS to QGIS conversion | `references/qgis-arcgis-conversion.md` |
| Prompt normalization and tool specification | `references/qgis-prompt-optimization.md` |
| Native cross-platform builds | `references/qgis-native-cross-platform-build.md`, `references/api-cpp/` |
| Common PyQGIS classes | `references/api/` |

## Public release rules

- Keep credentials and user files out of source, logs, fixtures and releases.
- Use public QGIS providers and APIs. Do not recreate private commercial algorithms or authorization/protection workflows.
- Keep custom native algorithm decisions in QGIS or an explicitly approved C++ core. C++ cores receive pure data and do not access QGIS objects directly.
- Do not bundle protected native sources, debug symbols or unreviewed binaries. Do not silently fall back to a Python implementation of a protected algorithm.
- Document installation, permissions, actual supported QGIS versions, test commands and known limitations.

`QGISMCP` also supplies public interface-reference, Processing-help and Python-toolbox tools for implementation and verification.
