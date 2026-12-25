# QgsMapTool — 地图画布交互工具 API 参考

> 来源：QGIS Python API 3.44 — [QgsMapTool](https://qgis.org/pyqgis/3.44/gui/QgsMapTool.html)
> GitHub 源码：[src/gui/qgsmaptool.h](https://github.com/qgis/QGIS/blob/master/src/gui/qgsmaptool.h) — 类定义
> GitHub 源码：[src/gui/qgsmapmouseevent.h](https://github.com/qgis/QGIS/blob/master/src/gui/qgsmapmouseevent.h) — 鼠标事件

## 概述

所有地图工具的抽象基类。地图工具是用户在地图画布上进行交互操作的工具（平移、缩放、绘制、选区等）。

## 继承体系

```
QgsMapTool (基类, QObject)
├── QgsMapToolPan            — 地图平移
├── QgsMapToolZoom           — 地图缩放
├── QgsMapToolEmitPoint      — 点击发射点
├── QgsMapToolExtent         — 绘制矩形发射范围
├── QgsMapToolIdentify       — 要素识别
└── QgsMapToolEdit           — 编辑工具基类
    └── QgsMapToolAdvancedDigitizing — 高级数字化
        └── QgsMapToolCapture — 要素捕获基类
            └── QgsMapToolDigitizeFeature — 要素数字化
                └── QgsMapToolAddFeature — 添加要素
```

## Flag 标志

通过 `flags()` 虚方法返回，控制工具行为：

| 标志 | 值 | 说明 | 适用场景 |
|------|----|------|---------|
| `Transient` | 2 | 临时工具，完成后自动切回前一工具 | 缩放、拾取等短期操作 |
| `EditTool` | 4 | 编辑工具标记 | 几何编辑操作 |
| `AllowZoomRect` | 8 | 允许拖拽矩形进行缩放 | 选区工具 |
| `ShowContextMenu` | 16 | 右键显示自定义上下文菜单 | 需要右键操作的工具 |

```python
def flags(self):
    return QgsMapTool.Flag.Transient | QgsMapTool.Flag.ShowContextMenu
```

## 必须重写的虚方法

### 鼠标事件

| 方法 | 签名 | 说明 |
|------|------|------|
| `canvasPressEvent()` | `(e: QgsMapMouseEvent)` | 鼠标按下 |
| `canvasMoveEvent()` | `(e: QgsMapMouseEvent)` | 鼠标移动 |
| `canvasReleaseEvent()` | `(e: QgsMapMouseEvent)` | 鼠标释放 |
| `canvasDoubleClickEvent()` | `(e: QgsMapMouseEvent)` | 鼠标双击 |
| `wheelEvent()` | `(e: QWheelEvent)` | 鼠标滚轮 |
| `canvasToolTipEvent()` | `(e: QHelpEvent) → bool` | 工具提示（3.22+） |

### 键盘事件

| 方法 | 签名 | 说明 |
|------|------|------|
| `keyPressEvent()` | `(e: QKeyEvent)` | 键盘按下 |
| `keyReleaseEvent()` | `(e: QKeyEvent)` | 键盘释放 |

### 生命周期

| 方法 | 签名 | 说明 |
|------|------|------|
| `activate()` | `()` | 工具被激活时调用 |
| `deactivate()` | `()` | 工具被停用时调用 |
| `reactivate()` | `()` | 工具在已激活状态下再次激活（3.32+） |
| `clean()` | `()` | 清理成员变量 |

### 上下文菜单

| 方法 | 签名 | 说明 |
|------|------|------|
| `populateContextMenu()` | `(menu: QMenu)` | 填充右键菜单（3.14+） |
| `populateContextMenuWithEvent()` | `(menu, event) → bool` | 带鼠标事件的上下文菜单（3.18+） |

> **注意**：上下文菜单仅在 `flags()` 中包含 `ShowContextMenu` 时显示。

### 光标

| 方法 | 签名 | 说明 |
|------|------|------|
| `setCursor()` | `(cursor: QCursor \| Qt.CursorShape)` | 设置自定义光标 |

### 手势

| 方法 | 签名 | 说明 |
|------|------|------|
| `gestureEvent()` | `(e: QGestureEvent) → bool` | 触摸手势事件 |

## 信号

| 信号 | 说明 |
|------|------|
| `activated` | 工具被激活 |
| `deactivated` | 工具被停用 |
| `reactivated` | 工具重复激活（3.32+） |
| `messageEmitted(message, level)` | 向用户显示消息 |
| `messageDiscarded` | 清除先前的消息 |

## 关联 UI 元素

```python
tool.setAction(action)       # 关联 QAction
tool.setButton(button)       # 关联 QAbstractButton
```

## 坐标转换方法

| 方法 | 说明 |
|------|------|
| `toMapCoordinates(point: QPoint) → QgsPointXY` | 屏幕坐标 → 地图坐标 |
| `toCanvasCoordinates(point: QgsPointXY) → QPoint` | 地图坐标 → 屏幕坐标 |
| `toLayerCoordinates(layer, point)` | 地图坐标 → 图层坐标 |
| `toLayerCoordinatesV2(layer, point)` | 地图坐标 → 图层坐标（QgsPoint 版本） |

## QgsMapMouseEvent 常用属性

`e.point()` — 鼠标在地图坐标中的位置
`e.pixelPoint()` — 鼠标在屏幕像素中的位置
`e.button()` — 触发的鼠标按钮
`e.modifiers()` — 修饰键（Shift/Ctrl/Alt）
`e.isLeftButton()` / `e.isRightButton()` / `e.isMiddleButton()`

## 搜索半径

```python
QgsMapTool.searchRadiusMM()            # 搜索半径（毫米）
QgsMapTool.searchRadiusMU(canvas)       # 搜索半径（地图单位）
```

## 简单示例：点击拾取工具

```python
from qgis.gui import QgsMapTool, QgsMapMouseEvent

class PointPickTool(QgsMapTool):
    def __init__(self, canvas, callback):
        super().__init__(canvas)
        self.callback = callback

    def canvasPressEvent(self, e: QgsMapMouseEvent):
        if e.button() == Qt.LeftButton:
            point = self.toMapCoordinates(e.pos())
            self.callback(point)

    def flags(self):
        return QgsMapTool.Flag.Transient
```

## 简单示例：带右键菜单的工具

```python
class ContextMenuTool(QgsMapTool):
    def __init__(self, canvas):
        super().__init__(canvas)

    def canvasPressEvent(self, e):
        pass  # 左键操作

    def populateContextMenu(self, menu):
        action = menu.addAction("My Custom Action")
        action.triggered.connect(self.onCustomAction)

    def onCustomAction(self):
        iface.messageBar().pushInfo("Info", "Action triggered")

    def flags(self):
        return QgsMapTool.Flag.ShowContextMenu
```
