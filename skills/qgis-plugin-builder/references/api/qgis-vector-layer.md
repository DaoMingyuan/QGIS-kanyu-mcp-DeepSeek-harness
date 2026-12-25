# QgsVectorLayer

> QGIS 3.34 / 4.x API 参考 — 核心类（core library）

## 用途

`QgsVectorLayer` 表示一个矢量图层，支持点/线/面/多几何类型数据的读取、编辑、选择、渲染、标注、连接、属性表配置、操作（Actions）等。它是最常用的图层类型，封装了 `QgsVectorDataProvider`，并维护一个编辑缓冲区（`QgsVectorLayerEditBuffer`）用于在提交前暂存更改。同时实现 `QgsFeatureSink` 接口，可直接接受要素写入。

## 继承链

```
QObject
  └── QgsMapLayer
        └── QgsVectorLayer  (实现 QgsFeatureSink, QgsAbstractProfileSource)
```

## 源码

- **GitHub 头文件**: https://github.com/qgis/QGIS/blob/master/src/core/vector/qgsvectorlayer.h
- **API 文档**: https://api.qgis.org/api/classQgsVectorLayer.html

## 构造函数

```python
QgsVectorLayer(path: str = "",
               baseName: str = "",
               providerLib: str = "ogr",
               options: QgsVectorLayer.LayerOptions = QgsVectorLayer.LayerOptions())
```

`LayerOptions` 包含忽略驱动选项、加载默认样式、只读等加载设置。

## 关键枚举（来自 Qgis 命名空间）

| 枚举 | 用途 |
|------|------|
| `Qgis.GeometryType` | Point / Line / Polygon / UnknownGeometry / NullGeometry |
| `Qgis.WkbType` | 详细 WKB 类型（Point, LineString, Polygon, MultiPoint, ... 含 Z/M） |
| `Qgis.SelectBehavior` | 选择行为：SetSelection / AddToSelection / IntersectSelection / RemoveFromSelection |
| `Qgis.VectorEditResult` | 顶点编辑结果：Success / EmptyGeometry / InvalidGeometry / EditFailed |
| `Qgis.GeometryOperationResult` | 几何操作结果码 |
| `Qgis.SpatialIndexPresence` | 空间索引状态：NotPresent / Present / Unknown |
| `Qgis.FeatureAvailability` | 要素可用性 |

## 几何与类型

| Python 签名 | 说明 |
|-------------|------|
| `geometryType() -> Qgis.GeometryType` | 返回点/线/面类型。 |
| `wkbType() -> Qgis.WkbType` | 返回 WKBType，错误时返回 WKBUnknown。 |
| `isSpatial() -> bool` | 是否为几何图层（NoGeometry/UnknownGeometry 返回 False）。 |
| `isSqlQuery() -> bool` | 是否为 SQL 查询图层。 |
| `geometryOptions() -> QgsGeometryOptions` | 编辑时自动应用的几何配置。 |

## 字段

| Python 签名 | 说明 |
|-------------|------|
| `fields() -> QgsFields` | 图层字段列表。 |
| `addAttribute(field: QgsField) -> bool` | 添加属性字段（不提交）。 |
| `addExpressionField(exp: str, fld: QgsField) -> int` | 添加通过表达式计算的新字段。 |
| `deleteAttribute(attr: int) -> bool` | 删除属性字段（不提交）。 |
| `deleteAttributes(attrs: List[int]) -> bool` | 删除多个属性字段。 |
| `renameAttribute(index: int, newName: str) -> bool` | 重命名属性字段。 |
| `removeExpressionField(index: int)` | 移除表达式字段。 |
| `updateExpressionField(index: int, exp: str)` | 更改表达式字段的表达式。 |
| `updateFields()` | 重新生成字段（来自 dataProvider、join、虚拟字段）。 |
| `attributeList() -> List[int]` | 属性索引列表。 |
| `attributeAlias(index: int) -> str` | 属性别名。 |
| `attributeDisplayName(index: int) -> str` | 别名（如有）或字段名。 |
| `setFieldAlias(index: int, aliasString: str)` | 设置属性别名。 |
| `removeFieldAlias(index: int)` | 移除属性别名。 |
| `fieldConstraints(fieldIndex: int) -> QgsFieldConstraints.Constraints` | 字段约束。 |
| `setFieldConstraint(index, constraint, strength=...)` | 设置字段约束。 |
| `removeFieldConstraint(index, constraint)` | 移除字段约束。 |
| `constraintExpression(index: int) -> str` | 约束表达式。 |
| `setConstraintExpression(index, expression, description="")` | 设置约束表达式。 |
| `editorWidgetSetup(index: int) -> QgsEditorWidgetSetup` | 编辑器组件设置。 |
| `setEditorWidgetSetup(index: int, setup: QgsEditorWidgetSetup)` | 设置编辑器组件。 |
| `defaultValue(index: int, feature: QgsFeature = QgsFeature(), context: QgsExpressionContext = None) -> QVariant` | 字段默认值。 |
| `defaultValueDefinition(index: int) -> QgsDefaultValue` | 默认值定义。 |
| `setDefaultValueDefinition(index: int, definition: QgsDefaultValue)` | 设置默认值定义。 |

