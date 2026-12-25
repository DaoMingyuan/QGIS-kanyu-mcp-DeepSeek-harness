# QgsFeatureSink (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgsfeaturesink.h`

## 类用途

`QgsFeatureSink` 是一个**抽象接口类**，定义了通过 `addFeature()` / `addFeatures()` 方法接受要素的对象接口。它是 QGIS 中所有要素写入目标的统一抽象，包括 `QgsVectorLayer`、`QgsVectorFileWriter`、`QgsVectorLayerExporter`、`QgsProcessingFeatureSink`、`QgsFeatureStore`、`QgsProxyFeatureSink`、`QgsRemappingProxyFeatureSink`、`QgsSpatialIndex` 等。自 QGIS 3.0 引入。

## 继承链

```
(抽象接口 — 无父类)
QgsFeatureSink  (abstract)
  ├── QgsVectorLayer
  ├── QgsVectorFileWriter
  ├── QgsVectorLayerExporter
  ├── QgsProcessingFeatureSink
  ├── QgsFeatureStore
  ├── QgsProxyFeatureSink
  ├── QgsRemappingProxyFeatureSink
  ├── QgsSpatialIndex
  ├── QgsVectorDataProviderFeaturePool
  ├── QgsVectorLayerFeaturePool
  └── QgsVectorDataProvider
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsfeaturesink.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsfeaturesink.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsFeatureSink.html

## 关键枚举

### `Flag`
控制要素添加到 sink 的方式：

```cpp
enum Flag {
    FastInsert      = 1 << 1,   // 使用更快插入，代价是不更新传入要素
    RollBackOnErrors = 1 << 2   // 单次添加失败时回滚整个事务
};
```

| Flag | 说明 |
|------|------|
| `FastInsert` | 使用更快插入，代价是不更新传入要素以反映 provider 所做的更改。包括跳过传入 feature ID 的更新以匹配数据 provider 中的实际 feature ID。各 sink 子类可自行决定是否遵守此标志 |
| `RollBackOnErrors` | 如果单次添加要素操作失败，回滚整个事务。各 sink 子类可自行决定是否遵守此标志 |

### `SinkFlag`
可设置在 sink 上的标志（自 QGIS 3.4）：

```cpp
enum SinkFlag {
    RegeneratePrimaryKey = 1 << 1   // 主键字段无法保证唯一，sink 应忽略它
};
```

| Flag | 说明 |
|------|------|
| `RegeneratePrimaryKey` | 指示主键字段无法保证唯一，sink 应尽可能忽略它。例如对 geopackage 文件，若 "fid" 字段可能包含重复值，`QgsVectorFileWriter` 或 `QgsVectorLayerExporter` 将优先重新生成 fid 而非重用 addFeature 调用中提供的 fid |

### 类型别名
```cpp
typedef QFlags<Flag> Flags;
typedef QFlags<SinkFlag> SinkFlags;
```

## 重要公共方法（完整 C++ 签名）

### 构造/析构

```cpp
virtual ~QgsFeatureSink() = default;
```

### 要素添加方法

```cpp
virtual bool addFeature(QgsFeature &feature,
                        QgsFeatureSink::Flags flags = QgsFeatureSink::Flags());
```
添加单个要素到 sink。要素添加行为由指定的 `flags` 控制。成功返回 `true`，失败返回 `false`。

```cpp
virtual bool addFeatures(QgsFeatureList &features,
                         QgsFeatureSink::Flags flags = QgsFeatureSink::Flags()) = 0;
```
添加要素列表到 sink（**纯虚函数**，子类必须实现）。成功返回 `true`，失败返回 `false`。

```cpp
virtual bool addFeatures(QgsFeatureIterator &iterator,
                         QgsFeatureSink::Flags flags = QgsFeatureSink::Flags());
