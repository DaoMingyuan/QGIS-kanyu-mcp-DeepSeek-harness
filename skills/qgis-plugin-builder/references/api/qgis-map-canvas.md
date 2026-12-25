# QgsMapCanvas

> QGIS 3.34 / 4.x API 参考 — GUI 类（gui library）

## 用途

`QgsMapCanvas` 是一个 Qt widget，用于在画布上显示所有 GIS 数据类型（矢量、栅格、网格等）。它管理图层集合、地图范围、目标 CRS、地图工具、比例尺、旋转、时间范围、Z 范围、缓存、并行渲染、捕捉、标注引擎等。插件通过 `iface.mapCanvas()` 获取主画布实例。它是 `QgsExpressionContextGenerator` 的实现者，可参与表达式上下文生成。

## 继承链

```
QWidget (Qt)
  └── QgsMapCanvas  (实现 QgsExpressionContextGenerator)
```

## 源码

- **GitHub 头文件**: https://github.com/qgis/QGIS/blob/master/src/gui/mapcanvas/qgsmapcanvas.h
- **API 文档**: https://api.qgis.org/api/classQgsMapCanvas.html

## 构造函数

```python
QgsMapCanvas(parent: QWidget = None)
```

## 关于枚举的说明

> 在当前版本（4.1.0-Master）的 `QgsMapCanvas` 类中，**没有定义 `Action` 和 `WheelAction` 枚举**。早期版本的滚轮行为相关枚举已移至 `QgsMapSettings` 或 `Qgis` 命名空间（如 `Qgis::MapSettingsFlag`）。画布行为标志通过 `Qgis::MapCanvasFlags` 控制（`flags()`/`setFlags()`）。

## 图层管理

| Python 签名 | 说明 |
|-------------|------|
| `setLayers(layers: List[QgsMapLayer])` | 设置画布中显示的图层列表。 |
| `setCurrentLayer(layer: QgsMapLayer)` | 设置当前图层。 |
| `currentLayer() -> QgsMapLayer` | 返回当前图层（由图例 widget 设置）。 |
| `layer(id: str) -> QgsMapLayer` | 按 ID 返回图层，找不到返回 None。 |
| `layer(index: int) -> QgsMapLayer` | 按图层栈索引返回图层。 |
| `layers(expandGroupLayers: bool = False) -> List[QgsMapLayer]` | 画布中显示的图层列表。 |
| `layerCount() -> int` | 地图上的图层数量。 |
| `layerStyleOverrides() -> Dict[str, str]` | 图层样式存储覆盖。 |
| `setLayerStyleOverrides(overrides: Dict[str, str])` | 设置样式覆盖。 |

## 范围管理

| Python 签名 | 说明 |
|-------------|------|
| `extent() -> QgsRectangle` | 画布的当前缩放范围。 |
| `setExtent(r: QgsRectangle, magnified: bool = False)` | 将画布范围设为指定矩形。 |
| `setReferencedExtent(extent: QgsReferencedRectangle) -> bool` | 设置带参考的范围。 |
| `fullExtent() -> QgsRectangle` | 画布上所有图层的组合范围。 |
| `projectExtent() -> QgsRectangle` | 关联项目的完整范围（画布 CRS 中）。 |
| `center() -> QgsPointXY` | 地图中心点（地理坐标）。 |
| `setCenter(center: QgsPointXY)` | 设置地图画布中心。 |
| `clearExtentHistory()` | 清除范围历史并将当前范围设为第一项。 |

## 坐标参考系

| Python 签名 | 说明 |
|-------------|------|
| `setDestinationCrs(crs: QgsCoordinateReferenceSystem)` | 设置目标坐标参考系。 |

## 地图设置与单位

| Python 签名 | 说明 |
|-------------|------|
| `mapSettings() -> QgsMapSettings` | 用于地图渲染的地图设置。 |
| `mapUnits() -> Qgis.DistanceUnit` | 当前画布地图单位。 |
| `mapUnitsPerPixel() -> float` | 每像素地图单位数。 |
| `setMapSettingsFlags(flags: Qgis.MapSettingsFlags)` | 重置画布地图设置标志。 |

## 地图工具

| Python 签名 | 说明 |
|-------------|------|
| `setMapTool(mapTool: QgsMapTool, clean: bool = False)` | 设置当前使用的地图工具。 |
| `unsetMapTool(mapTool: QgsMapTool)` | 取消当前地图工具或最后一个非缩放工具。 |
| `mapTool() -> QgsMapTool` | 当前活动工具。 |

## 比例尺

