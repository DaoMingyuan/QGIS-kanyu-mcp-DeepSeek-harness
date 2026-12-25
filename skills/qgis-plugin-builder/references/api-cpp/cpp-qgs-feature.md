# QgsFeature (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgsfeature.h`

## 类用途

`QgsFeature` 封装了一个单独的要素，包含其唯一 ID、几何图形（`QgsGeometry`）和字段/值属性列表（`QgsAttributes`）。它是 QGIS 矢量数据的基本单元，使用隐式共享机制（拷贝开销很小），可存储在 `QVariant` 中。该类不显式继承任何基类，但关联 `QgsFields`、`QgsGeometry`、`QgsAttributes`、`QgsSymbol` 等类型。

## 继承链

```
(无父类 — 独立类)
QgsFeature
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsfeature.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsfeature.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsFeature.html

## 关键类型

| 类型 | 说明 |
|------|------|
| `QgsFeatureId` | 要素 ID 类型（来自 `qgsfeatureid.h`） |
| `FID_NULL` | 空 ID 常量 |
| `QgsAttributes` | 属性值列表 |
| `QgsFields` | 字段映射 |
| `QgsGeometry` | 几何图形 |
| `QgsFeatureList` | `QList<QgsFeature>` |

## 属性（Properties）

| 属性名 | 类型 | 读写权限 |
|--------|------|----------|
| `id` | `QgsFeatureId` | readwrite |
| `attributes` | `QgsAttributes` | readwrite |
| `fields` | `QgsFields` | readwrite |
| `geometry` | `QgsGeometry` | readwrite |

## 重要公共方法（完整 C++ 签名）

### 构造与析构

```cpp
QgsFeature(QgsFeatureId id = FID_NULL);
QgsFeature(const QgsFields &fields, QgsFeatureId id = FID_NULL);
QgsFeature(const QgsFeature &rhs);
virtual ~QgsFeature();
```

### ID 相关方法

```cpp
QgsFeatureId id() const;
void setId(QgsFeatureId id);
```

> **警告**: 当要素被添加到矢量图层或数据提供者时，要素 ID 会自动更改。不建议手动指定 ID。

### 属性相关方法

```cpp
QgsAttributes attributes() const;
void setAttributes(const QgsAttributes &attrs);

QVariant attribute(const QString &name) const;
QVariant attribute(int fieldIdx) const;

bool setAttribute(const QString &name, const QVariant &value);
bool setAttribute(int field, const QVariant &attr);

int attributeCount() const;
QVariantMap attributeMap() const;

void initAttributes(int fieldCount);
void padAttributes(int count);
void resizeAttributes(int fieldCount);

bool deleteAttribute(const QString &name);
void deleteAttribute(int field);

int fieldNameIndex(const QString &fieldName) const;
bool isUnsetValue(int fieldIdx) const;
```

### 字段相关方法

```cpp
QgsFields fields() const;
void setFields(const QgsFields &fields, bool initAttributes = false);
```

> **注意**: `setFields()` 必须在使用按名称访问属性的方法（如 `attribute(name)`, `setAttribute(name, value)`）之前调用。

### 几何图形相关方法

```cpp
QgsGeometry geometry() const;
void setGeometry(const QgsGeometry &geometry);
void setGeometry(std::unique_ptr<QgsAbstractGeometry> geometry);
bool hasGeometry() const;
void clearGeometry();
```

### 有效性相关方法

```cpp
bool isValid() const;
void setValid(bool validity);
```

### 符号相关方法

```cpp
const QgsSymbol *embeddedSymbol() const;
void setEmbeddedSymbol(QgsSymbol *symbol);
```

### 内存使用

```cpp
int approximateMemoryUsage() const;
```

### 运算符重载

```cpp
QgsFeature &operator=(const QgsFeature &rhs);
bool operator==(const QgsFeature &other) const;
bool operator!=(const QgsFeature &other) const;
operator QVariant() const;  // inline
```

## C++ 代码示例

### 示例 1：创建并填充要素

```cpp
#include <qgsfeature.h>
#include <qgsfields.h>
#include <qgsfield.h>
#include <qgsgeometry.h>
#include <qgspointxy.h>

// 准备字段
QgsFields fields;
fields.append(QgsField("id", QVariant::Int));
fields.append(QgsField("name", QVariant::String));
fields.append(QgsField("area", QVariant::Double));

// 创建要素
QgsFeature feat(fields, FID_NULL);

// 设置属性
feat.setAttribute("id", 1);
feat.setAttribute("name", "building");
feat.setAttribute("area", 125.5);

// 设置几何
feat.setGeometry(QgsGeometry::fromPointXY(QgsPointXY(10.5, 20.3)));

// 访问属性
qDebug() << "ID:" << feat.id();
qDebug() << "Name:" << feat.attribute("name").toString();
qDebug() << "Has geometry:" << feat.hasGeometry();
qDebug() << "WKT:" << feat.geometry().asWkt();
```

### 示例 2：从图层迭代要素

```cpp
QgsVectorLayer *layer = /* ... */;
QgsFeatureIterator it = layer->getFeatures();
QgsFeature feat;
while (it.nextFeature(feat)) {
    // 处理每个要素
    qDebug() << "Feature" << feat.id()
             << "attributes:" << feat.attributes();
}
```

## 关键设计说明

1. **隐式共享**: `QgsFeature` 对象使用隐式共享机制，拷贝操作开销很小。
2. **自动有效性设置**: 调用 `setAttribute()`, `setAttributes()`, `setGeometry()` 方法会自动将要素标记为有效。
3. **字段关联要求**: 使用按名称访问属性的方法前，必须先调用 `setFields()` 关联字段映射。
4. **Python 迭代支持**: 在 Python 中可以直接迭代要素来获取其属性值。

## 交叉引用

- `QgsGeometry` — 几何图形
- `QgsFields` — 字段集合
- `QgsAttributes` — 属性值列表
- `QgsVectorLayer` — 拥有要素的图层
- `QgsFeatureIterator` — 要素迭代器
- `QgsFeatureSink` — 写入要素的接口
- `QgsSymbol` — 嵌入式符号
- `QgsAbstractGeometry` — 底层抽象几何

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。`QgsFeature` 是矢量数据的原子单元，隐式共享使其在值传递时高效。

