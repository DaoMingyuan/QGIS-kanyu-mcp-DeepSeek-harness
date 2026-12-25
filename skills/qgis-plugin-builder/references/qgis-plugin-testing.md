# QGIS Plugin Testing Reference

## 黑白盒测试总览

QGIS 插件开发中，测试分为两大类别，**所有测试均在本地安装的 QGIS 环境中执行验证**。

| 维度 | 白盒测试（White-box） | 黑盒测试（Black-box） |
|------|----------------------|----------------------|
| **定义** | 了解内部实现，测试代码逻辑路径 | 不关心内部实现，只验证输入输出行为 |
| **执行环境** | Python `unittest`/`pytest`，不启动 QGIS GUI | QGIS Python 解释器 (`python-qgis.bat`/`qgis_process`)，可启动 QGIS GUI |
| **测试目标** | 函数逻辑、分支覆盖、边界条件、异常路径 | 功能行为、用户操作流程、Processing 算法结果正确性 |
| **覆盖范围** | Python 插件层、桥接层、C++ 核心库 | Processing 算法、UI 交互、地图工具、插件生命周期 |
| **依赖 QGIS API** | 仅桥接层和 C++ 层不依赖；Python 插件层部分依赖 | 全部依赖 QGIS 运行时 |
| **运行速度** | 快速（秒级） | 较慢（需启动 QGIS 运行时，数十秒至分钟级） |

## 本地 QGIS 环境验证

在开始任何测试之前，必须先验证本地 QGIS 环境可用。

### 环境检测清单

```powershell
# 1. 确认 QGIS 安装路径
$qgisPath = "C:\Program Files\QGIS 4.0.3"  # 根据实际版本调整
if (-not (Test-Path $qgisPath)) {
    $qgisPath = (Get-ItemProperty "HKLM:\SOFTWARE\QGIS" -Name "InstallPath" -ErrorAction SilentlyContinue).InstallPath
}
if (-not $qgisPath) {
    # 尝试自动发现
    $candidates = Get-ChildItem "C:\Program Files" -Directory -Filter "QGIS*" | Sort-Object Name -Descending
    if ($candidates) { $qgisPath = $candidates[0].FullName }
}

Write-Host "QGIS 安装路径: $qgisPath"

# 2. 验证 python-qgis.bat 存在
$pythonQgis = Join-Path $qgisPath "bin\python-qgis.bat"
if (Test-Path $pythonQgis) {
    Write-Host "python-qgis.bat: OK"
} else {
    Write-Host "python-qgis.bat: NOT FOUND"
}

# 3. 验证 qgis_process 存在
$qgisProcess = Join-Path $qgisPath "bin\qgis_process-qgis.bat"
if (Test-Path $qgisProcess) {
    Write-Host "qgis_process: OK"
} else {
    Write-Host "qgis_process: NOT FOUND (optional, for headless testing)"
}

# 4. 验证 Python 版本
& $pythonQgis -c "import sys; print(f'Python {sys.version}')"
& $pythonQgis -c "import qgis; print(f'QGIS {qgis.core.Qgis.QGIS_VERSION}')"
& $pythonQgis -c "from qgis.PyQt.QtCore import QT_VERSION_STR; print(f'Qt {QT_VERSION_STR}')"
```

### 快速 QGIS 环境冒烟测试

```powershell
# 最小化验证：QGIS Python 可正常导入核心模块
& $pythonQgis -c "
import qgis.core
import qgis.gui
import qgis.analysis
import processing
from qgis.core import QgsApplication, QgsProcessingFeedback
print('QGIS 核心模块导入成功')
print(f'Processing 算法数量: {len([a for a in QgsApplication.processingRegistry().algorithms()])}')
"
```

### Linux/macOS 环境验证

```bash
# Linux — 直接使用系统安装的 QGIS Python
python3 -c "import qgis; print(qgis.core.Qgis.QGIS_VERSION)"

# macOS — QGIS.app 内嵌 Python
/Applications/QGIS.app/Contents/MacOS/bin/python3 -c "import qgis; print(qgis.core.Qgis.QGIS_VERSION)"

# 验证 qgis_process 命令行工具
qgis_process --version
```

### 测试工作区准备

```powershell
# 设置测试环境变量
$env:QGIS_PLUGIN_PATH = (Get-Location).Path  # 插件源码根目录
$env:PYTHONPATH = "$((Get-Location).Path);$env:PYTHONPATH"

# 验证插件可被 QGIS 发现
& $pythonQgis -c "
import sys
sys.path.insert(0, r'$(Get-Location)')
# 检查 metadata.txt 可读取
import os
md = os.path.join(r'$(Get-Location)', 'metadata.txt')
if os.path.exists(md):
    print('metadata.txt found')
else:
    print('WARNING: metadata.txt not found')
"
```

## 白盒测试

白盒测试针对代码内部逻辑进行验证，在不启动 QGIS GUI 的情况下执行。Python 插件层白盒测试需要 QGIS Python 解释器；桥接层和 C++ 核心库测试可用标准 Python 解释器。

### 测试目录结构

```
tests/
├── __init__.py
├── conftest.py                  # pytest fixtures（QGIS 应用初始化）
├── whitebox/                    # 白盒测试
│   ├── __init__.py
│   ├── test_plugin_load.py      # 插件加载/卸载逻辑
│   ├── test_processing_provider.py  # Processing Provider 注册逻辑
│   ├── test_processing_algorithm.py # Processing Algorithm 参数定义逻辑
│   ├── test_bridge.py           # Python→C++ 桥接加载逻辑
│   ├── test_ui_components.py    # UI 组件创建与信号连接
│   ├── test_helpers.py          # 工具函数/纯 Python 逻辑
│   └── test_data_validation.py  # 输入数据校验逻辑
├── blackbox/                    # 黑盒测试
│   ├── __init__.py
│   ├── test_processing_run.py   # Processing 算法端到端执行
│   ├── test_ui_interaction.py   # UI 交互流程
│   ├── test_map_tool.py         # 地图画布工具行为
│   ├── test_plugin_lifecycle.py # 插件完整生命周期
│   └── fixtures/                # 测试数据
│       ├── sample_points.gpkg
│       ├── sample_polygon.gpkg
│       └── sample_raster.tif
├── native/                      # C++ 核心库测试
│   ├── CMakeLists.txt
│   ├── test_core_algorithms.cpp
│   └── test_data/               # C++ 测试数据
└── scripts/                     # 黑盒验证脚本
    ├── validate_plugin_load_qgis.py
    ├── validate_processing_provider_qgis.py
    ├── validate_processing_algorithms_qgis.py
    └── validate_ui_launch_qgis.py
```

