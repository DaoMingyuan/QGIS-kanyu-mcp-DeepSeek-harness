# QgsProcessingProvider — 处理提供者 API 参考

> 来源：QGIS Python API 3.44 — [QgsProcessingProvider](https://qgis.org/pyqgis/3.44/core/QgsProcessingProvider.html) + [17. Writing a Processing Plugin](https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/processing.html)
> GitHub 源码：[src/core/processing/qgsprocessingprovider.h](https://github.com/qgis/QGIS/blob/master/src/core/processing/qgsprocessingprovider.h) — 类定义
> GitHub 源码：[python/plugins/processing/](https://github.com/qgis/QGIS/tree/master/python/plugins/processing) — 官方 Processing 插件源码

## 概述

处理提供者的抽象基类。一组相关算法的集合，在 Processing 工具箱中作为一个组显示。

## 必须实现的 3 个抽象方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `id()` | `→ str` | 唯一提供者 ID，不可本地化，仅小写字母数字（如 `"gdal"`） |
| `name()` | `→ str` | 提供者名称，应本地化且简短（如 `"GDAL"`） |
| `loadAlgorithms()` | `→ None` | 调用 `addAlgorithm()` 注册所有算法 |

## 提供者模板代码

```python
from qgis.core import (
    QgsApplication,
    QgsProcessingProvider,
)
from qgis.PyQt.QtGui import QIcon
from .example_algorithm import ExampleAlgorithm

class Provider(QgsProcessingProvider):
    def loadAlgorithms(self):
        self.addAlgorithm(ExampleAlgorithm())
        # self.addAlgorithm(MyOtherAlgorithm())

    def id(self) -> str:
        return 'myplugin'

    def name(self) -> str:
        return self.tr('My Plugin')

    def icon(self) -> QIcon:
        return QgsProcessingProvider.icon(self)
```

## 插件主类集成

```python
from qgis.core import QgsApplication
from .processing_provider.provider import Provider

class MyPlugin:
    def __init__(self):
        self.provider = None

    def initProcessing(self):
        self.provider = Provider()
        QgsApplication.processingRegistry().addProvider(self.provider)

    def initGui(self):
        self.initProcessing()

    def unload(self):
        QgsApplication.processingRegistry().removeProvider(self.provider)
```

## metadata.txt 必需字段

```ini
hasProcessingProvider=yes
```

## 目录结构

```
my_plugin/
├── __init__.py
├── metadata.txt
├── mainPlugin.py
└── processing_provider/
    ├── __init__.py                  # 空文件
    ├── provider.py                  # QgsProcessingProvider 子类
    └── example_algorithm.py         # QgsProcessingAlgorithm 子类
```

## 虚方法参考

### 标识与展示

| 方法 | 签名 | 说明 |
|------|------|------|
| `longName()` | `→ str` | 提供者长名称（可含版本号），默认返回 `name()` |
| `icon()` | `→ QIcon` | 提供者图标 |
| `svgIconPath()` | `→ str` | SVG 图标路径 |
| `helpId()` | `→ str` | 帮助 ID，用于构建 QgsHelp URL |
| `versionInfo()` | `→ str` | 版本信息字符串（3.8+） |

### 活动状态

| 方法 | 签名 | 说明 |
|------|------|------|
| `canBeActivated()` | `→ bool` | 是否可激活（如外部依赖是否存在） |
| `isActive()` | `→ bool` | 是否处于活动状态 |
| `load()` | `→ bool` | 加载提供者（不应在此加载算法，应调用 `refreshAlgorithms()`） |
| `unload()` | `→ None` | 卸载清理 |

### 输出格式支持

| 方法 | 签名 | 说明 |
|------|------|------|
| `supportedOutputVectorLayerExtensions()` | `→ list[str]` | 支持的矢量格式扩展名 |
| `supportedOutputRasterLayerExtensions()` | `→ list[str]` | 支持的栅格格式扩展名 |
| `supportedOutputPointCloudLayerExtensions()` | `→ list[str]` | 支持的点云格式扩展名（3.24+） |
| `supportedOutputVectorTileLayerExtensions()` | `→ list[str]` | 支持的矢量切片格式扩展名（3.32+） |
| `supportedOutputTableExtensions()` | `→ list[str]` | 支持的表格格式扩展名（3.4.3+） |
| `supportsNonFileBasedOutput()` | `→ bool` | 是否支持非文件输出（如内存图层） |
| `defaultVectorFileExtension()` | `→ str` | 默认矢量扩展名 |
| `defaultRasterFileExtension()` | `→ str` | 默认栅格扩展名 |
| `defaultPointCloudFileExtension()` | `→ str` | 默认点云扩展名（3.24+） |
| `defaultVectorTileFileExtension()` | `→ str` | 默认矢量切片扩展名（3.32+） |

### 其他

| 方法 | 签名 | 说明 |
|------|------|------|
| `flags()` | `→ ProcessingProviderFlags` | 提供者标志（3.14+） |
| `isSupportedOutputValue()` | `(outputValue, parameter, context) → (bool, str)` | 输出格式是否支持 |
| `warningMessage()` | `→ str` | 向用户显示的警告信息（3.10.1+） |

### 注册与刷新

```python
# 普通方法（非虚方法）
provider.addAlgorithm(algorithm)        # 添加算法（所有权转移）
provider.algorithm(name)               # 按名称获取算法
provider.algorithms()                  # 获取所有算法列表
provider.refreshAlgorithms()           # 刷新算法列表
```

## 信号

| 信号 | 说明 |
|------|------|
| `algorithmsLoaded` | 算法列表加载/刷新完成后发射 |

## 官方 Processing 提供者示例

| 提供者 | id | 说明 |
|--------|-----|------|
| `QgsNativeAlgorithms` | `native` | QGIS 内置原生算法 |
| `Qgs3DAlgorithms` | `3d` | 3D 相关算法 |
| GDAL | `gdal` | GDAL/OGR 算法 |
| GRASS | `grass` | GRASS GIS 算法 |
| SAGA | `saga` | SAGA GIS 算法 |
| OTB | `otb` | OrfeoToolBox 算法 |
| TauDEM | `taudem` | TauDEM 算法 |
| WhiteboxTools | `whitebox` | WhiteboxTools 算法 |
