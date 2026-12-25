# QgsMapLayer

> QGIS 3.34 / 4.x API 参考 — 核心基类（core library）

## 用途

`QgsMapLayer` 是所有 QGIS 地图图层类型的**抽象基类**（矢量、栅格、网格、点云、标注、矢量瓦片等）。它定义了所有图层共享的接口：身份（id/name/source）、CRS、范围、元数据、样式管理、渲染、混合模式、比例尺可见性、自动刷新、依赖、读写 XML、自定义属性等。子类必须实现 `createMapRenderer()`、`writeSymbology()`、`readSymbology()`、`clone()`、`setTransformContext()` 等纯虚方法。

## 继承链

```
QObject
  └── QgsMapLayer  (abstract)
        ├── QgsVectorLayer
        ├── QgsRasterLayer
        ├── QgsMeshLayer
        ├── QgsPointCloudLayer
        ├── QgsVectorTileLayer
        ├── QgsAnnotationLayer
        └── QgsTiledSceneLayer
```

## 源码

- **GitHub 头文件**: https://github.com/qgis/QGIS/blob/master/src/core/qgsmaplayer.h
- **API 文档**: https://api.qgis.org/api/classQgsMapLayer.html

## 关键枚举

### `LayerFlag` (since 3.4)

| 枚举值 | 值 | 说明 |
|--------|---|------|
| `Identifiable` | 1 << 0 | 图层可被识别工具和 WMS 识别使用 |
| `Removable` | 1 << 1 | 图层可从项目中移除 |
| `Searchable` | 1 << 2 | 矢量图层是否用于"搜索所有图层"定位器 |
| `Private` | 1 << 3 | 对 GUI 隐藏（不在图例树中显示） |

`LayerFlags = QFlags<LayerFlag>`

### `ReadFlag` (since 3.10)

| 枚举值 | 值 | 说明 |
|--------|---|------|
| `FlagDontResolveLayers` | 1 << 0 | 不解析图层路径或创建数据提供者 |
| `FlagTrustLayerMetadata` | 1 << 1 | 信任图层元数据，跳过昂贵检查（since 3.16） |
| `FlagReadExtentFromXml` | 1 << 2 | 从 XML 读取范围，跳过提供者获取 |
| `FlagForceReadOnly` | 1 << 3 | 强制以只读方式打开 |

### `StyleCategory` (since 3.4)

| 枚举值 | 值 | 说明 |
|--------|---|------|
| `LayerConfiguration` | 1 << 0 | 通用配置 |
| `Symbology` | 1 << 1 | 符号化 |
| `Symbology3D` | 1 << 2 | 3D 符号化 |
| `Labeling` | 1 << 3 | 标注 |
| `Fields` | 1 << 4 | 字段别名、widget、表达式等 |
| `Forms` | 1 << 5 | 要素表单 |
| `Actions` | 1 << 6 | 动作 |
| `MapTips` | 1 << 7 | 地图提示 |
| `Diagrams` | 1 << 8 | 图表 |
| `AttributeTable` | 1 << 9 | 属性表 |
| `Rendering` | 1 << 10 | 渲染 |
| `CustomProperties` | 1 << 11 | 自定义属性 |
| `GeometryOptions` | 1 << 12 | 几何选项 |
| `Relations` | 1 << 13 | 关系 |
| `Temporal` | 1 << 14 | 时间 |
| `Legend` | 1 << 15 | 图例 |
| `Elevation` | 1 << 16 | 高程 |
| `Notes` | 1 << 17 | 备注 |
| `AllVisualStyleCategories` | — | Symbology \| Symbology3D \| Labeling \| Diagrams |
| `AllAttributeCategories` | — | Fields \| Forms \| AttributeTable |
| `AllStyleCategories` | — | 所有类别组合 |

### `SaveStyleResult` (since 4.0)

| 枚举值 | 值 |
|--------|---|
| `Success` | 0 |
| `QmlGenerationFailed` | 1 << 0 |
| `SldGenerationFailed` | 1 << 1 |
| `DatabaseWriteFailed` | 1 << 2 |

