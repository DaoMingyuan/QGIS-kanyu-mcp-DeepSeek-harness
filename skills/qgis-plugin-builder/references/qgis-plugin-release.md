# QGIS Plugin Release Reference

## Read Order

When entering an unfamiliar QGIS plugin repo, read:

1. `metadata.txt`
2. `__init__.py`
3. Main plugin class, often `plugin_name.py`, `main.py`, or similar
4. Processing provider/algorithm registration
5. `docs/architecture.md`, `docs/usage.md`, `README.md`, `references/qgis-plugin-testing.md`, `references/qgis-environment-management.md`
6. `features/`, `ui/`, `core_bridge/`, `core_libs/`, `native/`
7. `scripts/package*.py`, `scripts/audit*.py`, `scripts/build*.py`, `scripts/smoke*.py`, `scripts/run_all_tests.ps1`, `scripts/qgis_native_build_matrix.py`, `scripts/qgis_plugin_validation.ps1`
8. `tests/` (`tests/whitebox/`, `tests/blackbox/`, `tests/native/`) and any `validate_*_qgis.py` scripts

## Architecture Boundaries

Use this split unless the existing repo clearly defines a stricter local pattern:

- `metadata.txt`: QGIS plugin metadata. Include `hasProcessingProvider=yes` when the plugin registers Processing algorithms.
- `__init__.py`: expose `classFactory(iface)`.
- Main plugin class: create/remove top menus, toolbar actions, context menus, browser/layer-tree integration, plugin info windows, and Processing provider registration.
- `processing_provider.py`: define `QgsProcessingProvider` and `QgsProcessingAlgorithm` classes; algorithms are **thin adapters** that only define parameters, call C++ core library, and write results back. **Core algorithm logic must never be implemented here.**
- `ui/`: dialogs, docks, selectors, execution/status windows, and QGIS interaction state.
- `features/`: reusable QGIS-layer and file-processing helper functions (Python-only, no core algorithms).
- `core_bridge/`: Python boundary to native runtime (`bridge.py` loads C++ library and exposes API). Only compiled bridge code is shipped; binding source (`.pyx`, `.sip`) is excluded.
- `native/`: C++ headers/sources, binding source, build instructions. **Development-only — absolutely excluded from install ZIP.**
- `core_libs/<platform>/`: compiled runtime libraries only (`.pyd`, `.dll`, `.so`, `.dylib`). No source files here.
- `vendor/`, `vendor_java/`, `assets/`: bundled runtime dependencies and static resources.
- `docs/`: public usage docs only (safe to ship). Internal docs (`architecture.md`, `build.md`) are excluded.
- `tests/`, `scripts/`, `tools/`: development/test/release helpers; **absolutely excluded from install ZIP.**

## Native Core Rules

- Keep protected algorithms, license/status checks, and reusable pure business rules in C++. **Python layer must never contain core algorithm implementations.**
- Export a stable C ABI when using `ctypes`; use pybind11/Cython/SIP only when the repo already does so or a Python extension ABI is required. **One plugin uses exactly one bridge style.**
- C++ core libraries must not depend on QGIS headers. All Python ↔ C++ communication goes through pure data types.
- Build platform runtime names consistently:
  - Windows: `{plugin}_core.pyd` or `{plugin}_core.dll` under `core_libs/windows-x86_64/`
  - Linux: `{plugin}_core.cpython-3xx-linux-x86_64.so` under `core_libs/linux-x86_64/`
  - macOS ARM64: `{plugin}_core.cpython-3xx-darwin.so` under `core_libs/macos-arm64/`
  - macOS x86_64: `{plugin}_core.cpython-3xx-darwin.so` under `core_libs/macos-x86_64/`
- Check binary signatures and architecture tags during release packaging when the repo has helpers for it.
- Use CMake + pybind11 as the default build toolchain. See `references/qgis-architecture.md` for complete build templates.

## Dependency Bundling

- Prefer open-source, redistributable libraries.
- Bundle pure-Python packages under `vendor/` and add a loader that prepends that directory to `sys.path`.
- Bundle Java jars or templates under project-specific runtime folders such as `vendor_java/` or `assets/`.
- Reject platform-specific binaries inside `vendor/`; put them in `core_libs/<platform>/`.
- Public docs should say components are bundled and should not instruct ordinary users to install dependencies manually.

