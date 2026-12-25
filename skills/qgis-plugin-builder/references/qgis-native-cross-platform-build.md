# QGIS 插件三端原生库编译与打包

本文件用于 QGIS Python 插件包含 C++ 核心库时的三端构建、运行库收集和发布校验。目标是让插件发布包同时包含 Windows、Linux、macOS 可用的运行库，同时排除所有开发源码和中间产物。

## 适用场景

- 插件包含 `native/`、`cpp/`、`native_core/` 等 C++ 工程目录。
- 插件通过 `core_bridge/` 从 Python 调用原生运行库。
- 发布包需要包含 `core_libs/windows-x86_64/`、`core_libs/linux-x86_64/`、`core_libs/macos-arm64/`、`core_libs/macos-x86_64/`。
- 需要在打包前确认 ZIP 没有包含 C++ 源码、构建目录、测试目录、调试符号或开发脚本。

## 推荐目录

```text
workspace/
├── KanyuTools/
│   ├── metadata.txt
│   ├── __init__.py
│   ├── core_bridge/
│   └── core_libs/
│       ├── windows-x86_64/
│       ├── linux-x86_64/
│       ├── macos-arm64/
│       └── macos-x86_64/
├── native/
│   ├── CMakeLists.txt
│   ├── src/
│   └── include/
├── build/
│   └── native/
└── scripts/
```

`native/` 和 `build/` 是开发目录，最终插件 ZIP 中不能出现。发布包只包含 `core_libs/<platform>/` 下的编译后文件。

## 平台标签与产物

| 平台标签 | 目标系统 | 常见产物 |
|---|---|---|
| `windows-x86_64` | Windows 64 位 | `.pyd`, `.dll` |
| `linux-x86_64` | Linux 64 位 | `.so` |
| `macos-arm64` | macOS Apple Silicon | `.dylib`, `.so` |
| `macos-x86_64` | macOS Intel | `.dylib`, `.so` |

## 通用脚本

本技能提供 `scripts/qgis_native_build_matrix.py`，用于执行以下工作：

- `plan`：输出三端构建计划，不修改文件。
- `build`：按目标平台调用 CMake 配置、编译、安装。
- `collect`：从构建目录收集运行库到 `core_libs/<platform>/`。
- `build-collect`：先编译再收集。
- `verify`：检查插件目录和 ZIP 内的运行库矩阵及源码排除情况。
- `full`：编译、收集、校验一并执行。

先运行计划模式确认路径：

```powershell
python scripts\qgis_native_build_matrix.py --workspace E:\work\project --plugin-dir E:\work\project\KanyuTools --mode plan
```

只校验已经收集好的三端运行库：

```powershell
python scripts\qgis_native_build_matrix.py --workspace E:\work\project --plugin-dir E:\work\project\KanyuTools --mode verify
```

校验插件 ZIP：

```powershell
python scripts\qgis_native_build_matrix.py --workspace E:\work\project --plugin-dir E:\work\project\KanyuTools --mode verify --zip E:\work\project\KanyuTools.zip
```

仅构建当前平台并收集：

```powershell
python scripts\qgis_native_build_matrix.py --workspace E:\work\project --plugin-dir E:\work\project\KanyuTools --platforms windows-x86_64 --mode build-collect
```

## 工具链映射

跨系统编译依赖具体工具链。非当前系统目标必须提供工具链配置文件，例如：

```json
{
  "windows-x86_64": {
    "generator": "Visual Studio 17 2022",
    "architecture": "x64",
    "cmake_args": [
      "-DPython3_ROOT_DIR=C:/Program Files/QGIS 4.0.3/apps/Python312"
    ]
  },
  "linux-x86_64": {
    "toolchain_file": "cmake/toolchains/linux-x86_64.cmake",
    "cmake_args": [
      "-DPython3_EXECUTABLE=/usr/bin/python3"
    ]
  },
  "macos-arm64": {
    "cmake_args": [
      "-DCMAKE_OSX_ARCHITECTURES=arm64"
    ]
  },
  "macos-x86_64": {
    "cmake_args": [
      "-DCMAKE_OSX_ARCHITECTURES=x86_64"
    ]
  }
}
```

执行全矩阵构建：

```powershell
python scripts\qgis_native_build_matrix.py --workspace E:\work\project --plugin-dir E:\work\project\KanyuTools --mode full --toolchain-json E:\work\project\toolchains.json --zip E:\work\project\KanyuTools.zip
```

如果只能在各自系统上构建，推荐在每个平台运行 `build-collect`，再把生成的 `core_libs/<platform>/` 汇总到发布工作区，最后运行 `verify --zip`。

## CI 构建顺序

1. Windows runner 编译 `windows-x86_64`，上传 `core_libs/windows-x86_64/`。
2. Linux runner 编译 `linux-x86_64`，上传 `core_libs/linux-x86_64/`。
3. macOS arm64 runner 编译 `macos-arm64`，上传 `core_libs/macos-arm64/`。
4. macOS x86_64 runner 编译 `macos-x86_64`，上传 `core_libs/macos-x86_64/`。
5. 发布 job 下载四个平台产物，放入插件目录，运行：

```bash
python scripts/qgis_native_build_matrix.py --workspace "$WORKSPACE" --plugin-dir "$PLUGIN_DIR" --mode verify
python scripts/package_kanyutools.py
python scripts/qgis_native_build_matrix.py --workspace "$WORKSPACE" --plugin-dir "$PLUGIN_DIR" --mode verify --zip "$WORKSPACE/KanyuTools.zip"
python scripts/audit_kanyutools_release.py --zip "$WORKSPACE/KanyuTools.zip"
```

## 发布前必须检查

- `core_libs/<platform>/` 下只放运行库和运行时清单，不放源码。
- ZIP 内不能出现 `native/`、`tests/`、`build/`、`scripts/`。
- ZIP 内不能出现 `.cpp`、`.h`、`.hpp`、`.pyx`、`.sip`、`CMakeLists.txt`、`.cmake`。
- ZIP 内不能出现 `.pdb`、`.obj`、`.o`、`.lib`、`.a`、`.exp`、`.ilk`。
- 当前平台必须能通过桥接层 smoke 测试加载运行库。
- 三端运行库缺失时，不要发布正式 ZIP；仅内部预览包可以显式使用 `--allow-missing`。

## 与一键验证脚本配合

`scripts/qgis_plugin_validation.ps1` 负责 QGIS 插件整体验证。需要纳入三端原生库校验时，先运行：

```powershell
python scripts\qgis_native_build_matrix.py --workspace E:\work\project --plugin-dir E:\work\project\KanyuTools --mode verify --zip E:\work\project\KanyuTools.zip
```

然后再运行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\qgis_plugin_validation.ps1 -Workspace E:\work\project -PluginDir E:\work\project\KanyuTools
```

如果项目需要把三端构建作为同一条流水线，优先在项目仓库中创建专属 `scripts/build_native_core.py` 或 CI 配置；本技能脚本作为通用基线复制使用。
