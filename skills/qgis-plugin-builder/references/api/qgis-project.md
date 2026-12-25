# QgsProject

> QGIS 3.34 / 4.x API 参考 — 核心类（core library）

## 用途

`QgsProject` 封装了一个 QGIS 项目，包括地图图层集及其样式、布局、标注、画布、CRS、关系、变量、元数据、捕捉配置、事务设置等。它既可作为单例使用（`QgsProject::instance()`，始终指向主 QGIS 应用中打开的规范项目），也可实例化为独立对象（用于批处理脚本、QGIS Server 等）。项目可持久化到 `.qgs`/`.qgz` 文件或自定义 `QgsProjectStorage`。

## 继承链

```
QObject
  └── QgsExpressionContextGenerator
        └── QgsExpressionContextScopeGenerator
              └── QgsProject  (同时继承 QgsProjectTranslator)
```

## 源码

- **GitHub 头文件**: https://github.com/qgis/QGIS/blob/master/src/core/project/qgsproject.h
- **API 文档**: https://api.qgis.org/api/classQgsProject.html

## 关键枚举

### `DataDefinedServerProperty` (enum class, since 3.14)

| 枚举值 | 值 | 说明 |
|--------|---|------|
| `NoProperty` | 0 | 无属性 |
| `AllProperties` | 1 | 所有属性 |
| `WMSOnlineResource` | 2 | WMS OnlineResource 别名 |

> 项目能力/标志请参见 `Qgis::ProjectCapability`、`Qgis::ProjectFlag`、`Qgis::ProjectReadFlag`、`Qgis::FilePathType` 等枚举（定义在 `Qgis` 命名空间）。

## 静态方法

| Python 签名 | 说明 |
|-------------|------|
| `QgsProject.instance() -> QgsProject` | 返回项目单例（QGIS 主应用中的规范项目）。 |
| `QgsProject.setInstance(project: QgsProject)` | 替换当前项目单例实例（高级用法）。 |

## 构造函数

```python
QgsProject(parent: QObject = None,
           capabilities: Qgis.ProjectCapabilities = Qgis.ProjectCapability.ProjectStyles)
```

> 大多数情况应使用 `QgsProject.instance()`，而非直接构造。

## 核心 I/O 方法

| Python 签名 | 说明 |
|-------------|------|
| `read(filename: str, flags: Qgis.ProjectReadFlags = Qgis.ProjectReadFlags()) -> bool` | 从给定文件读取项目。 |
| `read(flags: Qgis.ProjectReadFlags = Qgis.ProjectReadFlags()) -> bool` | 从当前关联文件读取项目。 |
| `write() -> bool` | 将项目写入当前关联文件。 |
| `write(filename: str) -> bool` | 将项目写入指定文件。 |
| `readLayer(layerNode: QDomNode) -> bool` | 读取 DOM 节点描述的图层。 |
| `clear()` | 清除项目，重置为空默认状态。 |
| `fileName() -> str` | 返回项目文件名。 |
| `setFileName(name: str)` | 设置项目关联的文件名。 |
| `absoluteFilePath() -> str` | 项目文件绝对路径（项目存储时返回空串）。 |
| `absolutePath() -> str` | 项目文件夹绝对路径。 |
| `baseName() -> str` | 项目文件基础名（无路径和扩展名）。 |
| `homePath() -> str` | 项目 home 路径。 |
| `presetHomePath() -> str` | 手动设置的 home 路径（未设置返回空串）。 |
| `setPresetHomePath(path: str)` | 设置项目 home 路径（slot）。 |
| `pathResolver() -> QgsPathResolver` | 返回路径解析器（考虑相对/绝对路径）。 |
| `readPath(filename: str) -> str` | 将项目文件中读取的 filename 转为绝对路径。 |
| `writePath(filename: str) -> str` | 准备文件名以保存到项目文件。 |
| `filePathStorage() -> Qgis.FilePathType` | 项目中文件路径存储类型。 |
| `setFilePathStorage(type: Qgis.FilePathType)` | 设置文件路径存储类型。 |

## 图层管理

