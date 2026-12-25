# QgsProcessingContext

> **库**: qgis.core (core library, `CORE_EXPORT`) | **头文件**: `#include <qgsprocessingcontext.h>` (位于 `src/core/processing/`)
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub**: https://github.com/qgis/QGIS/blob/master/src/core/processing/qgsprocessingcontext.h
> **API**: https://api.qgis.org/api/3.34/classQgsProcessingContext.html

## 1. 类用途

包含处理算法执行上下文的信息。上下文信息包括关联的项目(project)、表达式上下文(expression context)、反馈对象(feedback)等设置。

> **重要**: 此类属于 **core** 库(`CORE_EXPORT`),路径在 `src/core/processing/`,**不是** `src/analysis/processing/`(用户原始请求中的路径有误)。

> **不可复制**: 拷贝构造和赋值运算符被 `= delete`。使用 `copyThreadSafeSettings()` 跨线程复制。

## 2. 继承链

```
QgsProcessingContext  (无基类继承, 不可拷贝)
```

## 3. 嵌套类

### LayerDetails
用于加载到项目中的图层详细信息。

| 成员 | 类型 | 描述 | Since |
|------|------|------|-------|
| `name` | QString | 友好层名称 | - |
| `forceName` | bool | 是否强制使用 name | 3.16 |
| `outputName` | QString | 算法输出的关联名称 | - |
| `groupName` | QString | 图层树组名称 | 3.32 |
| `layerSortKey` | int | 输出图层排序键(越大越在上层) | 3.32 |
| `layerTypeHint` | QgsProcessingUtils::LayerHint | 图层类型提示 | 3.4 |
| `project` | QgsProject* | 目标项目 | - |

LayerDetails 方法:
- `postProcessor()` / `setPostProcessor()` — 后处理器
- `setOutputLayerName()` — 设置输出层名 (Since 3.10.1)

### QgsProcessingLayerPostProcessorInterface
纯虚接口,用于图层后处理(设置渲染器、编辑器组件等),**始终在主线程执行**。

## 4. 关键枚举

### Flag
| 值 | 描述 |
|----|------|
| `Unused` | 临时未使用条目(占位符,为未来扩展预留) |

### ProcessArgumentFlag (Since 3.24)
| 值 | 描述 |
|----|------|
| `IncludeProjectPath` | 包含关联的项目路径参数 |

### LogLevel
> **注意**: `LogLevel` 枚举定义在 `Qgis::ProcessingLogLevel` 命名空间中(自 3.20),非本文件内。
> 值: `DefaultLevel`, `Verbose`, `ModelDebug` (Since 3.34)

## 5. 公共方法

### 5.1 项目与变换上下文

| 方法 | 签名 | 描述 |
|------|------|------|
| `project()` | `QgsProject *project() const` | 返回执行所在的项目 |
| `setProject()` | `void setProject(QgsProject *project)` | 设置项目(**自动设置** transformContext, ellipsoid, distanceUnit, areaUnit) |
| `transformContext()` | `QgsCoordinateTransformContext transformContext() const` | 返回坐标变换上下文 |
| `setTransformContext()` | `void setTransformContext(const QgsCoordinateTransformContext &context)` | 设置坐标变换上下文 |
| `expressionContext()` [1/2] | `QgsExpressionContext &expressionContext()` | 返回表达式上下文(可修改) |
| `expressionContext()` [2/2] | `const QgsExpressionContext &expressionContext() const` | 返回表达式上下文(只读) |
| `setExpressionContext()` | `void setExpressionContext(const QgsExpressionContext &context)` | 设置表达式上下文 |

### 5.2 反馈对象

| 方法 | 签名 | 描述 |
|------|------|------|
| `feedback()` | `QgsProcessingFeedback *feedback()` | 返回关联的反馈对象 |
| `setFeedback()` | `void setFeedback(QgsProcessingFeedback *feedback)` | 设置反馈对象(**弱引用**,不转移所有权) |

### 5.3 无效几何检查

| 方法 | 签名 | 描述 |
|------|------|------|
| `invalidGeometryCheck()` | `Qgis::InvalidGeometryCheck invalidGeometryCheck() const` | 返回无效几何检查行为(**注意**: 返回类型为 Qgis::InvalidGeometryCheck,不是 QgsFeatureRequest::InvalidGeometryCheck) |
| `setInvalidGeometryCheck()` | `void setInvalidGeometryCheck(Qgis::InvalidGeometryCheck check)` | 设置无效几何检查行为 |
| `invalidGeometryCallback()` | `std::function<void(const QgsFeature &)> invalidGeometryCallback(QgsFeatureSource *source = nullptr) const` | 返回无效几何回调(Python 不可用) |
| `setInvalidGeometryCallback()` | `void setInvalidGeometryCallback(const std::function<void(const QgsFeature &)> &callback)` | 设置无效几何回调 |

