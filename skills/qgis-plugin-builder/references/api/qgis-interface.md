# QgisInterface (插件主接口)

> QGIS 3.34 / 4.x API 参考 — GUI 类（gui library）
>
> **注意**：该类在 QGIS 3.x 中已从 `QgsInterface` **重命名**为 `QgisInterface`。在旧代码中可能仍见到 `QgsInterface` 的引用，但当前 API 文档中正式类名为 `QgisInterface`。PyQGIS 中通过插件入口函数 `classFactory(iface)` 接收的 `iface` 对象即此类的实例（具体实现为 `QgisAppInterface`）。

## 用途

`QgisInterface` 是一个**抽象基类**，定义了由 QGIS 主程序（`QgisApp`）暴露并提供给插件使用的接口。**只有通过 `QgisInterface` 暴露的功能才能在插件中使用**。QGIS 在 `QgisAppInterface` 中实现了此接口；第三方应用程序可提供自己的实现来复用插件系统。插件通过全局 `iface` 对象访问主窗口、画布、菜单、工具栏、图层树、消息栏、插件管理器等。

## 继承链

```
QObject
  └── QgisInterface  (abstract, pure virtual interface)
        └── QgisAppInterface  (QGIS 主程序的实现，src/app/qgisappinterface.h)
```

## 源码

- **GitHub 头文件**: https://github.com/qgis/QGIS/blob/master/src/app/qgisinterface.h
- **API 文档**: https://api.qgis.org/api/classQgisInterface.html
- **实现类**: https://github.com/qgis/QGIS/blob/master/src/app/qgisappinterface.h

## 构造函数

```python
QgisInterface()  # 默认构造（抽象类，由 QgisAppInterface 实现）
```

## 关于枚举

`QgisInterface` 本身**未定义任何枚举**。方法中引用的枚举来自 `Qgis` 命名空间：
- `Qgis::LayerType` — 图层类型
- `Qgis::SceneMode` — 3D 场景模式（用于 `createNewMapCanvas3D`）
- `Qgis::DocumentationApi` — API 文档类型
- `Qgis::DocumentationBrowser` — 文档浏览器

## 核心访问器

| Python 签名 | 说明 |
|-------------|------|
| `mapCanvas() -> QgsMapCanvas` | 返回指向地图画布的指针。 |
| `mapCanvases() -> List[QgsMapCanvas]` | 应用中所有打开的地图画布列表。 |
| `mapCanvases3D() -> List[Qgs3DMapCanvas]` | 所有打开的 3D 地图画布列表。 |
| `createNewMapCanvas(name: str) -> QgsMapCanvas` | 创建指定唯一名称的新地图画布。 |
| `createNewMapCanvas3D(name: str, sceneMode: Qgis.SceneMode = Qgis.SceneMode.Local) -> Qgs3DMapCanvas` | 创建新 3D 地图画布。 |
| `closeMapCanvas(name: str)` | 关闭指定名称的附加地图画布。 |
| `closeMapCanvas3D(name: str)` | 关闭指定名称的 3D 地图画布。 |
| `mainWindow() -> QWidget` | 返回主窗口指针（QGIS 中为 QgisApp 实例）。 |
| `messageBar() -> QgsMessageBar` | 主应用的消息栏。 |
| `messageTimeout() -> int` | 定时消息超时时间（默认 5 秒）。 |
| `pluginManagerInterface() -> QgsPluginManagerInterface` | 插件管理器接口。 |
| `layerTreeView() -> QgsLayerTreeView` | 图层树视图。 |
| `layerTreeCanvasBridge() -> QgsLayerTreeMapCanvasBridge` | 图层树画布桥接器。 |
| `layerTreeInsertionPoint() -> QgsLayerTreeRegistryBridge.InsertionPoint` | 图层树插入点。 |
| `activeLayer() -> QgsMapLayer` | 活动图层（图例中选中的图层）。 |
| `setActiveLayer(layer: QgsMapLayer) -> bool` (slot) | 设置活动图层。 |
| `editableLayers(modified: bool = False) -> List[QgsMapLayer]` | 编辑模式中的矢量图层。 |
| `cadDockWidget() -> QgsAdvancedDigitizingDockWidget` | 高级数字化 dock 控件。 |
| `vectorLayerTools() -> QgsVectorLayerTools` | 矢量图层工具实例。 |
| `gpsTools() -> QgsGpsToolsInterface` | GPS 工具接口。 |
| `browserModel() -> QgsBrowserGuiModel` | 应用浏览器模型。 |
| `statusBarIface() -> QgsStatusBar` | 应用状态栏接口。 |
| `userProfileManager() -> QgsUserProfileManager` | 用户配置管理器。 |
| `iconSize(dockedToolbar: bool = False) -> QSize` | 工具栏图标大小。 |
| `mapToolActionGroup() -> QActionGroup` | 地图工具操作组。 |
| `openLayoutDesigners() -> List[QgsLayoutDesignerInterface]` | 当前打开的布局设计器。 |