> 图层类型本身定义在 `Qgis::LayerType`（Vector / Raster / Mesh / VectorTile / Annotation / Plugin / PointCloud / TiledScene / Group）。

## 构造函数

```python
QgsMapLayer(type: Qgis.LayerType = Qgis.LayerType.Vector,
            name: str = "",
            source: str = "")
```

## 核心属性方法

| Python 签名 | 说明 |
|-------------|------|
| `type() -> Qgis.LayerType` | 返回图层类型。 |
| `id() -> str` | 返回图层唯一 ID。 |
| `setId(id: str) -> bool` | 设置图层 ID。 |
| `name() -> str` | 返回显示名称。 |
| `setName(name: str)` | 设置显示名称。 |
| `source() -> str` | 返回图层源字符串。 |
| `publicSource(hidePassword: bool = False) -> str` | 返回移除敏感信息后的源。 |
| `isValid() -> bool` | 返回图层有效性状态。 |
| `providerType() -> str` | 返回提供者键（如 "ogr"、"gdal"）。 |
| `flags() -> QgsMapLayer.LayerFlags` | 返回图层标志。 |
| `setFlags(flags: QgsMapLayer.LayerFlags)` | 设置图层标志。 |
| `isSpatial() -> bool` | 是否为空间图层（虚函数）。 |
| `isTemporary() -> bool` | 是否为临时图层。 |
| `readOnly() -> bool` | 是否只读。 |
| `properties() -> Qgis.MapLayerProperties` | 返回图层属性标志（虚函数）。 |

## CRS 与范围

| Python 签名 | 说明 |
|-------------|------|
| `crs() -> QgsCoordinateReferenceSystem` | 图层空间参考系统。 |
| `setCrs(srs: QgsCoordinateReferenceSystem, emitSignal: bool = True)` | 设置图层 CRS。 |
| `crs3D() -> QgsCoordinateReferenceSystem` | 3D 数据变换使用的 CRS。 |
| `verticalCrs() -> QgsCoordinateReferenceSystem` | 垂直 CRS。 |
| `setVerticalCrs(crs: QgsCoordinateReferenceSystem, errorMessage: str = None) -> bool` | 设置垂直 CRS。 |
| `extent() -> QgsRectangle` | 图层范围（虚函数）。 |
| `extent3D() -> QgsBox3D` | 3D 范围。 |
| `wgs84Extent(forceRecalculate: bool = False) -> QgsRectangle` | WGS84 (EPSG:4326) 范围。 |
| `transformContext() -> QgsCoordinateTransformContext` | 数据提供者坐标变换上下文。 |
| `setTransformContext(transformContext: QgsCoordinateTransformContext)` | 设置变换上下文（纯虚）。 |

## 透明度与混合模式

| Python 签名 | 说明 |
|-------------|------|
| `opacity() -> float` | 不透明度（0=透明, 1.0=不透明）。 |
| `setOpacity(opacity: float)` | 设置不透明度。 |
| `blendMode() -> QPainter.CompositionMode` | 当前混合模式。 |
| `setBlendMode(blendMode: QPainter.CompositionMode)` | 设置渲染混合模式。 |

## 渲染器

| Python 签名 | 说明 |
|-------------|------|
| `renderer3D() -> QgsAbstract3DRenderer` | 关联的 3D 渲染器。 |
| `setRenderer3D(renderer: QgsAbstract3DRenderer)` | 设置 3D 渲染器。 |
| `createMapRenderer(rendererContext: QgsRenderContext) -> QgsMapLayerRenderer` | 返回新地图渲染器实例（纯虚）。 |

## 元数据

| Python 签名 | 说明 |
|-------------|------|
| `metadata() -> QgsLayerMetadata` | 图层元数据。 |
| `setMetadata(metadata: QgsLayerMetadata)` | 设置图层元数据。 |
| `htmlMetadata() -> str` | 格式化的 HTML 元数据字符串。 |
| `metadataUri() -> str` | 检索元数据 URI。 |

## 数据提供者

| Python 签名 | 说明 |
|-------------|------|
| `dataProvider() -> QgsDataProvider` | 返回数据提供者（可能为 None，虚函数）。 |
| `providerMetadata() -> QgsProviderMetadata` | 数据提供者元数据。 |