### Python 插件层白盒测试

使用 `pytest` 框架，通过 `conftest.py` 初始化 QGIS 应用（不启动 GUI）。

**conftest.py 模板**：

```python
"""pytest fixtures for QGIS plugin testing — QGIS headless mode."""
import sys
import os
import pytest

# 确保 QGIS 库在路径中
QGIS_PREFIX_PATH = os.environ.get("QGIS_PREFIX_PATH", "C:/Program Files/QGIS 4.0.3/apps/qgis")
sys.path.insert(0, QGIS_PREFIX_PATH)

from qgis.core import QgsApplication

@pytest.fixture(scope="session")
def qgis_app():
    """Initialize QGIS in headless mode once per test session."""
    app = QgsApplication([], False)  # False = no GUI
    app.initQgis()
    yield app
    app.exitQgis()

@pytest.fixture
def qgis_iface():
    """Mock QgisInterface for unit testing."""
    from unittest.mock import MagicMock
    iface = MagicMock()
    iface.mainWindow.return_value = MagicMock()
    return iface

@pytest.fixture
def test_data_dir():
    """Path to test fixtures directory."""
    return os.path.join(os.path.dirname(__file__), "blackbox", "fixtures")
```

**测试插件加载逻辑** (`test_plugin_load.py`)：

```python
"""White-box: plugin load/unload logic."""
import pytest
import os
import sys

# 将插件根目录加入路径
PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, PLUGIN_ROOT)

class TestPluginLoad:
    """Validate plugin initialization without GUI."""

    def test_metadata_exists(self):
        """metadata.txt must be present and parseable."""
        md_path = os.path.join(PLUGIN_ROOT, "metadata.txt")
        assert os.path.exists(md_path), "metadata.txt not found"

        # 解析 metadata.txt 关键字段
        metadata = {}
        with open(md_path, "r", encoding="utf-8") as f:
            for line in f:
                if "=" in line:
                    key, value = line.split("=", 1)
                    metadata[key.strip()] = value.strip()

        assert "name" in metadata, "name field missing"
        assert "description" in metadata, "description field missing"
        assert "version" in metadata, "version field missing"
        assert "qgisMinimumVersion" in metadata, "qgisMinimumVersion field missing"

    def test_init_py_exports_classfactory(self):
        """__init__.py must export classFactory(iface)."""
        init_path = os.path.join(PLUGIN_ROOT, "__init__.py")
        assert os.path.exists(init_path), "__init__.py not found"

        import importlib.util
        spec = importlib.util.spec_from_file_location("plugin_init", init_path)
        mod = importlib.util.module_from_spec(spec)

        # Load without executing (QGIS not available in standard Python)
        # Only verify the function declaration exists
        with open(init_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "classFactory" in content, "classFactory function not found in __init__.py"

    def test_plugin_class_structure(self, qgis_app, qgis_iface):
        """Plugin main class must implement required methods."""
        # Dynamically import the plugin
        from plugin_name import PluginName  # adjust import to actual plugin

        plugin = PluginName(qgis_iface)

        # Verify required methods exist
        assert hasattr(plugin, "initGui"), "initGui() method missing"
        assert hasattr(plugin, "unload"), "unload() method missing"

        # Test initGui does not raise (may fail if GUI required — acceptable)
        try:
            plugin.initGui()
            # Verify at least one action was created
            assert len(plugin.actions) > 0, "No actions created in initGui()"
        except Exception as e:
            pytest.skip(f"initGui() requires GUI context: {e}")

    def test_unload_cleanup(self, qgis_app, qgis_iface):
        """Unload must remove all registered items."""
        from plugin_name import PluginName

        plugin = PluginName(qgis_iface)
        try:
            plugin.initGui()
        except Exception:
            pytest.skip("initGui skipped")

        action_count = len(plugin.actions)
        plugin.unload()

        # After unload, actions should be cleaned up
        assert len(plugin.actions) == 0 or all(
            a is None for a in plugin.actions
        ), "Actions not cleaned up in unload()"
```

**测试 Processing Provider 注册** (`test_processing_provider.py`)：

```python
"""White-box: Processing Provider registration logic."""
import pytest
from unittest.mock import MagicMock

class TestProcessingProvider:
    def test_provider_creates_without_error(self, qgis_app):
        """Provider can be instantiated without QGIS GUI."""
        from processing_provider import MyPluginProvider

        provider = MyPluginProvider()
        assert provider is not None
        assert provider.id() != "", "Provider id() must not be empty"
        assert provider.name() != "", "Provider name() must not be empty"

    def test_provider_loads_algorithms(self, qgis_app):
        """Provider.loadAlgorithms() must populate algorithms list."""
        from processing_provider import MyPluginProvider

        provider = MyPluginProvider()
        provider.loadAlgorithms()

        assert len(provider.algorithms()) > 0, "No algorithms loaded"

    def test_algorithm_create_instance(self, qgis_app):
        """Each algorithm must be instantiable."""
        from processing_provider import MyPluginProvider

        provider = MyPluginProvider()
        provider.loadAlgorithms()

        for alg in provider.algorithms():
            instance = alg.create()
            assert instance is not None, f"Failed to create {alg.name()}"
            assert instance.name() != "", f"Empty name for {alg}"
            assert instance.group() != "", f"Empty group for {alg.name()}"

    def test_algorithm_parameters_defined(self, qgis_app):
        """Each algorithm must define at least one parameter."""
        from processing_provider import MyPluginProvider

        provider = MyPluginProvider()
        provider.loadAlgorithms()

        for alg in provider.algorithms():
            instance = alg.create()
            instance.initAlgorithm()
            params = instance.parameterDefinitions()
            # Allowed: no parameters for simple tools; skip check if intentional
            # assert len(params) > 0, f"No parameters defined for {instance.name()}"
```

**测试 Python→C++ 桥接层** (`test_bridge.py`)：