### 5.4 完成时加载图层

| 方法 | 签名 | 描述 |
|------|------|------|
| `layersToLoadOnCompletion()` | `QMap<QString, LayerDetails> layersToLoadOnCompletion() const` | 返回完成后加载的图层映射 |
| `setLayersToLoadOnCompletion()` | `void setLayersToLoadOnCompletion(const QMap<QString, LayerDetails> &layers)` | 设置完成后加载的图层 |
| `addLayerToLoadOnCompletion()` | `void addLayerToLoadOnCompletion(const QString &layer, const LayerDetails &details)` | 添加完成后加载的图层 |
| `willLoadLayerOnCompletion()` | `bool willLoadLayerOnCompletion(const QString &layer) const` | 是否将加载该图层 (Since 3.2) |
| `layerToLoadOnCompletionDetails()` | `LayerDetails &layerToLoadOnCompletionDetails(const QString &layer)` | 返回图层详情引用 (Since 3.2) |

### 5.5 临时图层存储

| 方法 | 签名 | 描述 |
|------|------|------|
| `temporaryLayerStore()` | `QgsMapLayerStore *temporaryLayerStore()` | 返回临时图层存储引用 |
| `getMapLayer()` | `QgsMapLayer *getMapLayer(const QString &identifier)` | 从上下文返回匹配图层(**不转移所有权**) |
| `takeResultLayer()` | `QgsMapLayer *takeResultLayer(const QString &id)` | 取出结果图层(**转移所有权**) |
| `takeResultsFrom()` | `void takeResultsFrom(QgsProcessingContext &context)` | 从另一上下文获取结果 |

### 5.6 椭球与单位(Since 3.16)

| 方法 | 签名 | 描述 |
|------|------|------|
| `ellipsoid()` | `QString ellipsoid() const` | 返回距离/面积计算的椭球(**注意**: 不是 distanceArea()) |
| `setEllipsoid()` | `void setEllipsoid(const QString &ellipsoid)` | 设置椭球 |
| `distanceUnit()` | `Qgis::DistanceUnit distanceUnit() const` | 返回距离单位 |
| `setDistanceUnit()` | `void setDistanceUnit(Qgis::DistanceUnit unit)` | 设置距离单位 |
| `areaUnit()` | `Qgis::AreaUnit areaUnit() const` | 返回面积单位 |
| `setAreaUnit()` | `void setAreaUnit(Qgis::AreaUnit areaUnit)` | 设置面积单位 |

### 5.7 编码

| 方法 | 签名 | 描述 |
|------|------|------|
| `defaultEncoding()` | `QString defaultEncoding() const` | 返回新文件的默认编码(**注意**: 不是 encoding()) |
| `setDefaultEncoding()` | `void setDefaultEncoding(const QString &encoding)` | 设置默认编码(**注意**: 不是 setEncoding()) |

### 5.8 标志与日志级别

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `flags()` | `Flags flags() const` | 返回上下文标志 | - |
| `setFlags()` | `void setFlags(Flags flags)` | 设置标志 | - |
| `logLevel()` | `Qgis::ProcessingLogLevel logLevel() const` | 返回日志级别 | 3.20 |
| `setLogLevel()` | `void setLogLevel(Qgis::ProcessingLogLevel level)` | 设置日志级别 | 3.20 |

### 5.9 输出格式偏好(Since 3.10)

| 方法 | 签名 | 描述 |
|------|------|------|
| `preferredRasterFormat()` | `QString preferredRasterFormat() const` | 返回首选栅格格式(如 "tif") |
| `setPreferredRasterFormat()` | `void setPreferredRasterFormat(const QString &format)` | 设置首选栅格格式 |
| `preferredVectorFormat()` | `QString preferredVectorFormat() const` | 返回首选矢量格式(如 "shp") |
| `setPreferredVectorFormat()` | `void setPreferredVectorFormat(const QString &format)` | 设置首选矢量格式 |

### 5.10 临时文件夹与线程(Since 3.32)

| 方法 | 签名 | 描述 |
|------|------|------|
| `temporaryFolder()` | `QString temporaryFolder() const` | 返回临时文件夹 |
| `setTemporaryFolder()` | `void setTemporaryFolder(const QString &folder)` | 设置临时文件夹 |
| `maximumThreads()` | `int maximumThreads() const` | 返回最大线程数 |
| `setMaximumThreads()` | `void setMaximumThreads(int threads)` | 设置最大线程数 |
| `thread()` | `QThread *thread()` | 返回上下文所在线程 |
| `pushToThread()` | `void pushToThread(QThread *thread)` | 将上下文推送到另一线程 |