## 样式管理

| Python 签名 | 说明 |
|-------------|------|
| `styleManager() -> QgsMapLayerStyleManager` | 图层样式管理器。 |
| `styleURI() -> str` | 样式 URI。 |
| `exportNamedStyle(doc: QDomDocument, errorMsg: str, context: QgsReadWriteContext = ..., categories: StyleCategories = AllStyleCategories)` | 导出命名样式。 |
| `importNamedStyle(doc: QDomDocument, errorMsg: str, categories: StyleCategories = AllStyleCategories) -> bool` | 导入命名样式。 |
| `loadDefaultStyle(resultFlag: bool) -> str` | 加载默认样式。 |
| `loadNamedStyle(uri: str, resultFlag: bool, categories: StyleCategories = ..., flags: Qgis.LoadStyleFlags = ...) -> str` | 加载命名样式。 |
| `saveNamedStyle(uri: str, resultFlag: bool, categories: StyleCategories = AllStyleCategories) -> str` | 保存命名样式。 |
| `saveSldStyle(uri: str, resultFlag: bool) -> str` | 保存为 SLD 文件。 |
| `readSymbology(node: QDomNode, errorMessage: str, context: QgsReadWriteContext, categories: StyleCategories = AllStyleCategories) -> bool` | 从 DOM 读取符号化（纯虚）。 |
| `writeSymbology(node: QDomNode, doc: QDomDocument, errorMessage: str, context: QgsReadWriteContext, categories: StyleCategories = AllStyleCategories) -> bool` | 写入符号化到 DOM（纯虚）。 |
| `readStyle(...) / writeStyle(...)` | 读写样式。 |

## 比例尺可见性 / 自动刷新

| Python 签名 | 说明 |
|-------------|------|
| `maximumScale() -> float` | 最大地图比例尺。 |
| `minimumScale() -> float` | 最小地图比例尺。 |
| `hasScaleBasedVisibility() -> bool` | 是否启用基于比例尺的可见性。 |
| `setScaleBasedVisibility(enabled: bool)` | 设置是否启用。 |
| `isInScaleRange(scale: float) -> bool` | 在指定比例尺下是否可见。 |
| `autoRefreshInterval() -> int` | 自动刷新间隔（毫秒）。 |
| `setAutoRefreshInterval(interval: int)` | 设置自动刷新间隔。 |
| `autoRefreshMode() -> Qgis.AutoRefreshMode` | 自动刷新模式。 |
| `setAutoRefreshMode(mode: Qgis.AutoRefreshMode)` | 设置自动刷新模式。 |

## 自定义属性

| Python 签名 | 说明 |
|-------------|------|
| `customProperty(value: str, defaultValue: QVariant = QVariant()) -> QVariant` | 读取自定义属性。 |
| `customPropertyKeys() -> List[str]` | 所有自定义属性键。 |
| `setCustomProperty(key: str, value: QVariant)` | 设置自定义属性。 |
| `removeCustomProperty(key: str)` | 移除自定义属性。 |

## 编辑状态 / 数据源

| Python 签名 | 说明 |
|-------------|------|
| `isEditable() -> bool` | 是否可编辑（虚函数）。 |
| `isModified() -> bool` | 自上次提交后是否被修改（虚函数）。 |
| `supportsEditing() -> bool` | 是否支持编辑（虚函数）。 |
| `setDataSource(dataSource: str, baseName: str, provider: str, options: QgsDataProvider.ProviderOptions, loadDefaultStyleFlag: bool = False)` | 更新图层的数据源。 |
| `reload()` | 与数据源更改同步（虚函数）。 |
| `dependencies() -> Set[QgsMapLayerDependency]` | 依赖列表。 |
| `setDependencies(layers: Set[QgsMapLayerDependency]) -> bool` | 设置依赖列表（slot）。 |
| `clone() -> QgsMapLayer` | 返回等效新实例（纯虚）。 |

## 触发重绘