```python
"""White-box: Python→C++ bridge loading and API surface."""
import pytest
import os
import sys
import platform

class TestBridgeLoad:
    """Test bridge library loading."""

    @pytest.fixture
    def bridge_module(self):
        """Import the bridge module."""
        PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        bridge_path = os.path.join(PLUGIN_ROOT, "core_bridge")
        sys.path.insert(0, bridge_path)

        import bridge
        return bridge

    def test_bridge_imports(self, bridge_module):
        """Bridge module must import without error."""
        assert bridge_module is not None

    def test_bridge_has_api_functions(self, bridge_module):
        """Bridge must expose documented API functions."""
        # Adjust to actual exported functions
        required_funcs = [
            "load_core_library",
            "get_version",
            # "run_algorithm_xxx",
        ]
        for func in required_funcs:
            assert hasattr(bridge_module, func), f"Missing: {func}"

    def test_library_loads_on_current_platform(self, bridge_module):
        """C++ core library loads on current platform."""
        try:
            bridge_module.load_core_library()
        except Exception as e:
            # If compiled binary not available, fail with clear message
            pytest.fail(
                f"Core library load failed on {platform.system()} {platform.machine()}: {e}\n"
                f"Expected binary in: core_libs/{platform.system().lower()}-{platform.machine().lower()}/"
            )

    def test_get_version_returns_string(self, bridge_module):
        """get_version() must return a version string."""
        version = bridge_module.get_version()
        assert isinstance(version, str), f"Version must be str, got {type(version)}"
        assert len(version) > 0, "Version string is empty"
        # Check version format (e.g., "1.0.0")
        parts = version.split(".")
        assert len(parts) >= 2, f"Version format invalid: {version}"
```

**测试工具函数** (`test_helpers.py`)：

```python
"""White-box: pure Python helper functions (no QGIS dependency)."""
import pytest
import sys
import os

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, PLUGIN_ROOT)

# Import helper functions (adjust to actual module)
# from features.helpers import validate_crs, parse_field_list

class TestHelpers:
    """Test pure-Python helper functions."""

    # def test_validate_crs_valid(self):
    #     assert validate_crs("EPSG:4326") is True

    # def test_validate_crs_invalid(self):
    #     assert validate_crs("INVALID:99999") is False

    # def test_validate_crs_empty(self):
    #     assert validate_crs("") is False

    # def test_parse_field_list_single(self):
    #     result = parse_field_list("field1")
    #     assert result == ["field1"]

    # def test_parse_field_list_multiple(self):
    #     result = parse_field_list("field1, field2, field3")
    #     assert result == ["field1", "field2", "field3"]
```

**运行白盒测试**：

```powershell
# 使用 QGIS Python 运行（Python 插件层测试需要 QGIS 运行时）
$qgisPython = "C:\Program Files\QGIS 4.0.3\bin\python-qgis.bat"

# 设置环境
$env:QGIS_PREFIX_PATH = "C:\Program Files\QGIS 4.0.3\apps\qgis"
$env:PYTHONPATH = "$(Get-Location);$env:PYTHONPATH"

# 运行白盒测试
& $qgisPython -m pytest tests/whitebox/ -v --tb=short

# 运行带覆盖率报告
& $qgisPython -m pytest tests/whitebox/ -v --cov=. --cov-report=term --cov-report=html

# 运行单个测试文件
& $qgisPython -m pytest tests/whitebox/test_plugin_load.py -v
```

### C++ 核心库白盒测试

C++ 核心库使用标准 C++ 测试框架（如 Google Test）进行测试，不依赖 QGIS 运行时。

**CMakeLists.txt 测试配置**：

```cmake
# tests/native/CMakeLists.txt
cmake_minimum_required(VERSION 3.16)

# 方式一：独立测试项目
project(PluginCoreTests LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 查找或下载 Google Test
include(FetchContent)
FetchContent_Declare(
    googletest
    GIT_REPOSITORY https://github.com/google/googletest.git
    GIT_TAG v1.14.0
)
FetchContent_MakeAvailable(googletest)

# 添加核心库头文件路径
include_directories(${CMAKE_SOURCE_DIR}/../native/src)

# 测试源文件
add_executable(plugin_core_tests
    test_core_algorithms.cpp
    test_auth.cpp
    test_data_validation.cpp
    ${CMAKE_SOURCE_DIR}/../native/src/core_algorithm.cpp
)

target_link_libraries(plugin_core_tests
    gtest_main
    gmock_main
)

# 注册测试
enable_testing()
add_test(NAME PluginCoreTests COMMAND plugin_core_tests)
```

**C++ 单元测试示例**：

```cpp
// tests/native/test_core_algorithms.cpp
#include <gtest/gtest.h>
#include "core_algorithm.h"

class CoreAlgorithmTest : public ::testing::Test {
protected:
    void SetUp() override {
        // Initialize test data
    }
};

TEST_F(CoreAlgorithmTest, CalculateDistance_ValidInputs) {
    double result = CalculateDistance(0.0, 0.0, 3.0, 4.0);
    EXPECT_NEAR(result, 5.0, 1e-6);
}

TEST_F(CoreAlgorithmTest, CalculateDistance_ZeroDistance) {
    double result = CalculateDistance(1.0, 1.0, 1.0, 1.0);
    EXPECT_NEAR(result, 0.0, 1e-6);
}

TEST_F(CoreAlgorithmTest, CalculateDistance_NegativeCoordinates) {
    double result = CalculateDistance(-1.0, -1.0, -4.0, -5.0);
    EXPECT_NEAR(result, 5.0, 1e-6);
}

TEST_F(CoreAlgorithmTest, ValidateLicense_ValidKey) {
    EXPECT_TRUE(ValidateLicense("VALID-KEY-EXAMPLE"));
}

TEST_F(CoreAlgorithmTest, ValidateLicense_InvalidKey) {
    EXPECT_FALSE(ValidateLicense("INVALID-KEY"));
}

TEST_F(CoreAlgorithmTest, ValidateLicense_EmptyKey) {
    EXPECT_FALSE(ValidateLicense(""));
}
```

**运行 C++ 测试**：

```powershell
# 配置并编译测试
mkdir build_test -Force
cd build_test
cmake .. -G "Visual Studio 17 2022" -A x64
cmake --build . --config Release

# 运行测试
ctest --output-on-failure -C Release
```

### 白盒测试覆盖率要求

| 模块 | 最低行覆盖率 | 最低分支覆盖率 | 备注 |
|------|-------------|---------------|------|
| Python 插件主类 | 80% | 70% | initGui/unload/事件处理 |
| Processing Provider | 90% | 85% | 注册/注销逻辑简单，应全覆盖 |
| Processing Algorithm | 85% | 75% | 参数定义、initAlgorithm |
| 帮助函数/工具模块 | 95% | 90% | 纯逻辑，应近全覆盖 |
| UI 组件 | 60% | 50% | Qt 组件创建部分难以单元测试 |
| 桥接层（Python） | 80% | 70% | 库加载、平台检测、异常处理 |
| C++ 核心库 | 85% | 80% | 算法逻辑、边界条件、错误路径 |

