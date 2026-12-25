# QgsRasterLayer

> QGIS 3.34 / 4.x API 参考 — 核心类（core library）

## 用途

`QgsRasterLayer` 表示一个栅格图层，封装了 `QgsRasterDataProvider` 和一个渲染管线（`QgsRasterPipe`），支持多波段栅格、调色板、单波段灰度/伪彩色、对比度增强、亮度/对比度/色相饱和度滤镜、重采样、标注、子集字符串、子图层等。栅格图层可通过 GDAL、WMS、WCS 等提供者加载。

## 继承链

```
QObject
  └── QgsMapLayer
        └── QgsRasterLayer  (实现 QgsAbstractProfileSource)
```

## 源码

- **GitHub 头文件**: https://github.com/qgis/QGIS/blob/master/src/core/raster/qgsrasterlayer.h
- **API 文档**: https://api.qgis.org/api/classQgsRasterLayer.html

## 构造函数

```python
QgsRasterLayer()  # 未设置数据提供者
QgsRasterLayer(uri: str,
               baseName: str = "",
               providerType: str = "gdal",
               options: QgsRasterLayer.LayerOptions = QgsRasterLayer.LayerOptions())
```

## 关键枚举

栅格类型与图层标志定义在 `Qgis` 命名空间和基类 `QgsMapLayer`：

### `Qgis::RasterLayerType`

| 枚举值 | 说明 |
|--------|------|
| `GrayOrUndefined` | 灰度或未定义 |
| `Palette` | 调色板 |
| `Multiband` | 多波段 |
| `ColorLayer` | 颜色图层（如 WMS） |
| `SingleBandColorDataStyle` | 单波段颜色数据 |

### `Qgis::RasterResamplingStage`

| 枚举值 | 说明 |
|--------|------|
| `ResampleFilter` | 在重采样滤镜阶段应用 |
| `Provider` | 在提供者阶段应用 |

### `Qgis::RasterRangeLimit`（对比度增强限制）

| 枚举值 | 说明 |
|--------|------|
| `MinMax` | 最小最大值 |
| `StdDev` | 标准差 |
| `CumulativeCut` | 累积切割 |

### `QgsContrastEnhancement::ContrastEnhancementAlgorithm`

| 枚举值 | 说明 |
|--------|------|
| `NoEnhancement` | 无增强 |
| `StretchToMinimumMaximum` | 拉伸到最小最大 |
| `StretchAndClipToMinimumMaximum` | 拉伸并裁剪 |
| `ClipToMinimumMaximum` | 裁剪到最小最大 |
| `UserDefinedEnhancement` | 用户定义 |

> `LayerFlag`、`ReadFlag`、`StyleCategory`、`SaveStyleResult` 等通用枚举继承自 `QgsMapLayer`。

## 栅格尺寸与类型

| Python 签名 | 说明 |
|-------------|------|
| `width() -> int` | 返回（未裁剪的）栅格宽度。 |
| `height() -> int` | 返回（未裁剪的）栅格高度。 |
| `rasterType() -> Qgis.RasterLayerType` | 返回栅格图层类型（只读属性）。 |
| `rasterUnitsPerPixelX() -> float` | X 轴上每个像素的栅格单位数。 |
| `rasterUnitsPerPixelY() -> float` | Y 轴上每个像素的栅格单位数。 |
| `isSpatial() -> bool` | 是否为空间图层。 |

## 波段相关

| Python 签名 | 说明 |
|-------------|------|
| `bandCount() -> int` | 此图层中的波段数。 |
| `bandName(bandNoInt: int) -> str` | 根据波段编号返回波段名称。 |

## 属性表（Raster Attribute Table）

| Python 签名 | 说明 |
|-------------|------|
| `attributeTable(bandNumber: int) -> QgsRasterAttributeTable` | 给定波段的（可能为 None 的）栅格属性表。 |
| `attributeTableCount() -> int` | 栅格的属性表数量。 |
| `canCreateRasterAttributeTable() -> bool` | 渲染器是否适合创建栅格属性表。 |

## 数据提供者与范围

| Python 签名 | 说明 |
|-------------|------|
| `dataProvider() -> QgsRasterDataProvider` | 源数据提供者。 |
| `setDataProvider(provider: str, options: QgsDataProvider.ProviderOptions, flags: Qgis.DataProviderReadFlags = Qgis.DataProviderReadFlags())` | 设置数据提供者。 |
| `extent() -> QgsRectangle` | 图层范围（继承自 QgsMapLayer）。 |
| `extent3D() -> QgsBox3D` | 3D 范围（继承）。 |
| `ignoreExtents() -> bool` | 是否设置了 ignoreExtent 标志（图层在提供者边界框外也渲染）。 |

