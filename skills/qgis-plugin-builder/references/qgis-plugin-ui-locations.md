# QGIS 插件工具入口位置分类参考

本文档定义 QGIS Python 插件中工具/功能的 UI 入口位置分类体系，规范描述各类入口的注册方式、适用场景和卸载清理要求。

## 位置分类总览

| 编号 | 位置分类 | PyQGIS 核心 API | 适用场景 |
|------|----------|-----------------|----------|
| 1 | 工具栏 | `iface.addToolBarIcon()` / `iface.addToolBar()` | 常用快捷操作，需一键触达 |
| 2 | 顶部菜单 | `iface.addPluginTo*Menu()` / `QMenu` | 按功能域归类的操作入口 |
| 3 | 处理工具箱（Processing Toolbox） | `QgsProcessingProvider` + `QgsProcessingAlgorithm` | 地理处理/数据分析算法 |
| 4 | 图层右键菜单 | `QgsMapLayerAction` + `QgsMapLayerActionRegistry` | 针对图层或要素的上下文操作 |
| 5 | 地图画布右键菜单 | `QgsMapCanvas` 信号 / `QgsMapTool` | 地图交互式工具 |
| 6 | 浏览器面板右键菜单 | `QgsDataItemGuiProvider` | 数据源管理和数据项操作 |
| 7 | 停靠面板（Dock Widget） | `iface.addDockWidget()` | 需要持久显示的辅助面板 |
| 8 | 图层面板嵌入式控件 | `QgsLayerTreeEmbeddedWidgetProvider` | 图层属性快速切换 |
| 9 | 选项对话框 | `QgsOptionsWidgetFactory` | 插件全局配置 |
| 10 | 定位器过滤器 | `QgsLocatorFilter` | 全局搜索快捷入口 |

---

## 1. 工具栏（Toolbar）

### 描述

工具栏位于 QGIS 主窗口上方，提供图标按钮供用户快速触发功能。插件可添加到现有的「插件工具栏」，也可创建独立工具栏。

### 注册方式

```python
from qgis.PyQt.QtWidgets import QAction
from qgis.PyQt.QtGui import QIcon

def initGui(self):
    self.action = QAction(
        QIcon(":/plugins/myplugin/icon.png"),
        "我的工具",
        self.iface.mainWindow()
    )
    self.action.setObjectName("myPluginAction")  # 必须设置
    self.action.triggered.connect(self.run)
    self.iface.addToolBarIcon(self.action)
```

### 自定义工具栏

```python
def initGui(self):
    self.toolbar = self.iface.addToolBar("我的工具栏")
    self.toolbar.setObjectName("myPluginToolBar")  # 必须设置
    self.toolbar.addAction(self.action)
```

### 卸载清理

```python
def unload(self):
    self.iface.removeToolBarIcon(self.action)
```

### 规范

- 每个 QAction 和 QToolBar **必须** 设置 `objectName()`，以便 QGIS 能正确保存用户自定义设置。
- 图标资源使用 Qt 资源文件（`.qrc`）编译后的前缀路径（如 `:/plugins/myplugin/icon.png`），避免路径冲突。
- 可复用 QGIS 内置图标：`QgsApplication.getThemeIcon("/mActionFileOpen.svg")`。

---

## 2. 顶部菜单（Top-level Menu）

### 描述

菜单位于 QGIS 主窗口菜单栏中。QGIS 提供预定义的分类菜单（矢量、栅格、数据库、Web），插件也可在「插件」菜单下创建子菜单，或直接插入自定义菜单组到菜单栏。

### 注册方式

#### 预定义分类菜单

```python
def initGui(self):
    self.action = QAction(QIcon(":/plugins/myplugin/icon.png"),
                          "我的工具", self.iface.mainWindow())
    self.action.triggered.connect(self.run)

    # 根据插件功能域选择对应的菜单方法：
    # iface.addPluginToMenu()        → 插件（Plugins）菜单
    # iface.addPluginToVectorMenu()   → 矢量（Raster）菜单
    # iface.addPluginToRasterMenu()   → 栅格（Vector）菜单
    # iface.addPluginToDatabaseMenu() → 数据库（Database）菜单
    # iface.addPluginToWebMenu()      → Web 菜单

    self.iface.addPluginToVectorMenu("我的子菜单", self.action)
```

