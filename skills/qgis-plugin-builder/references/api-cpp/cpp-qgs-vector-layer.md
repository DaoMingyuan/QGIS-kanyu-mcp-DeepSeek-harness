# QgsVectorLayer (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgsvectorlayer.h`

## 类用途

`QgsVectorLayer` 继承自 `QgsMapLayer`，是 QGIS 中表示矢量图层的核心类，管理基于矢量的数据集（点、线、面）。它提供完整的要素 CRUD 操作、编辑缓冲（撤销/重做）、选择管理、几何编辑（顶点/环/部分操作）、字段管理、标注/图表配置、聚合统计、连接（join）等功能。该类不可拷贝，通过 `clone()` 创建副本。

## 继承链

```
QObject
  └── QgsMapLayer
        └── QgsVectorLayer
              └── (实现 QgsFeatureSink 接口)
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/vector/qgsvectorlayer.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/vector/qgsvectorlayer.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsVectorLayer.html

## 关键枚举（引用自 Qgis 命名空间）

| 枚举 | 说明 |
|------|------|
| `Qgis::GeometryType` | 几何类型（Point, Line, Polygon, Unknown, NoGeometry） |
| `Qgis::WkbType` | WKB 几何类型 |
| `Qgis::GeometryOperationResult` | 几何操作结果码 |
| `Qgis::VectorEditResult` | 矢量编辑结果 |
| `Qgis::SelectBehavior` | 选择行为（SetSelection, AddToSelection, RemoveFromSelection, IntersectSelection） |
| `Qgis::VectorLayerTypeFlags` | 矢量图层类型标志 |

## 内部结构体

```cpp
struct DeleteContext;   // 级联删除要素的上下文
struct LayerOptions;    // 加载矢量图层的设置选项
```

## 重要公共方法（完整 C++ 签名）

### 构造与析构

```cpp
QgsVectorLayer(const QString &path = QString(),
               const QString &baseName = QString(),
               const QString &providerLib = "ogr",
               const QgsVectorLayer::LayerOptions &options = QgsVectorLayer::LayerOptions());
QgsVectorLayer(const QgsVectorLayer &rhs) = delete;
~QgsVectorLayer() override;
QgsVectorLayer &operator=(QgsVectorLayer const &rhs) = delete;
QgsVectorLayer *clone() const override;
```

### 图层信息与属性

```cpp
Q_INVOKABLE Qgis::GeometryType geometryType() const;
Q_INVOKABLE Qgis::WkbType wkbType() const FINAL;
QgsFields fields() const FINAL;
long long featureCount() const FINAL;
long long featureCount(const QString &legendKey) const;
QString storageType() const;
bool isSpatial() const FINAL;
bool isSqlQuery() const;
Qgis::VectorLayerTypeFlags vectorLayerTypeFlags() const;
```

### 要素查询

```cpp
QgsFeatureIterator getFeatures(const QgsFeatureRequest &request = QgsFeatureRequest()) const FINAL;
QgsFeatureIterator getFeatures(const QgsFeatureIds &fids);
QgsFeatureIterator getFeatures(const QgsRectangle &rectangle);
QgsFeatureIterator getFeatures(const QString &expression);
QgsFeature getFeature(QgsFeatureId fid) const;
QgsGeometry getGeometry(QgsFeatureId fid) const;
QgsFeatureIterator getSelectedFeatures(QgsFeatureRequest request = QgsFeatureRequest()) const;
```

### 选择操作

```cpp
Q_INVOKABLE const QgsFeatureIds &selectedFeatureIds() const;
Q_INVOKABLE QgsFeatureList selectedFeatures() const;
int selectedFeatureCount() const;
Q_INVOKABLE void select(const QgsFeatureIds &featureIds);
void select(QgsFeatureId featureId);
Q_INVOKABLE void deselect(const QgsFeatureIds &featureIds);
void deselect(QgsFeatureId featureId);
Q_INVOKABLE void removeSelection();
void reselect();
Q_INVOKABLE void selectAll();
Q_INVOKABLE void selectByExpression(const QString &expression,
    Qgis::SelectBehavior behavior = Qgis::SelectBehavior::SetSelection,
    QgsExpressionContext *context = nullptr);