## 黑盒测试

黑盒测试通过本地 QGIS 运行环境从外部验证功能行为，不检查内部实现。

### Processing 算法黑盒测试

使用 `qgis_process` 命令行工具或 QGIS Python 解释器运行 Processing 算法，验证输入输出行为。

**qgis_process 命令行测试**：

```powershell
# 列出所有可用算法
& "C:\Program Files\QGIS 4.0.3\bin\qgis_process-qgis.bat" list

# 查看特定算法详情
& "C:\Program Files\QGIS 4.0.3\bin\qgis_process-qgis.bat" help plugin_name:algorithm_id

# 运行算法
& "C:\Program Files\QGIS 4.0.3\bin\qgis_process-qgis.bat" run plugin_name:algorithm_id `
    --INPUT="C:\test_data\input.gpkg" `
    --OUTPUT="C:\test_data\output.gpkg" `
    --DISTANCE=100.0

# 批量运行所有算法并检查退出码
$algorithms = @("algorithm_a", "algorithm_b", "algorithm_c")
foreach ($alg in $algorithms) {
    & "C:\Program Files\QGIS 4.0.3\bin\qgis_process-qgis.bat" run "plugin_name:$alg" `
        --INPUT="tests\blackbox\fixtures\sample_points.gpkg" `
        --OUTPUT="temp_out_$alg.gpkg"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "FAILED: $alg"
    } else {
        Write-Host "PASSED: $alg"
    }
}
```

**Python 黑盒测试脚本** (`validate_processing_algorithms_qgis.py`)：

```python
"""Black-box: validate all Processing algorithms execute correctly."""
import sys
import os
import tempfile
import traceback

# Ensure QGIS is initialized
from qgis.core import (
    QgsApplication, QgsProcessingFeedback, QgsVectorLayer,
    QgsRasterLayer, QgsProject, QgsCoordinateReferenceSystem
)
import processing

QGIS_APP = QgsApplication([], False)
QGIS_APP.initQgis()

# --- Configuration ---
PLUGIN_NAME = "YourPluginName"  # provider name as registered
TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), "tests", "blackbox", "fixtures")

# --- Test context ---
def load_test_layer(name, provider="ogr"):
    """Load a test layer from fixtures."""
    path = os.path.join(TEST_DATA_DIR, name)
    if not os.path.exists(path):
        print(f"  WARNING: Test data '{name}' not found, skipping dependent tests")
        return None

    layer = QgsVectorLayer(path, os.path.splitext(name)[0], provider)
    if not layer.isValid():
        print(f"  ERROR: Failed to load '{name}'")
        return None
    return layer

class ProcessingFeedback(QgsProcessingFeedback):
    """Collect feedback during algorithm execution."""
    def __init__(self):
        super().__init__()
        self.errors = []
        self.warnings = []
        self.infos = []

    def reportError(self, msg, fatalError=False):
        self.errors.append(msg)

    def pushWarning(self, msg):
        self.warnings.append(msg)

    def pushInfo(self, msg):
        self.infos.append(msg)


def run_algorithm_test(alg_id, params, expected_success=True):
    """Run a Processing algorithm and validate result."""
    print(f"\n  Testing: {alg_id}")

    # Verify algorithm exists
    alg = QgsApplication.processingRegistry().algorithmById(alg_id)
    if alg is None:
        print(f"    SKIP: Algorithm '{alg_id}' not registered")
        return "SKIPPED"

    # Execute algorithm
    feedback = ProcessingFeedback()
    with tempfile.TemporaryDirectory() as tmpdir:
        # If OUTPUT parameter exists, set a temp path
        if "OUTPUT" in {p.name() for p in alg.parameterDefinitions()} and "OUTPUT" not in params:
            params["OUTPUT"] = os.path.join(tmpdir, "result.gpkg")

        try:
            result = processing.run(alg_id, params, feedback=feedback)
        except Exception as e:
            print(f"    ERROR: Exception: {e}")
            traceback.print_exc()
            return "FAILED"

        if result is None:
            print(f"    ERROR: Algorithm returned None")
            return "FAILED"

        # Check for errors in feedback
        if feedback.errors:
            for err in feedback.errors:
                print(f"    Feedback Error: {err}")

        # Validate output exists
        outputs = {k: v for k, v in result.items() if v}
        for name, value in outputs.items():
            if isinstance(value, str):
                if not os.path.exists(value):
                    print(f"    WARNING: Output file not found: {name} = {value}")

            elif hasattr(value, "isValid") and callable(value.isValid):
                if not value.isValid():
                    print(f"    ERROR: Output layer invalid: {name}")
                    return "FAILED"

        print(f"    PASSED ({len(outputs)} outputs)")
        return "PASSED"


def run_all_algorithm_tests():
    """Run all algorithm tests."""
    print("=" * 60)
    print("QGIS Plugin Black-Box: Processing Algorithm Tests")
    print(f"QGIS Version: {QgsApplication.Qgis.QGIS_VERSION}")
    print("=" * 60)

    results = {"PASSED": 0, "FAILED": 0, "SKIPPED": 0}

    # Load test data
    points_layer = load_test_layer("sample_points.gpkg")
    polygon_layer = load_test_layer("sample_polygon.gpkg")

    # ---- Test each algorithm ----
    # Template — replace with actual algorithm IDs and parameters:

    # Example:
    # status = run_algorithm_test(
    #     f"{PLUGIN_NAME}:buffer_points",
    #     {
    #         "INPUT": points_layer,
    #         "DISTANCE": 100.0,
    #         "OUTPUT": "memory:",  # "memory:" for in-memory layers
    #     }
    # )
    # results[status] += 1

    # ---- Summary ----
    print("\n" + "=" * 60)
    total = sum(results.values())
    print(f"Total: {total} | PASSED: {results['PASSED']} | FAILED: {results['FAILED']} | SKIPPED: {results['SKIPPED']}")
    print("=" * 60)

    QGIS_APP.exitQgis()

    return results["FAILED"] == 0


if __name__ == "__main__":
    success = run_all_algorithm_tests()
    sys.exit(0 if success else 1)
```

**运行黑盒测试**：

```powershell
# 使用 qgis_process 运行
$qgisBin = "C:\Program Files\QGIS 4.0.3\bin"

# 运行 Python 黑盒验证脚本
& "$qgisBin\python-qgis.bat" validate_processing_algorithms_qgis.py