> **关于 `legendInterface()`**：在 `QgisInterface` 中**未定义**。旧的图例接口（`QgsLegendInterface`）已弃用移除；图例相关功能现通过 `layerTreeView()` 提供。

## 菜单访问器

| Python 签名 | 说明 |
|-------------|------|
| `rasterMenu() -> QMenu` | 主窗口"栅格"菜单。 |
| `vectorMenu() -> QMenu` | 主窗口"矢量"菜单。 |
| `webMenu() -> QMenu` | 主窗口"Web"菜单。 |
| `databaseMenu() -> QMenu` | 主窗口"数据库"菜单。 |
| `meshMenu() -> QMenu` | 主窗口"网格"菜单。 |
| `pluginMenu() -> QMenu` | 主窗口"插件"菜单。 |
| `pluginHelpMenu() -> QMenu` | "插件帮助"子菜单。 |
| `editMenu() -> QMenu` | "编辑"菜单。 |
| `layerMenu() -> QMenu` | "图层"菜单。 |
| `viewMenu() -> QMenu` | "视图"菜单。 |
| `projectMenu() -> QMenu` | "项目"菜单。 |
| `settingsMenu() -> QMenu` | "设置"菜单。 |
| `helpMenu() -> QMenu` | "帮助"菜单。 |
| `windowMenu() -> QMenu` | "窗口"菜单。 |
| `newLayerMenu() -> QMenu` | "创建新图层"菜单。 |
| `addLayerMenu() -> QMenu` | "添加图层"菜单。 |
| `firstRightStandardMenu() -> QMenu` | 最右侧标准菜单。 |
| `projectImportExportMenu() -> QMenu` | 项目"导入/导出"菜单。 |
| `projectModelsMenu() -> QMenu` | 项目"模型"子菜单。 |
| `createProjectModelSubMenu(title: str) -> QMenu` | 在"项目-模型"中创建子菜单。 |

> **关于 `recentMenu()` 和 `databaseConnectionMenu()`**：这两个方法在 `QgisInterface` 中**未定义**。最近项目相关菜单由项目菜单/子菜单提供，数据库连接由"数据库"菜单（`databaseMenu()`）承载。

## 工具栏访问器

| Python 签名 | 说明 |
|-------------|------|
| `fileToolBar() -> QToolBar` | "文件"工具栏。 |
| `layerToolBar() -> QToolBar` | "图层"工具栏。 |
| `attributesToolBar() -> QToolBar` | "属性"工具栏。 |
| `digitizeToolBar() -> QToolBar` | "数字化"工具栏。 |
| `advancedDigitizeToolBar() -> QToolBar` | "高级数字化"工具栏。 |
| `shapeDigitizeToolBar() -> QToolBar` | "形状数字化"工具栏。 |
| `databaseToolBar() -> QToolBar` | "数据库"工具栏。 |
| `rasterToolBar() -> QToolBar` | "栅格"工具栏。 |
| `vectorToolBar() -> QToolBar` | "矢量"工具栏。 |
| `webToolBar() -> QToolBar` | "Web"工具栏。 |
| `pluginToolBar() -> QToolBar` | "插件"工具栏。 |
| `helpToolBar() -> QToolBar` | "帮助"工具栏。 |
| `mapNavToolToolBar() -> QToolBar` | "地图导航"工具栏。 |
| `selectionToolBar() -> QToolBar` | "选择"工具栏。 |
| `dataSourceManagerToolBar() -> QToolBar` | "数据源管理器"工具栏。 |

## 图层添加（slots）

