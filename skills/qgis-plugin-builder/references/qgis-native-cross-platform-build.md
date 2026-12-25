# 可选原生核心的跨平台构建

大多数 QGIS 插件只需调用 QGIS 自带的 C++ 实现，无需自有原生库。只有确有独立算法需求时，才创建公开的 C++17 核心，并让它通过纯数据与 Python 通信。

## 工具链

- Windows：MSVC 或兼容的 Clang/MinGW 工具链。
- Linux：GCC/Clang 与 CMake。
- macOS：Apple Clang，分别构建 arm64 与 x86_64。
- pybind11 适合现代 C++ 绑定；已有 C ABI 时使用 ctypes。一个插件选择一种桥接方式。

## 最小 CMake 约定

```cmake
cmake_minimum_required(VERSION 3.20)
project(example_core LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_library(example_core SHARED core.cpp)
```

在各自真实平台执行独立 Release 构建。不要在没有目标平台运行验证的情况下声称支持该平台。原生核心不得访问 QGIS 对象或依赖私有商业算法。

## 验证与打包

- 运行原生 ABI 测试和插件实际加载测试。
- 检查库架构、依赖、导出接口和许可证。
- 发布包仅携带已验证的运行库，不包含 C++ 源码、绑定源码、CMake 文件、构建目录、中间文件或调试符号。
- 不同平台的库按明确的平台目录组织，并为每个目标生成对应校验值。
- 若某平台未构建或未测试，在发布说明中明确标记，不以其他平台产物代替。