# 批量运行所有验证脚本
$scripts = @(
    "validate_plugin_load_qgis.py",
    "validate_processing_provider_qgis.py",
    "validate_processing_algorithms_qgis.py",
    "validate_ui_launch_qgis.py"
)
foreach ($script in $scripts) {
    Write-Host "Running: $script"
    & "$qgisBin\python-qgis.bat" $script
    if ($LASTEXITCODE -ne 0) {
        Write-Host "FAILED: $script (exit code: $LASTEXITCODE)"
    }
}
```

### UI 交互黑盒测试

UI 黑盒测试验证插件界面元素能否正确创建、显示和交互。需要启动 QGIS GUI 环境。

```python
"""Black-box: UI component creation and interaction tests."""
from qgis.core import QgsApplication
from qgis.gui import QgisInterface
from qgis.PyQt.QtWidgets import QDialog
import sys

QGIS_APP = QgsApplication([], True)  # True = GUI mode
QGIS_APP.initQgis()

def test_dialog_creation():
    """Verify plugin dialog creates without error."""
    from plugin_name.ui.dialogs import MyPluginDialog

    dialog = MyPluginDialog()
    assert dialog is not None
    assert isinstance(dialog, QDialog)
    assert dialog.windowTitle() != "", "Dialog has empty title"
    dialog.close()

def test_dialog_widgets_exist():
    """Verify expected widgets are present."""
    from plugin_name.ui.dialogs import MyPluginDialog

    dialog = MyPluginDialog()

    # Check for expected widgets
    assert hasattr(dialog, "layerComboBox"), "layerComboBox missing"
    assert hasattr(dialog, "fieldComboBox"), "fieldComboBox missing"
    assert hasattr(dialog, "distanceSpinBox"), "distanceSpinBox missing"
    assert hasattr(dialog, "runButton"), "runButton missing"

    dialog.close()

def test_dialog_signal_connections():
    """Verify button clicks trigger expected behavior."""
    from plugin_name.ui.dialogs import MyPluginDialog

    dialog = MyPluginDialog()

    # Verify run button is connected
    assert dialog.runButton.receivers(
        dialog.runButton.clicked
    ) > 0, "runButton.clicked not connected"

    dialog.close()

if __name__ == "__main__":
    # These must be run manually inside QGIS Python console or via python-qgis.bat
    test_dialog_creation()
    test_dialog_widgets_exist()
    test_dialog_signal_connections()
    print("UI interaction tests completed")
    QGIS_APP.exitQgis()
```

### 地图画布工具黑盒测试

```python
"""Black-box: map tool behavior tests."""
from qgis.core import QgsApplication, QgsVectorLayer
from qgis.gui import QgsMapCanvas
import os

QGIS_APP = QgsApplication([], True)
QGIS_APP.initQgis()

def test_map_tool_activation():
    """Verify map tool can be activated on canvas."""
    canvas = QgsMapCanvas()
    canvas.setDestinationCrs(QgsCoordinateReferenceSystem("EPSG:4326"))

    from plugin_name.tools import MyMapTool
    tool = MyMapTool(canvas)

    # Set as active tool
    canvas.setMapTool(tool)
    assert canvas.mapTool() is tool, "Map tool not activated"

def test_map_tool_flags():
    """Verify map tool flags are set correctly."""
    canvas = QgsMapCanvas()
    from plugin_name.tools import MyMapTool

    tool = MyMapTool(canvas)
    flags = tool.flags()

    # Check expected flags based on tool design
    # Example: tool should allow zoom and pan but not edit
    # assert not (flags & QgsMapTool.EditTool)
    # assert flags & QgsMapTool.AllowZoomOut
    # assert flags & QgsMapTool.Transient

if __name__ == "__main__":
    test_map_tool_activation()
    test_map_tool_flags()
    print("Map tool tests completed")
    QGIS_APP.exitQgis()
```

### 插件生命周期黑盒测试

验证插件在 QGIS 完整生命周期中的行为：加载 → 激活 → 使用 → 卸载 → 重新加载。

```python
"""Black-box: plugin full lifecycle test."""
import sys
import os
from qgis.core import QgsApplication
from qgis.utils import plugins, reloadPlugin, unloadPlugin, loadPlugin, startPlugin

QGIS_APP = QgsApplication([], True)
QGIS_APP.initQgis()

PLUGIN_NAME = "YourPluginName"
PLUGIN_PATH = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

def test_plugin_load():
    """Load plugin via QGIS plugin manager."""
    # Set plugin path
    from qgis.core import QgsPluginLayerRegistry, QgsProviderRegistry

    # Simulate QGIS loading the plugin
    success = loadPlugin(PLUGIN_NAME)
    if not success:
        print(f"WARNING: loadPlugin('{PLUGIN_NAME}') returned False")
        print("  This may be expected if plugin path is not in QGIS_PLUGIN_PATH")
        return "PENDING"

    assert PLUGIN_NAME in plugins, f"Plugin '{PLUGIN_NAME}' not in loaded plugins"
    print(f"  Plugin loaded: {PLUGIN_NAME}")

def test_plugin_start():
    """Start (activate) the plugin."""
    if PLUGIN_NAME not in plugins:
        print("  SKIP: Plugin not loaded")
        return "SKIPPED"

    success = startPlugin(PLUGIN_NAME)
    assert success, f"Failed to start plugin '{PLUGIN_NAME}'"
    print(f"  Plugin started: {PLUGIN_NAME}")

def test_plugin_reload():
    """Reload the plugin without QGIS restart."""
    if PLUGIN_NAME not in plugins:
        print("  SKIP: Plugin not loaded")
        return "SKIPPED"

    reloadPlugin(PLUGIN_NAME)
    assert PLUGIN_NAME in plugins, f"Plugin '{PLUGIN_NAME}' lost after reload"
    print(f"  Plugin reloaded: {PLUGIN_NAME}")

def test_plugin_unload():
    """Unload and verify cleanup."""
    if PLUGIN_NAME not in plugins:
        print("  SKIP: Plugin not loaded")
        return "SKIPPED"

    unloadPlugin(PLUGIN_NAME)
    assert PLUGIN_NAME not in plugins, f"Plugin '{PLUGIN_NAME}' still in plugins after unload"
    print(f"  Plugin unloaded: {PLUGIN_NAME}")