| Python 签名 | 说明 |
|-------------|------|
| `addVectorLayer(vectorLayerPath: str, baseName: str, providerKey: str) -> QgsVectorLayer` | 添加矢量图层到当前项目。 |
| `addRasterLayer(rasterLayerPath: str, baseName: str = "") -> QgsRasterLayer` | 根据文件名添加栅格图层。 |
| `addRasterLayer(url: str, layerName: str, providerKey: str) -> QgsRasterLayer` | 从提供者和 URL 添加栅格图层。 |
| `addMeshLayer(url: str, baseName: str, providerKey: str) -> QgsMeshLayer` | 添加网格图层。 |
| `addPointCloudLayer(url: str, baseName: str, providerKey: str) -> QgsPointCloudLayer` | 添加点云图层。 |
| `addVectorTileLayer(url: str, baseName: str) -> QgsVectorTileLayer` | 添加矢量瓦片图层。 |
| `addTiledSceneLayer(url: str, baseName: str, providerKey: str) -> QgsTiledSceneLayer` | 添加切片场景图层。 |

## 工具栏操作（slots）

| Python 签名 | 说明 |
|-------------|------|
| `addToolBar(name: str) -> QToolBar` | 添加指定名称的工具栏。 |
| `addToolBar(toolbar: QToolBar, area: Qt.ToolBarArea = Qt.TopToolBarArea)` | 添加工具栏对象。 |
| `addToolBarIcon(qAction: QAction) -> int` | 向插件工具栏添加图标。 |
| `addToolBarWidget(widget: QWidget) -> QAction` | 向插件工具栏添加控件。 |
| `removeToolBarIcon(qAction: QAction)` | 从插件工具栏移除操作。 |
| `addRasterToolBarIcon(qAction: QAction) -> int` | 向栅格工具栏添加图标。 |
| `removeRasterToolBarIcon(qAction: QAction)` | 从栅格工具栏移除操作。 |
| `addVectorToolBarIcon(qAction: QAction) -> int` | 向矢量工具栏添加图标。 |
| `removeVectorToolBarIcon(qAction: QAction)` | 从矢量工具栏移除操作。 |
| `addDatabaseToolBarIcon(qAction: QAction) -> int` | 向数据库工具栏添加图标。 |
| `removeDatabaseToolBarIcon(qAction: QAction)` | 从数据库工具栏移除操作。 |
| `addWebToolBarIcon(qAction: QAction) -> int` | 向 Web 工具栏添加图标。 |
| `removeWebToolBarIcon(qAction: QAction)` | 从 Web 工具栏移除操作。 |
| `addUserInputWidget(widget: QWidget)` | 向用户输入工具栏添加控件。 |

## 插件菜单操作（slots）

| Python 签名 | 说明 |
|-------------|------|
| `addPluginToMenu(name: str, action: QAction)` | 向插件菜单添加操作。 |
| `removePluginMenu(name: str, action: QAction)` | 从插件菜单移除操作。 |
| `addPluginToDatabaseMenu(name: str, action: QAction)` | 向数据库菜单添加操作。 |
| `removePluginDatabaseMenu(name: str, action: QAction)` | 从数据库菜单移除操作。 |
| `addPluginToMeshMenu(name: str, action: QAction)` | 向网格菜单添加操作。 |
| `removePluginMeshMenu(name: str, action: QAction)` | 从网格菜单移除操作。 |
| `addPluginToRasterMenu(name: str, action: QAction)` | 向栅格菜单添加操作。 |
| `removePluginRasterMenu(name: str, action: QAction)` | 从栅格菜单移除操作。 |
| `addPluginToVectorMenu(name: str, action: QAction)` | 向矢量菜单添加操作。 |
| `removePluginVectorMenu(name: str, action: QAction)` | 从矢量菜单移除操作。 |
| `addPluginToWebMenu(name: str, action: QAction)` | 向 Web 菜单添加操作。 |
| `removePluginWebMenu(name: str, action: QAction)` | 从 Web 菜单移除操作。 |

## Dock Widget 操作（slots）

| Python 签名 | 说明 |
|-------------|------|
| `addDockWidget(area: Qt.DockWidgetArea, dockwidget: QDockWidget)` | 将 dock 控件添加到指定停靠区域。 |
| `addTabifiedDockWidget(area: Qt.DockWidgetArea, dockwidget: QDockWidget, tabifyWith: List[str] = [], raiseTab: bool = False)` | 添加并标签化 dock 控件。 |
| `removeDockWidget(dockwidget: QDockWidget)` | 从主窗口移除 dock 控件（不删除）。 |