| Python 签名 | 说明 |
|-------------|------|
| `addMapLayer(mapLayer: QgsMapLayer, addToLegend: bool = True, takeOwnership: bool = True) -> QgsMapLayer` | 添加单个图层；触发 `layersAdded`/`layerWasAdded`；`addToLegend=True` 时触发 `legendLayersAdded`。 |
| `addMapLayers(mapLayers: Iterable[QgsMapLayer], addToLegend: bool = True, takeOwnership: bool = True) -> List[QgsMapLayer]` | 批量添加图层（推荐用于多个图层）。 |
| `removeMapLayer(layerId: str)` | 按 ID 移除图层。 |
| `removeMapLayer(layer: QgsMapLayer)` | 按图层指针移除。 |
| `removeMapLayers(layers: Iterable[QgsMapLayer])` | 移除一组图层。 |
| `removeMapLayers(layerIds: Iterable[str])` | 按 ID 列表移除一组图层。 |
| `removeAllMapLayers()` | 移除所有已注册图层。 |
| `takeMapLayer(layer: QgsMapLayer) -> QgsMapLayer` | 从注册表取出图层（不删除）。 |
| `mapLayer(layerId: str) -> QgsMapLayer` | 按 ID 检索图层。 |
| `mapLayers(validOnly: bool = False) -> Dict[str, QgsMapLayer]` | 返回所有图层映射（按 ID）。 |
| `mapLayersByName(layerName: str) -> List[QgsMapLayer]` | 按名称检索图层。 |
| `mapLayersByShortName(shortName: str) -> List[QgsMapLayer]` | 按 shortName 检索图层。 |
| `count() -> int` | 已注册图层数量。 |
| `validCount() -> int` | 有效图层数量。 |
| `layerStore() -> QgsMapLayerStore` | 项目内部图层存储。 |
| `layerTreeRoot() -> QgsLayerTree` | 项目图层树根节点。 |
| `reloadAllLayers()` | 重新加载所有图层的数据缓存。 |

## CRS 与坐标变换

| Python 签名 | 说明 |
|-------------|------|
| `crs() -> QgsCoordinateReferenceSystem` | 项目原生 CRS。 |
| `setCrs(crs: QgsCoordinateReferenceSystem, adjustEllipsoid: bool = False)` | 设置项目 CRS；`adjustEllipsoid=True` 时同时调整椭球体。 |
| `crs3D() -> QgsCoordinateReferenceSystem` | 3D 数据变换使用的 CRS。 |
| `verticalCrs() -> QgsCoordinateReferenceSystem` | 项目垂直 CRS。 |
| `setVerticalCrs(crs: QgsCoordinateReferenceSystem, errorMessage: str = None) -> bool` | 设置项目垂直 CRS。 |
| `defaultCrsForNewLayers() -> QgsCoordinateReferenceSystem` | 新图层的默认 CRS。 |
| `transformContext() -> QgsCoordinateTransformContext` | 项目坐标变换上下文。 |
| `setTransformContext(context: QgsCoordinateTransformContext)` | 设置坐标变换上下文。 |

## 关系 / 变量 / 元数据

| Python 签名 | 说明 |
|-------------|------|
| `relationManager() -> QgsRelationManager` | 项目关系管理器。 |
| `customVariables() -> Dict[str, QVariant]` | 自定义项目变量映射。 |
| `setCustomVariables(customVariables: Dict[str, QVariant])` | 设置自定义项目变量。 |
| `metadata() -> QgsProjectMetadata` | 项目元数据。 |
| `setMetadata(metadata: QgsProjectMetadata)` | 设置项目元数据。 |

## Dirty 标志

| Python 签名 | 说明 |
|-------------|------|
| `isDirty() -> bool` | 自上次 `write()` 以来是否被修改。 |
| `setDirty(b: bool = True)` (slot) | 标记项目为 dirty。 |

## 项目设置读写（键值）

| Python 签名 | 说明 |
|-------------|------|
| `readEntry(scope: str, key: str, def: str = "", ok: bool = None) -> str` | 读取字符串。 |
| `readNumEntry(scope: str, key: str, def: int = 0, ok: bool = None) -> int` | 读取整数。 |
| `readDoubleEntry(scope: str, key: str, def: float = 0, ok: bool = None) -> float` | 读取 double。 |
| `readBoolEntry(scope: str, key: str, def: bool = False, ok: bool = None) -> bool` | 读取布尔值。 |
| `readListEntry(scope: str, key: str, def: QStringList = [], ok: bool = None) -> List[str]` | 读取字符串列表。 |
| `writeEntry(scope: str, key: str, value) -> bool` | 写入值（支持 bool/str/strlist/double/int）。 |
| `removeEntry(scope: str, key: str) -> bool` | 从 scope 移除 key。 |
| `entryList(scope: str, key: str) -> List[str]` | 返回 scope/key 下有值的子键。 |
| `subkeyList(scope: str, key: str) -> List[str]` | 返回 scope/key 下含子键的子键列表。 |

## 管理器访问（节选）

| 方法 | 返回类型 |
|------|---------|
| `annotationManager()` | `QgsAnnotationManager` |
| `bookmarkManager()` | `QgsBookmarkManager` |
| `layoutManager()` | `QgsLayoutManager` |
| `mapThemeCollection()` | `QgsMapThemeCollection` |
| `viewSettings()` | `QgsProjectViewSettings` |
| `viewsManager()` | `QgsMapViewsManager` |
| `displaySettings()` | `QgsProjectDisplaySettings` |
| `timeSettings()` | `QgsProjectTimeSettings` |
| `elevationProperties()` | `QgsProjectElevationProperties` |
| `styleSettings()` | `QgsProjectStyleSettings` |
| `auxiliaryStorage()` | `QgsAuxiliaryStorage` |
| `mainAnnotationLayer()` | `QgsAnnotationLayer` |
| `projectStorage()` | `QgsProjectStorage` |

## 单位与椭球体