## 要素计数与查询

| Python 签名 | 说明 |
|-------------|------|
| `featureCount() -> int` | 要素计数（含未提交更改）。 |
| `featureCount(legendKey: str) -> int` | 指定图例键渲染的要素数。 |
| `hasFeatures() -> Qgis.FeatureAvailability` | 是否有要素。 |
| `getFeature(fid: QgsFeatureId) -> QgsFeature` | 查询指定 ID 的要素。 |
| `getFeatures(request: QgsFeatureRequest = QgsFeatureRequest()) -> QgsFeatureIterator` | 按请求查询要素。 |
| `getFeatures(fids: QgsFeatureIds) -> QgsFeatureIterator` | 按 ID 集合查询。 |
| `getFeatures(rectangle: QgsRectangle) -> QgsFeatureIterator` | 按矩形范围查询。 |
| `getFeatures(expression: str) -> QgsFeatureIterator` | 按表达式查询。 |
| `getGeometry(fid: QgsFeatureId) -> QgsGeometry` | 查询指定 ID 的几何。 |
| `aggregate(aggregate, fieldOrExpression, parameters=..., context=None, ok=None, fids=None, feedback=None, error=None) -> QVariant` | 计算聚合值。 |
| `maximumValue(index: int) -> QVariant` | 属性列最大值。 |
| `minimumValue(index: int) -> QVariant` | 属性列最小值。 |
| `minimumAndMaximumValue(index: int) -> (QVariant, QVariant)` | 同时计算最小和最大值。 |
| `uniqueValues(fieldIndex: int, limit: int = -1) -> Set[QVariant]` | 唯一值集合。 |
| `uniqueStringsMatching(index: int, substring: str, limit: int = -1, feedback: QgsFeedback = None) -> List[str]` | 包含子串的唯一字符串。 |

## 选择操作

| Python 签名 | 说明 |
|-------------|------|
| `selectedFeatureIds() -> QgsFeatureIds` | 选中要素的 ID 列表。 |
| `selectedFeatures() -> List[QgsFeature]` | 选中要素的副本。 |
| `selectedFeatureCount() -> int` | 选中要素数量。 |
| `getSelectedFeatures(request: QgsFeatureRequest = QgsFeatureRequest()) -> QgsFeatureIterator` | 选中要素迭代器。 |
| `select(featureIds: QgsFeatureIds)` (slot) | 按 ID 选择要素。 |
| `select(featureId: QgsFeatureId)` (slot) | 选择单个要素。 |
| `deselect(featureIds: QgsFeatureIds)` (slot) | 取消选择。 |
| `deselect(featureId: QgsFeatureId)` (slot) | 取消选择单个要素。 |
| `removeSelection()` (slot) | 清除选择。 |
| `reselect()` (slot) | 重新选择之前选中的要素集。 |
| `selectAll()` (slot) | 选择所有要素。 |
| `selectByExpression(expression: str, behavior: Qgis.SelectBehavior = Qgis.SelectBehavior.SetSelection, context: QgsExpressionContext = None)` | 按表达式选择。 |
| `selectByIds(ids: QgsFeatureIds, behavior: Qgis.SelectBehavior = Qgis.SelectBehavior.SetSelection, validateIds: bool = False)` | 按 ID 列表选择。 |
| `selectByRect(rect: QgsRectangle, behavior: Qgis.SelectBehavior = Qgis.SelectBehavior.SetSelection)` | 按矩形选择。 |
| `modifySelection(selectIds: QgsFeatureIds, deselectIds: QgsFeatureIds)` | 修改当前选择。 |
| `invertSelection()` | 反选。 |
| `invertSelectionInRectangle(rect: QgsRectangle)` | 反选矩形内要素。 |
| `boundingBoxOfSelected() -> QgsRectangle` | 选中要素的边界框。 |