`metadata.txt` 中通过 `category` 字段声明分类：

```ini
category=Vector    ; 可选值：Vector, Raster, Database, Web, MMQGIS, Navigation, etc.
```

#### 自定义菜单组（顶级菜单栏入口）

```python
from qgis.PyQt.QtWidgets import QMenu

def initGui(self):
    self.menu = QMenu(self.iface.mainWindow())
    self.menu.setObjectName("myPluginMenu")
    self.menu.setTitle("我的插件")

    self.action = QAction(QIcon(":/plugins/myplugin/icon.png"),
                          "执行操作", self.iface.mainWindow())
    self.action.setObjectName("myPluginAction")
    self.action.triggered.connect(self.run)
    self.menu.addAction(self.action)

    # 插入到菜单栏右侧标准菜单之前
    menu_bar = self.iface.mainWindow().menuBar()
    menu_bar.insertMenu(
        self.iface.firstRightStandardMenu().menuAction(),
        self.menu
    )

def unload(self):
    self.menu.deleteLater()
```

#### 帮助菜单入口

```python
def initGui(self):
    self.help_action = QAction(QIcon(":/plugins/myplugin/icon.png"),
                               self.tr("我的插件帮助..."),
                               self.iface.mainWindow())
    self.iface.pluginHelpMenu().addAction(self.help_action)
    self.help_action.triggered.connect(self.show_help)

def unload(self):
    self.iface.pluginHelpMenu().removeAction(self.help_action)
    del self.help_action
```

### 卸载清理

```python
def unload(self):
    self.iface.removePluginMenu("我的子菜单", self.action)
    self.iface.removePluginVectorMenu("我的子菜单", self.action)  # 对应注册方法
```

### 规范

- 预定义菜单方法语法一致，参数为 `(菜单项名称, action)`。
- 自定义菜单组的 `QMenu` 和 `QAction` 均需设置 `objectName()`。

---

## 3. 处理工具箱（Processing Toolbox）

### 描述

处理工具箱（Processing Toolbox）是 QGIS 的地理处理框架入口，位于左侧面板。注册为 Processing 算法后，工具会自动出现在处理工具箱、图形化建模器（Graphical Modeler）和批处理界面（Batch Processing）中，无需手动构建 UI。

### 注册方式

#### metadata.txt 声明

```ini
hasProcessingProvider=yes
```

#### 插件主类注册 Provider

```python
from qgis.core import QgsApplication
from .processing_provider.provider import Provider

class MyPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.provider = None

    def initGui(self):
        self.provider = Provider()
        QgsApplication.processingRegistry().addProvider(self.provider)

    def unload(self):
        QgsApplication.processingRegistry().removeProvider(self.provider)
```

#### Provider 实现

```python
# processing_provider/provider.py
from qgis.core import QgsProcessingProvider
from qgis.PyQt.QtGui import QIcon
from .example_algorithm import ExampleAlgorithm

class Provider(QgsProcessingProvider):
    def loadAlgorithms(self):
        self.addAlgorithm(ExampleAlgorithm())

    def id(self):
        return 'myplugin'  # 唯一标识符，不可本地化

    def name(self):
        return self.tr('我的插件')  # 工具箱中显示的名称

    def icon(self):
        return QIcon(":/plugins/myplugin/icon.png")
```

#### Algorithm 实现

```python
# processing_provider/example_algorithm.py
from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterFeatureSink,
)

class ExampleAlgorithm(QgsProcessingAlgorithm):
    INPUT = 'INPUT'
    OUTPUT = 'OUTPUT'

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(self.INPUT, '输入图层'))
        self.addParameter(QgsProcessingParameterFeatureSink(self.OUTPUT, '输出图层'))

    def processAlgorithm(self, parameters, context, feedback):
        # 实际处理逻辑
        return {self.OUTPUT: dest_id}

    def name(self):
        return 'example'  # 算法唯一标识符

    def displayName(self):
        return self.tr('示例算法')  # 工具箱中显示的名称

    def group(self):
        return self.tr('基础工具')  # 工具箱中的分组名称

    def groupId(self):
        return 'basictools'

    def createInstance(self):
        return ExampleAlgorithm()
```