| Python 签名 | 说明 |
|-------------|------|
| `scale() -> float` | 画布最后报告的比例尺。 |
| `scaleLocked() -> bool` | 比例尺是否锁定。 |
| `setScaleLocked(isLocked: bool)` | 锁定比例尺（用放大功能缩放）。 |
| `updateScale()` | 发射 `scaleChanged` 以更新主窗口比例尺。 |
| `zoomScale(scale: float, ignoreScaleLock: bool = False)` | 缩放到特定比例尺。 |
| `zoomByFactor(scaleFactor: float, center: QgsPointXY = None, ignoreScaleLock: bool = False)` | 按因子缩放。 |

## 缩放操作

| Python 签名 | 说明 |
|-------------|------|
| `zoomIn()` (slot) | 以固定因子放大。 |
| `zoomOut()` (slot) | 以固定因子缩小。 |
| `zoomToFullExtent()` (slot) | 缩放到所有可见图层的完整范围。 |
| `zoomToNextExtent()` | 缩放到下一个范围（视图）。 |
| `zoomToPreviousExtent()` | 缩放到上一个范围（视图）。 |
| `zoomToProjectExtent()` | 缩放到关联项目的完整范围。 |
| `zoomToLayers(layers: List[QgsMapLayer])` (slot) | 缩放到一组图层的组合范围。 |
| `zoomToSelected(layers: List[QgsMapLayer])` (slot) | 缩放到选中要素的组合范围。 |
| `zoomToSelected(layer: QgsMapLayer = None)` (slot) | 缩放到指定图层选中要素范围。 |
| `zoomToFeatureExtent(rect: QgsRectangle)` | 缩放到要素范围。 |
| `zoomToFeatureIds(layer: QgsVectorLayer, ids: QgsFeatureIds)` | 缩放到一组要素的边界框。 |
| `zoomWithCenter(x: int, y: int, zoomIn: bool)` | 以给定中心点放大/缩小。 |
| `zoomInFactor() -> float` | 放大因子。 |
| `zoomOutFactor() -> float` | 缩小因子。 |

## 刷新与渲染

| Python 签名 | 说明 |
|-------------|------|
| `refresh()` (slot) | 重绘画布地图。 |
| `refreshAllLayers()` (slot) | 重新加载所有图层（从数据源刷新属性），清除缓存并刷新画布。 |
| `redrawAllLayers()` (slot) | 清除所有缓存图像并重绘所有图层。 |
| `stopRendering()` (slot) | 停止正在进行的渲染。 |
| `setRenderFlag(flag: bool)` (slot) | 设置是否通过 GUI 禁用画布渲染。 |
| `renderFlag() -> bool` | 是否启用渲染。 |
| `clearCache()` (slot) | 从缓存移除所有已渲染图像。 |
| `isDrawing() -> bool` | 是否正在进行渲染。 |
| `isParallelRenderingEnabled() -> bool` | 是否并行渲染。 |
| `setParallelRenderingEnabled(enabled: bool)` | 设置并行渲染。 |
| `mapUpdateInterval() -> int` | 渲染时预览更新频率（毫秒）。 |
| `setMapUpdateInterval(timeMilliseconds: int)` | 设置更新频率。 |
| `waitWhileRendering()` | 阻塞直到渲染完成。 |
| `cancelJobs()` | 以阻塞方式取消任何渲染作业。 |
| `isCachingEnabled() -> bool` | 是否缓存已渲染图层图像。 |
| `setCachingEnabled(enabled: bool)` | 设置是否缓存。 |
| `cache() -> QgsMapRendererCache` | 地图渲染器缓存。 |
| `freeze(frozen: bool = True)` | 冻结/解冻画布。 |
| `isFrozen() -> bool` | 画布是否被冻结。 |

## 放大镜 / 旋转 / 主题

| Python 签名 | 说明 |
|-------------|------|
| `magnificationFactor() -> float` | 放大因子。 |
| `setMagnificationFactor(factor: float, center: QgsPointXY = None)` (slot) | 设置放大因子。 |
| `rotation() -> float` | 当前画布旋转角度（顺时针度数）。 |
| `setRotation(degrees: float)` | 设置画布旋转角度。 |
| `theme() -> str` | 画布显示的地图主题。 |
| `setTheme(theme: str)` (slot) | 设置地图主题。 |

## 闪烁与平移