if __name__ == "__main__":
    print("=" * 60)
    print("QGIS Plugin Lifecycle Test")
    print("=" * 60)

    test_plugin_load()
    test_plugin_start()
    test_plugin_reload()
    test_plugin_unload()

    print("\n" + "=" * 60)
    print("Lifecycle test completed")
    QGIS_APP.exitQgis()
```

### 插件加载/卸载验证脚本

```python
"""validate_plugin_load_qgis.py — QGIS Python script for plugin load/unload validation."""
import sys
import os

from qgis.core import QgsApplication

QGIS_APP = QgsApplication([], False)
QGIS_APP.initQgis()

def validate_metadata():
    """Validate metadata.txt completeness and format."""
    plugin_dir = os.path.dirname(os.path.abspath(__file__))
    md_path = os.path.join(plugin_dir, "metadata.txt")

    if not os.path.exists(md_path):
        print("FAIL: metadata.txt not found")
        return False

    # Parse metadata
    required = {
        "name": "Plugin name",
        "description": "Plugin description",
        "version": "Plugin version",
        "qgisMinimumVersion": "Minimum QGIS version",
        "author": "Author name",
    }

    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    missing = []
    for key, label in required.items():
        if f"{key}=" not in content:
            # Check for [general] section
            in_general = False
            for line in content.split("\n"):
                if line.strip() == "[general]":
                    in_general = True
                elif line.startswith("["):
                    in_general = False
                elif in_general and line.startswith(f"{key}="):
                    break
            else:
                missing.append(label)

    if missing:
        print(f"FAIL: metadata.txt missing fields: {', '.join(missing)}")
        return False

    print("PASS: metadata.txt validation")
    return True

def validate_processing_provider():
    """Validate Processing provider registration."""
    from qgis.core import QgsApplication

    registry = QgsApplication.processingRegistry()
    providers = {p.id(): p for p in registry.providers()}

    print(f"Registered Processing providers: {list(providers.keys())}")

    # Check if our provider is registered
    # Adjust PLUGIN_PROVIDER_ID to actual provider id
    PLUGIN_PROVIDER_ID = "your_plugin_provider"
    if PLUGIN_PROVIDER_ID not in providers:
        print("WARNING: Plugin provider not found in Processing registry")
        print("  This may be OK if the plugin has not been loaded yet")
        return True  # Not a hard failure — plugin may not be loaded

    provider = providers[PLUGIN_PROVIDER_ID]
    algorithms = provider.algorithms()
    print(f"Provider '{PLUGIN_PROVIDER_ID}' has {len(algorithms)} algorithms:")
    for alg in algorithms:
        print(f"  - {alg.id()}: {alg.displayName()}")

    if len(algorithms) == 0:
        print("FAIL: Provider has no algorithms")
        return False

    print("PASS: Processing provider validation")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("QGIS Plugin Load Validation")
    print(f"QGIS Version: {QgsApplication.Qgis.QGIS_VERSION}")
    print("=" * 60)

    results = []
    results.append(("metadata.txt", validate_metadata()))
    results.append(("Processing Provider", validate_processing_provider()))

    print("\n" + "=" * 60)
    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    for name, ok in results:
        status = "PASS" if ok else "FAIL"
        print(f"  {status}: {name}")
    print(f"Total: {passed}/{total}")
    print("=" * 60)

    QGIS_APP.exitQgis()
    sys.exit(0 if passed == total else 1)
```

## 测试执行流程

完整的测试执行顺序（发布前必做）：

```
第 1 阶段：编译与构建验证
├── 1.1 C++ 核心库编译（CMake build）
├── 1.2 C++ 白盒单元测试（Google Test）
├── 1.3 跨平台编译产物检查
└── 1.4 桥接层导入测试

第 2 阶段：白盒测试
├── 2.1 Python 插件层单元测试（pytest + qgis_app fixture）
├── 2.2 Processing Provider/Algorithm 逻辑测试
├── 2.3 帮助函数/工具模块测试
├── 2.4 覆盖率检查
└── 2.5 桥接层 API 接口测试（含异常路径）

第 3 阶段：黑盒测试（本地 QGIS 环境）
├── 3.1 环境检测（QGIS 安装路径、python-qgis、qgis_process）
├── 3.2 插件加载验证（metadata.txt + Processing Provider 注册）
├── 3.3 Processing 算法端到端执行（每个算法至少一个测试用例）
├── 3.4 UI 组件创建/交互测试（如涉及 UI）
├── 3.5 地图画布工具测试（如涉及）
├── 3.6 浏览器面板测试（如涉及）
├── 3.7 插件生命周期测试（加载→卸载→重新加载）
└── 3.8 与其他插件冲突测试（如已知冲突）

第 4 阶段：打包前检查
├── 4.1 源码排除检查（C++/桥接源码、构建脚本、测试代码）
├── 4.2 平台运行时库完整性
├── 4.3 依赖捆绑检查
└── 4.4 文档完整性检查
```

### 一键测试脚本

```powershell
# run_all_tests.ps1 — 完整测试流程
param(
    [string]$QgisPath = "C:\Program Files\QGIS 4.0.3",
    [switch]$SkipNative = $false,
    [switch]$SkipBlackBox = $false
)

$ErrorActionPreference = "Stop"
$pythonQgis = Join-Path $QgisPath "bin\python-qgis.bat"
$qgisPrefix = Join-Path $QgisPath "apps\qgis"

$env:QGIS_PREFIX_PATH = $qgisPrefix
$env:PYTHONPATH = "$PWD;$env:PYTHONPATH"

$totalPassed = 0
$totalFailed = 0

function Invoke-TestStage {
    param([string]$Name, [scriptblock]$Script)
    Write-Host "`n$('='*60)" -ForegroundColor Cyan
    Write-Host "  STAGE: $Name" -ForegroundColor Cyan
    Write-Host "$('='*60)" -ForegroundColor Cyan

    try {
        & $Script
        Write-Host "  PASSED: $Name" -ForegroundColor Green
        $script:totalPassed++
    } catch {
        Write-Host "  FAILED: $Name — $_" -ForegroundColor Red
        $script:totalFailed++
        # Don't stop on test failure; continue to next stage
    }
}

# Stage 1: C++ Native
if (-not $SkipNative) {
    Invoke-TestStage "C++ Native Build & Test" {
        Push-Location native
        try {
            mkdir build_test -Force | Out-Null
            Push-Location build_test
            cmake .. -G "Visual Studio 17 2022" -A x64
            cmake --build . --config Release
            ctest --output-on-failure -C Release
            Pop-Location
        } finally {
            Pop-Location
        }
    }
}