## 项目操作（slots）

| Python 签名 | 说明 |
|-------------|------|
| `addProject(project: str) -> bool` | 添加（打开）项目。 |
| `newProject(promptToSaveFlag: bool = False) -> bool` | 启动新的空白项目。 |

## 图层交互与编辑（slots）

| Python 签名 | 说明 |
|-------------|------|
| `copySelectionToClipboard(layer: QgsMapLayer)` | 复制选中要素到剪贴板。 |
| `pasteFromClipboard(layer: QgsMapLayer)` | 从剪贴板粘贴要素到图层。 |
| `openFeatureForm(l: QgsVectorLayer, f: QgsFeature, updateFeatureOnly: bool = False, showModal: bool = True) -> bool` | 打开要素表单。 |
| `getFeatureForm(l: QgsVectorLayer, f: QgsFeature) -> QgsAttributeDialog` | 返回要素表单。 |
| `preloadForm(uifile: str)` | 预加载自定义控件 UI 表单。 |
| `blockActiveLayerChanges(blocked: bool)` | 临时阻止活动图层更改。 |
| `askForDatumTransform(sourceCrs: QgsCoordinateReferenceSystem, destinationCrs: QgsCoordinateReferenceSystem) -> bool` | 检查/询问基准变换。 |

## 窗口和视图操作（slots）

| Python 签名 | 说明 |
|-------------|------|
| `addWindow(action: QAction)` | 将窗口添加到 Window 菜单。 |
| `removeWindow(action: QAction)` | 从 Window 菜单移除窗口。 |
| `openLayoutDesigner(layout: QgsMasterLayoutInterface) -> QgsLayoutDesignerInterface` | 打开布局设计器。 |
| `openMessageLog(tabName: str = "")` | 打开消息日志 dock。 |
| `openURL(url: str, useQgisDocDirectory: bool = True)` | 在浏览器中打开 URL（已弃用）。 |
| `showApiDocumentation(api: Qgis.DocumentationApi = ..., browser: Qgis.DocumentationBrowser = ..., object: str = "", module: str = "")` | 显示 API 文档。 |
| `showAttributeTable(l: QgsVectorLayer, filterExpression: str = "") -> QDialog` | 打开属性表对话框。 |
| `showLayerProperties(l: QgsMapLayer, page: str = "")` | 打开图层属性对话框。 |
| `showLayoutManager()` | 打开布局管理器。 |
| `showOptionsDialog(parent: QWidget = None, currentPage: str = "")` | 打开选项对话框。 |
| `showProjectPropertiesDialog(currentPage: str = "")` | 打开项目属性对话框。 |
| `openDataSourceManagerPage(pageName: str)` | 打开数据源管理器页面。 |

## 缩放操作（slots）

| Python 签名 | 说明 |
|-------------|------|
| `zoomFull()` | 缩放到所有图层完整范围。 |
| `zoomToActiveLayer()` | 缩放到活动图层范围。 |
| `zoomToNext()` | 缩放到下一个视图范围。 |
| `zoomToPrevious()` | 缩放到上一个视图范围。 |

## 注册/注销（slots，节选）

| Python 签名 | 说明 |
|-------------|------|
| `registerMainWindowAction(action: QAction, defaultShortcut: str) -> bool` | 将操作注册到快捷键管理器，使其快捷键可在 GUI 中更改。 |
| `unregisterMainWindowAction(action: QAction) -> bool` | 注销之前注册的操作（如插件卸载时）。 |
| `registerApplicationExitBlocker(blocker: QgsApplicationExitBlockerInterface)` | 注册应用退出阻止器。 |
| `registerCustomDropHandler(handler: QgsCustomDropHandler)` | 注册自定义拖放处理器。 |
| `registerCustomLayoutDropHandler(handler: QgsLayoutCustomDropHandler)` | 注册布局拖放处理器。 |
| `registerCustomProjectOpenHandler(handler: QgsCustomProjectOpenHandler)` | 注册项目打开处理器。 |
| `registerDevToolWidgetFactory(factory: QgsDevToolWidgetFactory)` | 在开发/调试工具 dock 注册工具。 |
| `registerLocatorFilter(filter: QgsLocatorFilter)` | 注册定位过滤器。 |
| `deregisterLocatorFilter(filter: QgsLocatorFilter)` | 注销定位过滤器。 |
| `registerMapLayerConfigWidgetFactory(factory: QgsMapLayerConfigWidgetFactory)` | 在图层属性对话框注册标签页。 |
| `registerMapToolHandler(handler: QgsAbstractMapToolHandler)` | 注册地图工具处理器。 |
| `registerOptionsWidgetFactory(factory: QgsOptionsWidgetFactory)` | 在选项对话框注册标签页。 |
| `registerProjectPropertiesWidgetFactory(factory: QgsOptionsWidgetFactory)` | 在项目属性对话框注册标签页。 |

