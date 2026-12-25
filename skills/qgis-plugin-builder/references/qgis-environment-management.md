# QGIS 完整安装与环境配置指南

> **QGIS 4.2.x update (2026-09-14):** Use `qgis-4.2-migration.md` for the 4.2 release baseline, Qt6-only compatibility, QGIS4 profile locations, `QGIS4.ini`, and 4.2 feature gates. Older `QGIS3` paths and `QGIS3.ini` examples below apply only to explicit 3.x maintenance; do not use them for QGIS 4 deployment or tests.
>
> Treat paths, installers, and package versions embedded below as historical examples unless runtime detection confirms them. Prefer the current release installation and a disposable QGIS4 test profile.

> **本文件是 qgis-plugin-builder 技能的权威环境参考**。涵盖 QGIS 软件本身的完整安装（Windows/Linux/macOS 全平台）、开发环境搭建、环境变量配置、版本管理、更新检查、命令行工具、IDE 调试、数据库连接、Python 包管理、从源码构建等全部内容。
>
> 所有内容基于 QGIS 官方文档（`qgis.org/resources/installation-guide/`）、PyQGIS Developer Cookbook（`docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/`）、QGIS GitHub 仓库（`github.com/qgis/QGIS`，INSTALL.md）、qgis_process 文档、qgis man page、IDE 调试文档。

---

## 目录