| Python 签名 | 说明 |
|-------------|------|
| `flashFeatureIds(layer: QgsVectorLayer, ids: QgsFeatureIds, startColor: QColor = QColor(255,0,0,255), endColor: QColor = QColor(255,0,0,0), flashes: int = 3, duration: int = 500)` | 闪烁要素。 |
| `flashGeometries(geometries: List[QgsGeometry], crs: QgsCoordinateReferenceSystem = ..., startColor=..., endColor=..., flashes: int = 3, duration: int = 500)` | 闪烁一组几何。 |
| `panToFeatureIds(layer: QgsVectorLayer, ids: QgsFeatureIds, alwaysRecenter: bool = True)` | 居中到要素 ID。 |
| `panToSelected(layers: List[QgsMapLayer])` (slot) | 平移到选中要素组合范围。 |
| `panToSelected(layer: QgsMapLayer = None)` (slot) | 平移到当前图层选中要素。 |

## 保存图像

| Python 签名 | 说明 |
|-------------|------|
| `saveAsImage(fileName: str, QPixmap: QPixmap = None, format: str = "PNG")` (slot) | 将画布内容保存为图像到磁盘。 |

## 项目 / 消息栏 / 状态栏 / 捕捉

| Python 签名 | 说明 |
|-------------|------|
| `project() -> QgsProject` | 链接到此画布的项目。 |
| `setProject(project: QgsProject)` | 设置项目。 |
| `messageBar() -> QgsMessageBar` | 关联的消息栏。 |
| `setMessageBar(bar: QgsMessageBar)` | 设置消息栏。 |
| `statusBar() -> QgsStatusBar` | 关联的状态栏。 |
| `setStatusBar(bar: QgsStatusBar)` | 设置状态栏。 |
| `snappingUtils() -> QgsSnappingUtils` | 捕捉工具。 |
| `setSnappingUtils(utils: QgsSnappingUtils)` | 设置捕捉工具。 |
| `labelingEngineSettings() -> QgsLabelingEngineSettings` | 全局标注引擎设置。 |
| `setLabelingEngineSettings(settings: QgsLabelingEngineSettings)` | 设置标注引擎设置。 |
| `labelingResults(allowOutdatedResults: bool = True) -> QgsLabelingResults` | 标注结果。 |
| `getCoordinateTransform() -> QgsMapToPixel` | 当前坐标变换。 |
| `createExpressionContext() -> QgsExpressionContext` | 创建表达式上下文（重写）。 |
| `expressionContextScope() -> QgsExpressionContextScope` | 画布表达式上下文范围。 |

## 时间 / Z 范围

| Python 签名 | 说明 |
|-------------|------|
| `temporalController() -> QgsTemporalController` | 时间控制器。 |
| `setTemporalController(controller: QgsTemporalController)` | 设置时间控制器。 |
| `temporalRange() -> QgsDateTimeRange` | 画布日期时间范围。 |
| `setTemporalRange(range: QgsDateTimeRange)` (slot) | 设置画布日期时间范围。 |
| `setZRange(range: QgsDoubleRange)` (slot) | 设置可见 z 值范围。 |
| `zRange() -> QgsDoubleRange` | 可见 z 值范围。 |

## 外观

| Python 签名 | 说明 |
|-------------|------|
| `canvasColor() -> QColor` | 背景色。 |
| `setCanvasColor(_newVal: QColor)` | 设置背景色。 |
| `selectionColor() -> QColor` | 选中要素颜色。 |
| `setSelectionColor(color: QColor)` | 设置选中要素颜色。 |
| `annotationsVisible() -> bool` | 注记是否可见。 |
| `setAnnotationsVisible(visible: bool)` | 设置注记可见性。 |
| `antiAliasingEnabled() -> bool` | 是否启用抗锯齿。 |
| `enableAntiAliasing(flag: bool)` | 设置抗锯齿。 |
| `flags() -> Qgis.MapCanvasFlags` | 控制画布行为的标志。 |
| `setFlags(flags: Qgis.MapCanvasFlags)` | 设置画布行为标志。 |

## 关键信号

### 用户重点关注

| 信号 | 参数 | 说明 |
|------|------|------|
| `xyCoordinates` | `QgsPointXY p` | 发射当前鼠标位置。 |
| `scaleChanged` | `float scale` | 地图比例尺变化时发射。 |
| `extentsChanged` | (无) | 地图范围变化时发射。 |
| `layersChanged` | (无) | 接收到新图层集合时发射。 |
| `mapToolSet` | `QgsMapTool newTool, QgsMapTool oldTool` | 地图工具改变时发射，携带旧工具。 |
| `selectionChanged` | `QgsMapLayer layer` | 任何图层选择变化时发射。 |

### 其他重要信号