### 适用场景

- 地理数据处理和分析算法。
- 需要支持批量处理、建模器组合、命令行调用（`qgis_process`）的功能。
- `metadata.txt` 中设置 `hasProcessingProvider=yes`。

### 规范

- 算法保持轻量：定义参数、调用核心功能、写入输出、返回结果。
- 算法 ID 发布后保持稳定，仅在兼容性需要时添加别名。
- 推荐目录结构：

```
myplugin/
├── __init__.py
├── metadata.txt
├── myplugin.py
└── processing_provider/
    ├── __init__.py
    ├── provider.py
    └── example_algorithm.py
```

---

## 4. 图层右键菜单（Layer Context Menu）

### 描述

在图层面板中右键点击图层、或在属性表中右键点击要素时出现的上下文菜单。通过 `QgsMapLayerAction` 注册的操作会自动出现在这些位置。

### 注册方式

```python
from qgis.gui import QgsMapLayerAction
from qgis.core import Qgis

class MyLayerAction(QgsMapLayerAction):
    def __init__(self):
        super().__init__(
            "我的图层操作",
            None,  # parent
        )
        # 设置作用目标（可组合）
        # Qgis.MapLayerActionTarget.Layer        → 单个图层
        # Qgis.MapLayerActionTarget.MultipleLayers → 多选图层
        # Qgis.MapLayerActionTarget.Feature      → 单个要素
        # Qgis.MapLayerActionTarget.MultipleFeatures → 多选要素
        # Qgis.MapLayerActionTarget.AllActions   → 所有场景
        self.setTargets(Qgis.MapLayerActionTarget.Layer)

    def triggeredForLayerV2(self, layer, context):
        # 对图层执行操作
        pass

# 注册
action = MyLayerAction()
QgsMapLayerActionRegistry.instance().addAction(action)
```

### 卸载清理

```python
QgsMapLayerActionRegistry.instance().removeAction(action)
```

### 出现位置

注册后自动出现在：
- 图层面板右键菜单
- 属性表右键菜单
- 图层属性对话框中的操作选项卡

### 规范

- 优先使用新版 API（带 `V2` 后缀的信号和方法，带 `context` 参数），旧版 API 自 QGIS 3.40 起弃用。

---

## 5. 地图画布右键菜单 / 地图交互工具（Map Canvas Context）

### 描述

在地图画布上右键点击时出现的上下文菜单，或通过自定义地图工具（`QgsMapTool`）实现交互式操作。此类入口用于需要用户在地图上点击、选区、绘制等交互的场景。

### 方式一：地图工具（Map Tool）

```python
from qgis.gui import QgsMapTool

class MyMapTool(QgsMapTool):
    def __init__(self, canvas):
        super().__init__(canvas)
        self.setCursor(Qt.CrossCursor)

    def canvasPressEvent(self, event):
        point = self.toMapCoordinates(event.pos())
        # 处理点击事件
        pass

    def canvasMoveEvent(self, event):
        pass

    def canvasReleaseEvent(self, event):
        pass

def initGui(self):
    self.tool = MyMapTool(self.iface.mapCanvas())
    self.iface.addToolBarIcon(self.tool_action)

def unload(self):
    self.iface.removeToolBarIcon(self.tool_action)
```

### 方式二：地图画布信号

```python
def initGui(self):
    self.iface.mapCanvas().renderComplete.connect(self.on_render_complete)
    self.iface.mapCanvas().xyCoordinates.connect(self.on_cursor_move)

def unload(self):
    self.iface.mapCanvas().renderComplete.disconnect(self.on_render_complete)
    self.iface.mapCanvas().xyCoordinates.disconnect(self.on_cursor_move)
```

### 适用场景