> **关于 `histogram()` 和 `identify()`**：这两个方法**不在 `QgsRasterLayer` 本身**，而是位于其数据提供者 `QgsRasterDataProvider`（以及基类 `QgsRasterInterface`）。通过 `layer.dataProvider().histogram(bandNo, binCount=256)` 和 `layer.dataProvider().identify(point, format)` 访问。

## 渲染器

| Python 签名 | 说明 |
|-------------|------|
| `renderer() -> QgsRasterRenderer` | 栅格的渲染器。 |
| `setRenderer(renderer: QgsRasterRenderer)` | 设置栅格渲染器。 |

## 滤镜

| Python 签名 | 说明 |
|-------------|------|
| `brightnessFilter() -> QgsBrightnessContrastFilter` | 亮度/对比度滤镜。 |
| `hueSaturationFilter() -> QgsHueSaturationFilter` | 色相/饱和度滤镜。 |
| `resampleFilter() -> QgsRasterResampleFilter` | 重采样滤镜。 |

## 管道

| Python 签名 | 说明 |
|-------------|------|
| `pipe() -> QgsRasterPipe` | 栅格管道。 |

## 对比度增强

| Python 签名 | 说明 |
|-------------|------|
| `setContrastEnhancement(algorithm: QgsContrastEnhancement.ContrastEnhancementAlgorithm, limits: Qgis.RasterRangeLimit = Qgis.RasterRangeLimit.MinimumMaximum, extent: QgsRectangle = QgsRectangle(), sampleSize: int = QgsRasterLayer.SAMPLE_SIZE, generateLookupTableFlag: bool = True)` | 设置对比度增强算法。 |
| `setDefaultContrastEnhancement()` | 设置默认对比度增强。 |
| `refreshContrastEnhancement(extent: QgsRectangle)` | 用新范围刷新对比度增强。 |
| `defaultContrastEnhancementSettings() -> (QgsContrastEnhancement.ContrastEnhancementAlgorithm, Qgis.RasterRangeLimit)` | 该类型栅格的默认对比度增强设置。 |
| `computeMinMax(band: int, mmo: QgsRasterMinMaxOrigin, limits: Qgis.RasterRangeLimit, extent: QgsRectangle, sampleSize: int) -> (float, float)` | 根据 MinMaxOrigin 计算 band 的最小最大值。 |

## 重采样

| Python 签名 | 说明 |
|-------------|------|
| `resamplingStage() -> Qgis.RasterResamplingStage` | 管道哪个阶段应用重采样。 |
| `setResamplingStage(stage: Qgis.RasterResamplingStage)` | 选择重采样阶段。 |

## 标注

| Python 签名 | 说明 |
|-------------|------|
| `labeling() -> QgsAbstractRasterLayerLabeling` | 标注配置。 |
| `setLabeling(labeling: QgsAbstractRasterLayerLabeling)` | 设置标注配置。 |
| `labelsEnabled() -> bool` | 是否包含已启用且应绘制的标注。 |
| `setLabelsEnabled(enabled: bool)` | 设置是否启用标注。 |

## 不透明度

| Python 签名 | 说明 |
|-------------|------|
| `opacity() -> float` | 不透明度（0=透明, 1.0=不透明）。 |
| `setOpacity(opacity: float)` | 设置不透明度。 |

## 绘制与预览

| Python 签名 | 说明 |
|-------------|------|
| `draw(theQPainter: QPainter, myRasterViewPort: QgsRasterViewPort, qgsMapToPixel: QgsMapToPixel = None)` | 绘制（由 draw() 和 thumbnailAsPixmap 调用）。 |
| `previewAsImage(size: QSize, bgColor: QColor = Qt.white, format: QImage.Format = QImage.Format_ARGB32_Premultiplied) -> QImage` | 将栅格图层的预览绘制到 QImage。 |
| `paletteAsPixmap(bandNumber: int = 1) -> QPixmap` | 返回颜色调色板的 100x100 像素图（**palette**）。 |

## 子图层与子集

| Python 签名 | 说明 |
|-------------|------|
| `subLayers() -> List[str]` | 此图层的子图层。 |
| `setLayerOrder(layers: List[str])` | 重新排序子图层。 |
| `setSubLayerVisibility(name: str, vis: bool)` | 设置子图层可见性。 |
| `setSubsetString(subset: str) -> bool` | 设置子集字符串（通常是 SQL）。 |
| `subsetString() -> str` | 返回子集字符串。 |

## 渲染与剖面 / 高程

| Python 签名 | 说明 |
|-------------|------|
| `createMapRenderer(rendererContext: QgsRenderContext) -> QgsMapLayerRenderer` | 创建地图渲染器。 |
| `createProfileGenerator(request: QgsProfileRequest) -> QgsAbstractProfileGenerator` | 创建剖面生成器。 |
| `profileSource() -> QgsAbstractProfileSource` | 剖面源。 |
| `profileSourceId() -> str` | 剖面源唯一标识。 |
| `profileSourceName() -> str` | 剖面源显示名称。 |
| `elevationProperties() -> QgsMapLayerElevationProperties` | 高程属性。 |