Q_INVOKABLE void selectByIds(const QgsFeatureIds &ids,
    Qgis::SelectBehavior behavior = Qgis::SelectBehavior::SetSelection);
Q_INVOKABLE void selectByRect(QgsRectangle &rect,
    Qgis::SelectBehavior behavior = Qgis::SelectBehavior::SetSelection);
Q_INVOKABLE void invertSelection();
Q_INVOKABLE void modifySelection(const QgsFeatureIds &selectIds,
                                  const QgsFeatureIds &deselectIds);
QgsRectangle boundingBoxOfSelected() const;
```

### 编辑控制

```cpp
Q_INVOKABLE bool startEditing();
Q_INVOKABLE bool commitChanges(bool stopEditing = true);
QStringList commitErrors() const;
Q_INVOKABLE bool rollBack(bool deleteBuffer = true);
bool isEditable() const FINAL;
bool isModified() const override;
bool supportsEditing() const override;
bool allowCommit() const;
void setAllowCommit(bool allowCommit);
bool setReadOnly(bool readonly = true);
bool isEditCommandActive() const;
```

### 要素增删改

```cpp
bool addFeature(QgsFeature &feature,
                QgsFeatureSink::Flags flags = QgsFeatureSink::Flags()) FINAL;
bool addFeatures(QgsFeatureList &features,
                 QgsFeatureSink::Flags flags = QgsFeatureSink::Flags()) FINAL;
bool deleteFeature(QgsFeatureId fid, QgsVectorLayer::DeleteContext *context = nullptr);
bool deleteFeatures(const QgsFeatureIds &fids, QgsVectorLayer::DeleteContext *context = nullptr);
Q_INVOKABLE bool deleteSelectedFeatures(int *deletedCount = nullptr,
    QgsVectorLayer::DeleteContext *context = nullptr);
bool updateFeature(QgsFeature &feature, bool skipDefaultValues = false);
bool changeAttributeValue(QgsFeatureId fid, int field, const QVariant &newValue,
                          const QVariant &oldValue = QVariant(),
                          bool skipDefaultValues = false);
bool changeAttributeValues(QgsFeatureId fid, const QgsAttributeMap &newValues,
                           const QgsAttributeMap &oldValues = QgsAttributeMap(),
                           bool skipDefaultValues = false);
bool changeGeometry(QgsFeatureId fid, QgsGeometry &geometry, bool skipDefaultValue = false);
```

### 几何编辑

```cpp
Q_INVOKABLE Qgis::GeometryOperationResult addPart(const QgsPointSequence &ring);
Q_INVOKABLE Qgis::GeometryOperationResult addRing(const QgsPointSequence &ring,
                                                   QgsFeatureId *featureId = nullptr);
Qgis::VectorEditResult deleteVertex(QgsFeatureId featureId, int vertex);
bool insertVertex(const QgsPoint &point, QgsFeatureId atFeatureId, int beforeVertex);
bool insertVertex(double x, double y, QgsFeatureId atFeatureId, int beforeVertex);
bool moveVertex(const QgsPoint &p, QgsFeatureId atFeatureId, int atVertex);
bool moveVertex(double x, double y, QgsFeatureId atFeatureId, int atVertex);
Q_INVOKABLE int translateFeature(QgsFeatureId featureId, double dx, double dy);
Q_INVOKABLE Qgis::GeometryOperationResult splitFeatures(const QgsPointSequence &splitLine,
                                                         bool topologicalEditing = false);
