# QgsProcessingAlgorithm — 处理算法 API 参考

> 来源：QGIS Python API 3.44 — [QgsProcessingAlgorithm](https://qgis.org/pyqgis/3.44/core/QgsProcessingAlgorithm.html) + [ScriptTemplate.py](https://github.com/qgis/QGIS/blob/release-3_44/python/plugins/processing/script/ScriptTemplate.py)

## 概述

处理算法的抽象基类。所有 Processing 算法必须继承此类。

## 必须实现的 5 个抽象方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `name()` | `→ str` | 算法唯一标识符，不可本地化，仅小写字母数字 |
| `displayName()` | `→ str` | 用户可见名称，应本地化，3-4 词以内 |
| `initAlgorithm()` | `(config=None)` | 定义所有输入参数和输出 |
| `processAlgorithm()` | `(parameters, context, feedback) → dict` | 执行算法逻辑 |
| `createInstance()` | `→ QgsProcessingAlgorithm` | 返回新实例 |

## 官方算法模板（ScriptTemplate.py）

```python
from typing import Any, Optional
from qgis.core import (
    QgsFeatureSink,
    QgsProcessing,
    QgsProcessingAlgorithm,
    QgsProcessingContext,
    QgsProcessingException,
    QgsProcessingFeedback,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
)
from qgis import processing

class ExampleProcessingAlgorithm(QgsProcessingAlgorithm):
    INPUT = "INPUT"
    OUTPUT = "OUTPUT"

    def name(self) -> str:
        return "myscript"

    def displayName(self) -> str:
        return "My Script"

    def group(self) -> str:
        return "Example scripts"

    def groupId(self) -> str:
        return "examplescripts"

    def shortHelpString(self) -> str:
        return "Example algorithm short description"

    def initAlgorithm(self, config: Optional[dict[str, Any]] = None):
        self.addParameter(
            QgsProcessingParameterFeatureSource(
                self.INPUT, "Input layer",
                [QgsProcessing.SourceType.TypeVectorAnyGeometry],
            )
        )
        self.addParameter(
            QgsProcessingParameterFeatureSink(self.OUTPUT, "Output layer")
        )

    def processAlgorithm(self, parameters, context, feedback):
        source = self.parameterAsSource(parameters, self.INPUT, context)
        if source is None:
            raise QgsProcessingException(
                self.invalidSourceError(parameters, self.INPUT))

        (sink, dest_id) = self.parameterAsSink(
            parameters, self.OUTPUT, context,
            source.fields(), source.wkbType(), source.sourceCrs())

        feedback.pushInfo(f"CRS is {source.sourceCrs().authid()}")
        if sink is None:
            raise QgsProcessingException(
                self.invalidSinkError(parameters, self.OUTPUT))

        total = 100.0 / source.featureCount() if source.featureCount() else 0
        for current, feature in enumerate(source.getFeatures()):
            if feedback.isCanceled():
                break
            sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)
            feedback.setProgress(int(current * total))

        # 嵌套调用其他 Processing 算法
        if False:
            buffered_layer = processing.run(
                "native:buffer",
                {"INPUT": dest_id, "DISTANCE": 1.5,
                 "SEGMENTS": 5, "END_CAP_STYLE": 0,
                 "JOIN_STYLE": 0, "MITER_LIMIT": 2,
                 "DISSOLVE": False, "OUTPUT": "memory:"},
                context=context, feedback=feedback
            )["OUTPUT"]

        return {self.OUTPUT: dest_id}

    def createInstance(self):
        return self.__class__()
```

## 重要的虚方法

### 分组与帮助

| 方法 | 签名 | 说明 |
|------|------|------|
| `group()` | `→ str` | 组名称（本地化） |
| `groupId()` | `→ str` | 组 ID（不可本地化，小写字母数字） |
| `shortHelpString()` | `→ str` | 简短帮助文本（本地化） |
| `helpUrl()` | `→ str` | 帮助页面 URL |
| `shortDescription()` | `→ str` | 简短描述 |
| `tags()` | `→ list[str]` | 搜索标签列表 |

### 生命周期

| 方法 | 签名 | 说明 |
|------|------|------|
| `prepareAlgorithm()` | `(parameters, context, feedback)` | 主线程预处理，返回是否成功 |
| `postProcessAlgorithm()` | `(parameters, context, feedback)` | 主线程后处理 |
| `preprocessParameters()` | `(parameters) → dict` | 参数预处理/清理 |
| `checkParameterValues()` | `(parameters, context) → (bool, str)` | 参数验证 |
| `canExecute()` | `→ (bool, str)` | 检查外部依赖是否满足 |

### 标志

| 方法 | 签名 | 默认值 |
|------|------|--------|
| `flags()` | `→ ProcessingAlgorithmFlags` | `FlagSupportsBatch \| FlagCanCancel` |
| `documentationFlags()` | `→ ProcessingAlgorithmDocumentationFlags` | 无 |

### 就地编辑

| 方法 | 签名 | 说明 |
|------|------|------|
| `supportInPlaceEdit()` | `(layer) → bool` | 是否支持就地编辑 |

## 参数评估方法速查表

在 `processAlgorithm()` 中用于从 `parameters` 字典读取用户输入：

### 数据类型读取

| 方法 | 返回类型 | 对应参数类 |
|------|----------|-----------|
| `parameterAsSource()` | `QgsProcessingFeatureSource` | `QgsProcessingParameterFeatureSource` |
| `parameterAsVectorLayer()` | `QgsVectorLayer` | `QgsProcessingParameterVectorLayer` |
| `parameterAsRasterLayer()` | `QgsRasterLayer` | `QgsProcessingParameterRasterLayer` |
| `parameterAsMeshLayer()` | `QgsMeshLayer` | `QgsProcessingParameterMeshLayer` |
| `parameterAsPointCloudLayer()` | `QgsPointCloudLayer` | `QgsProcessingParameterPointCloudLayer` |
| `parameterAsLayer()` | `QgsMapLayer` | `QgsProcessingParameterMapLayer` |
| `parameterAsLayerList()` | `list[QgsMapLayer]` | `QgsProcessingParameterMultipleLayers` |
| `parameterAsFile()` | `str` | `QgsProcessingParameterFile` |
| `parameterAsFileList()` | `list[str]` | `QgsProcessingParameterMultipleLayers` (TypeFile) |

### 输出数据写入

| 方法 | 返回类型 | 说明 |
|------|----------|------|
| `parameterAsSink()` | `(QgsFeatureSink, str)` | 矢量要素输出汇 |
| `parameterAsFileOutput()` | `str` | 文件输出路径 |

### 基础类型读取

| 方法 | 返回类型 | 对应参数类 |
|------|----------|-----------|
| `parameterAsBool()` / `parameterAsBoolean()` | `bool` | `QgsProcessingParameterBoolean` |
| `parameterAsInt()` | `int` | `QgsProcessingParameterNumber` (Integer) |
| `parameterAsInts()` | `list[int]` | 多选数值 |
| `parameterAsDouble()` | `float` | `QgsProcessingParameterNumber` (Double) |
| `parameterAsEnum()` | `int` | `QgsProcessingParameterEnum` |
| `parameterAsEnumString()` | `str` | `QgsProcessingParameterEnum`（字符串形式） |
| `parameterAsEnums()` | `list[int]` | 多选枚举 |
| `parameterAsString()` | `str` | `QgsProcessingParameterString` |
| `parameterAsStrings()` | `list[str]` | 多选字符串 |
| `parameterAsExpression()` | `str` | `QgsProcessingParameterExpression` |
| `parameterAsColor()` | `QColor` | `QgsProcessingParameterColor` |
| `parameterAsDateTime()` | `QDateTime` | `QgsProcessingParameterDateTime` |
| `parameterAsRange()` | `list[float]` | `QgsProcessingParameterRange` |
| `parameterAsMatrix()` | `list[Any]` | `QgsProcessingParameterMatrix` |

### 空间类型读取

| 方法 | 返回类型 | 对应参数类 |
|------|----------|-----------|
| `parameterAsExtent()` | `QgsRectangle` | `QgsProcessingParameterExtent` |
| `parameterAsPoint()` | `QgsPointXY` | `QgsProcessingParameterPoint` |
| `parameterAsGeometry()` | `QgsGeometry` | `QgsProcessingParameterGeometry` |
| `parameterAsCrs()` | `QgsCoordinateReferenceSystem` | `QgsProcessingParameterCrs` |

### 字段与数据库

| 方法 | 返回类型 | 对应参数类 |
|------|----------|-----------|
| `parameterAsFields()` | `list[str]` | `QgsProcessingParameterField`（3.40 起弃用，用 `parameterAsStrings`） |
| `parameterAsField()` | `str` | `QgsProcessingParameterField` |
| `parameterAsConnectionName()` | `str` | `QgsProcessingParameterProviderConnection` |
| `parameterAsSchema()` | `str` | `QgsProcessingParameterDatabaseSchema` |
| `parameterAsDatabaseTableName()` | `str` | `QgsProcessingParameterDatabaseTable` |

### ⚠️ 线程安全警告

以下方法**非线程安全**，需使用 `FlagNoThreading` 或仅在 `prepareAlgorithm()`/`postProcessAlgorithm()` 中访问：

| 方法 | 说明 |
|------|------|
| `parameterAsAnnotationLayer()` | 注释图层（3.22+） |
| `parameterAsLayout()` | 打印布局（3.8+） |
| `parameterAsLayoutItem()` | 布局项（3.8+） |

## 错误处理辅助方法

```python
self.invalidSourceError(parameters, name)   # 源参数无效
self.invalidSinkError(parameters, name)      # 输出汇无效
self.invalidRasterError(parameters, name)    # 栅格图层无效
self.invalidPointCloudError(parameters, name) # 点云图层无效
self.writeFeatureError(parameters, name)      # 要素写入失败
```

## 静态错误消息

这些方法返回用户友好的中文/本地化错误字符串，应在 `raise QgsProcessingException(...)` 中使用。

## 算法 ID 格式

算法完整 ID 格式为 `provider_id:algorithm_name`，例如：
- `qgis:buffer`
- `native:buffer`
- `gdal:cliprasterbyextent`