## 编辑操作

| Python 签名 | 说明 |
|-------------|------|
| `startEditing() -> bool` (slot) | 使图层可编辑。 |
| `commitChanges(stopEditing: bool = True) -> bool` (slot) | 提交缓冲更改到数据提供者。 |
| `commitErrors() -> List[str]` | 提交时的错误消息列表。 |
| `rollBack(deleteBuffer: bool = True) -> bool` (slot) | 停止编辑并丢弃未提交更改。 |
| `isEditable() -> bool` | 是否处于编辑模式。 |
| `isModified() -> bool` | 自上次提交后是否被修改。 |
| `isEditCommandActive() -> bool` | 编辑命令是否激活。 |
| `editBuffer() -> QgsVectorLayerEditBuffer` | 未提交编辑操作缓冲区（仅编辑状态有效）。 |
| `beginEditCommand(text: str)` | 创建撤销/重做编辑命令。 |
| `endEditCommand()` | 结束编辑命令并添加到撤销/重做栈。 |
| `destroyEditCommand()` | 销毁活动命令并恢复其中所有更改。 |
| `supportsEditing() -> bool` | 是否支持编辑。 |
| `allowCommit() -> bool` | 是否允许提交更改。 |
| `setAllowCommit(allowCommit: bool)` | 设置是否允许提交。 |
| `setReadOnly(readonly: bool = True) -> bool` | 设置图层只读。 |
| `updateFeature(feature: QgsFeature, skipDefaultValues: bool = False) -> bool` | 更新现有要素（属性和几何）。 |

## 要素增删改

| Python 签名 | 说明 |
|-------------|------|
| `addFeature(feature: QgsFeature, flags: QgsFeatureSink.Flags = QgsFeatureSink.Flags()) -> bool` | 添加单个要素。 |
| `addFeatures(features: List[QgsFeature], flags: QgsFeatureSink.Flags = ...) -> bool` | 添加要素列表。 |
| `deleteFeature(fid: QgsFeatureId, context: QgsVectorLayer.DeleteContext = None) -> bool` | 删除要素（不提交）。 |
| `deleteFeatures(fids: QgsFeatureIds, context: QgsVectorLayer.DeleteContext = None) -> bool` | 删除多个要素。 |
| `deleteSelectedFeatures(deletedCount: int = None, context: QgsVectorLayer.DeleteContext = None) -> bool` | 删除选中要素。 |
| `changeAttributeValue(fid: QgsFeatureId, field: int, newValue: QVariant, oldValue: QVariant = QVariant(), skipDefaultValues: bool = False, context: QgsVectorLayerToolsContext = None) -> bool` | 修改属性值（不立即提交）。 |
| `changeAttributeValues(fid: QgsFeatureId, newValues: Dict[int, QVariant], oldValues: Dict[int, QVariant] = ..., skipDefaultValues: bool = False, context: QgsVectorLayerToolsContext = None) -> bool` | 修改多个属性值。 |
| `changeGeometry(fid: QgsFeatureId, geometry: QgsGeometry, skipDefaultValue: bool = False) -> bool` | 修改要素几何（不立即提交）。 |

## 顶点编辑（节选）

