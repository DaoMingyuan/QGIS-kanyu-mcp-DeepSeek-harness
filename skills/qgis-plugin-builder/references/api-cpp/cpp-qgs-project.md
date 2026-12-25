# QgsProject (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgsproject.h`

## 类用途

`QgsProject` 封装了一个完整的 QGIS 项目，包括地图图层集及其样式、布局、标注、画布、CRS、关系管理器、表达式上下文等。它是 QGIS 项目的核心容器类，提供项目的读写（`.qgs`/`.qgz` 文件）、图层注册表管理、CRS 管理、坐标变换上下文、以及丰富的信号通知机制。通过 `instance()` 获取单例实例。

## 继承链

```
QObject
  └── QgsProject
        ├── QgsExpressionContextGenerator      (虚接口)
        ├── QgsExpressionContextScopeGenerator (虚接口)
        └── QgsProjectTranslator               (虚接口)
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/project/qgsproject.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/project/qgsproject.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsProject.html

## 关键枚举

### `DataDefinedServerProperty`
```cpp
enum DataDefinedServerProperty {
    NoProperty        = 0,
    AllProperties     = 1,
    WMSOnlineResource = 2
};
```

## 重要公共方法（完整 C++ 签名）

### 静态方法与构造

```cpp
static QgsProject *instance();
static void setInstance(QgsProject *project);

explicit QgsProject(QObject *parent = nullptr,
                    Qgis::ProjectCapabilities capabilities = Qgis::ProjectCapability::ProjectStyles);
~QgsProject() override;
```

### 项目读写

```cpp
bool read(const QString &filename, Qgis::ProjectReadFlags flags = Qgis::ProjectReadFlags());
bool read(Qgis::ProjectReadFlags flags = Qgis::ProjectReadFlags());
bool readLayer(const QDomNode &layerNode);
bool write();
bool write(const QString &filename);
```

### 文件路径相关

```cpp
QString fileName() const;
void setFileName(const QString &name);
QString absoluteFilePath() const;
QString absolutePath() const;
QString baseName() const;
QString homePath() const;
void setPresetHomePath(const QString &path);
QString presetHomePath() const;
```

### 图层管理

```cpp
QgsMapLayer *addMapLayer(QgsMapLayer *mapLayer, bool addToLegend = true, bool takeOwnership = true);
QList<QgsMapLayer*> addMapLayers(const QList<QgsMapLayer*> &mapLayers,
                                  bool addToLegend = true, bool takeOwnership = true);
void removeMapLayer(const QString &layerId);
void removeMapLayer(QgsMapLayer *layer);
void removeMapLayers(const QList<QgsMapLayer*> &layers);
void removeMapLayers(const QStringList &layerIds);
void removeAllMapLayers();
QgsMapLayer *mapLayer(const QString &layerId) const;
template<class T> T mapLayer(const QString &layerId) const;
QMap<QString, QgsMapLayer*> mapLayers(const bool validOnly = false) const;
QList<QgsMapLayer*> mapLayersByName(const QString &layerName) const;
QList<QgsMapLayer*> mapLayersByShortName(const QString &shortName) const;
template<typename T> QVector<T> layers() const;
QgsMapLayer *takeMapLayer(QgsMapLayer *layer);
int count() const;
int validCount() const;
void reloadAllLayers();
```

### CRS / 坐标参考系统

```cpp
QgsCoordinateReferenceSystem crs() const;
void setCrs(const QgsCoordinateReferenceSystem &crs, bool adjustEllipsoid = false);
QgsCoordinateTransformContext transformContext() const;
void setTransformContext(const QgsCoordinateTransformContext &context);
```

### 管理器访问

```cpp
QgsRelationManager *relationManager() const;
QgsAnnotationManager *annotationManager();
QgsLayoutManager *layoutManager();
QgsMapThemeCollection *mapThemeCollection();
QgsBookmarkManager *bookmarkManager();
QgsMapLayerStore *layerStore();
QgsLayerTree *layerTreeRoot() const;
QgsSensorManager *sensorManager();
```

### 表达式上下文

```cpp
QgsExpressionContext createExpressionContext() const override;
QgsExpressionContextScope *createExpressionContextScope() const override;
```

### 编辑相关

```cpp
bool startEditing(QgsVectorLayer *vectorLayer = nullptr);
bool commitChanges(QStringList &commitErrors, bool stopEditing = true,
                   QgsVectorLayer *vectorLayer = nullptr);
bool rollBack(QStringList &rollbackErrors, bool stopEditing = true,
              QgsVectorLayer *vectorLayer = nullptr);
```

### 项目属性读写

```cpp
QString readEntry(const QString &scope, const QString &key,
                  const QString &def = QString(), bool *ok = nullptr) const;
bool readBoolEntry(const QString &scope, const QString &key,
                   bool def = false, bool *ok = nullptr) const;