| Python 签名 | 说明 |
|-------------|------|
| `areaUnits() -> Qgis.AreaUnit` | 项目默认面积单位。 |
| `setAreaUnits(unit: Qgis.AreaUnit)` | 设置面积单位。 |
| `distanceUnits() -> Qgis.DistanceUnit` | 项目默认距离单位。 |
| `setDistanceUnits(unit: Qgis.DistanceUnit)` | 设置距离单位。 |
| `ellipsoid() -> str` | 项目椭球体 proj 字符串（如 "WGS84"）。 |
| `setEllipsoid(ellipsoid: str)` | 设置椭球体。 |

## 关键信号

### 图层相关

| 信号 | 参数 | 说明 |
|------|------|------|
| `layersAdded` | `List[QgsMapLayer]` | 一个或多个图层被添加到注册表时触发。 |
| `layersRemoved` | `List[str]` (layerIds) | 一个或多个图层从注册表移除后触发。 |
| `layersWillBeRemoved` | `List[QgsMapLayer]` / `List[str]` | 图层即将移除时触发（两个重载）。 |
| `layerWasAdded` | `QgsMapLayer` | 图层被添加到注册表时触发。 |
| `layerWillBeRemoved` | `str` / `QgsMapLayer` | 单个图层即将移除时触发。 |
| `layerRemoved` | `str` (layerId) | 单个图层移除后触发。 |
| `legendLayersAdded` | `List[QgsMapLayer]` | 图层被添加到注册表和图例时触发。 |
| `layerLoaded` | `int i, int n` | 项目中的图层被读取时触发（进度）。 |
| `loadingLayer` | `str` (layerName) | 图层正在加载时触发。 |
| `readMapLayer` | `QgsMapLayer, QDomElement` | 从项目文件完成图层基本初始化后触发。 |
| `writeMapLayer` | `QgsMapLayer, QDomElement, QDomDocument` | 图层正在被保存时触发。 |
| `removeAll` | (无) | 所有图层被移除时触发。 |

### 项目读写

| 信号 | 参数 | 说明 |
|------|------|------|
| `readProject` | `QDomDocument` | 项目正在被读取时触发。 |
| `writeProject` | `QDomDocument` | 项目正在被写入时触发。 |
| `projectSaved` | (无) | 项目文件已写入并关闭后触发。 |
| `oldProjectVersionWarning` | `str` | 读取旧项目文件时触发（已弃用）。 |

### CRS / 状态

| 信号 | 参数 | 说明 |
|------|------|------|
| `crsChanged` | (无) | 项目 `crs()` 改变时触发。 |
| `transformContextChanged` | (无) | 变换上下文改变时触发。 |
| `isDirtyChanged` | `bool dirty` | 项目 dirty 状态改变时触发。 |
| `fileNameChanged` | (无) | 项目文件名改变时触发。 |
| `titleChanged` | (无) | 项目标题改变时触发。 |
| `metadataChanged` | (无) | 项目元数据改变时触发。 |
| `customVariablesChanged` | (无) | 自定义变量改变时触发。 |
| `cleared` | (无) | 项目被清除时触发。 |
| `snappingConfigChanged` | `QgsSnappingConfig` | 捕捉配置改变时触发。 |

## Python 代码示例

### 示例 1：添加图层并保存项目

```python
from qgis.core import QgsProject, QgsVectorLayer

project = QgsProject.instance()

# 添加一个矢量图层到项目和图例
layer = QgsVectorLayer("C:/data/roads.shp", "roads", "ogr")
if not layer.isValid():
    raise RuntimeError("图层加载失败")

project.addMapLayer(layer)

# 设置项目 CRS 与标题
from qgis.core import QgsCoordinateReferenceSystem
project.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
project.setTitle("示例项目")

# 保存到 .qgz 文件
project.write("C:/data/my_project.qgz")
```

### 示例 2：遍历图层并监听添加/移除

```python
project = QgsProject.instance()

# 列出所有矢量图层
for lid, layer in project.mapLayers().items():
    print(layer.name(), layer.crs().authid())

# 监听图层添加与移除
project.layersAdded.connect(lambda layers: print("已添加:", [l.name() for l in layers]))
project.layersRemoved.connect(lambda ids: print("已移除:", ids))

# 按 ID 移除图层
project.removeMapLayer(layer.id())
```

## 交叉引用

- `QgsMapLayer` / `QgsVectorLayer` / `QgsRasterLayer` — 可加入项目的图层类型
- `QgsLayerTree` — 图层树（`layerTreeRoot()`）
- `QgsMapLayerStore` — 内部图层存储
- `QgsRelationManager` — 关系管理
- `QgsProjectMetadata` — 元数据
- `QgsCoordinateReferenceSystem` / `QgsCoordinateTransformContext` — CRS
- `QgsSnappingConfig` — 捕捉配置
- `QgsLayoutManager` / `QgsAnnotationManager` / `QgsMapThemeCollection` — 各管理器
- `QgsProjectStorage` — 自定义项目存储后端