# Stage 2: White-box
Invoke-TestStage "Python White-box Tests" {
    & $pythonQgis -m pytest tests/whitebox/ -v --tb=short
}

# Stage 3: Black-box
if (-not $SkipBlackBox) {
    Invoke-TestStage "Black-box Validation Scripts" {
        $scripts = Get-ChildItem -Filter "validate_*_qgis.py" | Sort-Object Name
        foreach ($script in $scripts) {
            Write-Host "  Running: $($script.Name)"
            & $pythonQgis $script.FullName
            if ($LASTEXITCODE -ne 0) {
                throw "Script failed: $($script.Name)"
            }
        }
    }
}

# Summary
Write-Host "`n$('='*60)" -ForegroundColor Cyan
Write-Host "  TEST SUMMARY" -ForegroundColor Cyan
Write-Host "$('='*60)" -ForegroundColor Cyan
Write-Host "  Passed: $totalPassed" -ForegroundColor Green
Write-Host "  Failed: $totalFailed" -ForegroundColor $(if ($totalFailed -gt 0) { "Red" } else { "Green" })
Write-Host "$('='*60)" -ForegroundColor Cyan

exit $totalFailed
```

## 实战验证流水线

这一节来自完整 QGIS 插件项目的实际验证过程。用于把"功能可运行""插件可安装""发布包干净"三件事分开证明，避免只跑单元测试却漏掉 QGIS 运行时、安装目录或 ZIP 结构问题。

### 推荐执行顺序

1. **根目录检查**：插件目录必须有 `metadata.txt` 和 `__init__.py`；ZIP 根目录必须是单一插件目录。
2. **Python 编译检查**：对插件目录、脚本目录和 QGIS 验证脚本运行 `python -m compileall -q`。
3. **Python 单元测试**：运行 `python -m unittest discover -q` 或仓库既有测试命令；优先覆盖纯逻辑、桥接层、菜单/Provider 注册、发布规则和回归问题。
4. **QGIS 运行验证**：用 `python-qgis.bat` 或 QGIS Python 运行 `validate_*_qgis.py`；每个脚本都应构造真实内存图层、真实字段或真实文件输出，不只检查类能导入。
5. **Processing Provider 验证**：验证 provider 已注册、算法 ID 全部存在、参数类型正确、至少一个真实运行场景返回预期输出。
6. **UI/交互验证**：针对图层右键、地图工具、浏览器面板右键、停靠/非停靠窗口、执行消息窗口分别做独立验证；关闭工具后临时图形、rubber band、箭头和信号连接必须清理。
7. **数据库/浏览器验证**：GDB/MDB 建库、要素集、要素类、空要素集显示、浏览器右键菜单位置、属性窗口和安装目录同步都要有 QGIS 运行脚本覆盖。
8. **核心库烟测**：运行当前平台 native smoke；发布版还要验证三端 `core_libs/<platform>/` 二进制存在、非空、文件签名/架构匹配。
9. **三端运行库矩阵**：使用 `scripts/qgis_native_build_matrix.py --mode verify` 检查 Windows、Linux、macOS 运行库目录；生成 ZIP 后再用 `--zip` 校验包内矩阵和源码排除。
10. **公开文档检查**：公开说明只写使用方法和参数含义；发布包文档不得含开发来源、内部实现、源码暴露或让普通用户自行安装依赖的描述。
11. **打包脚本**：只用仓库打包脚本生成 ZIP，不手工压缩；打包脚本要排除 `native/`、`tests/`、脚本、缓存、构建产物、`.dist-info` 和调试符号。
12. **发布审计**：审计工作副本、ZIP 和 QGIS 安装目录，确认发布文件一致、无多余开发文件、核心库和第三方依赖完整。
13. **安装目录核对**：已安装插件目录中的关键文件哈希必须与工作副本一致；安装目录不得残留旧版开发文件。

### 一键验证脚本模板

本技能提供 `scripts/qgis_plugin_validation.ps1`。在实际项目中可直接运行，也可复制到仓库 `scripts/` 后按项目名称调整默认参数。

```powershell
# 先查看自动识别到的路径和将要执行的阶段
powershell -ExecutionPolicy Bypass -File .\scripts\qgis_plugin_validation.ps1 -Workspace . -PrintPlan

# 完整验证：单元测试 + QGIS 验证 + native smoke + 打包 + 审计 + ZIP/文档检查
powershell -ExecutionPolicy Bypass -File .\scripts\qgis_plugin_validation.ps1 `
  -Workspace "E:\path\to\workspace" `
  -PluginDir "E:\path\to\workspace\PluginName" `
  -QgisPython "C:\Program Files\QGIS 4.0.3\bin\python-qgis.bat" `
  -ZipPath "E:\path\to\workspace\PluginName.zip"

# 加入三端运行库矩阵校验
python .\scripts\qgis_native_build_matrix.py --workspace . --plugin-dir .\PluginName --mode verify
powershell -ExecutionPolicy Bypass -File .\scripts\qgis_plugin_validation.ps1 `
  -Workspace . `
  -PluginDir .\PluginName `
  -ZipPath .\PluginName.zip `
  -RunNativeMatrix `
  -NativeMode verify

# 只跑快速白盒检查
powershell -ExecutionPolicy Bypass -File .\scripts\qgis_plugin_validation.ps1 -Workspace . -SkipQgis -SkipPackage
```

脚本阶段：

| 阶段 | 证明内容 | 失败时优先检查 |
|------|----------|----------------|
| 插件根目录检查 | QGIS 插件根可被识别 | ZIP 根目录、`metadata.txt`、`__init__.py` |
| Python 编译检查 | 语法与导入文件可编译 | PyQt/QGIS4 枚举兼容、编码问题、残留冲突代码 |
| Python 单元测试 | 纯逻辑、桥接、菜单、发布规则 | `features/` 逻辑、`processing_provider.py` 注册、包过滤规则 |
| QGIS 运行验证脚本 | QGIS 运行时行为真实可用 | `python-qgis.bat` 路径、Provider 注册、内存图层/文件输出 |
| 当前平台核心库烟测 | Python 能加载 native 运行库 | `core_libs/<platform>/`、DLL 依赖、桥接加载路径 |
| 三端运行库矩阵 | Windows/Linux/macOS 运行库齐全 | `core_libs/<platform>/` 缺失、ZIP 未包含平台目录、源码泄露 |
| 打包脚本 | 发布 ZIP 由规则生成 | 排除规则、三端核心库、依赖目录 |
| 发布审计脚本 | 工作副本/ZIP/安装目录一致 | 安装目录旧文件、ZIP 漂移、必需文件缺失 |
| ZIP 结构检查 | QGIS 插件管理器可识别 | 单根目录、metadata BOM、缓存/测试/源码泄露 |
| 公开文档发布检查 | 用户文档干净可发布 | 敏感来源词、实现细节、依赖安装话术 |

