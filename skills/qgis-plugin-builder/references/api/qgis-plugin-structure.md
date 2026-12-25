# QGIS Python 插件结构与生命周期

> 来源：QGIS 官方文档 [16.1. Structuring Python Plugins](https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/plugins/plugins.html)（PyQGIS Cookbook 3.44）
> GitHub 源码参考：[QGIS 仓库 python/plugins/](https://github.com/qgis/QGIS/tree/master/python/plugins) — 官方插件示例
> 环境管理参考：`references/qgis-environment-management.md` — 插件路径配置、版本检查、环境变量

## 插件目录结构

| 文件 | 说明 | 必需 |
|------|------|------|
| `metadata.txt` | 插件元数据：名称、版本、描述、作者等 | **必需** |
| `__init__.py` | 插件入口，必须包含 `classFactory(iface)` | **必需** |
| `mainPlugin.py` | 插件核心代码（可自定义文件名） | **核心** |
| `form.ui` | Qt Designer 创建的 GUI 界面 | 带 GUI 的插件 |
| `form.py` | 编译后的 UI（`pyuic5` 生成） | 带 GUI 的插件 |
| `resources.qrc` | Qt 资源文件（图标等） | 可选 |
| `resources.py` | 编译后的资源文件（`pyrcc5` 生成） | 可选 |
| `LICENSE` | 许可证文件 | 上传官方仓库时**必需** |
| `i18n/` | 翻译文件目录 | 国际化时 |
| `test/` | 测试目录 | 推荐 |

## metadata.txt 完整字段

```ini
[general]
name=MyPlugin
qgisMinimumVersion=3.0
description=Plugin description (no HTML)
about=Detailed description (no HTML)
version=1.0
author=Author Name
email=author@example.com

# 必需 - 源码仓库地址
repository=https://github.com/user/myplugin

# 可选字段
category=Vector          ; Vector | Raster | Database | Mesh | Web
homepage=https://example.com
tracker=https://github.com/user/myplugin/issues
icon=icon.png
tags=vector,buffer,analysis

# 提供处理算法
hasProcessingProvider=yes

# 版本约束
qgisMaximumVersion=3.99

# 标志
experimental=False
deprecated=False

# 插件依赖（PIP 格式）
plugin_dependencies=OtherPlugin==1.12,YetAnotherPlugin
```

**category 与菜单的对应关系**：

| category 值 | 对应菜单 | API 方法 |
|-------------|---------|---------|
| `Vector` | 矢量菜单 | `iface.addPluginToVectorMenu()` |
| `Raster` | 栅格菜单 | `iface.addPluginToRasterMenu()` |
| `Database` | 数据库菜单 | `iface.addPluginToDatabaseMenu()` |
| `Mesh` | Mesh 菜单 | `addPluginToMeshMenu()` |
| `Web` | Web 菜单 | `iface.addPluginToWebMenu()` |
| 未设置 | 插件菜单（Plugins） | `iface.addPluginToMenu()` |

## __init__.py 模板

```python
def classFactory(iface):
    from .mainPlugin import MyPlugin
    return MyPlugin(iface)
```

## 主插件类（必须实现的方法）

```python
from qgis.PyQt.QtWidgets import QAction
from qgis.PyQt.QtGui import QIcon

class MyPlugin:
    def __init__(self, iface):
        self.iface = iface

    def initGui(self):
        """插件加载时调用 — 注册所有 UI 元素"""
        # 创建 action
        self.action = QAction(
            QIcon(":/plugins/myplugin/icon.png"),
            "My Tool",
            self.iface.mainWindow()
        )
        self.action.setObjectName("myPluginAction")
        self.action.triggered.connect(self.run)

        # 注册到工具栏
        self.iface.addToolBarIcon(self.action)

        # 注册到菜单（根据 category 选择对应方法）
        self.iface.addPluginToMenu("&My Plugin", self.action)

    def unload(self):
        """插件卸载时调用 — 清理所有注册的 UI 元素"""
        self.iface.removePluginMenu("&My Plugin", self.action)
        self.iface.removeToolBarIcon(self.action)

        # 断开所有信号连接
        # self.iface.mapCanvas().renderComplete.disconnect(self.my_handler)

    def run(self):
        """工具执行逻辑"""
        pass
```

### QgisInterface 菜单注册方法

| 方法 | 目标菜单 |
|------|---------|
| `iface.addPluginToMenu(menu, action)` | 插件菜单（Plugins） |
| `iface.addPluginToVectorMenu(menu, action)` | 矢量菜单 |
| `iface.addPluginToRasterMenu(menu, action)` | 栅格菜单 |
| `iface.addPluginToDatabaseMenu(menu, action)` | 数据库菜单 |
| `iface.addPluginToWebMenu(menu, action)` | Web 菜单 |

对应的移除方法：将 `add` 替换为 `remove`。

### 自定义顶级菜单组

```python
def initGui(self):
    self.menu = QMenu(self.iface.mainWindow())
    self.menu.setObjectName("myCustomMenu")
    self.menu.setTitle("MyMenu")

    self.action = QAction(QIcon(":/plugins/myplugin/icon.png"),
                          "My Tool", self.iface.mainWindow())
    self.action.setObjectName("myAction")
    self.action.triggered.connect(self.run)
    self.menu.addAction(self.action)

    menuBar = self.iface.mainWindow().menuBar()
    menuBar.insertMenu(
        self.iface.firstRightStandardMenu().menuAction(),
        self.menu
    )

def unload(self):
    self.menu.deleteLater()
```

### 帮助菜单入口

```python
def initGui(self):
    self.help_action = QAction(
        QIcon(":/plugins/myplugin/icon.png"),
        self.tr("My Plugin Help..."),
        self.iface.mainWindow()
    )
    self.iface.pluginHelpMenu().addAction(self.help_action)
    self.help_action.triggered.connect(self.show_help)

def unload(self):
    self.iface.pluginHelpMenu().removeAction(self.help_action)
    del self.help_action
```

## 资源文件编译

```bash
# 编译 .qrc 为 .py
pyrcc5 -o resources.py resources.qrc
```

`.qrc` 文件示例：
```xml
<RCC>
  <qresource prefix="/plugins/myplugin">
    <file>icon.png</file>
  </qresource>
</RCC>
```

## 插件访问与调试

```python
# 通过 Python 控制台访问已安装的插件
my_plugin = qgis.utils.plugins['My Plugin Name']
```

## 插件 CI/CD 工具

- [qgis-plugin-ci](https://opengisch.github.io/qgis-plugin-ci/)：命令行工具，支持自动打包、发布、翻译管理，可与 GitHub Actions / GitLab CI 集成

## 模板资源

- [Minimal Plugin Template](https://github.com/wonder-sk/qgis-minimal-plugin)：极简插件骨架
- [Plugin Builder 3](https://plugins.qgis.org/plugins/pluginbuilder3/)：功能完整的插件生成器（含测试和本地化）