| Python 签名 | 说明 |
|-------------|------|
| `insertVertex(point: QgsPoint, atFeatureId: QgsFeatureId, beforeVertex: int) -> bool` | 插入新顶点。 |
| `insertVertex(x: float, y: float, atFeatureId: QgsFeatureId, beforeVertex: int) -> bool` | 插入新顶点（坐标方式）。 |
| `moveVertex(p: QgsPoint, atFeatureId: QgsFeatureId, atVertex: int) -> bool` | 移动顶点。 |
| `deleteVertex(featureId: QgsFeatureId, vertex: int) -> Qgis.VectorEditResult` | 删除顶点。 |
| `deleteVertices(featureId: QgsFeatureId, vertices: Set[int]) -> Qgis.VectorEditResult` | 删除多个顶点。 |
| `addPart(ring: QgsPointSequence) -> Qgis.GeometryOperationResult` | 添加部分到多部件要素。 |
| `addRing(ring: QgsPointSequence, featureId: QgsFeatureId = None) -> Qgis.GeometryOperationResult` | 添加环到多边形。 |
| `addTopologicalPoints(geom: QgsGeometry) -> int` | 为几何所有顶点添加拓扑点。 |
| `translateFeature(featureId: QgsFeatureId, dx: float, dy: float) -> int` | 平移要素。 |
| `splitFeatures(splitLine: QgsPointSequence, topologicalEditing: bool = False) -> Qgis.GeometryOperationResult` | 按线分割要素。 |

## 渲染与标注

| Python 签名 | 说明 |
|-------------|------|
| `renderer() -> QgsFeatureRenderer` | 2D 要素渲染器。 |
| `setRenderer(r: QgsFeatureRenderer)` | 设置 2D 要素渲染器。 |
| `addFeatureRendererGenerator(generator: QgsFeatureRendererGenerator)` | 添加渲染器生成器。 |
| `removeFeatureRendererGenerator(id: str)` | 移除渲染器生成器。 |
| `labeling() -> QgsAbstractVectorLayerLabeling` | 标注配置。 |
| `setLabeling(labeling: QgsAbstractVectorLayerLabeling)` | 设置标注配置。 |
| `labelsEnabled() -> bool` | 标注是否启用。 |
| `setLabelsEnabled(enabled: bool)` | 设置标注启用状态。 |
| `featureBlendMode() -> QPainter.CompositionMode` | 要素混合模式。 |
| `setFeatureBlendMode(blendMode: QPainter.CompositionMode)` | 设置要素混合模式。 |
| `countSymbolFeatures(storeSymbolFids: bool = False) -> QgsVectorLayerFeatureCounter` | 统计符号要素数。 |
| `simplifyMethod() -> QgsVectorSimplifyMethod` | 简化设置。 |
| `setSimplifyMethod(simplifyMethod: QgsVectorSimplifyMethod)` | 设置简化设置。 |

## 图表

| Python 签名 | 说明 |
|-------------|------|
| `diagramLayerSettings() -> QgsDiagramLayerSettings` | 图表图层设置。 |
| `diagramRenderer() -> QgsDiagramRenderer` | 图表渲染器。 |
| `diagramsEnabled() -> bool` | 图表是否启用。 |
| `setDiagramLayerSettings(s: QgsDiagramLayerSettings)` | 设置图表图层设置。 |
| `setDiagramRenderer(r: QgsDiagramRenderer)` | 设置图表渲染器。 |

## 连接（Joins）

| Python 签名 | 说明 |
|-------------|------|
| `addJoin(joinInfo: QgsVectorLayerJoinInfo) -> bool` | 连接另一个矢量图层。 |
| `removeJoin(joinLayerId: str) -> bool` | 移除矢量图层连接。 |
| `joinBuffer() -> QgsVectorLayerJoinBuffer` | 连接缓冲对象。 |
| `vectorJoins() -> List[QgsVectorLayerJoinInfo]` | 连接列表。 |

## 数据提供者与源

