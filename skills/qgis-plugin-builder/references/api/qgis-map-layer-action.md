# QgsMapLayerAction — 图层右键菜单操作 API 参考

> 来源：QGIS Python API 3.44 — [QgsMapLayerAction](https://qgis.org/pyqgis/3.44/gui/QgsMapLayerAction.html)
> GitHub 源码：[src/gui/qgsmaplayeraction.h](https://github.com/qgis/QGIS/blob/master/src/gui/qgsmaplayeraction.h) — 类定义

## 概述

用于在图层面板、属性表、图层属性对话框中添加上下文操作的类。

## Target 枚举（Qgis.MapLayerActionTarget）

定义操作在哪些位置可见和可触发：

| 枚举值 | 说明 | 触发方式 |
|--------|------|---------|
| `SingleLayer` | 单图层上触发 | 右键单个图层 |
| `MultipleLayers` | 多图层上触发 | 右键多个选中图层 |
| `AllLayers` | 所有图层 | 不限数量 |
| `ActiveLayer` | 活动图层上触发 | 右键当前活动图层 |
| `Feature` | 单个要素上触发 | 右键属性表中单个要素或画布识别 |
| `Features` | 多个要素上触发 | 右键属性表中多个选中要素 |

## 构造方式

### 方式一：通用图层操作

```python
action = QgsMapLayerAction(
    name="My Action",           # 操作名称
    parent=self.iface.mainWindow(),
    targets=Qgis.MapLayerActionTarget.SingleLayer,  # 作用目标
    icon=QIcon(":/icons/myicon.png")
)
```

### 方式二：特定图层类型操作

```python
action = QgsMapLayerAction(
    name="My Vector Action",
    parent=self.iface.mainWindow(),
    layerType=Qgis.LayerType.Vector,  # 仅矢量图层
    targets=Qgis.MapLayerActionTarget.SingleLayer | Qgis.MapLayerActionTarget.Feature
)
```

## 两种使用方式

### 方式一：连接信号（推荐简单操作）

```python
class MyPlugin:
    def initGui(self):
        self.action = QgsMapLayerAction(
            "Export Attributes", self.iface.mainWindow(),
            Qgis.MapLayerActionTarget.SingleLayer
        )
        # 3.30+ 使用 V2 信号
        self.action.triggeredForLayerV2.connect(self.onLayerTriggered)
        self.action.triggeredForFeatureV2.connect(self.onFeatureTriggered)

        # 注册到 QGIS
        QgsMapLayerActionRegistry.instance().addAction(self.action)

    def onLayerTriggered(self, layer, context):
        iface.messageBar().pushInfo("Info", f"Triggered on: {layer.name()}")

    def onFeatureTriggered(self, layer, feature, context):
        iface.messageBar().pushInfo("Info", f"Feature: {feature.id()}")

    def unload(self):
        QgsMapLayerActionRegistry.instance().removeAction(self.action)
```

### 方式二：子类化重写虚方法（推荐复杂操作）

```python
class MyLayerAction(QgsMapLayerAction):
    def triggerForLayer(self, layer, context):
        # 对整个图层执行操作
        pass

    def triggerForFeature(self, layer, feature, context):
        # 对单个要素执行操作
        pass

    def triggerForFeatures(self, layer, featureList, context):
        # 对多个要素执行操作
        pass

    def canRunUsingLayer(self, layer, context):
        # 检查是否可以在此图层上运行
        return isinstance(layer, QgsVectorLayer)
```

## V2 信号（3.30+，推荐使用）

| 信号 | 参数 | 说明 |
|------|------|------|
| `triggeredForLayerV2` | `(layer, context)` | 对整个图层触发 |
| `triggeredForFeatureV2` | `(layer, feature, context)` | 对单个要素触发 |
| `triggeredForFeaturesV2` | `(layer, featureList, context)` | 对多个要素触发 |

> 旧版信号（`triggeredForLayer` 等，无 `context` 参数）已弃用。

## V2 虚方法（3.30+，推荐使用）

| 方法 | 签名 | 说明 |
|------|------|------|
| `triggerForLayer()` | `(layer, context)` | 对图层执行操作 |
| `triggerForFeature()` | `(layer, feature, context)` | 对单个要素执行操作 |
| `triggerForFeatures()` | `(layer, featureList, context)` | 对多个要素执行操作 |
| `canRunUsingLayer()` | `(layer, context) → bool` | 检查是否可运行 |

## 注册与清理

```python
# 注册
QgsMapLayerActionRegistry.instance().addAction(action)

# 清理
QgsMapLayerActionRegistry.instance().removeAction(action)
```

## Flag 标志（Qgis.MapLayerActionFlag）

| 属性 | 说明 |
|------|------|
| `isEnabledOnlyWhenEditable` | 仅在图层可编辑时启用 |

```python
action = QgsMapLayerAction(
    name="Delete Selected", parent=self.iface.mainWindow(),
    targets=Qgis.MapLayerActionTarget.AllLayers,
    flags=Qgis.MapLayerActionFlag.IsEnabledOnlyWhenEditable
)
```

## 操作出现的位置

| 位置 | 触发条件 |
|------|---------|
| 图层面板右键菜单 | 右键点击图层树中的图层 |
| 属性表右键菜单 | 右键点击属性表中的行 |
| 图层属性对话框 | 取决于实现方式 |
| 识别结果 | 识别工具选中要素后的右键菜单 |

## QgsMapLayerActionContext

V2 方法中的 `context` 参数提供了操作执行的上下文信息（自 3.30 起），包括：
- 操作来源（图层面板/属性表/识别结果）
- 当前选中的要素
- 其他上下文信息