### 5.11 时间范围(Since 3.18)

| 方法 | 签名 | 描述 |
|------|------|------|
| `currentTimeRange()` | `QgsDateTimeRange currentTimeRange() const` | 返回当前时间范围 |
| `setCurrentTimeRange()` | `void setCurrentTimeRange(const QgsDateTimeRange &currentTimeRange)` | 设置当前时间范围 |

### 5.12 导出与参数(Since 3.24)

| 方法 | 签名 | 描述 |
|------|------|------|
| `exportToMap()` | `QVariantMap exportToMap() const` | 导出设置为变体映射 |
| `asQgisProcessArguments()` | `QStringList asQgisProcessArguments(ProcessArgumentFlags flags = ...) const` | 返回等效 qgis_process 参数 |
| `copyThreadSafeSettings()` | `void copyThreadSafeSettings(const QgsProcessingContext &other)` | 从另一上下文复制线程安全设置 |

## 6. 信号

`QgsProcessingContext` **没有定义任何 Qt 信号**。不继承自 `QObject`。

## 7. 代码示例

### 示例 1: 基本处理上下文
```python
from qgis.core import QgsProcessingContext, QgsProject, QgsProcessingFeedback

context = QgsProcessingContext()
context.setProject(QgsProject.instance())

feedback = QgsProcessingFeedback()
context.setFeedback(feedback)

# 设置无效几何检查
from qgis.core import Qgis
context.setInvalidGeometryCheck(Qgis.InvalidGeometryCheck.GeometryAbortOnInvalid)

# 设置椭球
context.setEllipsoid("WGS84")
```

### 示例 2: 执行算法
```python
from qgis.core import QgsApplication

# 获取处理注册表
processing = QgsApplication.processingRegistry()

# 创建上下文
context = QgsProcessingContext()
context.setProject(QgsProject.instance())

feedback = QgsProcessingFeedback()
context.setFeedback(feedback)

# 获取算法
algorithm = processing.algorithmById("native:buffer")

# 准备参数
params = {
    "INPUT": layer,
    "DISTANCE": 1000,
    "SEGMENTS": 5,
    "OUTPUT": "memory:"
}

# 执行
results = algorithm.processAlgorithm(params, context, feedback)
print(f"结果: {results}")

# 获取结果图层
if "OUTPUT" in results:
    result_layer = context.takeResultLayer(results["OUTPUT"])
```

### 示例 3: 添加完成后加载的图层
```python
from qgis.core import QgsProcessingContext

context = QgsProcessingContext()
details = QgsProcessingContext.LayerDetails(
    "My Output Layer",
    QgsProject.instance(),
    "OUTPUT"
)
context.addLayerToLoadOnCompletion("output_layer_id", details)

# 检查是否将加载
if context.willLoadLayerOnCompletion("output_layer_id"):
    details = context.layerToLoadOnCompletionDetails("output_layer_id")
    print(f"将加载: {details.name}")
```

## 8. 源文件

- GitHub: https://github.com/qgis/QGIS/blob/master/src/core/processing/qgsprocessingcontext.h
- 源码浏览: https://api.qgis.org/api/3.34/qgsprocessingcontext_8h_source.html

## 9. 交叉引用

| 相关类 | 说明 |
|--------|------|
| `QgsProject` | 关联的项目 |
| `QgsProcessingFeedback` | 反馈对象 |
| `QgsExpressionContext` | 表达式上下文 |
| `QgsCoordinateTransformContext` | 坐标变换上下文 |
| `QgsMapLayerStore` | 临时图层存储 |
| `QgsProcessingAlgorithm` | 使用上下文执行算法 |
| `QgsProcessingLayerPostProcessorInterface` | 图层后处理器接口 |
| `QgsProcessingFeedback` | 反馈和进度报告 |
| `Qgis::InvalidGeometryCheck` | 无效几何检查枚举 |
| `Qgis::ProcessingLogLevel` | 日志级别枚举 |

## 10. 重要说明

### 关于用户请求中未找到的方法

| 请求的方法 | 实际情况 |
|------------|----------|
| `destinationProject()` / `setDestinationProject()` | 未找到,通过 `project()` / `setProject()` 实现 |
| `distanceArea()` | 未找到,使用 `ellipsoid()` + `distanceUnit()` + `areaUnit()` |
| `encoding()` / `setEncoding()` | 实际为 `defaultEncoding()` / `setDefaultEncoding()` |
| `handleRemainingResults()` | 未找到,3.34 中不存在 |
| `cancelable()` | 未找到 |

### 模块归属
- 虽然用户请求中提到 `src/analysis/processing/`,但实际路径为 `src/core/processing/`
- 使用 `CORE_EXPORT` 宏,属于 core 模块