| Python 签名 | 说明 |
|-------------|------|
| `dataProvider() -> QgsVectorDataProvider` | 数据提供者。 |
| `storageType() -> str` | 永久存储类型。 |
| `dataComment() -> str` | 数据提供者中的描述。 |
| `subsetString() -> str` | 子集字符串。 |
| `setSubsetString(subset: str) -> bool` | 设置子集字符串。 |
| `sourceName() -> str` | 源的显示名称。 |
| `sourceCrs() -> QgsCoordinateReferenceSystem` | 源 CRS。 |
| `sourceExtent() -> QgsRectangle` | 源几何范围。 |
| `sourceExtent3D() -> QgsBox3D` | 源 3D 范围。 |
| `setProviderEncoding(encoding: str)` | 设置数据提供者文本编码。 |
| `reload()` | 与数据源变更同步。 |
| `dependencies() -> Set[QgsMapLayerDependency]` | 依赖列表。 |
| `setDependencies(layers: Set[QgsMapLayerDependency]) -> bool` | 设置依赖列表。 |

## 范围 / 属性表 / 操作

| Python 签名 | 说明 |
|-------------|------|
| `extent() -> QgsRectangle` | 图层范围。 |
| `extent3D() -> QgsBox3D` | 3D 范围。 |
| `updateExtents(force: bool = False)` | 更新图层范围。 |
| `attributeTableConfig() -> QgsAttributeTableConfig` | 属性表配置。 |
| `setAttributeTableConfig(attributeTableConfig: QgsAttributeTableConfig)` | 设置属性表配置。 |
| `actions() -> QgsActionManager` | 所有图层操作（Actions）。 |
| `editFormConfig() -> QgsEditFormConfig` | 编辑表单配置。 |
| `setEditFormConfig(editFormConfig: QgsEditFormConfig)` | 设置编辑表单配置。 |

## 辅助 / 关系 / 主键

| Python 签名 | 说明 |
|-------------|------|
| `auxiliaryLayer() -> QgsAuxiliaryLayer` | 当前辅助图层。 |
| `setAuxiliaryLayer(layer: QgsAuxiliaryLayer = None)` | 设置辅助图层。 |
| `loadAuxiliaryLayer(storage: QgsAuxiliaryStorage, key: str = "") -> bool` | 加载辅助图层。 |
| `displayExpression() -> str` | 预览表达式。 |
| `setDisplayExpression(displayExpression: str)` | 设置预览表达式。 |
| `displayField() -> str` | 简单字段时的显示字段简写。 |
| `referencingRelations(idx: int) -> List[QgsRelation]` | 外键在本图层的关联关系。 |
| `weakRelations() -> List[QgsWeakRelation]` | 弱关联关系。 |
| `primaryKeyAttributes() -> List[int]` | 主键属性列表。 |
| `capabilitiesString() -> str` | 能力（逗号分隔、已翻译）。 |
| `hasSpatialIndex() -> Qgis.SpatialIndexPresence` | 空间索引状态。 |

## 关键信号

### 编辑相关

| 信号 | 参数 | 说明 |
|------|------|------|
| `editingStarted` | (无) | 编辑开始（继承自 QgsMapLayer）。 |
| `editingStopped` | (无) | 编辑成功写入（继承）。 |
| `beforeEditingStarted` | (无) | 编辑开始前。 |
| `beforeCommitChanges` | `bool stopEditing` | 提交前。 |
| `beforeRollBack` | (无) | 回滚前。 |
| `afterCommitChanges` | (无) | 提交到数据提供者后。 |
| `afterRollBack` | (无) | 回滚后。 |
| `editCommandStarted` | `str` (text) | 编辑命令开始。 |
| `editCommandEnded` | (无) | 编辑命令成功结束。 |
| `editCommandDestroyed` | (无) | 编辑命令销毁。 |
| `allowCommitChanged` | (无) | allowCommit 变化。 |
| `readOnlyChanged` | (无) | 只读状态改变。 |
| `supportsEditingChanged` | (无) | 只读状态或提供者改变。 |

### 属性 / 要素变更