int addTopologicalPoints(const QgsGeometry &geom);
int addTopologicalPoints(const QgsPoint &p);
```

### 属性字段管理

```cpp
bool addAttribute(const QgsField &field);
int addExpressionField(const QString &exp, const QgsField &fld);
virtual bool deleteAttribute(int attr);
bool deleteAttributes(const QList<int> &attrs);
bool renameAttribute(int index, const QString &newName);
void removeExpressionField(int index);
void updateExpressionField(int index, const QString &exp);
void updateFields();
QVariant defaultValue(int index, const QgsFeature &feature = QgsFeature(),
                      QgsExpressionContext *context = nullptr) const;
QgsDefaultValue defaultValueDefinition(int index) const;
```

### 字段约束与别名

```cpp
QString attributeAlias(int index) const;
QString attributeDisplayName(int index) const;
void setFieldAlias(int index, const QString &aliasString);
void removeFieldAlias(int index);
QgsFieldConstraints::Constraints fieldConstraints(int fieldIndex) const;
void setFieldConstraint(int index, QgsFieldConstraints::Constraint constraint,
    QgsFieldConstraints::ConstraintStrength strength = QgsFieldConstraints::ConstraintStrengthHard);
void removeFieldConstraint(int index, QgsFieldConstraints::Constraint constraint);
void setConstraintExpression(int index, const QString &expression,
                             const QString &description = QString());
QgsEditorWidgetSetup editorWidgetSetup(int index) const;
void setEditorWidgetSetup(int index, const QgsEditorWidgetSetup &setup);
```

### 渲染与样式

```cpp
QgsFeatureRenderer *renderer();
void setRenderer(QgsFeatureRenderer *r);
QPainter::CompositionMode featureBlendMode() const;
void setFeatureBlendMode(QPainter::CompositionMode blendMode);
void setSimplifyMethod(const QgsVectorSimplifyMethod &simplifyMethod);
const QgsVectorSimplifyMethod &simplifyMethod() const;
```

### 标注与图表

```cpp
QgsAbstractVectorLayerLabeling *labeling();
void setLabeling(QgsAbstractVectorLayerLabeling *labeling);
bool labelsEnabled() const;
void setLabelsEnabled(bool enabled);
bool diagramsEnabled() const;
const QgsDiagramRenderer *diagramRenderer() const;
void setDiagramRenderer(QgsDiagramRenderer *r);
```

### 数据提供者与连接

```cpp
QgsVectorDataProvider *dataProvider() FINAL;
const QgsVectorDataProvider *dataProvider() const FINAL;
bool addJoin(const QgsVectorLayerJoinInfo &joinInfo);
bool removeJoin(const QString &joinLayerId);
QgsVectorLayerJoinBuffer *joinBuffer();
QList<QgsVectorLayerJoinInfo> vectorJoins() const;
```

### 编辑命令（撤销/重做）

```cpp
void beginEditCommand(const QString &text);
void endEditCommand();
void destroyEditCommand();
QgsVectorLayerEditBuffer *editBuffer();
```

### 聚合与统计

```cpp
QVariant aggregate(QgsAggregateCalculator::Aggregate aggregate,
                   const QString &fieldOrExpression,
                   const QgsAggregateCalculator::AggregateParameters &parameters = QgsAggregateCalculator::AggregateParameters(),
                   QgsExpressionContext *context = nullptr, bool *ok = nullptr,
                   QgsFeatureIds *fids = nullptr, QgsFeedback *feedback = nullptr,
                   QString *error = nullptr) const;