- 地图选区、要素拾取、坐标采集。
- 地图上的绘制、标注、测量工具。
- 地图画布渲染后的叠加绘制（`renderComplete` 信号回调中使用 `QPainter`）。

### 规范

- 自定义 `QgsMapTool` 需要正确管理光标样式和事件状态。
- 信号连接必须在 `unload()` 中断开，防止悬空引用。

---

## 6. 浏览器面板右键菜单（Browser Panel Context Menu）

### 描述

浏览器面板（Browser Panel）位于 QGIS 左侧，用于浏览和管理数据源（文件、数据库连接、WMS/WFS 服务等）。通过 `QgsDataItemGuiProvider` 可在浏览器面板数据项的右键菜单中添加自定义操作。

### 注册方式

```python
from qgis.gui import QgsDataItemGuiProvider
from qgis.PyQt.QtWidgets import QAction, QMenu

class MyBrowserProvider(QgsDataItemGuiProvider):
    def name(self):
        return "我的浏览器提供器"  # 必须实现

    def populateContextMenu(self, item, menu, selectedItems, context):
        """在浏览器面板数据项的右键菜单中添加操作"""
        from qgis.core import QgsLayerItem

        if isinstance(item, QgsLayerItem):
            action = QAction("自定义导出", menu)
            action.triggered.connect(lambda: self._export(item, context))
            menu.addAction(action)

            # 支持批量操作
            if len(selectedItems) > 1:
                batch_action = QAction(
                    f"批量导出 ({len(selectedItems)} 个图层)", menu)
                batch_action.triggered.connect(
                    lambda: self._batch_export(selectedItems, context))
                menu.addAction(batch_action)

    def handleDoubleClick(self, item, context):
        """自定义双击行为，返回 True 阻止默认行为"""
        return False

# 注册
provider = MyBrowserProvider()
QgsApplication.dataItemGuiProviderRegistry().addProvider(provider)
```

### 卸载清理

```python
QgsApplication.dataItemGuiProviderRegistry().removeProvider(provider)
```

### 适用场景

- 数据源导入/导出、格式转换。
- 数据库连接管理。
- 数据项的批量操作（复制、移动、删除）。

### 规范

- `populateContextMenu()` 中创建的 `QAction` 和 `QMenu` **必须**以 `menu` 为父对象，避免内存泄漏。
- `handleDoubleClick()` 返回 `True` 会阻止默认的双击行为和其他 Provider 的处理。
- 自 QGIS 3.10 起还支持拖放（`acceptDrop()` + `handleDrop()`）、重命名（`rename()`）和删除（`deleteLayer()`）。

---

## 7. 停靠面板（Dock Widget）

### 描述

停靠面板是可自由拖拽、停靠到 QGIS 主窗口各边缘的面板。适用于需要持久显示、与用户操作并行的辅助界面。

### 注册方式

```python
from qgis.PyQt.QtWidgets import QDockWidget, Qt

def initGui(self):
    self.dock = QDockWidget("我的面板", self.iface.mainWindow())
    self.dock.setWidget(self.dock_content)  # 自定义 QWidget
    self.iface.addDockWidget(Qt.RightDockWidgetArea, self.dock)

def unload(self):
    self.iface.removeDockWidget(self.dock)
    self.dock.deleteLater()
```

### 适用场景

- 属性检查器、坐标显示面板。
- 图层列表的定制视图。
- 实时日志/输出面板。

### 规范

- `addDockWidget()` 的第一个参数指定初始停靠区域：`Qt.LeftDockWidgetArea`、`Qt.RightDockWidgetArea`、`Qt.TopDockWidgetArea`、`Qt.BottomDockWidgetArea`。
- 卸载时需调用 `removeDockWidget()` 和 `deleteLater()` 释放资源。

---

## 8. 图层面板嵌入式控件（Layer Tree Embedded Widget）

### 描述

在图层面板（图层树）中嵌入自定义 UI 控件，出现在图层名称下方，用于快速切换图层属性（如样式、可见性等）。

### 注册方式