## 自定义操作与项目导入/导出（slots）

| Python 签名 | 说明 |
|-------------|------|
| `addCustomActionForLayer(action: QAction, layer: QgsMapLayer)` | 为特定图层添加上下文菜单操作。 |
| `addCustomActionForLayerType(action: QAction, menu: str, type: Qgis.LayerType, allLayers: bool)` | 为图层类型添加上下文菜单操作。 |
| `removeCustomActionForLayerType(action: QAction) -> bool` | 移除通过 `addCustomActionForLayerType` 添加的操作。 |
| `addProjectExportAction(action: QAction)` | 向"导出项目"菜单添加操作。 |
| `addProjectImportAction(action: QAction)` | 向"导入项目"菜单添加操作。 |
| `insertAddLayerAction(action: QAction)` | 向图层菜单添加"添加图层"操作。 |
| `removeAddLayerAction(action: QAction)` | 从图层菜单移除"添加图层"操作。 |

## 其他（slots）

| Python 签名 | 说明 |
|-------------|------|
| `browserModel() -> QgsBrowserGuiModel` | 应用浏览器模型。 |
| `buildStyleSheet(opts: Dict[str, QVariant])` | 生成样式表。 |
| `saveStyleSheetOptions(opts: Dict[str, QVariant])` | 保存样式表选项到设置。 |
| `invalidateLocatorResults()` | 使定位过滤器结果失效。 |
| `locatorSearch(searchText: str)` | 在定位栏执行搜索。 |
| `reloadConnections()` | 连接发生更改时触发。 |
| `takeAppScreenShots(saveDirectory: str, categories: int = 0)` | 为文档截图。 |

## QAction 访问器（节选，均为 `virtual QAction* methodName() = 0`）

`QgisInterface` 暴露了大量原生 QAction 访问器，常用的包括：

| 方法 | 说明 |
|------|------|
| `actionNewProject()` / `actionOpenProject()` / `actionSaveProject()` / `actionSaveProjectAs()` | 项目操作 |
| `actionAddOgrLayer()` / `actionAddPgLayer()` / `actionAddRasterLayer()` / `actionAddWmsLayer()` | 添加图层 |
| `actionAddPointCloudLayer()` / `actionAddVectorTileLayer()` / `actionAddXyzLayer()` | 添加图层（since 3.14/3.18） |
| `actionAddFeature()` / `actionAddPart()` / `actionAddRing()` | 数字化 |
| `actionDeleteSelected()` / `actionSplitFeatures()` / `actionSplitParts()` | 编辑 |
| `actionToggleEditing()` / `actionSaveEdits()` / `actionSaveAllEdits()` / `actionRollbackAllEdits()` / `actionCancelAllEdits()` | 编辑会话 |
| `actionCopyFeatures()` / `actionCutFeatures()` / `actionPasteFeatures()` / `actionMoveFeature()` | 要素操作 |
| `actionVertexTool()` / `actionVertexToolActiveLayer()` | 顶点工具 |
| `actionPan()` / `actionPanToSelected()` / `actionIdentify()` | 地图工具 |
| `actionSelect()` / `actionSelectRectangle()` / `actionSelectPolygon()` / `actionSelectFreehand()` / `actionSelectRadius()` | 选择工具 |
| `actionMeasure()` / `actionMeasureArea()` / `actionMapTips()` | 测量/提示 |
| `actionZoomIn()` / `actionZoomOut()` / `actionZoomFullExtent()` / `actionZoomActualSize()` / `actionZoomLast()` / `actionZoomNext()` / `actionZoomToLayers()` / `actionZoomToSelected()` | 缩放 |
| `actionShowAllLayers()` / `actionHideAllLayers()` / `actionHideSelectedLayers()` / `actionShowSelectedLayers()` / `actionToggleSelectedLayers()` | 图层可见性 |
| `actionOpenTable()` / `actionLayerProperties()` / `actionLayerSaveAs()` / `actionDuplicateLayer()` / `actionCopyLayerStyle()` / `actionPasteLayerStyle()` | 图层操作 |
| `actionSaveMapAsImage()` / `actionNewBookmark()` / `actionShowBookmarks()` | 地图/书签 |
| `actionCreatePrintLayout()` / `actionShowLayoutManager()` | 布局 |
| `actionNewVectorLayer()` / `actionOpenFieldCalculator()` / `actionOpenStatisticalSummary()` | 新建/计算 |
| `actionToggleFullScreen()` / `actionShowPythonDialog()` | 窗口 |

