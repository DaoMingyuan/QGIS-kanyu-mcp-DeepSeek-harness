# QgsDataItemGuiProvider — 浏览器面板 API 参考

> 来源：QGIS Python API 3.44 — [QgsDataItemGuiProvider](https://qgis.org/pyqgis/3.44/gui/QgsDataItemGuiProvider.html)
> GitHub 源码：[src/gui/qgsdataitemguiprovider.h](https://github.com/qgis/QGIS/blob/master/src/gui/qgsdataitemguiprovider.h) — 类定义

## 概述

用于向 QGIS 浏览器面板（Browser Panel）添加右键菜单操作、拖放处理和其他交互行为的抽象基类。自 QGIS 3.6 起可用。

## 注册方式

```python
from qgis.gui import QgsDataItemGuiProvider
from qgis.core import QgsApplication

class MyBrowserProvider(QgsDataItemGuiProvider):
    def name(self) -> str:
        return "my_browser_provider"

    def populateContextMenu(self, item, menu, selectedItems, context):
        # 检查是否是我们的目标数据项
        if self._isMyItemType(item):
            action = menu.addAction("My Custom Action")
            action.triggered.connect(lambda: self._doSomething(item))
            menu.addSeparator()

    def _isMyItemType(self, item):
        # 检查数据项类型
        return hasattr(item, 'path') and item.path().endswith('.geojson')

    def _doSomething(self, item):
        QgsDataItemGuiProvider.notify(
            "My Plugin", "Operation completed",
            context, Qgis.MessageLevel.Success
        )

# 注册
provider = MyBrowserProvider()
QgsApplication.dataItemGuiProviderRegistry().addProvider(provider)

# 卸载
QgsApplication.dataItemGuiProviderRegistry().removeProvider(provider)
```

## 必须实现的抽象方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `name()` | `→ str` | 返回提供者唯一名称 |

## 虚方法

### 核心交互

| 方法 | 签名 | 说明 | 版本 |
|------|------|------|------|
| `populateContextMenu()` | `(item, menu, selectedItems, context)` | **填充右键菜单** — 最常用 | 3.6 |
| `handleDoubleClick()` | `(item, context) → bool` | 处理双击，返回 True 阻止默认行为 | 3.6 |
| `precedenceWhenPopulatingMenus()` | `→ int` | 菜单填充优先级（值大=后调用） | 3.22 |

### 拖放操作

| 方法 | 签名 | 说明 | 版本 |
|------|------|------|------|
| `acceptDrop()` | `(item, context) → bool` | 是否接受拖放 | 3.10 |
| `handleDrop()` | `(item, context, data, action) → bool` | 处理拖放 | 3.10 |

### 数据项操作

| 方法 | 签名 | 说明 | 版本 |
|------|------|------|------|
| `deleteLayer()` | `(item, context) → bool` | 删除图层 | 3.10 |
| `rename()` | `(item, name, context) → bool` | 重命名数据项 | 3.10 |
| `createParamWidget()` | `(item, context) → QWidget` | 创建属性页参数控件 | 3.10 |

## populateContextMenu 详细说明

```python
def populateContextMenu(self, item, menu, selectedItems, context):
    """
    参数:
      item: QgsDataItem - 右键点击的数据项
      menu: QMenu - 将要显示的右键菜单
      selectedItems: list[QgsDataItem] - 浏览器中所有选中的项
      context: QgsDataItemGuiContext - 上下文（含消息栏等）
    """
```

- `selectedItems` 包含所有选中项，可创建批量操作
- 必须为新创建的 QAction/QMenu 设置父对象为 `menu`，避免内存泄漏
- 为所有注册的 `QgsDataItemGuiProvider` 逐一调用，子类需自行判断适用性

## notify 静态方法

```python
QgsDataItemGuiProvider.notify(
    title="标题",
    message="消息内容",
    context=context,                        # QgsDataItemGuiContext
    level=Qgis.MessageLevel.Info,            # 消息级别
    duration=-1,                             # 超时秒数（-1=默认, 0=手动关闭）
    parent=None                               # 父窗口
)
```

## 浏览器面板右键菜单操作出现的位置

| 位置 | 触发条件 |
|------|---------|
| 浏览器面板数据树 | 右键点击任何数据项（文件、数据库连接、图层等） |
| 浏览器面板空白区域 | 右键点击空白处 |

## 典型应用场景

- 数据源导入/导出（如 GeoJSON → PostGIS）
- 数据库连接管理
- 批量重命名/移动文件
- 自定义数据项的属性检查
- 数据格式转换快捷操作

## 注意事项

- 插件卸载时必须调用 `removeProvider()` 清理
- `populateContextMenu` 应尽量轻量，避免阻塞菜单显示
- 使用 `precedenceWhenPopulatingMenus()` 控制菜单项的插入位置