| 信号 | 参数 | 说明 |
|------|------|------|
| `canvasColorChanged` | (无) | 画布背景色变化。 |
| `currentLayerChanged` | `QgsMapLayer layer` | 当前图层改变。 |
| `destinationCrsChanged` | (无) | 地图 CRS 改变。 |
| `keyPressed` | `QKeyEvent e` | 按键按下。 |
| `keyReleased` | `QKeyEvent e` | 按键释放。 |
| `layerStyleOverridesChanged` | (无) | 图层样式覆盖变化。 |
| `magnificationChanged` | `float magnification` | 放大因子变化。 |
| `mapCanvasRefreshed` | (无) | 画布完成刷新。 |
| `mapRefreshCanceled` | (无) | 待处理刷新被取消。 |
| `messageEmitted` | `str title, str message, Qgis.MessageLevel level` | 发射消息（显示在消息栏）。 |
| `panDistanceBearingChanged` | `float distance, Qgis.DistanceUnit unit, float bearing` | 平移距离/方位改变。 |
| `renderComplete` | `QPainter painter` | 画布完成渲染。 |
| `renderErrorOccurred` | `str error, QgsMapLayer layer` | 渲染遇到错误。 |
| `renderStarting` | (无) | 画布即将开始渲染。 |
| `rotationChanged` | `float rotation` | 地图旋转角度变化。 |
| `scaleLockChanged` | `bool locked` | 比例尺锁定状态变化。 |
| `tapAndHoldGestureOccurred` | `QgsPointXY mapPoint, QTapAndHoldGesture gesture` | 长按手势。 |
| `temporalRangeChanged` | (无) | 画布时间范围变化。 |
| `themeChanged` | `str theme` | 画布地图主题变化。 |
| `transformContextChanged` | (无) | 画布变换上下文改变。 |
| `zoomLastStatusChanged` | `bool available` | 上一个缩放状态改变。 |
| `zoomNextStatusChanged` | `bool available` | 下一个缩放状态改变。 |
| `zRangeChanged` | (无) | 画布 z（高程）范围变化。 |
| `contextMenuAboutToShow` | `QMenu menu, QgsMapMouseEvent event` | 右键菜单即将显示前。 |

## 保护方法（事件处理）

`keyPressEvent(e: QKeyEvent)`、`keyReleaseEvent`、`mousePressEvent`、`mouseMoveEvent`、`mouseReleaseEvent`、`mouseDoubleClickEvent`、`wheelEvent`、`paintEvent`、`resizeEvent`、`dragEnterEvent`、`dropEvent`、`event`、`showEvent`、`viewportEvent` 等均被重写，可用于子类化自定义画布行为。

## Python 代码示例

### 示例 1：刷新画布并缩放到选中要素

```python
canvas = iface.mapCanvas()

# 刷新画布
canvas.refresh()

# 缩放到所有图层的完整范围
canvas.zoomToFullExtent()

# 监听鼠标坐标与比例尺变化
canvas.xyCoordinates.connect(lambda p: print(f"位置: {p.x():.4f}, {p.y():.4f}"))
canvas.scaleChanged.connect(lambda s: print(f"比例尺 1:{int(s)}"))
```

### 示例 2：设置自定义地图工具与目标 CRS

```python
from qgis.core import QgsCoordinateReferenceSystem
from qgis.gui import QgsMapToolPan

canvas = iface.mapCanvas()

# 设置目标 CRS
canvas.setDestinationCrs(QgsCoordinateReferenceSystem("EPSG:3857"))

# 安装平移工具并设为当前
pan_tool = QgsMapToolPan(canvas)
canvas.setMapTool(pan_tool)

# 保存画布为图像
canvas.saveAsImage("C:/output/map.png")
```

## 交叉引用

- `QgsMapSettings` — 地图设置（`mapSettings()`）
- `QgsMapTool` — 地图工具基类（`setMapTool()`/`mapTool()`）
- `QgsMapLayer` — 图层（`setLayers()`/`layers()`）
- `QgsRectangle` / `QgsPointXY` — 范围与坐标
- `QgsCoordinateReferenceSystem` — 目标 CRS
- `QgsProject` — 关联项目（`project()`/`setProject()`）
- `QgsSnappingUtils` — 捕捉工具
- `QgsMessageBar` / `QgsStatusBar` — 消息栏与状态栏
- `QgsLabelingEngineSettings` / `QgsLabelingResults` — 标注
- `QgsTemporalController` / `QgsDateTimeRange` — 时间控制
- `QgsMapToPixel` — 坐标变换
- `Qgis::MapCanvasFlags` / `Qgis::MapSettingsFlags` — 画布/设置标志