```python
from qgis.gui import QgsLayerTreeEmbeddedWidgetProvider
from qgis.PyQt.QtWidgets import QComboBox

class MyStyleWidget(QComboBox):
    def __init__(self, layer):
        super().__init__()
        # 初始化下拉选项
        pass

class MyEmbeddedWidgetProvider(QgsLayerTreeEmbeddedWidgetProvider):
    def id(self):
        return "mystyle"

    def name(self):
        return "样式选择器"

    def createWidget(self, layer, widgetIndex):
        return MyStyleWidget(layer)

    def supportsLayer(self, layer):
        return True

provider = MyEmbeddedWidgetProvider()
QgsGui.layerTreeEmbeddedWidgetRegistry().addProvider(provider)
```

### 适用场景

- 图层样式快速切换。
- 图层渲染模式的快速切换。
- 图层特定属性的简易控件。

---

## 9. 选项对话框（Options Dialog）

### 描述

在 QGIS「设置 ► 选项」对话框中添加插件专属的配置选项卡。

### 注册方式

```python
from qgis.gui import QgsOptionsWidgetFactory, QgsOptionsPageWidget

class MyOptionsFactory(QgsOptionsWidgetFactory):
    def icon(self):
        return QIcon(":/plugins/myplugin/icon.png")

    def createWidget(self, parent):
        return MyOptionsPage(parent)

class MyOptionsPage(QgsOptionsPageWidget):
    def __init__(self, parent):
        super().__init__(parent)
        # 构建配置 UI
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

def initGui(self):
    self.options_factory = MyOptionsFactory()
    self.options_factory.setTitle(self.tr('我的插件'))
    self.iface.registerOptionsWidgetFactory(self.options_factory)

def unload(self):
    self.iface.unregisterOptionsWidgetFactory(self.options_factory)
```

### 适用场景

- 插件全局设置（默认参数、服务器地址、认证配置等）。
- 用户偏好设置。

---

## 10. 定位器过滤器（Locator Filter）

### 描述

QGIS 定位器栏（快捷键 Ctrl+K）中的自定义搜索过滤器。用户可通过关键词快速触发插件功能。

### 注册方式

```python
from qgis.gui import QgsLocatorFilter

class MyLocatorFilter(QgsLocatorFilter):
    def name(self):
        return "我的插件"

    def displayName(self):
        return self.tr("我的工具")

    def prefix(self):
        return "my"  # 用户输入 "my" 前缀后触发过滤

    def fetchResults(self, query, context, feedback):
        # 根据 query 生成匹配结果
        self.resultFetched.emit(
            QgsLocatorResult("操作名称", "结果数据"))

    def triggerResult(self, result):
        # 用户点击结果后的执行逻辑
        pass

def initGui(self):
    self.filter = MyLocatorFilter()
    self.iface.registerLocatorFilter(self.filter)

def unload(self):
    self.iface.deregisterLocatorFilter(self.filter)
```

### 适用场景

- 快速搜索并跳转到特定功能。
- 全局快捷命令入口。

---

## 组合使用规范

一个插件可同时注册多个入口位置。典型组合：

| 插件类型 | 推荐入口组合 |
|----------|-------------|
| 简单工具 | 工具栏 + 顶部菜单 |
| 数据处理 | 处理工具箱 + 顶部菜单 |
| 数据管理 | 浏览器面板右键 + 图层右键菜单 |
| 交互式地图工具 | 工具栏 + 地图工具（QgsMapTool） |
| 辅助面板 | 停靠面板 + 顶部菜单 + 选项对话框 |
| 复杂工具集 | 工具栏 + 自定义菜单组 + 处理工具箱 + 定位器过滤器 |

## 通用规则

1. 所有注册操作在 `initGui()` 中完成，所有清理操作在 `unload()` 中完成。
2. 注册和清理必须**成对**实现，防止内存泄漏和悬空引用。
3. `QAction` 和 `QMenu` 必须设置 `objectName()`。
4. 图标资源使用 Qt 资源文件（`.qrc`），前缀以 `/plugins/插件名/` 开头。
5. 卸载时按注册的逆序清理（先断信号，再移除 UI 元素，最后释放对象）。