QVariant maximumValue(int index) const FINAL;
QVariant minimumValue(int index) const FINAL;
void minimumAndMaximumValue(int index, QVariant &minimum, QVariant &maximum) const;
QSet<QVariant> uniqueValues(int fieldIndex, int limit = -1) const FINAL;
```

## 关键信号

### 编辑信号

```cpp
void editingStarted();
void editingStopped();
void beforeEditingStarted();
void beforeModifiedCheck() const;
void layerModified();
void beforeCommitChanges(bool stopEditing);
void afterCommitChanges();
void beforeRollBack();
void afterRollBack();
void allowCommitChanged();
void supportsEditingChanged();
void readOnlyChanged();
```

### 要素变更信号

```cpp
void featureAdded(QgsFeatureId fid);
void featureDeleted(QgsFeatureId fid);
void featuresDeleted(const QgsFeatureIds &fids);
void geometryChanged(QgsFeatureId fid, const QgsGeometry &geometry);
void attributeValueChanged(QgsFeatureId fid, int idx, const QVariant &value);
void attributeAdded(int idx);
void attributeDeleted(int idx);
void updatedFields();
```

### 编辑命令信号

```cpp
void editCommandStarted(const QString &text);
void editCommandEnded();
void editCommandDestroyed();
```

### 提交到提供者的信号

```cpp
void committedAttributesAdded(const QString &layerId, const QList<QgsField> &addedAttributes);
void committedAttributesDeleted(const QString &layerId, const QgsAttributeList &deletedAttributes);
void committedAttributeValuesChanges(const QString &layerId, const QgsChangedAttributesMap &changedAttributesValues);
void committedFeaturesAdded(const QString &layerId, const QgsFeatureList &addedFeatures);
void committedFeaturesRemoved(const QString &layerId, const QgsFeatureIds &deletedFeatureIds);
void committedGeometriesChanges(const QString &layerId, const QgsGeometryMap &changedGeometries);
```

### 选择与渲染信号

```cpp
void selectionChanged(const QgsFeatureIds &selected,
                      const QgsFeatureIds &deselected, bool clearAndSelect);
void featureBlendModeChanged(QPainter::CompositionMode blendMode);
void displayExpressionChanged();
void subsetStringChanged();
void symbolFeatureCountMapChanged();
void raiseError(const QString &msg);
void editFormConfigChanged();
```

## C++ 代码示例

### 示例 1：编辑矢量图层要素

```cpp
#include <qgsvectorlayer.h>

QgsVectorLayer *layer = new QgsVectorLayer("/path/to/shapefile.shp", "roads", "ogr");
if (!layer->isValid()) return;

// 开始编辑会话
layer->startEditing();

// 修改属性值
layer->changeAttributeValue(1, 2, QVariant("new value"));

// 修改几何
QgsGeometry geom = QgsGeometry::fromWkt("POINT(10 20)");
layer->changeGeometry(1, geom);

// 添加新要素
QgsFeature feat(layer->fields());
feat.setGeometry(QgsGeometry::fromPointXY(QgsPointXY(30, 40)));
feat.setAttribute("name", "new point");
layer->addFeature(feat);

// 提交更改
if (!layer->commitChanges()) {
    qDebug() << "Commit failed:" << layer->commitErrors();
    layer->rollBack();
}
```

### 示例 2：查询与选择

```cpp
// 按表达式选择
layer->selectByExpression("\"population\" > 10000");

// 获取已选要素
const QgsFeatureIds selected = layer->selectedFeatureIds();
qDebug() << "Selected:" << selected.size();

// 遍历要素
QgsFeatureIterator it = layer->getFeatures();
QgsFeature feat;
while (it.nextFeature(feat)) {
    qDebug() << "Feature ID:" << feat.id()
             << "Geometry:" << feat.geometry().asWkt();
}
```

## 交叉引用

- `QgsMapLayer` — 父类
- `QgsFeature` — 要素
- `QgsGeometry` — 几何
- `QgsFields` — 字段集合
- `QgsFeatureRenderer` — 渲染器
- `QgsVectorDataProvider` — 数据提供者
- `QgsFeatureSink` — 实现的写入接口
- `QgsFeatureRequest` — 要素查询请求
- `QgsVectorLayerEditBuffer` — 编辑缓冲

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。`QgsVectorLayer` 实现了 `QgsFeatureSink` 接口，可直接作为要素写入目标。