| Python 签名 | 说明 |
|-------------|------|
| `triggerRepaint(deferredUpdate: bool = False)` (slot) | 通知地图画布此图层需要重绘。 |
| `trigger3DUpdate()` (slot) | 通知 3D 地图此图层需要更新。 |
| `emitStyleChanged()` (slot) | 触发 `styleChanged()` 信号。 |

## 关键信号

| 信号 | 参数 | 说明 |
|------|------|------|
| `crsChanged` | (无) | CRS 改变时触发。 |
| `crs3DChanged` | (无) | 3D CRS 改变时触发。 |
| `verticalCrsChanged` | (无) | 垂直 CRS 改变时触发。 |
| `nameChanged` | (无) | 名称改变时触发。 |
| `idChanged` | `str` (id) | 图层 ID 改变时触发。 |
| `isValidChanged` | (无) | 图层有效性改变时触发。 |
| `dataSourceChanged` | (无) | 数据源改变时触发。 |
| `dataChanged` | (无) | 图层数据改变时触发。 |
| `rendererChanged` | (无) | 渲染器改变时触发。 |
| `renderer3DChanged` | (无) | 3D 渲染器改变时触发。 |
| `styleChanged` | (无) | 影响样式的改变发生时触发。 |
| `styleLoaded` | `StyleCategories` | 样式已加载时触发。 |
| `blendModeChanged` | `QPainter.CompositionMode` | 混合模式改变时触发。 |
| `opacityChanged` | `float` | 透明度改变时触发。 |
| `metadataChanged` | (无) | 元数据改变时触发。 |
| `flagsChanged` | (无) | 图层标志修改时触发。 |
| `repaintRequested` | `bool deferredUpdate` | 外观或内容已改变，需要刷新显示。 |
| `request3DUpdate` | (无) | 图层需要在 3D 地图中更新。 |
| `recalculateExtents` | (无) | 请求使用此图层的地图画布更新范围。 |
| `editingStarted` | (无) | 开始编辑时触发。 |
| `editingStopped` | (无) | 编辑成功写入数据提供者时触发。 |
| `layerModified` | (无) | 图层被修改时触发。 |
| `customPropertyChanged` | `str` (key) | 自定义属性改变或移除时触发。 |
| `legendChanged` | (无) | 图例改变时触发。 |
| `statusChanged` | `str` | 状态改变（如显示在状态栏）。 |
| `willBeDeleted` | (无) | 析构中触发，图层即将被删除前的最后清理机会。 |
| `beforeResolveReferences` | `QgsProject` | 所有图层加载完成、引用即将解析前触发。 |
| `dependenciesChanged` | (无) | 依赖改变时触发。 |
| `mapTipsEnabledChanged` / `mapTipTemplateChanged` | — | 地图提示相关变化。 |

## Python 代码示例

### 示例 1：通用图层信息打印

```python
from qgis.core import QgsProject

for layer in QgsProject.instance().mapLayers().values():
    print(f"名称: {layer.name()}")
    print(f"  ID: {layer.id()}")
    print(f"  类型: {layer.type()}")
    print(f"  源: {layer.publicSource()}")
    print(f"  CRS: {layer.crs().authid()}")
    print(f"  范围: {layer.extent().toString()}")
    print(f"  有效: {layer.isValid()}")
```

### 示例 2：修改样式并触发重绘

```python
layer = iface.activeLayer()
if layer:
    # 设置自定义属性并标记样式变化
    layer.setCustomProperty("my_plugin_timestamp", "2026-01-01")
    layer.setOpacity(0.8)
    layer.triggerRepaint()  # 通知画布重绘
```

## 交叉引用

- `QgsVectorLayer` / `QgsRasterLayer` / `QgsMeshLayer` / `QgsPointCloudLayer` — 直接子类
- `QgsDataProvider` — 数据提供者抽象
- `QgsMapLayerStyleManager` — 样式管理
- `QgsMapLayerLegend` — 图例控制
- `QgsCoordinateReferenceSystem` / `QgsCoordinateTransformContext` — CRS
- `QgsRectangle` / `QgsBox3D` — 范围
- `QgsLayerMetadata` — 元数据
- `QgsMapLayerRenderer` — 渲染器
- `Qgis::LayerType` / `Qgis::MapLayerProperties` — 枚举
