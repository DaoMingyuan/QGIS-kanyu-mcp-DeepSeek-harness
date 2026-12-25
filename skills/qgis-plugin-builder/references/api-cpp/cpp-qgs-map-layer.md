# QgsMapLayer (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgsmaplayer.h`

## 类用途

`QgsMapLayer` 是 QGIS 中所有地图图层类型（矢量、栅格、点云、注记等）的**抽象基类**。它定义了图层的通用接口：身份标识（ID/名称）、数据源、CRS、范围、元数据、渲染、样式管理、依赖、时间/高程属性等。该类不可拷贝，通过 `clone()` 纯虚函数由子类实现克隆。子类必须实现 `createMapRenderer()`、`readSymbology()`、`writeSymbology()`、`setTransformContext()` 等纯虚方法。

## 继承链

```
QObject
  └── QgsMapLayer (abstract)
        ├── QgsVectorLayer
        ├── QgsRasterLayer
        ├── QgsPluginLayer
        ├── QgsMeshLayer
        ├── QgsPointCloudLayer
        ├── QgsAnnotationLayer
        ├── QgsVectorTileLayer
        └── QgsTiledSceneLayer
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsmaplayer.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsmaplayer.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsMapLayer.html

## 关键枚举

### `LayerFlag`
```cpp
enum LayerFlag {
    Identifiable = 1 << 0,   // 可使用识别工具识别
    Removable    = 1 << 1,   // 可从项目中移除
    Searchable   = 1 << 2,   // 用于"搜索所有图层"定位器
    Private      = 1 << 3    // 在图层图例树中隐藏
};
```

### `PropertyType`
```cpp
enum PropertyType {
    Style    = 0,
    Metadata
};
```

### `ReadFlag`
```cpp
enum ReadFlag {
    FlagDontResolveLayers  = 1 << 0,
    FlagTrustLayerMetadata = 1 << 1,
    FlagReadExtentFromXml  = 1 << 2,
    FlagForceReadOnly      = 1 << 3
};
```

### `StyleCategory`
```cpp
enum StyleCategory {
    LayerConfiguration = 1 << 0,
    Symbology          = 1 << 1,
    Symbology3D        = 1 << 2,
    Labeling           = 1 << 3,
    Fields             = 1 << 4,
    Forms              = 1 << 5,
    Actions            = 1 << 6,
    MapTips            = 1 << 7,
    Diagrams           = 1 << 8,
    AttributeTable     = 1 << 9,
    Rendering          = 1 << 10,
    CustomProperties   = 1 << 11,
    GeometryOptions    = 1 << 12,
    Relations          = 1 << 13,
    Temporal           = 1 << 14,
    Legend             = 1 << 15,
    Elevation          = 1 << 16,
    Notes              = 1 << 17,
    AllStyleCategories
};
```

### LayerType (定义于 `Qgis` 命名空间)
```cpp
enum class LayerType {
    Vector,
    Raster,
    Plugin,
    Mesh,
    VectorTile,
    Annotation,
    PointCloud,
    Group,
    TiledScene
};
```

## 重要公共方法（完整 C++ 签名）

### 构造与析构

```cpp
QgsMapLayer(Qgis::LayerType type = Qgis::LayerType::Vector,
            const QString &name = QString(),
            const QString &source = QString());
QgsMapLayer(QgsMapLayer const &) = delete;
~QgsMapLayer() override;
```

### 图层基本属性

```cpp
Qgis::LayerType type() const;
QString id() const;
QString name() const;
void setName(const QString &name);
QString source() const;
QString publicSource(bool hidePassword = false) const;
bool isValid() const;
QString providerType() const;
```

### 坐标参考系统

```cpp
QgsCoordinateReferenceSystem crs() const;
void setCrs(const QgsCoordinateReferenceSystem &srs, bool emitSignal = true);
QgsCoordinateTransformContext transformContext() const;
```

### 范围与几何

```cpp
virtual QgsRectangle extent() const;
QgsRectangle wgs84Extent(bool forceRecalculate = false) const;
virtual bool isSpatial() const;
```

### 元数据

```cpp
virtual const QgsLayerMetadata &metadata() const;
virtual void setMetadata(const QgsLayerMetadata &metadata);
virtual QString htmlMetadata() const;
virtual QString metadataUri() const;
```

### 渲染器

```cpp
QgsAbstract3DRenderer *renderer3D() const;
void setRenderer3D(QgsAbstract3DRenderer *renderer);
virtual QgsMapLayerRenderer *createMapRenderer(QgsRenderContext &rendererContext) = 0;
```

### 标志与依赖

```cpp
QgsMapLayer::LayerFlags flags() const;
void setFlags(QgsMapLayer::LayerFlags flags);
virtual QSet<QgsMapLayerDependency> dependencies() const;
virtual bool setDependencies(const QSet<QgsMapLayerDependency> &layers);
```

### 临时图层与重载

```cpp
virtual bool isTemporary() const;
virtual Q_INVOKABLE void reload();
```

### 数据提供者

```cpp
virtual Q_INVOKABLE QgsDataProvider *dataProvider();
virtual const QgsDataProvider *dataProvider() const;
```

### 透明度与混合模式

```cpp
virtual double opacity() const;
virtual void setOpacity(double opacity);
QPainter::CompositionMode blendMode() const;
void setBlendMode(QPainter::CompositionMode blendMode);
```

### 比例尺可见性

```cpp
bool hasScaleBasedVisibility() const;
bool isInScaleRange(double scale) const;
double maximumScale() const;
double minimumScale() const;
void setMaximumScale(double scale);
void setMinimumScale(double scale);
void setScaleBasedVisibility(bool enabled);
```

### 编辑状态

```cpp
virtual bool isEditable() const;
virtual bool isModified() const;
virtual bool supportsEditing() const;
bool readOnly() const;
```

### 克隆与数据源

```cpp
virtual QgsMapLayer *clone() const = 0;
void setDataSource(const QString &dataSource, const QString &baseName,
                   const QString &provider, bool loadDefaultStyleFlag = false);