## Testing Matrix

**完整测试指南见 `references/qgis-plugin-testing.md`**，包含黑白盒测试方法论、本地 QGIS 环境配置、测试代码模板、一键测试脚本和常见问题。以下为发布打包前的关键检查摘要。

Run tests in this order:

1. Public-doc/package-rule precheck.
2. C++ 核心库白盒单元测试（Google Test），独立编译运行。
3. Python 插件层白盒单元测试（pytest + QGIS headless fixture），覆盖插件加载、Provider 注册、桥接层 API。
4. Native current-platform smoke test（桥接层加载验证）。
5. QGIS black-box scripts through QGIS Python, for example:

```powershell
& 'C:\Program Files\QGIS 4.0.3\bin\python-qgis.bat' validate_processing_provider_qgis.py
```

6. Processing 算法黑盒端到端执行（每个算法至少一个测试用例）。
7. 插件生命周期黑盒测试（加载→卸载→重新加载）。
8. Full `validate_*_qgis.py` suite when QGIS is installed.
9. Package script.
10. Release audit against workspace, ZIP, and installed plugin directory.
11. ZIP structure validation（源码排除、平台库完整性）。

If a validation script fails, create a minimal reproduction. Fix product code when the product is wrong; fix the validation script only when it creates stale state, self-conflicting data, or invalid assumptions.

## Common Commands

Adapt names to the repository:

```powershell
# 白盒测试
python -m unittest discover -s tests
$qgisPython = "C:\Program Files\QGIS 4.0.3\bin\python-qgis.bat"
& $qgisPython -m pytest tests/whitebox/ -v --tb=short --cov=. --cov-report=term

# C++ 核心库测试
cd native\build_test; cmake --build . --config Release; ctest --output-on-failure -C Release; cd ..\..

# 黑盒测试 — Processing 算法
& $qgisPython validate_processing_algorithms_qgis.py

# 黑盒测试 — qgis_process 命令行
& "C:\Program Files\QGIS 4.0.3\bin\qgis_process-qgis.bat" run plugin_name:algorithm_id --INPUT="test.gpkg" --OUTPUT="result.gpkg"

# 冒烟测试
python scripts\smoke_native_core.py
python scripts\build_native_core.py --all-release-platforms
python scripts\package_kanyutools.py
python scripts\audit_kanyutools_release.py --zip KanyuTools.zip
```

Run QGIS validations:

```powershell
$qgisPython = 'C:\Program Files\QGIS 4.0.3\bin\python-qgis.bat'
$scripts = Get-ChildItem -Filter 'validate_*_qgis.py' | Sort-Object Name
foreach ($script in $scripts) {
  & $qgisPython $script.FullName
  if ($LASTEXITCODE -ne 0) { throw "QGIS validation failed: $($script.Name)" }
}
```

## Package Acceptance Criteria

A final QGIS plugin package should satisfy:

- ZIP root contains exactly the plugin folder, not loose files.
- ZIP includes `metadata.txt` and `__init__.py`.
- ZIP includes Python layer source (main plugin, Processing thin adapters, UI, features, core_bridge/bridge.py), runtime dependencies, public docs, assets, and compiled runtime libraries (`core_libs/<platform>/`).
- ZIP **absolutely excludes**: `native/` (C++ source), binding source (`.pyx`, `.sip`), `tests/`, `scripts/`, build directories, CMake files, `__pycache__/`, `.pyc`, `.pdb`, `.obj`, `.lib`, `.a`, debug symbols, `.git/`, internal docs (`architecture.md`, `build.md`), and all generated temp files.
- Current platform can load the native runtime or the documented fallback status is visible in the plugin.
- Release audit reports workspace/ZIP/install consistency.
- No Python source file contains core algorithm logic that should be in C++.
- **All tests pass locally**: C++ unit tests, Python white-box tests, and QGIS black-box validation scripts all exit with code 0. Run `run_all_tests.ps1` from `references/qgis-plugin-testing.md` for one-click verification.

See `references/qgis-architecture.md` § "源码保护规则" for the complete exclusion list and ZIP structure validation template.