## 克隆 / 元数据

| Python 签名 | 说明 |
|-------------|------|
| `clone() -> QgsRasterLayer` | 返回等效新实例。 |
| `htmlMetadata() -> str` | 格式化 HTML 元数据字符串。 |
| `temporalProperties() -> QgsMapLayerTemporalProperties` | 时间属性。 |
| `properties() -> Qgis.MapLayerProperties` | 地图图层属性。 |
| `timestamp() -> QDateTime` | 数据源时间戳。 |
| `reload()` | 与数据源变更同步。 |

## 静态方法与常量

| 签名 | 说明 |
|------|------|
| `QgsRasterLayer.isValidRasterFileName(fileName: str) -> bool` | 检查是否为有效栅格文件名。 |
| `QgsRasterLayer.isValidRasterFileName(fileName: str, retError: str) -> bool` | 带错误返回。 |
| `QgsRasterLayer.lastModified(name: str) -> QDateTime` | 文件最后修改时间。 |
| `QgsRasterLayer.SAMPLE_SIZE` (= 250000) | 估计统计/直方图的默认样本大小（像素数）。 |
| `QgsRasterLayer.MULTIPLE_BAND_MULTI_BYTE_ENHANCEMENT_ALGORITHM` | 多波段非 Byte 默认增强算法（StretchToMinimumMaximum）。 |
| `QgsRasterLayer.SINGLE_BAND_ENHANCEMENT_ALGORITHM` | 单波段默认增强算法（StretchToMinimumMaximum）。 |

## 关键信号

| 信号 | 参数 | 说明 |
|------|------|------|
| `subsetStringChanged` | (无) | 子集字符串变化时触发。 |
| `rendererChanged` | (无) | 渲染器改变（继承）。 |
| `styleChanged` | (无) | 样式改变（继承）。 |
| `dataChanged` | (无) | 图层数据更改（继承）。 |
| `dataSourceChanged` | (无) | 数据源更改（继承）。 |
| `repaintRequested` | `bool deferredUpdate` | 需要重绘（继承）。 |
| `opacityChanged` | `float` | 不透明度更改（继承）。 |
| `crsChanged` | (无) | CRS 更改（继承）。 |
| `nameChanged` | (无) | 名称更改（继承）。 |
| `metadataChanged` | (无) | 元数据更改（继承）。 |
| `legendChanged` | (无) | 图例更改（继承）。 |
| `isValidChanged` | (无) | 有效性更改（继承）。 |

## Python 代码示例

### 示例 1：加载栅格图层并设置单波段伪彩色渲染器

```python
from qgis.core import QgsProject, QgsRasterLayer

layer = QgsRasterLayer("C:/data/dem.tif", "dem", "gdal")
if not layer.isValid():
    raise RuntimeError("栅格图层加载失败")

print(f"尺寸: {layer.width()} x {layer.height()}")
print(f"波段数: {layer.bandCount()}")
for b in range(1, layer.bandCount() + 1):
    print(f"  波段 {b}: {layer.bandName(b)}")

QgsProject.instance().addMapLayer(layer)
```

### 示例 2：使用数据提供者识别像素值与直方图

```python
from qgis.core import QgsPointXY

layer = QgsProject.instance().mapLayersByName("dem")[0]
provider = layer.dataProvider()

# 识别像素值（identify 在 dataProvider 上）
result = provider.identify(QgsPointXY(125.6, 10.1),
                           QgsRaster.IdentifyFormat.Value)
if result.isValid():
    print("像素值:", result.results())

# 直方图（histogram 在 dataProvider 上）
hist = provider.histogram(bandNo=1, binCount=256)
print(f"范围: {hist.minimum} - {hist.maximum}")
print(f"直方图桶数: {len(hist.histogramVector)}")
```

## 交叉引用

- `QgsMapLayer` — 基类
- `QgsRasterDataProvider` — 数据提供者（含 `identify()`/`histogram()`）
- `QgsRasterRenderer` — 渲染器（`renderer()`/`setRenderer()`）
- `QgsRasterPipe` — 渲染管线
- `QgsBrightnessContrastFilter` / `QgsHueSaturationFilter` / `QgsRasterResampleFilter` — 滤镜
- `QgsContrastEnhancement` — 对比度增强
- `QgsRasterMinMaxOrigin` — 最小最大值来源
- `QgsRasterViewPort` — 视口
- `QgsAbstractRasterLayerLabeling` — 栅格标注
- `Qgis::RasterLayerType` / `Qgis::RasterResamplingStage` / `Qgis::RasterRangeLimit` — 枚举
