# Processing 参数类型速查表

> 来源：QGIS Python API 3.44 — QgsProcessingParameter 类族
> GitHub 源码：[src/core/processing/qgsprocessingparameters.h](https://github.com/qgis/QGIS/blob/master/src/core/processing/qgsprocessingparameters.h) — 参数类定义
> GitHub 源码：[python/plugins/processing/](https://github.com/qgis/QGIS/tree/master/python/plugins/processing) — Processing 插件源码

## 概述

Processing 框架共提供 42 种参数类型，分为 8 大类别。在 `QgsProcessingAlgorithm.initAlgorithm()` 中通过 `self.addParameter()` 添加。

## 一、图层输入参数

| 参数类 | 用户输入 | 说明 |
|--------|---------|------|
| `QgsProcessingParameterFeatureSource` | 矢量图层 | **最通用**的矢量输入，返回 `QgsProcessingFeatureSource` |
| `QgsProcessingParameterVectorLayer` | 矢量图层 | 返回 `QgsVectorLayer`，适合需要图层引用的场景 |
| `QgsProcessingParameterRasterLayer` | 栅格图层 | 返回 `QgsRasterLayer` |
| `QgsProcessingParameterMeshLayer` | 网格图层 | 返回 `QgsMeshLayer` |
| `QgsProcessingParameterPointCloudLayer` | 点云图层 | 返回 `QgsPointCloudLayer` |
| `QgsProcessingParameterMapLayer` | 任意图层 | 返回 `QgsMapLayer`（不限定类型） |
| `QgsProcessingParameterMultipleLayers` | 多图层 | 可选多个图层，`layerType` 限定类型或 TypeFile |
| `QgsProcessingParameterAnnotationLayer` | 注释图层 | 返回注释图层（3.22+） |

**SourceType 约束**（用于 FeatureSource/MultipleLayers）：

| 值 | 说明 |
|----|------|
| `QgsProcessing.SourceType.TypeVectorAnyGeometry` | 任意几何 |
| `QgsProcessing.SourceType.TypeVectorPoint` | 点 |
| `QgsProcessing.SourceType.TypeVectorLine` | 线 |
| `QgsProcessing.SourceType.TypeVectorPolygon` | 面 |
| `QgsProcessing.SourceType.TypeRaster` | 栅格 |
| `QgsProcessing.SourceType.TypeFile` | 文件 |
| `QgsProcessing.SourceType.TypeMesh` | 网格 |

## 二、图层输出参数

| 参数类 | 输出类型 | 读取方法 |
|--------|---------|---------|
| `QgsProcessingParameterFeatureSink` | 矢量图层（最常用） | `parameterAsSink()` |
| `QgsProcessingParameterVectorDestination` | 矢量文件 | `parameterAsSink()` |
| `QgsProcessingParameterRasterDestination` | 栅格文件 | `parameterAsFileOutput()` |
| `QgsProcessingParameterFileDestination` | 通用文件 | `parameterAsFileOutput()` |
| `QgsProcessingParameterFolderDestination` | 文件夹 | `parameterAsFileOutput()` |
| `QgsProcessingParameterMeshDestination` | 网格文件 | `parameterAsFileOutput()` |
| `QgsProcessingParameterPointCloudDestination` | 点云文件 | `parameterAsFileOutput()` |
| `QgsProcessingParameterVectorTileWriterLayers` | 矢量切片 | 特殊用法 |

## 三、字段参数

| 参数类 | 说明 |
|--------|------|
| `QgsProcessingParameterField` | 单字段选择 |
| `QgsProcessingParameterFieldMapping` | 字段映射（源字段 → 目标字段） |
| `QgsProcessingParameterAggregate` | 聚合字段（字段+聚合方式） |

### Field DataType 约束

```python
QgsProcessingParameterField(
    "FIELD", "Select field",
    parentLayerParameterName="INPUT",
    dataType=QgsProcessing.ParameterType.AnyDataType
)
```

| DataType 值 | 说明 |
|------------|------|
| `AnyDataType` | 任意类型 |
| `String` | 字符串 |
| `Integer` | 整数 |
| `Float` | 浮点数 |
| `Numeric` | 数值（整数+浮点） |
| `DateTime` | 日期时间 |
| `Date` | 日期 |
| `Time` | 时间 |
| `Boolean` | 布尔 |
| `Binary` | 二进制 |

## 四、基础类型参数

| 参数类 | 读取方法 | 说明 |
|--------|---------|------|
| `QgsProcessingParameterBoolean` | `parameterAsBool()` | 布尔值 |
| `QgsProcessingParameterNumber` | `parameterAsInt()` / `parameterAsDouble()` | 数值 |
| `QgsProcessingParameterString` | `parameterAsString()` | 字符串 |
| `QgsProcessingParameterEnum` | `parameterAsEnum()` | 枚举（单选/多选） |
| `QgsProcessingParameterExpression` | `parameterAsExpression()` | QGIS 表达式 |
| `QgsProcessingParameterColor` | `parameterAsColor()` | 颜色（3.10+） |
| `QgsProcessingParameterDateTime` | `parameterAsDateTime()` | 日期时间（3.14+） |
| `QgsProcessingParameterRange` | `parameterAsRange()` | 数值范围 |

### Number 参数子类型

```python
QgsProcessingParameterNumber(
    "DISTANCE", "Buffer distance",
    type=QgsProcessingParameterNumber.Double,  # Integer | Double
    minValue=0.0,
    maxValue=10000.0,
    defaultValue=100.0
)
```

### Enum 参数

```python
QgsProcessingParameterEnum(
    "METHOD", "Method",
    options=["Method A", "Method B", "Method C"],
    allowMultiple=False,        # 是否多选
    defaultValue=0
)
```

## 五、空间参数

| 参数类 | 说明 |
|--------|------|
| `QgsProcessingParameterExtent` | 矩形范围 |
| `QgsProcessingParameterPoint` | 坐标点 |
| `QgsProcessingParameterCoordinateOperation` | 坐标转换操作 |
| `QgsProcessingParameterCrs` | 坐标参考系统 |
| `QgsProcessingParameterGeometry` | 几何对象 |

## 六、文件与连接参数

| 参数类 | 说明 |
|--------|------|
| `QgsProcessingParameterFile` | 文件（`behavior` 控制文件/文件夹选择） |
| `QgsProcessingParameterAuthConfig` | 认证配置 |
| `QgsProcessingParameterProviderConnection` | 数据提供者连接（3.14+） |
| `QgsProcessingParameterDatabaseSchema` | 数据库模式（3.14+） |
| `QgsProcessingParameterDatabaseTable` | 数据库表（3.14+） |

### File Behavior

| Behavior 值 | 说明 |
|------------|------|
| `File` | 文件选择 |
| `Folder` | 文件夹选择 |

## 七、其他参数

| 参数类 | 说明 |
|--------|------|
| `QgsProcessingParameterMatrix` | 矩阵/表格 |
| `QgsProcessingParameterBand` | 栅格波段 |
| `QgsProcessingParameterLayout` | 布局 |
| `QgsProcessingParameterLayoutItem` | 布局项 |
| `QgsProcessingParameterMapTheme` | 地图主题 |
| `QgsProcessingParameterMeshDatasetGroups` | 网格数据组 |
| `QgsProcessingParameterMeshDatasetTime` | 网格时间步 |
| `QgsProcessingParameterPointCloudAttribute` | 点云属性 |
| `QgsProcessingParameterTinInputLayers` | TIN 输入图层 |
| `QgsProcessingParameterAlignRasterLayers` | 栅格对齐图层 |
| `QgsProcessingParameterDxfLayers` | DXF 图层 |
| `QgsProcessingParameterDistance` | 距离值（3.16+） |

## 参数通用属性

```python
self.addParameter(QgsProcessingParameterFeatureSource(
    "INPUT",
    "Input layer description",          # 用户可见的名称
    optional=False,                      # 是否可选
    defaultValue=None                    # 默认值
))
```

## 输出参数通用属性

```python
self.addParameter(QgsProcessingParameterFeatureSink(
    "OUTPUT",
    "Output layer description",
    createByDefault=True,               # 是否自动创建默认输出
    defaultValue="memory:"              # 默认输出路径
))
```

## 常用默认输出值

| 值 | 说明 |
|----|------|
| `"memory:"` | 内存临时图层（运行后自动加载） |
| `"TEMPORARY_OUTPUT"` | 临时文件 |
| 具体文件路径 | 如 `"C:/output.shp"` |