```

### 样式管理

```cpp
QgsMapLayerStyleManager *styleManager() const;
virtual QString styleURI() const;
virtual bool readSymbology(const QDomNode &node, QString &errorMessage,
                           QgsReadWriteContext &context,
                           StyleCategories categories = AllStyleCategories) = 0;
virtual bool writeSymbology(QDomNode &node, QDomDocument &doc, QString &errorMessage,
                            const QgsReadWriteContext &context,
                            StyleCategories categories = AllStyleCategories) const = 0;
```

### 时间与高程

```cpp
virtual QgsMapLayerTemporalProperties *temporalProperties();
virtual QgsMapLayerElevationProperties *elevationProperties();
```

### 项目与撤销栈

```cpp
QgsProject *project() const;
QUndoStack *undoStack();
QUndoStack *undoStackStyles();
```

## 公有槽

```cpp
void emitStyleChanged();
QgsProject *project() const;
virtual bool setDependencies(const QSet<QgsMapLayerDependency> &layers);
void setMaximumScale(double scale);
void setMinimumScale(double scale);
void setRefreshOnNofifyMessage(const QString &message);
void setRefreshOnNotifyEnabled(bool enabled);
void setScaleBasedVisibility(bool enabled);
virtual void setTransformContext(const QgsCoordinateTransformContext &transformContext) = 0;
void trigger3DUpdate();
void triggerRepaint(bool deferredUpdate = false);
```

## 关键信号

```cpp
void repaintRequested(bool deferredUpdate = false);
void crsChanged();
void nameChanged();
void metadataChanged();
void styleChanged();
void dataChanged();
void dataSourceChanged();
void rendererChanged();
void renderer3DChanged();
void isValidChanged();
void willBeDeleted();
void flagsChanged();
void blendModeChanged(QPainter::CompositionMode blendMode);
void opacityChanged(double opacity);
void customPropertyChanged(const QString &key);
void editingStarted();
void editingStopped();
void layerModified();
void recalculateExtents() const;
void statusChanged(const QString &status);
void styleLoaded(QgsMapLayer::StyleCategories categories);
void autoRefreshIntervalChanged(int interval);
void dependenciesChanged();
void request3DUpdate();
void beforeResolveReferences(QgsProject *project);
```

## 静态公共方法

```cpp
static QString extensionPropertyType(PropertyType type);
static QString formatLayerName(const QString &name);
static QString generateId(const QString &layerName);
static QgsDataProvider::ReadFlags providerReadFlags(const QDomNode &layerNode,
    QgsMapLayer::ReadFlags layerReadFlags);
```

## C++ 代码示例

### 示例 1：访问图层基本属性

```cpp
#include <qgsmaplayer.h>
#include <qgsproject.h>

QgsProject *project = QgsProject::instance();
const auto layers = project->mapLayers();
for (auto it = layers.constBegin(); it != layers.constEnd(); ++it) {
    QgsMapLayer *layer = it.value();
    qDebug() << "Name:" << layer->name()
             << "Type:" << static_cast<int>(layer->type())
             << "Valid:" << layer->isValid()
             << "CRS:" << layer->crs().authid()
             << "Source:" << layer->publicSource();
}
```

### 示例 2：监听图层信号

```cpp
QgsMapLayer *layer = project->mapLayer("layer_id_001");

// 连接重绘请求信号
QObject::connect(layer, &QgsMapLayer::repaintRequested,
                 [](bool deferred) { qDebug() << "Repaint requested"; });

// 连接 CRS 变化信号
QObject::connect(layer, &QgsMapLayer::crsChanged,
                 []() { qDebug() << "CRS changed"; });

// 触发重绘
layer->triggerRepaint();
```

## 交叉引用

- `QgsVectorLayer` — 矢量图层子类
- `QgsRasterLayer` — 栅格图层子类
- `QgsDataProvider` — 数据提供者
- `QgsCoordinateReferenceSystem` — CRS
- `QgsRectangle` — 范围
- `QgsLayerMetadata` — 元数据
- `QgsMapLayerStyleManager` — 样式管理器
- `QgsProject` — 拥有图层的项目

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。`QgsMapLayer` 作为抽象基类，定义了所有图层类型的通用契约，子类必须实现其纯虚方法。