1. [QGIS 版本体系](#1-qgis-版本体系)
2. [Windows 完整安装](#2-windows-完整安装)
3. [Linux 完整安装](#3-linux-完整安装)
4. [macOS 完整安装](#4-macos-完整安装)
5. [容器与云端环境](#5-容器与云端环境)
6. [跨平台安装路径检测](#6-跨平台安装路径检测)
7. [环境变量完整配置](#7-环境变量完整配置)
8. [QgsApplication 初始化](#8-qgsapplication-初始化)
9. [Python 环境与包管理](#9-python-环境与包管理)
10. [插件搜索路径与用户配置](#10-插件搜索路径与用户配置)
11. [metadata.txt 完整字段参考](#11-metadatatxt-完整字段参考)
12. [插件生命周期与代码骨架](#12-插件生命周期与代码骨架)
13. [命令行工具完整说明](#13-命令行工具完整说明)
14. [IDE 调试环境配置](#14-ide-调试环境配置)
15. [Qt Designer 与资源编译](#15-qt-designer-与资源编译)
16. [数据库连接配置](#16-数据库连接配置)
17. [QGIS 版本兼容性检查](#17-qgis-版本兼容性检查)
18. [QGIS 更新检查](#18-qgis-更新检查)
19. [环境完整性检测脚本](#19-环境完整性检测脚本)
20. [从源码构建 QGIS](#20-从源码构建-qgis)
21. [QGIS Server 安装](#21-qgis-server-安装)
22. [常见问题排查](#22-常见问题排查)

---

## 1. QGIS 版本体系

### 1.1 版本类型

| 类型 | 说明 | 当前版本（截至 2026-09-14） |
|------|------|---------------------|
| **LTR (Long Term Release)** | 长期支持版，至少一年 bug 修复 | 3.44.x Solothurn；4.2 将成为首个 4.x LTR |
| **LR (Latest Release)** | 最新功能发布版 | 4.2.x Belém do Pará（最新补丁 4.2.2；4.2.1/4.2.2 为纯 bugfix 补丁，无 API 变更） |
| **Development** | 每日构建开发版本 | 4.3 master |

> **关键变更**：QGIS 4.0 起仅支持 Qt6（3.x 之前 Qt6 支持是实验性的）。从 4.0 起构建依赖 Qt >= 6.6.0、Python >= 3.11、PROJ >= 8.1.0、GDAL >= 3.2.0、GEOS >= 3.9。

### 1.2 版本号编码规则

QGIS 版本整数编码：`主版本 × 10000 + 次版本 × 100 + 补丁版本`

| QGIS 版本 | 版本整数 | 示例用途 |
|-----------|---------|---------|
| 3.4.0 | 30400 | `if Qgis.QGIS_VERSION_INT >= 30400:` |
| 3.34.0 | 33400 | `if Qgis.QGIS_VERSION_INT >= 33400:` |
| 3.44.0 | 34400 | LTR 版本检查 |
| 4.0.0 | 40000 | `if Qgis.QGIS_VERSION_INT >= 40000:` |
| 4.2.0 | 40200 | `if Qgis.QGIS_VERSION_INT >= 40200:` |
| 4.2.1 | 40201 | 纯 bugfix 补丁（无 API 变更，特性门控仍用 40200） |
| 4.2.2 | 40202 | 纯 bugfix 补丁（无 API 变更，特性门控仍用 40200） |

### 1.3 版本检查 API

```python
from qgis.core import Qgis

# 字符串形式
version_str = Qgis.version()           # "3.34.11-Solothurn"
release_name = Qgis.QGIS_RELEASE_NAME  # "Solothurn"
dev_version = Qgis.devVersion()        # 开发版本 hash

# 整数形式（用于比较）
version_int = Qgis.QGIS_VERSION_INT     # 33411

# 版本兼容性检查
if Qgis.QGIS_VERSION_INT >= 33400:
    print("支持 QgsProcessingParameterMeshLayer")
```

### 1.4 命令行版本检查

```bash
# 所有平台 — 桌面版
qgis --version
# 输出: QGIS 3.34.11-Solothurn, exported out of 'git'

# qgis_process 工具
qgis_process --version
# 输出: QGIS Processing Executor - 3.35.0-Master 'Master'
```

---

## 2. Windows 完整安装

### 2.1 离线（独立）安装包

独立安装包包含 QGIS 所需的所有内容，下载后无需联网即可安装。新版本发布时需重新下载完整安装包。

**标准安装包（不含投影网格）：**
- 最新发布 4.0.3：`https://download.qgis.org/downloads/QGIS-OSGeo4W-4.0.3-1.msi`
- 校验文件：`https://download.qgis.org/downloads/QGIS-OSGeo4W-4.0.3-1.sha256sum`
- LTR 3.44.11：`https://download.qgis.org/downloads/QGIS-OSGeo4W-3.44.11-1.msi`
- 开发版每周快照：`https://qgis.org/downloads/windows/weekly/`

**含投影网格的安装包（更大体积）：**
- 最新发布 4.0.3：`https://download.qgis.org/downloads/QGIS-Grids-OSGeo4W-4.0.3-1.msi`
- LTR 3.44.11：`https://download.qgis.org/downloads/QGIS-Grids-OSGeo4W-3.44.11-1.msi`

> 投影网格说明：从 4.0.1 起常规安装包约 0.5 GiB，含全部网格的安装包约 1.2 GiB。可稍后用内置 "OSGeo4W Setup" 安装 `proj-data` 包，或用命令行工具 `projsync`（`https://proj.org/en/stable/apps/projsync.html`）下载特定区域网格。

**安装步骤：**
1. 下载对应 `.msi` 文件
2. 双击运行，按向导完成安装（默认路径 `C:\Program Files\QGIS 4.0.3\`）
3. 安装完成后，开始菜单出现 QGIS Desktop、QGIS Browser、OSGeo4W Shell 等快捷方式
4. 验证：打开 QGIS Desktop，菜单 Help → About 确认版本

### 2.2 在线 (OSGeo4W) 安装包

适合高级用户，可并行安装多个 QGIS 版本，更新效率更高（仅下载变更组件）。

**安装步骤：**
1. 下载 OSGeo4W Installer：`https://download.osgeo.org/osgeo4w/v2/osgeo4w-setup.exe`
2. 运行 `osgeo4w-setup.exe`
3. 选择 _Express Install_，然后选择 _QGIS_（最新发布版）和/或 _QGIS LTR_（长期支持版）
4. 点击下一步，等待下载安装完成

**Advanced Install 模式（推荐插件开发使用）：**

在安装器第一屏选择 _Advanced Install_，可精确控制安装的包。Desktop 部分可选包：

| 发布类型 | 版本 | 包名 | 说明 |
|---------|------|------|------|
| 最新发布 | 4.0.3 Norrköping | `qgis` | 发布版 |
| 最新发布 | — | `qgis-rel-dev` | 即将发布的点版本的每夜构建 |
| 长期发布 | 3.44.11 Solothurn LTR | `qgis-ltr` | 发布版 |
| 长期发布 | — | `qgis-ltr-dev` | 即将发布的长期支持点版本的每夜构建 (Qt5) |
| 开发版 | 4.1 master | `qgis-dev` | 开发版本的每夜构建 |

**插件开发必需的包：**
- `qgis`（或 `qgis-ltr` / `qgis-dev`）— QGIS 本体
- `qgis-dev-deps` — 从源码构建 QGIS 所需的开发依赖（仅从源码编译时需要）
- `python-qgis` — QGIS Python 绑定（通常随 `qgis` 包安装）
- `qgis-process` — 命令行处理工具

**包变体后缀说明：**
- `-full-free`：包含一些流行插件使用的额外可选依赖
- `-full`：包含 `-full-free` 的所有内容，加上 Oracle 驱动、ECW 和 MrSID 等专有扩展
- `-full-grids`：包含可选的投影网格（即 `-full` 加上 `proj-data` 包）

> Express 安装引用 `-full` 变体；独立安装包也基于这些 OSGeo4W 包集制作。

**重要警告：不要安装 `msinttypes` 包** — 会与 Visual Studio 的 `stdint.h` 冲突，破坏 virtual layer provider 构建。

### 2.3 Windows 安装后验证

打开 OSGeo4W Shell（开始菜单 → QGIS → OSGeo4W Shell），运行：

```powershell
# 验证 QGIS 版本
qgis --version

# 验证 Python 绑定
python-qgis -c "from qgis.core import Qgis; print(Qgis.version())"

# 验证 qgis_process
qgis_process --version
```

---

## 3. Linux 完整安装

大多数 Linux 发行版将 QGIS 分为多个包；通常需要 `qgis` 和 `qgis-python`（用于运行插件）。`qgis-grass`（或 `qgis-plugin-grass`）、`qgis-server` 等按需安装。

### 3.1 Debian / Ubuntu

**第1步：安装必要工具：**
```bash
sudo apt install gnupg software-properties-common
```

**第2步：安装 QGIS 签名密钥：**
```bash
# apt 2.4.0 以上版本（Debian 12、Ubuntu 22+）不需要 mkdir
sudo mkdir -m755 -p /etc/apt/keyrings
sudo wget -O /etc/apt/keyrings/qgis-archive-keyring.gpg https://download.qgis.org/downloads/qgis-archive-keyring.gpg
```

**第3步：添加 QGIS 仓库**

编辑 `/etc/apt/sources.list.d/qgis.sources`（将 `your-distributions-codename` 替换为实际代号）：
```
Types: deb deb-src
URIs: https://qgis.org/debian
Suites: your-distributions-codename
Architectures: amd64
Components: main
Signed-By: /etc/apt/keyrings/qgis-archive-keyring.gpg
```

> `Suites` 取决于发行版。运行 `lsb_release -cs` 显示代号。Linux Mint 中用 `. /etc/os-release; echo "$UBUNTU_CODENAME"`。

**第4步：更新并安装：**
```bash
sudo apt update
sudo apt install qgis qgis-plugin-grass
# 如需 QGIS Server
sudo apt install qgis-server
# 如需服务器 Python 插件
sudo apt install python3-qgis
```

**GPG 密钥验证（可选）：**
```bash
wget https://download.qgis.org/downloads/qgis-archive-keyring.gpg
gpg --no-default-keyring --keyring ./qgis-archive-keyring.gpg --list-keys
```
预期输出：
```
pub   rsa4096 2022-08-08 [SCEA] [expires: 2027-08-08]
      2D7E3441A707FDB3E7059441D155B8E6A419C5BE
uid           [ unknown] QGIS Archive Automatic Signing Key (2022-2027) <qgis-developer@lists.osgeo.org>
```

**所有可用仓库 URL：**

| 发布类型 | 仓库 URL |
|---------|---------|
| 最新发布 (Debian/Ubuntu) | `https://qgis.org/debian` 或 `https://qgis.org/ubuntu` |
| 最新发布 (基于 ubuntugis-unstable) | `https://qgis.org/ubuntugis` |
| 最新发布每夜构建 | `https://qgis.org/debian-nightly-release` 或 `https://qgis.org/ubuntu-nightly-release` |
| 最新发布每夜构建 (ubuntugis) | `https://qgis.org/ubuntugis-nightly-release` |
| LTR (Debian/Ubuntu) | `https://qgis.org/debian-ltr` 或 `https://qgis.org/ubuntu-ltr` |
| LTR (ubuntugis) | `https://qgis.org/ubuntugis-ltr` |
| LTR 每夜构建 | `https://qgis.org/debian-nightly-ltr` 或 `https://qgis.org/ubuntu-nightly-ltr` |
| LTR 每夜构建 (ubuntugis) | `https://qgis.org/ubuntugis-nightly-ltr` |
| 开发版每夜构建 | `https://qgis.org/debian-nightly` 或 `https://qgis.org/ubuntu-nightly` |
| 开发版每夜构建 (ubuntugis) | `https://qgis.org/ubuntugis-nightly` |

**支持的发行版版本及代号：**

| 发行版 | 版本 | 代号 | 仅 LTR | ubuntugis |
|--------|------|------|--------|-----------|
| Debian | 12.x (oldstable) | bookworm | yes | |
| Debian | 13.x (stable) | trixie | | |
| Debian | unstable | sid | | |
| Ubuntu | 26.04 (LTS) | resolute | | |
| Ubuntu | 25.10 | questing | | |
| Ubuntu | 25.04 | plucky | | |
| Ubuntu | 24.04 (LTS) | noble | | |
| Ubuntu | 22.04 (LTS) | jammy | yes | yes |

> 代号脚注：`yes`（仅 LTR）表示该发行版依赖项尚未准备好 QGIS 4（Qt6 或依赖包、Python/sip 版本过低）。

**Ubuntu 22.04 Jammy 上安装 LTR 示例：**
```
Types: deb deb-src
URIs: https://qgis.org/ubuntu-ltr
Suites: jammy
Architectures: amd64
Components: main
Signed-By: /etc/apt/keyrings/qgis-archive-keyring.gpg
```

### 3.2 Fedora

```bash
sudo dnf install qgis python3-qgis qgis-grass qgis-server
```

Fedora Atomic Desktopes（安装到系统，会略微减慢系统更新）：
```bash
rpm-ostree install qgis python3-qgis qgis-grass qgis-server
```

Fedora 各版本对应的 QGIS 版本：
- Fedora 40/41 → 3.44.x Solothurn LTR
- Fedora 42 → 4.0.x Norrköping

版本信息页面：`https://packages.fedoraproject.org/pkgs/qgis/qgis`

### 3.3 openSUSE

可用仓库：
- Tumbleweed：`https://download.opensuse.org/repositories/Application:/Geo/openSUSE_Tumbleweed/`
- Leap 15.2：`https://download.opensuse.org/repositories/Application:/Geo/openSUSE_Leap_15.2/`
- 全部仓库：`https://download.opensuse.org/repositories/Application:/Geo/`

所有包都包含 GRASS 和 Python 支持。安装：
```bash
sudo zypper in qgis qgis-plugin-grass
```

### 3.4 Arch Linux

```bash
pacman -S qgis              # 稳定版（官方仓库）
yaourt -S qgis-ltr          # LTR（AUR）
yaourt -S qgis-git          # 测试版（AUR）
```

参考页面：
- 稳定版：`https://archlinux.org/packages/extra/x86_64/qgis/`
- LTR AUR：`https://aur.archlinux.org/packages/qgis-ltr`
- 测试版 AUR：`https://aur.archlinux.org/packages/qgis-git`

### 3.5 NixOS

```bash
nix-shell -p qgis --command qgis           # 临时使用最新稳定版
nix-shell -p qgis-ltr --command qgis       # 临时使用 LTR
```

添加到 `configuration.nix`：
```nix
environment.systemPackages = [ pkgs.qgis-ltr ];   # 或 pkgs.qgis
```

运行开发快照：`nix run github:qgis/QGIS#qgis`

运行时添加额外 Python 包（临时）：
```bash
nix-shell -p 'qgis.override { extraPythonPackages = (ps: [ ps.numpy ps.future ps.geopandas ps.rasterio ps.debugpy ]);}' --command "qgis"
```

### 3.6 Flatpak

```bash
flatpak install flathub org.qgis.qgis
flatpak run org.qgis.qgis
flatpak update
```

Flathub 页面：`https://flathub.org/apps/details/org.qgis.qgis`
查看运行时版本：`flatpak info org.qgis.qgis --show-runtime`

**安装额外 Python 模块（供插件使用）：**
```bash
flatpak run --devel --command=pip3 org.qgis.qgis install scipy --user
# 若出现 "error: runtime/org.kde.Sdk/x86_64/VERSION not installed"：
flatpak install runtime/org.kde.Sdk/x86_64/VERSION
```

**HTML 渲染支持（地图布局中使用 HTML，默认不提供）：**
```bash
flatpak install app/io.qt.qtwebkit.BaseApp/x86_64/VERSION
```

### 3.7 Distrobox / Toolbx

```bash
# distrobox (openSUSE Tumbleweed 示例)
distrobox-create box -i registry.opensuse.org/opensuse/toolbox:latest
distrobox-enter box
sudo zypper in qgis
distrobox-export --app qgis qgis-plugin-grass
distrobox upgrade --all

# toolbx (Fedora rawhide 示例)
toolbox create box -i registry.fedoraproject.org/fedora-toolbox:rawhide
toolbox enter box
sudo dnf install qgis qgis-grass python3-qgis
```

### 3.8 其他 Linux 发行版

- **FreeBSD**：`pkg install qgis`（二进制）或 `cd /usr/ports/graphics/qgis && make install clean`（ports）；LTR 同理 `qgis-ltr`
- **OpenBSD**：`pkg_add qgis`
- **Spack**：`spack install qgis` → `spack load qgis`
- **Mandriva**：`urpmi qgis-python qgis-grass`
- **Slackware**：`https://slackbuilds.org/result/?search=qgis`

---

## 4. macOS 完整安装

### 4.1 官方安装包 (DMG)

从 `https://qgis.org/download/` 下载。兼容 High Sierra (10.14) 及更新版本，支持 Intel x64 和 Apple silicon (ARM)。

**下载链接：**
- 最新发布 4.0.3：`https://download.qgis.org/downloads/macos/pr/qgis_pr_final-4_0_3.dmg`
- LTR 3.44.11：`https://download.qgis.org/downloads/macos/ltr/qgis_ltr_final-3_44_10.dmg`
- 旧版本：`https://qgis.org/downloads/macos/` 或 kyngchaos 归档 `https://www.kyngchaos.com/software/archive/qgis/`

**安装步骤：**
1. 下载 `.dmg` 文件
2. 双击打开 DMG 镜像
3. 将 QGIS 图标拖放到 Applications 文件夹
4. 首次启动：右键 → 打开（绕过 Gatekeeper），确认权限后即可正常启动

### 4.2 MacPorts

提供 `qgis3`（最新发布版）和 `qgis3-ltr`（长期版本），安装原生架构。安装后位于 `/Applications/MacPorts/QGIS3.app`。

```bash
sudo port info qgis3
sudo port install qgis3 +grass
sudo port selfupdate
sudo port upgrade outdated
```

> Homebrew 和 MacPorts 不能同时安装，会导致冲突。

### 4.3 Homebrew

官方安装指南未提供 Homebrew/brew cask 的具体安装命令。社区实践：

```bash
brew install --cask qgis
```

---

## 5. 容器与云端环境

### 5.1 Docker 容器

实验性多架构 JupyterLab QGIS 容器（支持 `linux/amd64`、`linux/arm64/v8`，GPU 加速基于 CUDA）：

```bash
# 基础容器
docker run -it --rm -p 8888:8888 -v jupyterlab-jovyan:/home/jovyan \
  quay.io/bedata/jupyterlab/qgis/base

# LTR 容器
docker run -it --rm -p 8888:8888 -v jupyterlab-jovyan:/home/jovyan \
  quay.io/bedata/jupyterlab/qgis/base:ltr

# GPU 加速容器
docker run -it --rm --gpus 'device=all' -p 8888:8888 -v jupyterlab-jovyan:/home/jovyan \
  quay.io/bedata/jupyterlab/cuda/qgis/base
```

---

## 6. 跨平台安装路径检测

### 6.1 Windows 路径表

| 安装方式 | 安装路径 | Python 模块路径 | 可执行文件 |
|---------|---------|----------------|-----------|
| 独立安装器 | `C:\Program Files\QGIS 4.0.3\` | `<install>\apps\qgis\python` | `<install>\bin\python-qgis.bat` |
| OSGeo4W (qgis) | `C:\OSGeo4W\apps\qgis` | `C:\OSGeo4W\apps\qgis\python` | `C:\OSGeo4W\bin\python-qgis.bat` |
| OSGeo4W (qgis-ltr) | `C:\OSGeo4W\apps\qgis-ltr` | `C:\OSGeo4W\apps\qgis-ltr\python` | `C:\OSGeo4W\bin\python-qgis-ltr.bat` |
| OSGeo4W (qgis-dev) | `C:\OSGeo4W\apps\qgis-dev` | `C:\OSGeo4W\apps\qgis-dev\python` | `C:\OSGeo4W\bin\python-qgis-dev.bat` |

**自动检测脚本（PowerShell）：**

```powershell
function Find-QgisInstallation {
    # 1. 尝试注册表
    $reg = Get-ItemProperty "HKLM:\SOFTWARE\QGIS" -Name "InstallPath" -ErrorAction SilentlyContinue
    if ($reg) { return @{ Path = $reg.InstallPath; Source = "Registry" } }

    # 2. 尝试 Program Files 下的 QGIS 目录
    $candidates = Get-ChildItem "C:\Program Files" -Directory -Filter "QGIS*" -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending
    if ($candidates) {
        $path = $candidates[0].FullName
        $pythonQgis = Join-Path $path "bin\python-qgis.bat"
        if (Test-Path $pythonQgis) {
            return @{ Path = $path; Source = "ProgramFiles" }
        }
    }

    # 3. 尝试 OSGeo4W（多个变体）
    $osgeo = "C:\OSGeo4W"
    if (Test-Path $osgeo) {
        foreach ($sub in @("apps\qgis", "apps\qgis-ltr", "apps\qgis-dev")) {
            $full = Join-Path $osgeo $sub
            $bat = Join-Path $osgeo "bin\python-qgis$(if ($sub -like '*-ltr') {'-ltr'} elseif ($sub -like '*-dev') {'-dev'} else {''}).bat"
            if ((Test-Path $full) -and (Test-Path $bat)) {
                return @{ Path = $full; Source = "OSGeo4W"; PythonBat = $bat }
            }
        }
    }

    return $null
}

$qgis = Find-QgisInstallation
if ($qgis) {
    Write-Host "QGIS Path: $($qgis.Path) (Source: $($qgis.Source))"
    if ($qgis.PythonBat) { Write-Host "Python BAT: $($qgis.PythonBat)" }
} else {
    Write-Host "QGIS not found"
}
```

### 6.2 Linux 路径表

| 安装方式 | 安装路径 | Python 模块路径 | 库路径 |
|---------|---------|----------------|--------|
| apt (Debian/Ubuntu) | `/usr` | `/usr/share/qgis/python` | `/usr/lib` |
| dnf (Fedora) | `/usr` | `/usr/share/qgis/python` | `/usr/lib` |
| Flatpak | Flatpak sandbox | — | — |
| Snap | `/snap/qgis/current` | `/snap/qgis/current/share/qgis/python` | `/snap/qgis/current/lib` |

**自动检测脚本（Bash）：**

```bash
#!/bin/bash
detect_qgis_linux() {
    # 1. 检查 qgis 可执行文件
    QGIS_BIN=$(which qgis 2>/dev/null || which qgis-ltr 2>/dev/null)
    if [ -z "$QGIS_BIN" ]; then
        echo "QGIS not found in PATH"
        return 1
    fi

    # 2. 获取安装路径
    QGIS_PREFIX=$(dirname $(dirname $(readlink -f "$QGIS_BIN")))
    PYTHON_PATH="$QGIS_PREFIX/share/qgis/python"

    # 3. 验证
    if [ -d "$PYTHON_PATH" ]; then
        echo "QGIS Path: $QGIS_PREFIX"
        echo "Python Path: $PYTHON_PATH"
        echo "Binary: $QGIS_BIN"
    else
        echo "QGIS found but Python path missing: $PYTHON_PATH"
    fi

    # 4. 检查 qgis_process
    QGIS_PROCESS=$(which qgis_process 2>/dev/null)
    if [ -n "$QGIS_PROCESS" ]; then
        echo "qgis_process: $QGIS_PROCESS"
    fi
}
detect_qgis_linux
```

### 6.3 macOS 路径表

| 安装方式 | 安装路径 | Python 模块路径 |
|---------|---------|----------------|
| 官方 DMG | `/Applications/QGIS.app` | `/Applications/QGIS.app/Contents/Resources/python` |
| MacPorts | `/Applications/MacPorts/QGIS3.app` | `<app>/Contents/Resources/python` |

**自动检测脚本（Bash）：**

```bash
detect_qgis_macos() {
    for app in "/Applications/QGIS.app" "/Applications/MacPorts/QGIS3.app"; do
        if [ -d "$app" ]; then
            echo "QGIS App: $app"
            echo "Python Path: $app/Contents/Resources/python"
            echo "Binary: $app/Contents/MacOS/QGIS"
            return 0
        fi
    done
    echo "QGIS.app not found"
    return 1
}
detect_qgis_macos
```

---

## 7. 环境变量完整配置

### 7.1 必需环境变量

| 环境变量 | 用途 | Windows | Linux | macOS |
|----------|------|---------|-------|-------|
| `PYTHONPATH` | Python 模块搜索路径 | `C:\OSGeo4W\apps\qgis\python` | `/usr/share/qgis/python` | `/Applications/QGIS.app/Contents/Resources/python` |
| `PATH` | DLL/可执行文件搜索路径 | `<qgis>\bin;<qgis>\apps\qgis\bin` | — | — |
| `LD_LIBRARY_PATH` | 共享库搜索路径 | — | `/usr/lib` | — |
| `QGIS_PREFIX_PATH` | QGIS 安装路径 | `C:\OSGeo4W\apps\qgis` | `/usr` | `/Applications/QGIS.app/Contents/MacOS` |
| `QT_QPA_PLATFORM` | Qt 平台插件 | — | `offscreen`（headless 时） | `offscreen`（headless 时） |

### 7.2 可选环境变量

| 环境变量 | 用途 |
|----------|------|
| `QGIS_PLUGINPATH` | 额外插件搜索目录（添加到默认搜索路径列表） |
| `PYQGIS_STARTUP` | QGIS 初始化前运行的 Python 文件路径 |
| `QGIS_CUSTOM_CONFIG_PATH` | 自定义 QGIS 配置文件路径 |
| `GDAL_DATA` | GDAL 数据目录 |
| `GDAL_DRIVER_PATH` | GDAL 驱动目录 |
| `PROJ_LIB` / `PROJ_DATA` | PROJ 投影数据库目录 |
| `QGIS_DEBUG` | 调试输出级别 |

### 7.3 QGIS GUI 自定义环境变量

路径：Settings ► Options ► System Settings ► Environment

启用：☑ Use custom variables (restart required - include separators)

每个变量可配置 Variable name、Value、Apply method。Apply method 六种选项：

| Apply Method | 说明 |
|-------------|------|
| `Overwrite` | 替换变量已存在的任何值 |
| `If undefined` | 如果变量在更高层级未定义，则使用此值 |
| `Unset` | 从环境中移除该变量（Value 不使用） |
| `Prepend` | 将值前置到变量已有值之前 |
| `Append` | 将值追加到变量已有值之后 |
| `Skip` | 保留在列表中供将来参考但不使用 |

> 对 Mac 等平台很有用（GUI 应用不一定继承用户 shell 环境）；对设置 Processing 工具集（如 GRASS）的外部工具环境变量和开启特定源代码段调试输出也很有用。

### 7.4 Windows 环境设置脚本

```powershell
function Set-QgisEnvironment {
    param([string]$QgisPath = "C:\Program Files\QGIS 4.0.3")

    if (-not (Test-Path $QgisPath)) {
        throw "QGIS not found at: $QgisPath"
    }

    # 设置环境变量
    $env:QGIS_PREFIX_PATH = "$QgisPath\apps\qgis"
    $env:PYTHONPATH = "$QgisPath\apps\qgis\python;$env:PYTHONPATH"
    $env:PATH = "$QgisPath\bin;$QgisPath\apps\qgis\bin;$env:PATH"

    # 验证
    $pythonQgis = "$QgisPath\bin\python-qgis.bat"
    $qgisProcess = "$QgisPath\bin\qgis_process-qgis.bat"

    Write-Host "QGIS_PREFIX_PATH: $env:QGIS_PREFIX_PATH"
    Write-Host "PYTHONPATH includes: $QgisPath\apps\qgis\python"
    Write-Host "python-qgis.bat: $(if (Test-Path $pythonQgis) {'OK'} else {'NOT FOUND'})"
    Write-Host "qgis_process: $(if (Test-Path $qgisProcess) {'OK'} else {'NOT FOUND'})"

    # 快速验证
    & $pythonQgis -c "
from qgis.core import Qgis, QgsApplication
print(f'QGIS Version: {Qgis.version()}')
print(f'QGIS Version Int: {Qgis.QGIS_VERSION_INT}')
print(f'Prefix: {QgsApplication.prefixPath()}')
print(f'Platform: {QgsApplication.osName()}')
"
}
```

### 7.5 Linux/macOS 环境设置脚本

```bash
set_qgis_env() {
    local prefix="$1"
    if [ -z "$prefix" ]; then
        prefix="/usr"  # Linux 默认
        if [ "$(uname)" = "Darwin" ]; then
            prefix="/Applications/QGIS.app/Contents/MacOS"
        fi
    fi

    export QGIS_PREFIX_PATH="$prefix"
    export PYTHONPATH="$prefix/share/qgis/python:$PYTHONPATH"
    if [ "$(uname)" = "Linux" ]; then
        export LD_LIBRARY_PATH="$prefix/lib:$LD_LIBRARY_PATH"
    fi

    echo "QGIS_PREFIX_PATH: $QGIS_PREFIX_PATH"
    echo "PYTHONPATH: $PYTHONPATH"

    # 验证
    python3 -c "
from qgis.core import Qgis, QgsApplication
print(f'QGIS Version: {Qgis.version()}')
print(f'QGIS Version Int: {Qgis.QGIS_VERSION_INT}')
print(f'Prefix: {QgsApplication.prefixPath()}')
print(f'Platform: {QgsApplication.osName()}')
"
}
```

### 7.6 Headless 环境必需配置

在无窗口管理器系统（headless 服务器、CI 容器）上运行 QGIS 或 qgis_process 前，必须设置：

```bash
# Linux/macOS
export QT_QPA_PLATFORM=offscreen

# Windows（PowerShell）— headless 模式不常用，但可设
$env:QT_QPA_PLATFORM = "offscreen"
```

未设置时会出现错误：`Could not connect to display` 或 `Failed to create platform window`。

---

## 8. QgsApplication 初始化

### 8.1 Headless 模式（无 GUI，用于测试和独立脚本）

```python
from qgis.core import QgsApplication, Qgis

# 1. 设置前缀路径（必须在创建实例之前）
QgsApplication.setPrefixPath("/path/to/qgis", True)

# 2. 创建实例（False = 无 GUI）
app = QgsApplication([], False)

# 3. 初始化 QGIS（加载 providers 和 layer registry）
app.initQgis()

try:
    # 在此处使用 QGIS API
    print(f"QGIS Version: {Qgis.version()}")
    print(f"Prefix: {QgsApplication.prefixPath()}")
    print(f"Plugin Path: {QgsApplication.pluginPath()}")
    print(f"PkgData Path: {QgsApplication.pkgDataPath()}")
    print(f"OS: {QgsApplication.osName()}")
    print(f"Platform: {QgsApplication.platform()}")

    # Processing registry 可用
    alg_count = len(QgsApplication.processingRegistry().algorithms())
    print(f"Processing algorithms: {alg_count}")

finally:
    # 4. 清理（必须调用）
    app.exitQgis()
```

> **警告**：不要将脚本命名为 `qgis.py`，否则会遮蔽 Python 绑定导致无法导入。

### 8.2 GUI 模式（用于 UI 测试）

```python
from qgis.core import QgsApplication

QgsApplication.setPrefixPath("/path/to/qgis", True)
app = QgsApplication([], True)  # True = 有 GUI
app.initQgis()

# ... UI 测试代码 ...

app.exitQgis()
```

### 8.3 pytest conftest.py 集成

```python
"""conftest.py — pytest QGIS headless fixture."""
import pytest
import os
import sys

# 平台特定路径设置
if sys.platform == "win32":
    QGIS_PREFIX = os.environ.get("QGIS_PREFIX_PATH", r"C:\Program Files\QGIS 4.0.3\apps\qgis")
    sys.path.insert(0, os.path.join(os.path.dirname(QGIS_PREFIX), "python"))
elif sys.platform == "darwin":
    QGIS_PREFIX = "/Applications/QGIS.app/Contents/MacOS"
    sys.path.insert(0, "/Applications/QGIS.app/Contents/Resources/python")
else:
    QGIS_PREFIX = "/usr"
    sys.path.insert(0, "/usr/share/qgis/python")

from qgis.core import QgsApplication

@pytest.fixture(scope="session")
def qgis_app():
    """Session-level QGIS application (headless)."""
    QgsApplication.setPrefixPath(QGIS_PREFIX, True)
    app = QgsApplication([], False)
    app.initQgis()
    yield app
    app.exitQgis()

@pytest.fixture(scope="session")
def qgis_version():
    """Current QGIS version integer."""
    from qgis.core import Qgis
    return Qgis.QGIS_VERSION_INT
```

---

## 9. Python 环境与包管理

### 9.1 QGIS 自带 Python

QGIS 安装时自带一个 Python 解释器，所有插件代码必须在该解释器中运行。

| 平台 | Python 解释器路径 |
|------|-----------------|
| Windows (OSGeo4W qgis) | `C:\OSGeo4W\bin\python-qgis.bat` |
| Windows (OSGeo4W qgis-ltr) | `C:\OSGeo4W\bin\python-qgis-ltr.bat` |
| Windows (OSGeo4W qgis-dev) | `C:\OSGeo4W\bin\python-qgis-dev.bat` |
| Windows (独立安装) | `<install>\bin\python-qgis.bat` |
| Linux | 系统 Python 3（`/usr/bin/python3`） |
| macOS | `<QGIS.app>/Contents/MacOS/bin/python3` |

### 9.2 在 QGIS 中安装 Python 包（pip）

官方文档未提供专门页面，社区实践：

**Windows OSGeo4W：**
```powershell
# 使用 OSGeo4W Shell
python-qgis -m pip install numpy geopandas shapely
```

**Linux：**
```bash
# 使用系统 pip（QGIS 使用系统 Python）
sudo pip3 install numpy geopandas shapely
# 或用户级安装
pip3 install --user numpy geopandas shapely
```

**macOS（QGIS.app 自带 Python）：**
```bash
/Applications/QGIS.app/Contents/MacOS/bin/python3 -m pip install numpy geopandas shapely
```

**Flatpak：**
```bash
flatpak run --devel --command=pip3 org.qgis.qgis install scipy --user
# 若出现 "error: runtime/org.kde.Sdk/x86_64/VERSION not installed"：
flatpak install runtime/org.kde.Sdk/x86_64/VERSION
```

**NixOS（运行时添加 Python 包）：**
```bash
nix-shell -p 'qgis.override { extraPythonPackages = (ps: [ ps.numpy ps.geopandas ps.rasterio ps.debugpy ]);}' --command "qgis"
```

### 9.3 插件依赖管理

通过 `metadata.txt` 的 `plugin_dependencies` 字段声明其他插件依赖（自 QGIS 3.8 起），类 PIP 格式逗号分隔列表，使用其他插件 metadata 的 `name` 字段：

```ini
plugin_dependencies=MyOtherPlugin==1.12,YetAnotherPlugin
```

> **官方文档未提供声明 Python pip 包依赖的内置机制**。最佳实践：
> 1. 在插件文档中说明需要预装的 pip 包
> 2. 在 `__init__.py` 中加入导入检查，提示用户安装缺失的包
> 3. 或在 `initGui()` 中动态安装（不推荐，可能引发权限问题）

```python
# 插件 __init__.py 中的依赖检查示例
def classFactory(iface):
    try:
        import geopandas  # noqa
    except ImportError:
        from qgis.PyQt.QtWidgets import QMessageBox
        QMessageBox.critical(
            None, "Missing Dependency",
            "This plugin requires 'geopandas'. Install with:\n"
            "  python-qgis -m pip install geopandas"
        )
        raise
    from .main_plugin import MyPlugin
    return MyPlugin(iface)
```

### 9.4 PyQt 与 SIP

PyQGIS bindings 依赖 SIP 和 PyQt。QGIS 3.x 使用 PyQt5/SIP；QGIS 4.x 使用 PyQt6。

```python
# 版本无关导入（推荐）
from qgis.PyQt.QtWidgets import QApplication, QAction
from qgis.PyQt.QtCore import Qt, QT_VERSION_STR
from qgis.PyQt.QtGui import QIcon

# 检查 Qt 版本
print(f"Qt Version: {QT_VERSION_STR}")
```

---

## 10. 插件搜索路径与用户配置

### 10.1 插件搜索路径

QGIS 启动时按以下顺序搜索 Python 插件：

1. `~/(UserProfile)/python/plugins` — 用户 profile 目录
2. UNIX/Mac：`(qgis_prefix)/share/qgis/python/plugins` — 系统目录
3. Windows：`(qgis_prefix)/python/plugins` — 系统目录
4. `QGIS_PLUGINPATH` 环境变量指向的目录（如有）

### 10.2 用户 Profile 路径（各平台）

| 平台 | Profile 根目录 |
|------|--------------|
| **Windows** | `%AppData%\Roaming\QGIS\QGIS3\profiles\default\` |
| **Linux** | `~/.local/share/QGIS/QGIS3/profiles/default/` |
| **macOS** | `~/Library/Application Support/QGIS/QGIS3/profiles/default/` |

插件安装目录：`<profile>/python/plugins/<plugin_name>/`

启动特定配置文件：
```bash
qgis --profile profile_name
```

指定 profile 存储路径：
```bash
qgis --profiles-path /custom/path/to/profiles
```

### 10.3 配置文件位置

所有 QGIS 相关设置保存在活动用户 profile 目录下的 `QGIS/QGIS3.ini` 文件中：
- Linux：`~/.local/share/QGIS/QGIS3/profiles/<profile>/QGIS/QGIS3.ini`
- Windows：`%AppData%\Roaming\QGIS\QGIS3\profiles\<profile>\QGIS\QGIS3.ini`
- macOS：`~/Library/Application Support/QGIS/QGIS3/profiles/<profile>/QGIS/QGIS3.ini`

### 10.4 startup.py 与 PYQGIS_STARTUP

**方式一：`startup.py` 文件** — QGIS 每次启动时搜索用户 Python home 目录：

| 平台 | 路径 |
|------|------|
| **Linux** | `~/.local/share/QGIS/QGIS3/startup.py` |
| **Windows** | `%APPDATA%\Roaming\QGIS\QGIS3\startup.py` |
| **macOS** | `~/Library/Application Support/QGIS/QGIS3/startup.py` |

**方式二：`PYQGIS_STARTUP` 环境变量** — 设为现有 Python 文件路径。此代码在 QGIS 初始化完成**之前**运行，适用于清理 `sys.path` 或隔离/加载初始环境。

```bash
export PYQGIS_STARTUP=/path/to/startup_file.py
```

**方式三：`--code` 参数** — `qgis --code qgis_init.py`。通过 `--code` 提供的代码在 QGIS 初始化阶段后期执行。

**传递额外 Python 参数：`--py-args`**
```bash
qgis --code qgis_init.py --py-args myfile.tif -- otherfile.tif
```
- `myfile.tif` → 通过 `sys.argv` 在 Python 中可用，但 QGIS **不会**加载它
- `otherfile.tif` → QGIS 会加载，但**不在** `sys.argv` 中

从 Python 中访问所有命令行参数：
```python
args = QgsApplication.instance().arguments()
# 或
from qgis.PyQt.QtCore import QCoreApplication
args = QCoreApplication.arguments()
```

---

## 11. metadata.txt 完整字段参考

所有元数据必须使用 UTF-8 编码。

| 字段名 | 是否必需 | 说明 |
|--------|----------|------|
| `name` | True | 插件名称短字符串 |
| `qgisMinimumVersion` | True | 最低 QGIS 版本（点分表示法） |
| `qgisMaximumVersion` | False | 最高 QGIS 版本；为空时上传官方仓库自动设为主版本号 + `.99` |
| `description` | True | 描述插件的短文本，不允许 HTML |
| `about` | True | 详细描述插件的较长文本，不允许 HTML |
| `version` | True | 版本号字符串（点分表示法） |
| `author` | True | 作者名称 |
| `email` | True | 作者邮箱（网站上仅登录用户可见，安装后插件管理器可见） |
| `changelog` | False | 字符串，可多行，不允许 HTML |
| `experimental` | False | 布尔值，此版本是实验性的则为 `True` |
| `deprecated` | False | 布尔值，适用于整个插件而非仅上传版本 |
| `tags` | False | 逗号分隔列表，单个标签内允许空格 |
| `homepage` | False | 插件主页有效 URL |
| `repository` | True | 源代码仓库有效 URL |
| `tracker` | False | 工单和错误报告有效 URL |
| `icon` | False | 文件名或相对路径，Web 友好图像（PNG、JPEG） |
| `category` | False | 以下之一：`Raster`、`Vector`、`Database`、`Mesh`、`Web` |
| `plugin_dependencies` | False | 类 PIP 格式逗号分隔列表，指定要安装的其他插件 |
| `server` | False | 布尔值，确定插件是否具有服务器接口 |
| `hasProcessingProvider` | False | 布尔值，确定插件是否提供处理算法 |

**完整 metadata.txt 示例：**

```ini
; the next section is mandatory
[general]
name=HelloWorld
email=me@example.com
author=Just Me
qgisMinimumVersion=3.0
description=This is an example plugin for greeting the world.
    Multiline is allowed:
    lines starting with spaces belong to the same
    field, in this case to the "description" field.
    HTML formatting is not allowed.
about=This paragraph can contain a detailed description
    of the plugin. Multiline is allowed, HTML is not.
version=version 1.2
tracker=http://bugs.itopen.it
repository=http://www.itopen.it/repo
; end of mandatory metadata

; start of optional metadata
category=Raster
changelog=The changelog lists the plugin versions
    and their changes as in the example below:
    1.0 - First stable release
    0.9 - All features implemented
    0.8 - First testing release

tags=wkt,raster,hello world

homepage=https://www.itopen.it
icon=icon.png

experimental=True
deprecated=False
qgisMaximumVersion=3.99

; Since QGIS 3.8, a comma separated list of plugins to be installed
plugin_dependencies=MyOtherPlugin==1.12,YetAnotherPlugin

; Processing provider plugin
hasProcessingProvider=True

; Server plugin
server=False
```

---

## 12. 插件生命周期与代码骨架

### 12.1 插件文件结构

| 文件 | 是否必需 | 说明 |
|------|----------|------|
| `metadata.txt` | 必需 | 通用信息、版本、名称等元数据 |
| `__init__.py` | 必需 | 入口点，必须含 `classFactory()` |
| `mainPlugin.py` | 核心代码 | 主代码 |
| `form.ui` | 带 GUI 时需要 | Qt Designer 创建的 GUI 文件 |
| `form.py` | 带 GUI 时需要 | `form.ui` 编译后的 Python 版本 |
| `resources.qrc` | 可选 | Qt Designer 创建的资源 .xml 文档 |
| `resources.py` | 可选 | `.qrc` 编译后的 Python 版本 |
| `LICENSE` | 发布到官方仓库时必需 | 纯文本，无扩展名 |

**模板资源：**
- 最小化模板：`https://github.com/wonder-sk/qgis-minimal-plugin`
- Plugin Builder：`https://plugins.qgis.org/plugins/pluginbuilder3/`

### 12.2 `__init__.py`

```python
def classFactory(iface):
    """Plugin entry point.

    :param iface: An interface instance that will be passed to this class
        which provides the hook by which you can manipulate the QGIS
        application at run time.
    :type iface: QgsInterface
    """
    from .mainPlugin import TestPlugin
    return TestPlugin(iface)
```

### 12.3 `mainPlugin.py` 完整示例

```python
from qgis.PyQt.QtGui import *
from qgis.PyQt.QtWidgets import *

# initialize Qt resources from file resources.py
from . import resources

class TestPlugin:

    def __init__(self, iface):
        # save reference to the QGIS interface
        self.iface = iface

    def initGui(self):
        # create action that will start plugin configuration
        self.action = QAction(QIcon("testplug:icon.png"),
                              "Test plugin",
                              self.iface.mainWindow())
        self.action.setObjectName("testAction")
        self.action.setWhatsThis("Configuration for test plugin")
        self.action.setStatusTip("This is status tip")
        self.action.triggered.connect(self.run)

        # add toolbar button and menu item
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&Test plugins", self.action)

        # connect to signal renderComplete which is emitted when canvas
        # rendering is done
        self.iface.mapCanvas().renderComplete.connect(self.renderTest)

    def unload(self):
        # remove the plugin menu item and icon
        self.iface.removePluginMenu("&Test plugins", self.action)
        self.iface.removeToolBarIcon(self.action)

        # disconnect form signal of the canvas
        self.iface.mapCanvas().renderComplete.disconnect(self.renderTest)

    def run(self):
        # create and show a configuration dialog or something similar
        print("TestPlugin: run called!")

    def renderTest(self, painter):
        # use painter for drawing to map canvas
        print("TestPlugin: renderTest called!")
```

**主插件源文件必须存在的函数：**
- `__init__(self, iface)` — 获取 QGIS 接口访问权限
- `initGui(self)` — 插件加载时调用
- `unload(self)` — 插件卸载时调用

**菜单注册方法（语法相同）：**
- `addPluginToMenu()` / `removePluginToMenu()`
- `addPluginToRasterMenu()` / `removePluginToRasterMenu()`
- `addPluginToVectorMenu()` / `removePluginToVectorMenu()`
- `addPluginToDatabaseMenu()` / `removePluginToDatabaseMenu()`
- `addPluginToWebMenu()` / `removePluginToWebMenu()`

### 12.4 从 Python 访问插件

```python
my_plugin = qgis.utils.plugins['My Plugin']
```

### 12.5 推荐的开发辅助插件

通过 Plugins ► Manage and Install plugins… 安装：
- **Plugin reloader** — 重载插件拉取新更改而无需重启 QGIS
- **First Aid** — 插件抛出异常时添加 Python 控制台和本地调试器检查变量
- **Plugin Builder 3** — 生成插件骨架代码
- **qgis-plugin-ci** — 自动化发布、翻译、生成 XML 插件仓库文件（`https://opengisch.github.io/qgis-plugin-ci/`）

---

## 13. 命令行工具完整说明

### 13.1 qgis 桌面命令行参数

```
qgis [options] [file ...]
```

| 参数 | 语法 | 说明 |
|------|------|------|
| `-p`, `--project` _projectfile_ | `qgis --project path/to/project.qgs` | 加载给定 QGIS 项目文件 |
| `-s`, `--snapshot` _filename_ | `qgis --snapshot output.png` | 将已加载数据集快照输出到给定图像文件 |
| `-w`, `--width` _width_ | `qgis --width 1024` | 快照宽度 |
| `-h`, `--height` _height_ | `qgis --height 768` | 快照高度 |
| `-e`, `--extent` _xmin,ymin,xmax,ymax_ | `qgis --extent xmin,ymin,xmax,ymax` | 设置初始地图范围 |
| `-n`, `--nologo` | `qgis --nologo` | 启动时隐藏启动画面 |
| `-V`, `--noversioncheck` | `qgis --noversioncheck` | 启动时不检查新版本 |
| `-P`, `--noplugins` | `qgis --noplugins` | 启动时不恢复插件 |
| `--nopython` | `qgis --nopython` | 完全禁用 Python 支持 |
| `-B`, `--skipbadlayers` | `qgis --skipbadlayers` | 不提示缺失图层 |
| `-C`, `--nocustomization` | `qgis --nocustomization` | 不应用 GUI 自定义 |
| `-z`, `--customizationfile` _path_ | `qgis --customizationfile path` | 使用给定 ini 文件作为 GUI 自定义 |
| `-f`, `--code` _path_ | `qgis --code path/to/script.py` | 加载时运行给定 Python 文件 |
| `--profile` _name_ | `qgis --profile profilename` | 从 profiles 文件夹加载命名 profile |
| `-S`, `--profiles-path` _path_ | `qgis --profiles-path path` | 存储用户 profile 文件夹的路径 |
| `-l`, `--lang` _language_ | `qgis --lang language` | 使用指定语言作为界面语言 |
| `-d`, `--defaultui` | `qgis --defaultui` | 重置用户 UI 设置为默认 |
| `--hide-browser` | `qgis --hide-browser` | 隐藏浏览器部件 |
| `--dxf-export` _filename.dxf_ | `qgis --dxf-export output.dxf` | 输出已加载数据集的 DXF |
| `--dxf-extent` _xmin,ymin,xmax,ymax_ | — | 设置 DXF 导出范围 |
| `--dxf-symbology-mode` _mode_ | — | DXF 导出符号化模式：`none`、`symbollayer`、`feature` |
| `--py-args` | `qgis --code qgis_init.py --py-args myfile.tif -- otherfile.tif` | 传递额外 Python 参数 |
| `-v`, `--version` | `qgis --version` | 显示版本信息并退出 |
| `--help` | `qgis --help` | 显示帮助文本 |

> 注意：`--configpath`（QGIS 2.x）在 QGIS 3.x 中被 `--profiles-path` 替代。用户设置存储在 `~/.config/QGIS/qgis.conf`。

### 13.2 qgis_process 工具完整用法

`qgis_process` 是 QGIS 自带的命令行处理工具，可在无 GUI 环境下运行 Processing 算法。完整帮助：

```
QGIS Processing Executor - 3.35.0-Master 'Master'
Usage: qgis_process [--help] [--version] [--json] [--verbose] [--no-python] [--skip-loading-plugins] [command] [algorithm id, path to model file, or path to Python script] [parameters]

Options:
  --help or -h            Output the help
  --version or -v         Output all versions related to QGIS Process
  --json                  Output results as JSON objects
  --verbose               Output verbose logs
  --no-python             Disable Python support (results in faster startup)
  --skip-loading-plugins  Avoid loading enabled plugins (results in faster startup)

Available commands:
  plugins            list available and active plugins
  plugins enable     enables an installed plugin. The plugin name must be specified, e.g. "plugins enable cartography_tools"
  plugins disable    disables an installed plugin. The plugin name must be specified, e.g. "plugins disable cartography_tools"
  list               list all available processing algorithms
  help               show help for an algorithm. The algorithm id or a path to a model file must be specified.
  run                runs an algorithm. The algorithm id or a path to a model file and parameter values must be specified.
                     Parameter values are specified after -- with PARAMETER=VALUE syntax.
                     Ordered list values for a parameter can be created by specifying the parameter multiple times,
                     e.g. --LAYERS=layer1.shp --LAYERS=layer2.shp
                     Alternatively, a '-' character in place of the parameters argument indicates that the parameters should be read from STDIN as a JSON object.
                     The JSON should be structured as a map containing at least the "inputs" key specifying a map of input parameter values.
                     This implies the --json option for output as a JSON object.
                     If required, the ellipsoid to use for distance and area calculations can be specified via the "--ELLIPSOID=name" argument.
                     If required, an existing QGIS project to use during the algorithm execution can be specified via the "--PROJECT_PATH=path" argument.
```

**子命令示例：**

```bash
# 列出所有算法
qgis_process list

# 查看算法帮助
qgis_process help qgis:regularpoints

# 运行算法
qgis_process run native:buffer -- INPUT=source.shp DISTANCE=2 OUTPUT=buffered.shp

# 多图层合并
qgis_process run native:mergevectorlayers -- LAYERS=input1.shp LAYERS=input2.shp OUTPUT=merged.shp

# 从 STDIN 读取 JSON 参数
qgis_process run algorithmId -
echo "{'inputs': {'INPUT': 'my_shape.shp', 'DISTANCE': 5}}" | qgis_process run native:buffer -

# JSON 输出
qgis_process run native:buffer -- INPUT=source.shp DISTANCE=2 OUTPUT=buffered.shp --json

# 启用/禁用插件
qgis_process plugins enable cartography_tools
qgis_process plugins disable cartography_tools

# 跳过插件加载以加速启动
qgis_process --skip-loading-plugins list
```

`run` 命令支持的进一步参数：
- `--json` — JSON 结构化 stdout 输出
- `--ellipsoid` — 设置椭球
- `--distance_units` — 使用指定距离单位
- `--area_units` — 使用指定面积单位
- `--project_path` — 加载指定项目运行算法

> **重要**：只有 `metadata.txt` 中声明 `hasProcessingProvider=yes` 的已安装插件才会被 qgis_process 识别。
>
> **Headless 环境**：在无窗口管理器系统上调用 qgis_process 前，必须设置 `export QT_QPA_PLATFORM=offscreen`。

**STDIN JSON 完整示例：**

```json
{
  "ellipsoid": "EPSG:7019",
  "distance_units": "feet",
  "area_units": "ha",
  "project_path": "C:/temp/my_project.qgs",
  "inputs": {"DISTANCE": 5, "SEGMENTS": 8}
}
```

---

## 14. IDE 调试环境配置

### 14.1 Linux 配置（通用）

添加 QGIS 库位置到 `PYTHONPATH`，编辑 `~/.bashrc` 或 `~/.bash-profile`：

```bash
export PYTHONPATH="$PYTHONPATH:/usr/share/qgis/python/plugins:/usr/share/qgis/python"
```

生效：`source ~/.bashrc`

### 14.2 Windows 配置（通用）

需确保与 QGIS 相同的环境设置、库和解释器。最快方法是修改 QGIS 启动批处理文件。OSGeo4W 安装下在 `bin` 文件夹查找，如 `C:\OSGeo4W\bin\qgis-unstable.bat`。

### 14.3 Pyscripter IDE (Windows)

1. 复制 `qgis-unstable.bat` 重命名为 `pyscripter.bat`
2. 移除启动 QGIS 的最后一行
3. 添加指向 Pyscripter 可执行文件的行及 Python 版本参数
4. 添加指向 QGIS Python dll 文件夹的参数（OSGeo4W 的 bin 文件夹）

```bat
@echo off
SET OSGEO4W_ROOT=C:\OSGeo4W
call "%OSGEO4W_ROOT%"\bin\o4w_env.bat
call "%OSGEO4W_ROOT%"\bin\gdal16.bat
@echo off
path %PATH%;%GISBASE%\bin
Start C:\pyscripter\pyscripter.exe --python25 --pythondllpath=C:\OSGeo4W\bin
```

### 14.4 Eclipse + PyDev

**安装：** Eclipse、Aptana Studio 3 Plugin 或 PyDev、QGIS 3.x、可选 _Remote Debug_ QGIS 插件（实验性，需先勾选 Experimental plugins）。

**Windows 启动脚本：**
```bat
call "C:\OSGeo4W\bin\o4w_env.bat"
set PATH=%PATH%;C:\path\to\your\qgis_core.dll\parent\folder
start /B C:\path\to\your\eclipse.exe
```
> `qgis_core.dll` 通常在 `C:\OSGeo4W\apps\qgis\bin`；自编译在 `output/bin/RelWithDebInfo`

**配置调试器：**
1. Debug perspective：Window ► Open Perspective ► Other ► Debug
2. 启动 PyDev debug server：PyDev ► Start Debug Server
3. QGIS 中点击 _Remote Debug_ 插件的 bug 符号连接
4. 设置断点（双击行号左侧空白）

**让 Eclipse 理解 API：**
1. Window ► Preferences ► PyDev ► Interpreter ► Python
2. Libraries 标签 → New Folder → 添加 QGIS python 文件夹（在 QGIS Python console 输入 `qgis` 回车查看路径，去掉 `/qgis/__init__.pyc`）
3. 添加 plugins 文件夹（user profile 下的 `python/plugins`）
4. Forced Builtins 标签 → New… → 输入 `qgis`（也加 `PyQt`）
5. API 变化时回到此页面点 Apply 重新解析

### 14.5 PyCharm

**Ubuntu（自编译 QGIS）配置步骤：**

假设构建目录 `~/dev/qgis/build/master`。

1. Project Properties ► Project Interpreter ► 创建虚拟环境 `QGIS`
2. 选 Virtualenv environment，位置如 `~/dev/qgis/venv`
3. 选 Python 3 基础解释器，勾选 Inherit global site-packages 和 Make available to all projects
4. 小齿轮 ► Show all → 选 `QGIS` 解释器 → Show paths for the selected interpreter
5. 添加绝对路径 `~/dev/qgis/build/master/output/python`
6. 重启 PyCharm

PyCharm 会识别 QGIS API 和 PyQt API（用 `from qgis.PyQt.QtCore import QDir`）。Professional 版支持远程调试；Community 版仅本地调试（代码须在 PyCharm 内运行），QGIS 内运行代码用 First Aid 插件。

**Windows PyCharm 配置：**
1. File ► Settings ► Project ► Python Interpreter
2. 齿轮 → Add → System Interpreter → 找到 `C:\OSGeo4W\bin\python-qgis.bat`（或对应 Python.exe）
3. 在解释器设置中添加路径：
   - `C:\OSGeo4W\apps\qgis\python`
   - `C:\OSGeo4W\apps\qgis\python\plugins`
4. Apply → OK

### 14.6 VS Code 配置

1. 安装 Python 扩展
2. Ctrl+Shift+P → "Python: Select Interpreter" → 选择 QGIS 的 Python（如 `C:\OSGeo4W\bin\python3.exe`）
3. 创建 `.vscode/settings.json`：
```json
{
  "python.defaultInterpreterPath": "C:\\OSGeo4W\\bin\\python3.exe",
  "python.analysis.extraPaths": [
    "C:\\OSGeo4W\\apps\\qgis\\python",
    "C:\\OSGeo4W\\apps\\qgis\\python\\plugins"
  ],
  "python.envFile": "${workspaceFolder}/.env"
}
```
4. 创建 `.env` 文件：
```
PYTHONPATH=C:\OSGeo4W\apps\qgis\python;C:\OSGeo4W\apps\qgis\python\plugins
PATH=C:\OSGeo4W\bin;C:\OSGeo4W\apps\qgis\bin;${PATH}
QGIS_PREFIX_PATH=C:\OSGeo4W\apps\qgis
```

### 14.7 PDB 调试

在调试位置添加：
```python
# Use pdb for debugging
import pdb
# also import pyqtRemoveInputHook
from qgis.PyQt.QtCore import pyqtRemoveInputHook
# These lines allow you to set a breakpoint in the app
pyqtRemoveInputHook()
pdb.set_trace()
```

从命令行运行 QGIS：
- Linux：`$ ./Qgis`
- macOS：`$ /Applications/Qgis.app/Contents/MacOS/Qgis`
- Windows：从 OSGeo4W Shell 运行 `qgis.bat`

命中断点后在控制台输入 PDB 命令（`n` 单步、`s` 步入、`c` 继续、`p var` 打印变量等）。

---

## 15. Qt Designer 与资源编译

### 15.1 资源文件 (.qrc) 编译

`resources.qrc` 示例：
```xml
<RCC>
  <qresource prefix="/plugins/testplug" >
    <file>icon.png</file>
  </qresource>
</RCC>
```

**编译命令（Qt5/PyQt5）：**
```bash
pyrcc5 -o resources.py resources.qrc
```

**编译命令（Qt6/PyQt6）：**
> Qt6 移除了 `pyrcc6`。推荐使用 `pyqt5compat` 或手动编译：
```bash
# 方案 1：使用 PyQt5 兼容工具
pyrcc5 -o resources.py resources.qrc

# 方案 2：使用 rcc 编译为二进制再注册
rcc -g python resources.qrc -o resources_rc.py
```

> Windows 注意：从命令提示符/PowerShell 运行 `pyrcc5` 可能报错 "Windows cannot access the specified device..."。建议使用 OSGeo4W Shell，或手动在 PATH 中添加路径，可执行文件位于 `<Your QGIS Install Directory>\bin\pyrcc5.exe`。

### 15.2 UI 文件 (.ui) 编译

**编译命令（Qt5/PyQt5）：**
```bash
pyuic5 form.ui -o form.py
```

**编译命令（Qt6/PyQt6）：**
```bash
pyuic6 form.ui -o form.py
```

### 15.3 Qt Designer 安装

- **Windows (OSGeo4W)**：Advanced Install → 搜索 `qt5-designer` 或 `qt6-designer`，安装后从开始菜单启动 "Qt Designer"
- **Linux**：`sudo apt install qttools5-dev-tools`（Qt5）或 `sudo apt install qt6-tools-dev`（Qt6）
- **macOS**：通过 Qt 安装器或 `brew install --cask qt-creator`

### 15.4 翻译（i18n）

```bash
# 安装 Qt Linguist
sudo apt install qttools5-dev-tools          # Qt5
# 或
sudo apt install qt6-l10n-tools              # Qt6

cd your_plugin/i18n
pylupdate5 your_plugin.pro                   # Qt5 生成 .ts
# 或
pylupdate6 your_plugin.pro                   # Qt6 生成 .ts
lrelease your_plugin.ts                      # 生成 .qm
```

`.ts` 文件必须命名为 `your_plugin_` + `language` + `.ts`（2 字母语言缩写）。Plugin Builder 创建的插件可用 Makefile：
- `make transup` — 更新 .ts
- `make transcompile` — 编译 .qm
- Makefile 开头设 `LOCALES = en hu`

---

## 16. 数据库连接配置

### 16.1 PostGIS 连接

**驱动安装：**
- Windows (OSGeo4W)：默认包含 PostgreSQL 支持
- Linux：`sudo apt install libpq-dev python3-psycopg2`
- macOS：QGIS.app 自带

**连接字符串示例：**
```
host=localhost port=5432 dbname=mydb user=postgres password=secret sslmode=disable
```

**Python 代码连接：**
```python
from qgis.core import QgsDataSourceUri, QgsVectorLayer

uri = QgsDataSourceUri()
uri.setConnection("localhost", "5432", "mydb", "postgres", "secret")
uri.setDataSource("public", "mytable", "geom")

layer = QgsVectorLayer(uri.uri(False), "My Layer", "postgres")
if not layer.isValid():
    print("Layer failed to load!")
```

### 16.2 SpatiaLite 连接

**创建 SpatiaLite 数据库：**
```bash
# 安装 spatialite-tools
sudo apt install spatialite-bin

# 创建数据库
spatialite mydb.sqlite "SELECT InitSpatialMetadata(1);"
```

**Python 代码连接：**
```python
from qgis.core import QgsVectorLayer

# 连接 SpatiaLite
layer = QgsVectorLayer(
    "dbname='/path/to/mydb.sqlite' table=\"mytable\" (geom) sql=",
    "My Layer",
    "spatialite"
)
if not layer.isValid():
    print("Layer failed to load!")
```

### 16.3 GeoPackage 连接

```python
from qgis.core import QgsVectorLayer

layer = QgsVectorLayer(
    "/path/to/my.gpkg|layername=mytable",
    "My Layer",
    "ogr"
)
```

### 16.4 GDAL/PROJ 数据目录配置

确保 GDAL 和 PROJ 能找到数据文件：

```bash
# Linux
export GDAL_DATA=/usr/share/gdal
export PROJ_LIB=/usr/share/proj
# 或 PROJ >= 9.0
export PROJ_DATA=/usr/share/proj

# Windows (OSGeo4W)
set GDAL_DATA=C:\OSGeo4W\share\gdal
set PROJ_LIB=C:\OSGeo4W\share\proj
# 或 PROJ >= 9.0
set PROJ_DATA=C:\OSGeo4W\share\proj
```

---

## 17. QGIS 版本兼容性检查

### 17.1 插件 metadata.txt 版本约束

```ini
[general]
# 必填：插件要求的最低 QGIS 版本
qgisMinimumVersion=3.34

# 可选：插件支持的最高 QGIS 版本
# 留空时，上传官方仓库自动设为主版本+.99
qgisMaximumVersion=4.99
```

### 17.2 运行时版本检查

```python
from qgis.core import Qgis

def check_qgis_compatibility():
    """检查当前 QGIS 版本是否满足插件要求。"""
    version_int = Qgis.QGIS_VERSION_INT

    # 最低版本检查
    MIN_VERSION = 33400  # 3.34.0
    if version_int < MIN_VERSION:
        raise RuntimeError(
            f"此插件需要 QGIS >= 3.34.0，当前版本: {Qgis.version()}"
        )

    # 最高版本检查
    MAX_VERSION = 49999  # 4.99.99
    if version_int > MAX_VERSION:
        raise RuntimeError(
            f"此插件不支持 QGIS > 4.99，当前版本: {Qgis.version()}"
        )

    # 功能可用性检查
    features = {
        30400: "Processing Framework 基础",
        31800: "QgsMapLayerAction V2 信号",
        33000: "QgsMapLayerAction V2 虚方法",
        33400: "QgsProcessingParameterMeshLayer",
        34400: "LTR Solothurn",
        40000: "Qt6 only",
        40200: "QGIS 4.2 feature baseline",
    }

    available = [name for ver, name in features.items() if version_int >= ver]
    print(f"QGIS {Qgis.version()} 可用功能: {', '.join(available)}")

    return True
```

### 17.3 跨版本 API 兼容

```python
from qgis.core import Qgis

# QGIS 3.x vs 4.x 兼容
if Qgis.QGIS_VERSION_INT >= 40000:
    # QGIS 4.x — Qt6 only
    from qgis.PyQt.QtWidgets import QApplication  # Qt6
    from qgis.PyQt.QtCore import QT_VERSION_STR
else:
    # QGIS 3.x — Qt5
    from qgis.PyQt.QtWidgets import QApplication  # Qt5
    from qgis.PyQt.QtCore import QT_VERSION_STR

# 枚举兼容（QGIS 3.x → 4.x 迁移）
# 旧: Qt.AlignCenter → 新: Qt.AlignmentFlag.AlignCenter
# 使用兼容层或条件导入
```

---

## 18. QGIS 更新检查

### 18.1 GUI 自动更新检查

QGIS 内置更新检查功能：

1. **QGIS 版本更新**：Settings > Options > General > "Check QGIS version at startup to keep you informed if a newer version is released"
2. **插件更新**：Plugins > Manage and Install Plugins > Settings > "Check for Updates on Startup"（最多每 3 天检查一次）

### 18.2 编程式版本检查（在线）

```python
import urllib.request
import json
from qgis.core import Qgis

def check_qgis_version_online():
    """检查 QGIS 最新版本（需要网络连接）。"""
    url = "https://api.github.com/repos/qgis/QGIS/releases/latest"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "QGIS-Plugin-Checker"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            latest_tag = data.get("tag_name", "unknown")
            return {
                "latest_release": latest_tag,
                "current_version": Qgis.version(),
                "current_int": Qgis.QGIS_VERSION_INT,
                "update_available": latest_tag not in Qgis.version(),
            }
    except Exception as e:
        return {
            "error": str(e),
            "current_version": Qgis.version(),
        }
```

### 18.3 插件仓库版本检查

```python
import urllib.request
from xml.etree import ElementTree
from qgis.core import Qgis

def check_plugin_updates(plugin_name, repository_url="https://plugins.qgis.org/plugins/plugins.xml"):
    """检查指定插件的最新版本。"""
    url = f"{repository_url}?qgis={Qgis.QGIS_VERSION_INT}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "QGIS-Plugin-Checker"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            tree = ElementTree.parse(resp)
            root = tree.getroot()

            plugins = root.findall(".//pyqgis_plugin")
            updates = []
            for plugin in plugins:
                name = plugin.get("name", "")
                if name.lower() == plugin_name.lower():
                    version = plugin.findtext("version", "")
                    experimental = plugin.findtext("experimental", "False")
                    updates.append({
                        "name": name,
                        "version": version,
                        "experimental": experimental.lower() == "true",
                        "download_url": plugin.findtext("download_url", ""),
                    })
            return updates
    except Exception as e:
        return [{"error": str(e)}]
```

---

## 19. 环境完整性检测脚本

### 19.1 完整环境检测脚本

```python
"""qgis_env_check.py — QGIS 环境完整性检测和更新提示。"""
import sys
import os
import platform
from qgis.core import QgsApplication, Qgis

def run_environment_check():
    """完整环境检测报告。"""
    print("=" * 60)
    print("QGIS Environment Check Report")
    print("=" * 60)

    # 1. QGIS 版本
    print(f"\n[QGIS]")
    print(f"  Version: {Qgis.version()}")
    print(f"  Version Int: {Qgis.QGIS_VERSION_INT}")
    print(f"  Release Name: {Qgis.QGIS_RELEASE_NAME}")

    # 2. 路径信息
    print(f"\n[Paths]")
    print(f"  Prefix: {QgsApplication.prefixPath()}")
    print(f"  Plugin: {QgsApplication.pluginPath()}")
    print(f"  PkgData: {QgsApplication.pkgDataPath()}")
    print(f"  Library: {QgsApplication.libraryPath()}")
    print(f"  I18n: {QgsApplication.i18nPath()}")

    # 3. 系统信息
    print(f"\n[System]")
    print(f"  OS: {QgsApplication.osName()}")
    print(f"  Platform: {QgsApplication.platform()}")
    print(f"  Python: {sys.version}")
    print(f"  Machine: {platform.machine()}")

    # 4. Processing 注册表
    print(f"\n[Processing]")
    registry = QgsApplication.processingRegistry()
    providers = registry.providers()
    print(f"  Providers: {len(providers)}")
    for p in providers:
        algs = p.algorithms()
        print(f"    {p.id()}: {len(algs)} algorithms")

    # 5. Qt 版本
    print(f"\n[Qt]")
    from qgis.PyQt.QtCore import QT_VERSION_STR
    print(f"  Qt Version: {QT_VERSION_STR}")

    # 6. 环境变量
    print(f"\n[Environment Variables]")
    qgis_vars = {k: v for k, v in os.environ.items()
                 if "QGIS" in k.upper() or "PYQGIS" in k.upper()
                 or "GDAL" in k.upper() or "PROJ" in k.upper()}
    for k, v in sorted(qgis_vars.items()):
        print(f"  {k}={v}")
    if not qgis_vars:
        print("  (none set)")

    # 7. 插件路径
    print(f"\n[Plugin Search Paths]")
    if sys.platform == "win32":
        paths = [
            os.path.join(QgsApplication.prefixPath(), "python", "plugins"),
            os.path.join(os.environ.get("APPDATA", ""),
                         "QGIS", "QGIS3", "profiles", "default",
                         "python", "plugins"),
        ]
    elif sys.platform == "darwin":
        paths = [
            os.path.join(QgsApplication.prefixPath(), "..", "Resources", "python", "plugins"),
            os.path.expanduser("~/.local/share/QGIS/QGIS3/profiles/default/python/plugins"),
        ]
    else:
        paths = [
            os.path.join(QgsApplication.prefixPath(), "share", "qgis", "python", "plugins"),
            os.path.expanduser("~/.local/share/QGIS/QGIS3/profiles/default/python/plugins"),
        ]
    for p in paths:
        exists = os.path.exists(p)
        print(f"  {'[OK]' if exists else '[MISSING]'} {p}")

    print("\n" + "=" * 60)
    print("Environment check completed.")
    print("=" * 60)

if __name__ == "__main__":
    QgsApplication.setPrefixPath(None, True)
    app = QgsApplication([], False)
    app.initQgis()
    try:
        run_environment_check()
    finally:
        app.exitQgis()
```

### 19.2 一键环境检测（PowerShell，Windows）

```powershell
<#
.SYNOPSIS
    QGIS 环境一键检测脚本
.DESCRIPTION
    检测 QGIS 安装、Python 绑定、qgis_process、环境变量等
#>

$ErrorActionPreference = "Continue"

Write-Host "=== QGIS Environment Check (Windows) ===" -ForegroundColor Cyan

# 1. 查找 QGIS
Write-Host "`n[1] Locating QGIS..." -ForegroundColor Yellow
$qgisPaths = @(
    "C:\Program Files\QGIS*",
    "C:\OSGeo4W\apps\qgis",
    "C:\OSGeo4W\apps\qgis-ltr",
    "C:\OSGeo4W\apps\qgis-dev"
)

$foundQgis = $null
foreach ($pathPattern in $qgisPaths) {
    $matches = Get-Item $pathPattern -ErrorAction SilentlyContinue
    foreach ($m in $matches) {
        $bat = Join-Path $m.FullName "bin\python-qgis.bat"
        if (-not (Test-Path $bat)) {
            $bat = "C:\OSGeo4W\bin\python-qgis.bat"
        }
        if (Test-Path $bat) {
            $foundQgis = @{ Path = $m.FullName; PythonBat = $bat }
            break
        }
    }
    if ($foundQgis) { break }
}

if ($foundQgis) {
    Write-Host "  QGIS Path: $($foundQgis.Path)"
    Write-Host "  Python BAT: $($foundQgis.PythonBat)"
} else {
    Write-Host "  [ERROR] QGIS not found!" -ForegroundColor Red
    exit 1
}

# 2. 版本检查
Write-Host "`n[2] Checking QGIS version..." -ForegroundColor Yellow
& $foundQgis.PythonBat -c "from qgis.core import Qgis, QgsApplication; print(f'  Version: {Qgis.version()}'); print(f'  Version Int: {Qgis.QGIS_VERSION_INT}'); print(f'  Qt: {__import__(\"qgis.PyQt.QtCore\", fromlist=[\"QT_VERSION_STR\"]).QT_VERSION_STR}')"

# 3. qgis_process 检查
Write-Host "`n[3] Checking qgis_process..." -ForegroundColor Yellow
$qgisProcess = Get-ChildItem "C:\OSGeo4W\bin\qgis_process*.bat" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($qgisProcess) {
    Write-Host "  qgis_process: $($qgisProcess.FullName)"
    & $qgisProcess.FullName --version
} else {
    Write-Host "  [WARN] qgis_process not found" -ForegroundColor Yellow
}

# 4. 环境变量
Write-Host "`n[4] Environment variables..." -ForegroundColor Yellow
$envVars = @("QGIS_PREFIX_PATH", "PYTHONPATH", "PATH", "GDAL_DATA", "PROJ_LIB", "PROJ_DATA")
foreach ($v in $envVars) {
    $val = [Environment]::GetEnvironmentVariable($v)
    if ($val) {
        Write-Host "  $v = $val"
    } else {
        Write-Host "  $v = (not set)" -ForegroundColor DarkGray
    }
}

# 5. Processing 算法数
Write-Host "`n[5] Processing algorithms..." -ForegroundColor Yellow
& $foundQgis.PythonBat -c "
from qgis.core import QgsApplication, Qgis
QgsApplication.setPrefixPath(None, True)
app = QgsApplication([], False)
app.initQgis()
try:
    registry = QgsApplication.processingRegistry()
    providers = registry.providers()
    print(f'  Providers: {len(providers)}')
    for p in providers:
        print(f'    {p.id()}: {len(p.algorithms())} algorithms')
finally:
    app.exitQgis()
"

Write-Host "`n=== Check completed ===" -ForegroundColor Cyan
```

---

## 20. 从源码构建 QGIS

> 通常不需要从源码构建，除非需要最新功能或参与 QGIS 开发。以下为各平台构建步骤摘要。

### 20.1 构建依赖完整列表

**必需构建工具：**

| 依赖 | 最低版本 |
|------|----------|
| CMake | >= 3.22.0 |
| Flex | >= 2.5.6 |
| Bison | >= 2.4 |
| Python | >= 3.11 |

**必需构建依赖：**

| 依赖 | 最低版本 | 备注 |
|------|----------|------|
| Qt | >= 6.6.0 | master 分支（QGIS 4.0）使用 Qt6 |
| Proj | >= 8.1.0 | — |
| GEOS | >= 3.9 | — |
| Sqlite3 | >= 3.0.0 | — |
| SpatiaLite | >= 4.2.0 | — |
| libspatialindex | — | 无版本约束 |
| GDAL/OGR | >= 3.2.0 | — |
| Qwt | >= 5.0 & (< 6.1 with internal QwtPolar) | — |
| expat | >= 1.95 | — |
| QScintilla2 | — | 无版本约束 |
| QCA | — | 无版本约束 |
| qtkeychain | >= 0.5 | — |
| libzip | — | 无版本约束 |
| protobuf | — | 无版本约束 |

**可选依赖：**

| 依赖 | 最低版本 | 用途 |
|------|----------|------|
| GRASS | >= 7.0.0 | GRASS providers 和 plugin |
| GSL | >= 1.8 | georeferencer |
| PostgreSQL | >= 8.0.x | PostGIS 支持 |
| gpsbabel | — | gps plugin |
| SIP | >= 4.12 | Python 支持 |
| PyQt | >= 5.3 | 必须匹配 Qt 版本 |
| FastCGI | — | qgis mapserver |
| Oracle OCI library | — | oracle provider |
| SFCGAL | >= 2.0 | SFCGAL 支持 |
| GeographicLib | — | magnetic model 支持 |

### 20.2 CMake 关键构建标志

| 标志 | 说明 |
|------|------|
| `WITH_3D` | 是否构建 QGIS 3D 库 |
| `WITH_ANALYSIS` | 是否构建 QGIS 分析库 |
| `WITH_AUTH` | 是否构建 QGIS 认证方法 |
| `WITH_BINDINGS` | 是否构建 Python 绑定 |
| `WITH_COPC` | 是否构建 Cloud Optimized Point Cloud (COPC) 支持 |
| `WITH_DESKTOP` | 是否构建 QGIS 桌面版 |
| `WITH_EPT` | 是否构建 Entwine Point Cloud (EPT) 支持 |
| `WITH_GRASS${GRASS_CACHE_VERSION}` | 是否构建 GRASS 插件 |
| `WITH_GUI` | 是否构建 QGIS GUI 库 |
| `WITH_HANA` | 是否构建 SAP HANA Spatial 支持 |
| `WITH_ORACLE` | 是否构建 Oracle 支持 |
| `WITH_PDAL` | 是否构建 PDAL 支持 |
| `WITH_POSTGRESQL` | 是否构建 POSTGRESQL 支持 |
| `WITH_PYTHON` | 是否构建 Python 支持（禁用后将禁用 processing） |
| `WITH_QGIS_PROCESS` | 是否构建独立的 "qgis_process" 工具 |
| `WITH_QSPATIALITE` | 是否构建 QSPATIALITE sql 驱动 |
| `WITH_SERVER` | 是否构建 QGIS 服务器 |
| `WITH_SPATIALITE` | 是否构建 Spatialite 支持 |
| `WITH_SERVER_LANDINGPAGE_WEBAPP` | 启用 QGIS Server Landing Page/Catalog Webapp |
| `WITH_VCPKG` | 启用 vcpkg 依赖管理 |
| `WITH_QTWEBENGINE` | Qt WebEngine 支持 |
| `CMAKE_BUILD_TYPE` | 设为 `Debug` 或 `RelWithDebInfo` 以启用调试 |
| `CMAKE_INSTALL_PREFIX` | 安装路径前缀 |
| `ENABLE_TESTS` | 设为 `TRUE` 以启用测试 |
| `VCPKG_TARGET_TRIPLET` | vcpkg 目标 triplet |
| `VCPKG_HOST_TRIPLET` | vcpkg 主机 triplet |

提取完整标志列表的命令：`cmake .. -N -LH | grep -B1 WITH_`

### 20.3 获取源码

```bash
cd ${HOME}/dev/cpp
git clone https://github.com/qgis/QGIS.git          # 匿名检出
git clone git@github.com:qgis/QGIS.git              # 开发者检出
```

### 20.4 GNU/Linux 构建

```bash
# ccache 设置（可选但推荐）
sudo ln -s /usr/bin/ccache gcc
sudo ln -s /usr/bin/ccache g++

mkdir -p ${HOME}/dev/cpp
cd ${HOME}/dev/cpp
mkdir -p ${HOME}/apps

cd QGIS
mkdir build-master
cd build-master

# 交互式配置（按 'c' 配置，'e' 忽略错误，'g' 生成，'q' 退出）
ccmake ..
# 或命令行配置
cmake -D CMAKE_BUILD_TYPE=Debug -D CMAKE_INSTALL_PREFIX=${HOME}/apps ..

make -jX                    # X 为可用核心数
./output/bin/qgis           # 直接从构建目录运行
make install                # 安装
$HOME/apps/bin/qgis         # 运行已安装的
sudo ldconfig               # 共享库错误处理
```

**使用 Ninja 构建：**
```bash
ccmake -G Ninja ..
# 或
cmake -G Ninja -D CMAKE_BUILD_TYPE=Debug -D CMAKE_INSTALL_PREFIX=${HOME}/apps ..
ninja
ninja install
ninja qgis                  # 构建特定目标
ninja pycore
ninja qgis_desktop
```

**Linux vcpkg 构建：**
```bash
cmake -S . -B ./build-x64-linux -GNinja \
      -DCMAKE_BUILD_TYPE=Debug \
      -DWITH_VCPKG=ON \
      -DWITH_BINDINGS=ON \
      -DVCPKG_TARGET_TRIPLET=x64-linux-dynamic-release \
      -DVCPKG_HOST_TRIPLET=x64-linux-dynamic-release
cmake --build ./build-x64-linux
```

### 20.5 Windows - MSVC 构建

**必需工具：**
- Visual Studio 2022 Community（"Desktop Development with C++"）
- CMake (v3.31.4+)
- Cygwin（bison, flex, git）
- OSGeo4W（Advanced Install 安装 `qgis-dev-deps`，**不要**安装 msinttypes 包）
- ninja (>= 1.10，复制到 `C:\OSGeo4W\bin\`)

```cmd
cd C:\OSGeo4W
git clone git://github.com/qgis/QGIS.git
cd QGIS
git config core.filemode false
mkdir osgeo4w-build
cd osgeo4w-build
curl -JLO https://raw.githubusercontent.com/jef-n/OSGeo4W/refs/heads/master/bootstrap.cmd
curl -JLO https://raw.githubusercontent.com/jef-n/OSGeo4W/refs/heads/master/bootstrap.sh
bootstrap.cmd qgis-dev
```

### 20.6 Windows - vcpkg 构建

```powershell
# 使用 SDK（推荐）
cmake -S . -B build `
      -DSDK_PATH="path/to/vcpkg-export-[date]" `
      -DVCPKG_TARGET_TRIPLET=x64-windows-release `
      -DFLEX_EXECUTABLE="path/to/flex-executable" `
      -DBISON_EXECUTABLE="path/to/bison-executable"
cmake --build build --config Release

# 本地构建所有依赖
cmake -S . -B build `
      -D WITH_VCPKG=ON `
      -D VCPKG_TARGET_TRIPLET=x64-windows-release `
      -D VCPKG_HOST_TRIPLET=x64-windows-release
```

### 20.7 macOS 构建

**Mac Packager 方式：**
```bash
sudo xcode-select --install
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/master/install.sh)"
brew install git cmake ninja pkg-config wget bash-completion curl gnu-sed coreutils ccache libtool help2man autoconf automake pandoc draco
```

从 `https://qgis.org/downloads-list/#macos/deps` 下载 QGIS-Deps 安装到 `/opt/`。

```bash
QGIS_DEPS_VERSION=0.9; QT_VERSION=5.15.2; \
PATH=/opt/QGIS/qgis-deps-${QGIS_DEPS_VERSION}/stage/bin:$PATH; \
cmake -D CMAKE_INSTALL_PREFIX=~/Applications -D CMAKE_BUILD_TYPE=Release \
      -D QGIS_MAC_DEPS_DIR=/opt/QGIS/qgis-deps-${QGIS_DEPS_VERSION}/stage \
      -D CMAKE_PREFIX_PATH=/opt/Qt/${QT_VERSION}/clang_64 ../QGIS
make -j [#cpus]
./output/bin/QGIS.app/Contents/MacOS/QGIS
```

**macOS - vcpkg：**
```bash
export TRIPLET=arm64-osx-dynamic-release   # 或 x64-osx-dynamic-release
cmake -S . -G Ninja -B build \
      -D WITH_VCPKG=ON -D WITH_BINDINGS=ON -D WITH_QTWEBENGINE=OFF \
      -D VCPKG_TARGET_TRIPLET="$TRIPLET" -D VCPKG_HOST_TRIPLET="$TRIPLET"
cmake --build build --config RelWithDebInfo
export PYTHONHOME=$(pwd)/build/vcpkg_installed/$TRIPLET
./build/output/Contents/MacOS/qgis
```

### 20.8 重要构建注意事项

1. **Qt5 → Qt6 迁移**：不要重用现有 Qt5 构建目录，构建目录必须完全为空
2. **Windows OSGeo4W**：不要安装 msinttypes 包（会与 Visual Studio 的 stdint.h 冲突，破坏 virtual layer provider 构建）
3. **macOS**：配置后检查所有库从 QGIS-Deps `/opt/QGIS` 获取，而非系统 `/usr/lib`、Homebrew `/usr/local/` 或 Frameworks `/Library/Frameworks/`（特别检查 Proj、GDAL、sqlite3、Python）
4. **libqgis1-dev 冲突**：如已安装需先 `dpkg -r libqgis1-dev`
5. **构建加速**：使用 ccache 和 ninja
6. **Nix 运行**：`nix run github:qgis/QGIS#qgis` 或 `nix run github:qgis/QGIS/<BRANCH>#qgis`

---

## 21. QGIS Server 安装

### 21.1 Debian/Ubuntu

```bash
sudo apt update
sudo apt install qgis-server --no-install-recommends --no-install-suggests
# 如需安装服务器 Python 插件
sudo apt install python3-qgis
```

> 安装前请移除从其他仓库安装的所有 QGIS 和 GRASS 包。

### 21.2 Windows (OSGeo4W)

在 OSGeo4W Advanced Install 模式中，`qgis-server` 可作为独立包安装。

### 21.3 Fedora

```bash
sudo dnf install qgis-server
```

### 21.4 QGIS Server 环境变量

| 环境变量 | 用途 |
|---------|------|
| `QGIS_SERVER_LANDING_PAGE_PROJECTS` | Landing Page 显示的项目 |
| `QGIS_SERVER_TRUST_LAYER_METADATA` | 信任图层元数据（提升性能） |
| `QGIS_SERVER_PARALLEL_RENDERING` | 启用并行渲染 |
| `MAX_THREADS` | 并行渲染最大线程数 |
| `QGIS_SERVER_LOG_LEVEL` | 日志级别（0-4） |
| `QGIS_SERVER_LOG_FILE` | 日志文件路径 |
| `QGIS_AUTH_DB_DIR_PATH` | 认证数据库目录 |

---

## 22. 常见问题排查

### 22.1 ImportError: No module named qgis.core

**原因**：Python 找不到 QGIS 模块，PYTHONPATH 未正确设置。

**解决**：

| 平台 | 命令 |
|------|------|
| Linux | `export PYTHONPATH=/<qgispath>/share/qgis/python` |
| Windows | `set PYTHONPATH=c:\<qgispath>\python` |
| macOS | `export PYTHONPATH=/<qgispath>/Contents/Resources/python` |

### 22.2 ImportError: libqgis_core.so.3.2.0: cannot open shared object file

**原因**：动态链接库搜索路径未正确设置。

**解决**：

| 平台 | 命令 |
|------|------|
| Linux | `export LD_LIBRARY_PATH=/<qgispath>/lib` |
| Windows | `set PATH=C:\<qgispath>\bin;C:\<qgispath>\apps\<qgisrelease>\bin;%PATH%` |

Windows 中 `<qgisrelease>` 应替换为发布类型：`qgis-ltr`、`qgis`、`qgis-dev`。

### 22.3 Could not connect to display（headless 环境）

**原因**：未设置 Qt 平台插件。

**解决**：
```bash
export QT_QPA_PLATFORM=offscreen
```

### 22.4 QGIS 模块冲突（脚本命名为 qgis.py）

**原因**：脚本遮蔽了 Python 绑定。

**解决**：将脚本重命名为非 `qgis.py` 的名称。

### 22.5 Windows pyrcc5 报错 "Windows cannot access the specified device"

**原因**：PATH 未正确配置。

**解决**：使用 OSGeo4W Shell 运行，或手动在 PATH 中添加 `<QGIS Install Directory>\bin`。

### 22.6 Flatpak 安装 Python 包报错 "runtime not installed"

**原因**：缺少 KDE SDK runtime。

**解决**：
```bash
flatpak install runtime/org.kde.Sdk/x86_64/VERSION
```

### 22.7 GPG 密钥验证失败（Debian/Ubuntu）

**原因**：密钥过期或未正确添加。

**解决**：
```bash
sudo wget -O /etc/apt/keyrings/qgis-archive-keyring.gpg https://download.qgis.org/downloads/qgis-archive-keyring.gpg
sudo apt update
```

### 22.8 多版本 QGIS 冲突（Windows）

**原因**：同时安装独立安装器和 OSGeo4W 版本，PATH 冲突。

**解决**：
- 推荐只用 OSGeo4W 管理所有 QGIS 版本
- 或卸载独立安装器版本
- 使用对应的 `python-qgis.bat` / `python-qgis-ltr.bat` / `python-qgis-dev.bat` 选择版本

### 22.9 Qt5 → Qt6 迁移问题（QGIS 3.x → 4.x）

**原因**：QGIS 4.0 起仅支持 Qt6，部分 API 变更。

**解决**：
- 枚举访问：`Qt.AlignCenter` → `Qt.AlignmentFlag.AlignCenter`
- 类访问：`QApplication` → `QGuiApplication`（部分场景）
- 使用 `qgis.PyQt` 兼容导入路径：`from qgis.PyQt.QtWidgets import ...`

### 22.10 libqgis1-dev 冲突（Linux 源码构建）

**原因**：已安装旧版开发库。

**解决**：
```bash
sudo dpkg -r libqgis1-dev
```

---

## 关键外部资源

| 资源 | 链接 |
|------|------|
| QGIS 官网 | `https://qgis.org/` |
| QGIS 安装指南 | `https://qgis.org/resources/installation-guide/` |
| QGIS 下载页 | `https://qgis.org/download/` |
| QGIS GitHub 仓库 | `https://github.com/qgis/QGIS` |
| QGIS GitHub INSTALL.md | `https://raw.githubusercontent.com/qgis/QGIS/master/INSTALL.md` |
| PyQGIS Developer Cookbook | `https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/` |
| QGIS C++ API | `https://api.qgis.org/api/3.44/` |
| PyQGIS API (3.44) | `https://qgis.org/pyqgis/3.44/` |
| qgis.core 模块 | `https://qgis.org/pyqgis/3.44/core` |
| qgis.gui 模块 | `https://qgis.org/pyqgis/3.44/gui` |
| QgisInterface | `https://qgis.org/pyqgis/3.44/gui/QgisInterface.html` |
| QgsApplication | `https://qgis.org/pyqgis/3.44/core/QgsApplication.html` |
| Plugin Repository | `https://plugins.qgis.org/` |
| qgis-plugin-ci | `https://opengisch.github.io/qgis-plugin-ci/` |
| 发布路线图 | `https://www.qgis.org/en/site/getinvolved/development/roadmap.html` |
| qgis_process 文档 | `https://docs.qgis.org/3.44/en/docs/user_manual/processing/standalone.html` |
| IDE 调试文档 | `https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/plugins/ide_debugging.html` |
| qgis man page | `https://linuxcommandlibrary.com/man/qgis` |

---

> **本文件定位**：当用户需要进行 QGIS 安装、环境配置、版本管理、IDE 调试、源码构建、Server 部署、数据库连接、Python 包管理、更新检查等任何环境相关操作时，**必须首先查阅本文件**。本文件是 qgis-plugin-builder 技能的权威环境参考。