int readNumEntry(const QString &scope, const QString &key,
                 int def = 0, bool *ok = nullptr) const;
double readDoubleEntry(const QString &scope, const QString &key,
                       double def = 0, bool *ok = nullptr) const;
QStringList readListEntry(const QString &scope, const QString &key,
                          const QStringList &def = QStringList(), bool *ok = nullptr) const;
bool writeEntry(const QString &scope, const QString &key, bool value);
bool writeEntry(const QString &scope, const QString &key, const QString &value);
bool writeEntry(const QString &scope, const QString &key, const QStringList &value);
bool writeEntry(const QString &scope, const QString &key, double value);
bool writeEntry(const QString &scope, const QString &key, int value);
```

### 其他重要方法

```cpp
void clear();
QString title() const;
void setTitle(const QString &title);
bool isDirty() const;
void setDirty(bool b = true);
QgsProjectMetadata metadata() const;
void setMetadata(const QgsProjectMetadata &metadata);
QgsPathResolver pathResolver() const;
QString readPath(const QString &filename) const;
QString writePath(const QString &filename) const;
```

## 关键信号

### 项目生命周期信号

```cpp
void aboutToBeCleared();
void cleared();
void readProject(const QDomDocument &);
void readProjectWithContext(const QDomDocument &, QgsReadWriteContext &context);
void writeProject(QDomDocument &);
void projectSaved();
void dirtySet();
void isDirtyChanged(bool dirty);
void readVersionMismatchOccurred(const QString &fileVersion);
```

### 图层相关信号

```cpp
void layerLoaded(int i, int n);
void loadingLayer(const QString &layerName);
void layersAdded(const QList<QgsMapLayer*> &layers);
void layerWasAdded(QgsMapLayer *layer);
void legendLayersAdded(const QList<QgsMapLayer*> &layers);
void layerRemoved(const QString &layerId);
void layersRemoved(const QStringList &layerIds);
void layerWillBeRemoved(const QString &layerId);
void layerWillBeRemoved(QgsMapLayer *layer);
void layersWillBeRemoved(const QList<QgsMapLayer*> &layers);
void layersWillBeRemoved(const QStringList &layerIds);
void readMapLayer(QgsMapLayer *mapLayer, const QDomElement &layerNode);
void writeMapLayer(QgsMapLayer *mapLayer, QDomElement &layerElem, QDomDocument &doc);
```

### CRS / 单位信号

```cpp
void crsChanged();
void transformContextChanged();
void areaUnitsChanged();
void distanceUnitsChanged();
void ellipsoidChanged(const QString &ellipsoid);
```

### 其他信号

```cpp
void fileNameChanged();
void homePathChanged();
void metadataChanged();
void customVariablesChanged();
void backgroundColorChanged();
void selectionColorChanged();
void topologicalEditingChanged();
void snappingConfigChanged(const QgsSnappingConfig &config);
```

## C++ 代码示例

### 示例 1：加载项目并访问图层

```cpp
#include <qgsproject.h>
#include <qgsvectorlayer.h>

// 获取项目单例
QgsProject *project = QgsProject::instance();

// 读取项目文件
if (!project->read("/path/to/project.qgz")) {
    qDebug() << "Failed to read project";
    return;
}

// 遍历所有图层
const auto layers = project->mapLayers().values();
for (QgsMapLayer *layer : layers) {
    qDebug() << "Layer:" << layer->name() << "ID:" << layer->id();
}

// 按名称查找图层
QList<QgsMapLayer*> matched = project->mapLayersByName("roads");
if (!matched.isEmpty()) {
    QgsVectorLayer *vl = qobject_cast<QgsVectorLayer*>(matched.first());
    if (vl) {
        qDebug() << "Feature count:" << vl->featureCount();
    }
}
```

### 示例 2：创建新项目并添加图层

```cpp
QgsProject *project = QgsProject::instance();
project->clear();

// 创建矢量图层
QgsVectorLayer *layer = new QgsVectorLayer("point?crs=EPSG:4326", "mypoints", "memory");
if (layer->isValid()) {
    project->addMapLayer(layer);
    project->setCrs(QgsCoordinateReferenceSystem::fromEpsgId(4326));
    project->setFileName("/path/to/new.qgz");
    project->write();
}
```

## 交叉引用

- `QgsMapLayer` — 项目中管理的图层基类
- `QgsVectorLayer` — 矢量图层
- `QgsRelationManager` — 关系管理器
- `QgsLayerTree` — 图层树
- `QgsCoordinateReferenceSystem` — CRS
- `QgsCoordinateTransformContext` — 坐标变换上下文
- `QgsMapLayerStore` — 图层存储

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。`QgsProject` 是项目级状态的中心，单例模式确保全局访问一致性。