```
添加指定迭代器中的所有要素到 sink。如果所有要素成功添加返回 `true`，否则返回 `false`。

### 缓冲与错误

```cpp
virtual bool flushBuffer();
```
刷新 sink 中可能存在的任何内部缓冲区，导致缓冲的要素被添加到 sink 的目标。如果任何缓冲要素无法添加返回 `false`。

```cpp
virtual QString lastError() const;
```
返回 sink 遇到的最近错误（例如 `addFeatures()` 返回 `false` 时）。自 QGIS 3.16。

## 方法实现说明

| 方法 | 类型 | 默认实现 |
|------|------|----------|
| `addFeature()` | virtual | 默认调用 `addFeatures()` 处理单个要素 |
| `addFeatures(QgsFeatureList&)` | **pure virtual** | 子类必须实现 |
| `addFeatures(QgsFeatureIterator&)` | virtual | 默认遍历迭代器调用 `addFeatures()` |
| `flushBuffer()` | virtual | 默认返回 `true`（无操作） |
| `lastError()` | virtual | 默认返回空字符串 |

## C++ 代码示例

### 示例 1：使用 QgsFeatureSink 写入要素

```cpp
#include <qgsfeaturesink.h>
#include <qgsvectorlayer.h>
#include <qgsfeature.h>

QgsVectorLayer *layer = /* 获取有效矢量图层 */;

// QgsVectorLayer 实现了 QgsFeatureSink 接口
QgsFeatureSink *sink = layer;

// 准备要素
QgsFeature feat(layer->fields());
feat.setGeometry(QgsGeometry::fromPointXY(QgsPointXY(10, 20)));
feat.setAttribute("name", "test point");

// 添加单个要素（使用 FastInsert 提升性能）
if (!sink->addFeature(feat, QgsFeatureSink::FastInsert)) {
    qWarning() << "Failed to add feature:" << sink->lastError();
}

// 批量添加
QgsFeatureList features;
for (int i = 0; i < 100; ++i) {
    QgsFeature f(layer->fields());
    f.setGeometry(QgsGeometry::fromPointXY(QgsPointXY(i, i)));
    f.setAttribute("name", QString("point_%1").arg(i));
    features << f;
}

if (!sink->addFeatures(features, QgsFeatureSink::FastInsert)) {
    qWarning() << "Failed to add features:" << sink->lastError();
}
```

### 示例 2：自定义 sink 实现

```cpp
class MyFeatureSink : public QgsFeatureSink
{
public:
    bool addFeatures(QgsFeatureList &features,
                     QgsFeatureSink::Flags flags = QgsFeatureSink::Flags()) override
    {
        for (QgsFeature &feat : features) {
            // 处理每个要素
            mFeatures << feat;
            if (feat.id() == FID_NULL) {
                if (flags & QgsFeatureSink::RollBackOnErrors) {
                    return false;
                }
            }
        }
        return true;
    }

    QString lastError() const override
    {
        return mLastError;
    }

private:
    QgsFeatureList mFeatures;
    QString mLastError;
};

// 使用自定义 sink
MyFeatureSink mySink;
QgsFeature feat;
mySink.addFeature(feat);
```

## 交叉引用

- `QgsVectorLayer` — 实现该接口的矢量图层
- `QgsVectorFileWriter` — 文件写入器实现
- `QgsVectorLayerExporter` — 图层导出器实现
- `QgsProcessingFeatureSink` — Processing 框架的 sink 实现
- `QgsFeatureStore` — 要素存储实现
- `QgsProxyFeatureSink` — 代理 sink
- `QgsRemappingProxyFeatureSink` — 重映射代理 sink
- `QgsFeature` — 要素
- `QgsFeatureIterator` — 要素迭代器
- `QgsProcessingAlgorithm` — 通过 `parameterAsSink()` 创建 sink

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。`QgsFeatureSink` 是要素写入的统一抽象，使用 `FastInsert` 标志可显著提升批量写入性能（但会跳过 feature ID 更新），`RollBackOnErrors` 标志用于保证事务原子性。