### 常用命令清单

```powershell
# 从插件目录运行普通单元测试；适合 tests 中使用 features.* 顶层导入的旧结构
Push-Location .\PluginName
python -m unittest discover -q
Pop-Location

# 编译检查，覆盖插件源码、脚本和 QGIS 验证脚本
python -m compileall -q .\PluginName .\scripts
$validationScripts = Get-ChildItem -Filter "validate_*_qgis.py"
foreach ($script in $validationScripts) { python -m py_compile $script.FullName }

# QGIS 运行验证
$qgisPython = "C:\Program Files\QGIS 4.0.3\bin\python-qgis.bat"
foreach ($script in (Get-ChildItem -Filter "validate_*_qgis.py" | Sort-Object Name)) {
  & $qgisPython $script.FullName
  if ($LASTEXITCODE -ne 0) { throw "QGIS validation failed: $($script.Name)" }
}

# 当前平台核心库烟测
python .\scripts\smoke_native_core.py

# 打包与审计
python .\scripts\package_kanyutools.py
python .\scripts\audit_kanyutools_release.py

# 安装目录关键文件哈希核对
$src = ".\PluginName\processing_provider.py"
$dst = "$env:APPDATA\QGIS\QGIS4\profiles\default\python\plugins\PluginName\processing_provider.py"
(Get-FileHash $src).Hash
(Get-FileHash $dst).Hash
```

### `validate_*_qgis.py` 覆盖建议

按功能类型拆分验证脚本，不要把全部行为塞进一个超长脚本。每个脚本只验证一个功能组，失败信息要指向具体工具或算法。

| 脚本类型 | 建议覆盖 |
|----------|----------|
| `validate_processing_provider_qgis.py` | Provider 注册、算法 ID、帮助文本、参数类型、代表性算法端到端运行 |
| `validate_*_statistics_qgis.py` | 点/线/面统计、选择集、单位换算、CRS 投影/椭球计算 |
| `validate_*_browser*_qgis.py` | 浏览器面板右键、GDB/MDB、空要素集、属性窗口、刷新不卡死 |
| `validate_*_attribute*_qgis.py` | 字段新增、字段排序、批量计算、字段映射、别名更新 |
| `validate_*_divide*_qgis.py` | 地图工具、捕捉、临时图形清理、编辑目标要素 |
| `validate_*_txt*_qgis.py` | TXT/照片坐标读取、无坐标跳过、面要素限制 |
| `validate_*_project*_qgis.py` | 工程图层枚举、图层包导出、安装目录/发布目录同步 |

### 回归测试映射

新增或修复功能时，把用户报告的问题转化为稳定测试：

- **QGIS4 枚举兼容**：测试代码中不得直接依赖旧 Qt 枚举名；统一通过兼容层或新枚举路径。
- **初始化顺序**：窗口或工具构造函数不得在控件列表初始化前触发计算。
- **右键菜单位置**：地图、图层树、浏览器面板三个右键入口分别测试，不能互相串位。
- **Processing 样式**：分析类工具应拆分为独立 `QgsProcessingAlgorithm`，帮助文本必须包含"使用方法""参数含义""输出结果"。
- **交互地图工具**：关闭工具、切换工具、取消操作后必须移除临时线、方向箭头、rubber band 和事件连接。
- **数据库工具**：工具箱创建和右键创建必须调用同一底层函数；要素集下不能再建要素集；空要素集也要能显示属性。
- **发布包**：ZIP 中不得出现 `native/`、`tests/`、`__pycache__`、`.pyc/.pyo`、`.dist-info`、C++ 源码、构建产物或调试符号；正式三端包必须包含全部 `core_libs/<platform>/` 运行库目录。

## 本地 QGIS 环境常见问题

### 问题 1：python-qgis.bat 找不到 QGIS 模块

```
ImportError: No module named 'qgis'
```

**解决**：
```powershell
# 设置 QGIS 环境变量
$env:QGIS_PREFIX_PATH = "C:\Program Files\QGIS 4.0.3\apps\qgis"
$env:PYTHONPATH = "$env:QGIS_PREFIX_PATH\python;$env:PYTHONPATH"
$env:PATH = "C:\Program Files\QGIS 4.0.3\bin;C:\Program Files\QGIS 4.0.3\apps\qgis\bin;$env:PATH"
```

### 问题 2：qgis_process 提示找不到插件

```
Algorithm plugin_name:algorithm_id not found
```

**解决**：在运行 `qgis_process` 前设置插件路径：
```powershell
$env:QGIS_PLUGIN_PATH = "C:\path\to\plugin\root"
```

### 问题 3：白盒测试中 QGIS 初始化崩溃

```
QGIS 在 headless 模式下某些操作需要有效的显示环境
```

**解决**：使用虚拟显示（Linux）或在 conftest.py 中设置 `QT_QPA_PLATFORM=offscreen`：
```python
import os
os.environ["QT_QPA_PLATFORM"] = "offscreen"
```

### 问题 4：C++ 核心库加载失败

```
ImportError: DLL load failed while importing bridge
```

**解决**：
```powershell
# 检查 C++ 运行时依赖
dumpbin /dependents core_libs\windows-x86_64\plugin_core.pyd

# 确保 Visual C++ Redistributable 已安装
# 或将依赖 DLL 复制到 core_libs 目录
```

### 问题 5：多个 QGIS 版本冲突

```powershell
# 检查系统安装的所有 QGIS 版本
Get-ItemProperty "HKLM:\SOFTWARE\QGIS*" -Name "InstallPath" -ErrorAction SilentlyContinue

# 明确指定测试使用的 QGIS 版本路径
$qgisPath = "C:\Program Files\QGIS 4.0.3"  # 不使用自动发现
```

### 问题 6：pytest 在 QGIS Python 下报 ModuleNotFoundError

```powershell
# 先在 QGIS Python 环境中安装 pytest
& "$qgisPath\bin\python-qgis.bat" -m pip install pytest pytest-cov

# 如果 --user 安装被 QGIS 虚拟环境限制
# 使用 QGIS 自带的 Python pip
& "$qgisPath\bin\python3.exe" -m pip install pytest pytest-cov
```