| 信号 | 参数 | 说明 |
|------|------|------|
| `attributeAdded` | `int idx` | 新属性添加。 |
| `attributeDeleted` | `int idx` | 属性删除。 |
| `attributeValueChanged` | `QgsFeatureId fid, int idx, QVariant value` | 编辑缓冲区中属性值变更。 |
| `beforeAddingExpressionField` | `str` (fieldName) | 表达式字段添加前。 |
| `beforeRemovingExpressionField` | `int idx` | 表达式字段删除前。 |
| `updatedFields` | (无) | 可用字段变更。 |
| `displayExpressionChanged` | (无) | 显示表达式变更。 |
| `editFormConfigChanged` | (无) | 编辑表单配置变更。 |
| `featureAdded` | `QgsFeatureId fid` | 新要素添加。 |
| `featureDeleted` | `QgsFeatureId fid` | 要素删除。 |
| `featuresDeleted` | `QgsFeatureIds fids` | 多个要素删除。 |
| `geometryChanged` | `QgsFeatureId fid, QgsGeometry geometry` | 编辑缓冲区中几何变更。 |
| `layerModified` | (无) | 图层被修改（继承）。 |

### 提交后

| 信号 | 参数 | 说明 |
|------|------|------|
| `committedAttributesAdded` | `str layerId, List[QgsField] addedAttributes` | 属性添加到提供者。 |
| `committedAttributesDeleted` | `str layerId, List[int] deletedAttributes` | 属性从提供者删除。 |
| `committedAttributeValuesChanges` | `str layerId, Dict changedAttributesValues` | 属性值保存到提供者。 |
| `committedFeaturesAdded` | `str layerId, List[QgsFeature] addedFeatures` | 要素添加到提供者。 |
| `committedFeaturesRemoved` | `str layerId, QgsFeatureIds deletedFeatureIds` | 要素从提供者删除。 |
| `committedGeometriesChanges` | `str layerId, Dict changedGeometries` | 几何保存到提供者。 |

### 选择 / 渲染 / 其他

| 信号 | 参数 | 说明 |
|------|------|------|
| `selectionChanged` | `QgsFeatureIds selected, QgsFeatureIds deselected, bool clearAndSelect` | 选择变更。 |
| `featureBlendModeChanged` | `QPainter.CompositionMode` | 要素混合模式改变。 |
| `symbolFeatureCountMapChanged` | (无) | 符号要素计数重新计算。 |
| `subsetStringChanged` | (无) | 子集字符串变更。 |
| `raiseError` | `str` (msg) | 错误信号。 |

## Python 代码示例

### 示例 1：按表达式选择并缩放到选中要素

```python
from qgis.core import QgsProject

layer = QgsProject.instance().mapLayersByName("roads")[0]

# 按表达式选择
layer.selectByExpression('"highway" = \'primary\'')

# 打印选中要素数
print("选中:", layer.selectedFeatureCount())

# 缩放到选中要素
canvas = iface.mapCanvas()
canvas.zoomToSelected(layer)
```

### 示例 2：编辑会话 — 添加要素并提交

```python
from qgis.core import QgsProject, QgsFeature, QgsGeometry, edit

layer = QgsProject.instance().mapLayersByName("points")[0]

# 使用 edit() 上下文管理器（自动 begin/endEditCommand + commit）
with edit(layer):
    feat = QgsFeature(layer.fields())
    feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(125.6, 10.1)))
    feat["name"] = "测试点"
    layer.addFeature(feat)

# 等价的手动写法：
# layer.startEditing()
# layer.beginEditCommand("添加要素")
# layer.addFeature(feat)
# layer.endEditCommand()
# layer.commitChanges()
```

## 交叉引用

- `QgsMapLayer` — 基类
- `QgsVectorDataProvider` — 数据提供者
- `QgsVectorLayerEditBuffer` — 编辑缓冲区（`editBuffer()`）
- `QgsFeatureRenderer` — 渲染器（`renderer()`/`setRenderer()`）
- `QgsAbstractVectorLayerLabeling` — 标注（`labeling()`/`setLabeling()`）
- `QgsVectorLayerJoinInfo` / `QgsVectorLayerJoinBuffer` — 连接
- `QgsAttributeTableConfig` — 属性表配置
- `QgsActionManager` — 操作（`actions()`）
- `QgsEditFormConfig` — 编辑表单配置
- `QgsAuxiliaryLayer` — 辅助图层
- `QgsFeatureRequest` / `QgsFeatureIterator` — 要素查询
- `Qgis::GeometryType` / `Qgis::WkbType` / `Qgis::SelectBehavior` — 枚举