## 关键信号

| 信号 | 参数 | 说明 |
|------|------|------|
| `currentLayerChanged` | `QgsMapLayer layer` | 当前（选中的）图层改变时触发。 |
| `currentThemeChanged` | `str theme` | 当前主题改变时触发（插件可据此更改图标）。 |
| `initializationCompleted` | (无) | 初始化完成时触发。 |
| `layerSavedAs` | `QgsMapLayer l, str path` | 图层通过"另存为"保存时触发。 |
| `layoutDesignerClosed` | (无) | 布局设计器窗口关闭后触发。 |
| `layoutDesignerOpened` | `QgsLayoutDesignerInterface designer` | 新布局设计器打开时触发。 |
| `layoutDesignerWillBeClosed` | `QgsLayoutDesignerInterface designer` | 布局设计器即将关闭和删除前触发。 |
| `newProjectCreated` | (无) | 开始全新项目时触发。 |
| `projectRead` | (无) | 项目文件成功读取时触发。 |

## Python 代码示例

### 示例 1：典型插件 classFactory 与菜单/工具栏注册

```python
def classFactory(iface):
    """插件入口函数。iface 即 QgisInterface 实例。"""
    from .my_plugin import MyPlugin
    return MyPlugin(iface)


# my_plugin.py
from PyQt5.QtWidgets import QAction
from PyQt5.QtGui import QIcon

class MyPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None

    def initGui(self):
        # 创建动作并添加到插件工具栏与菜单
        self.action = QAction(QIcon("icon.png"), "我的插件", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("我的插件", self.action)
        # 注册快捷键
        self.iface.registerMainWindowAction(self.action, "Ctrl+Shift+M")

    def unload(self):
        # 卸载时清理
        self.iface.removePluginMenu("我的插件", self.action)
        self.iface.removeToolBarIcon(self.action)
        self.iface.unregisterMainWindowAction(self.action)

    def run(self):
        canvas = self.iface.mapCanvas()
        layer = self.iface.activeLayer()
        self.iface.messageBar().pushInfo("我的插件", f"当前图层: {layer.name() if layer else '无'}")
```

### 示例 2：添加图层并打开属性表

```python
# 添加矢量图层
layer = iface.addVectorLayer("C:/data/roads.shp", "roads", "ogr")

# 添加栅格图层
raster = iface.addRasterLayer("C:/data/dem.tif", "dem")

# 打开活动图层的属性表
active = iface.activeLayer()
if active:
    iface.showAttributeTable(active)

# 监听项目读取完成
iface.projectRead.connect(lambda: print("项目已读取"))
```

## 交叉引用

- `QgsMapCanvas` — 地图画布（`mapCanvas()`）
- `QgsMapLayer` / `QgsVectorLayer` / `QgsRasterLayer` — 图层（`activeLayer()`/`addVectorLayer()` 等）
- `QgsLayerTreeView` — 图层树视图（`layerTreeView()`）
- `QgsMessageBar` — 消息栏（`messageBar()`）
- `QgsPluginManagerInterface` — 插件管理器
- `QgsLayoutDesignerInterface` / `QgsMasterLayoutInterface` — 布局设计器
- `QgsAdvancedDigitizingDockWidget` — 高级数字化 dock
- `QgsVectorLayerTools` — 矢量图层工具
- `QgsBrowserGuiModel` — 浏览器模型
- `QgsStatusBar` — 状态栏
- `QgsUserProfileManager` — 用户配置管理器
- `QgisAppInterface` — 主程序实现类
- `Qgis::LayerType` / `Qgis::SceneMode` — 枚举
