# QgsFeature

> **库**: qgis.core (core library)
> **头文件**: `#include <qgsfeature.h>`
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub 源码**: https://github.com/qgis/QGIS/blob/final-3_34_0/src/core/qgsfeature.h
> **API 文档**: https://api.qgis.org/api/3.34/classQgsFeature.html

## 1. 类用途与描述

`QgsFeature` 类封装了单个要素,包括其唯一 ID、几何图形和字段/值属性列表。

> **重要**: `QgsFeature` 对象是**隐式共享**(implicitly shared)的,复制成本低。采用写时复制语义,通过 `QExplicitlySharedDataPointer<QgsFeaturePrivate> d` 实现。

`QgsFeature` 是 QGIS 矢量数据模型的核心,每个要素都包含:
- 唯一标识符 (`QgsFeatureId`)
- 属性值列表 (`QgsAttributes`)
- 关联的字段定义 (`QgsFields`)
- 可选的几何图形 (`QgsGeometry`)
- 可选的嵌入符号 (`QgsSymbol`)

## 2. 继承链

```
QgsFeature  (Q_GADGET, 无基类继承)
```

- 使用 `Q_GADGET` 宏(而非 `Q_OBJECT`),支持 `Q_PROPERTY` 但不引入信号/槽机制
- 标记为 `CORE_EXPORT`(核心库导出)
- 通过 `Q_DECLARE_METATYPE(QgsFeature)` 可存储在 QVariant 中

### 内部类型

**QgsFeatureId** 是一个类型定义(typedef),定义在 `qgsfeatureid.h` 中,**不是** QgsFeature 的内部类。

**特殊常量**:
- `FID_NULL` — 表示空/未设置的要素 ID

## 3. 关键枚举

`QgsFeature` 类本身**没有定义公共枚举**。

## 4. 属性 (Q_PROPERTY)

| 属性名 | 类型 | 可读 | 可写 |
|--------|------|------|------|
| `attributes` | `QgsAttributes` | 是 | 是 |
| `fields` | `QgsFields` | 是 | 是 |
| `geometry` | `QgsGeometry` | 是 | 是 |
| `id` | `QgsFeatureId` | 是 | 是 |

## 5. 构造函数

| 构造函数 | 签名 | 描述 |
|----------|------|------|
| [1/3] 默认 | `QgsFeature(QgsFeatureId id = FID_NULL)` | 构造要素,可指定 ID |
| [2/3] 带字段 | `QgsFeature(const QgsFields &fields, QgsFeatureId id = FID_NULL)` | 关联字段映射和 ID |
| [3/3] 拷贝 | `QgsFeature(const QgsFeature &rhs)` | 拷贝构造(隐式共享) |
| 析构 | `virtual ~QgsFeature()` | 虚析构函数 |

## 6. 公共方法

### 6.1 ID 相关

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `id()` | `QgsFeatureId id() const` | 返回要素 ID | - |
| `setId()` | `void setId(QgsFeatureId id)` | 设置要素 ID(**不是** setFeatureId) | - |

### 6.2 属性相关

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `attributes()` | `QgsAttributes attributes() const` | 返回属性列表 | 2.9 |
| `setAttributes()` | `void setAttributes(const QgsAttributes &attrs)` | 设置属性(自动标记有效) | - |
| `attribute(name)` | `QVariant attribute(const QString &name) const` | 按名称查找属性值 | - |
| `attribute(idx)` | `QVariant attribute(int fieldIdx) const` | 按索引查找属性值 | - |
| `setAttribute(name,val)` | `bool setAttribute(const QString &name, const QVariant &value)` | 按名称设置属性(**不是** setValue) | - |
| `setAttribute(idx,val)` | `bool setAttribute(int field, const QVariant &attr)` | 按索引设置属性 | - |
| `attributeCount()` | `int attributeCount() const` | 返回属性数量 | 3.18 |
| `attributeMap()` | `QVariantMap attributeMap() const` | 返回字段名到值的映射 | 3.22.2 |
| `deleteAttribute(name)` | `bool deleteAttribute(const QString &name)` | 按名称清除属性 | - |
| `deleteAttribute(idx)` | `void deleteAttribute(int field)` | 按索引清除属性 | - |
| `fieldNameIndex()` | `int fieldNameIndex(const QString &fieldName) const` | 从字段名获取索引(找不到返回-1) | - |
| `initAttributes()` | `void initAttributes(int fieldCount)` | 初始化指定数量的属性 | - |
| `padAttributes()` | `void padAttributes(int count)` | 追加 NULL 值 | 3.18 |
| `resizeAttributes()` | `void resizeAttributes(int fieldCount)` | 调整属性数量 | 3.18 |
| `isUnsetValue()` | `bool isUnsetValue(int fieldIdx) const` | 是否为未设置的值 | 3.28 |

### 6.3 字段相关

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `fields()` | `QgsFields fields() const` | 返回关联的字段映射 | - |
| `setFields()` | `void setFields(const QgsFields &fields, bool initAttributes = false)` | 分配字段映射 | 2.9 |

### 6.4 几何图形相关

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `geometry()` | `QgsGeometry geometry() const` | 返回几何图形(无则返回空对象) | - |
| `setGeometry(geom)` | `void setGeometry(const QgsGeometry &geometry)` | 设置几何图形(标记有效) | - |
| `setGeometry(ptr)` | `void setGeometry(std::unique_ptr<QgsAbstractGeometry> geometry)` | 设置几何(所有权转移) | 3.6 |
| `clearGeometry()` | `void clearGeometry()` | 移除所有几何图形 | 3.0 |
| `hasGeometry()` | `bool hasGeometry() const` | 是否有关联几何图形 | 3.0 |

### 6.5 有效性相关

| 方法 | 签名 | 描述 |
|------|------|------|
| `isValid()` | `bool isValid() const` | 返回要素有效性 |
| `setValid()` | `void setValid(bool validity)` | 设置有效性 |

### 6.6 嵌入符号相关

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `embeddedSymbol()` | `const QgsSymbol* embeddedSymbol() const` | 返回嵌入符号 | 3.20 |
| `setEmbeddedSymbol()` | `void setEmbeddedSymbol(QgsSymbol *symbol)` | 设置嵌入符号(所有权转移) | 3.20 |

### 6.7 其他

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `approximateMemoryUsage()` | `int approximateMemoryUsage() const` | 返回大致 RAM 使用量(字节) | 3.16 |

### 6.8 运算符重载

| 运算符 | 签名 | 描述 |
|--------|------|------|
| `operator QVariant()` | `operator QVariant() const` | 构造 QVariant |
| `operator==()` | `bool operator==(const QgsFeature &other) const` | 比较相等 |
| `operator!=()` | `bool operator!=(const QgsFeature &other) const` | 比较不等 |
| `operator=()` | `QgsFeature& operator=(const QgsFeature &rhs)` | 赋值运算符 |

### 6.9 Python 魔术方法
通过 SIP 绑定支持:
- `__iter__` — 迭代属性
- `__getitem__` / `__setitem__` — 按索引或名称访问: `feature['name']` / `feature[0]`
- `__delitem__` — 删除属性
- `__hash__` — 哈希支持

## 7. 信号

`QgsFeature` 类**没有定义任何 Qt 信号**。不继承自 `QObject`(使用 `Q_GADGET`)。

## 8. 静态方法

无静态方法。

## 9. 代码示例

### 示例 1: 创建并填充要素
```python
from qgis.core import QgsFeature, QgsFields, QgsField, QgsGeometry, QgsPointXY
from PyQt5.QtCore import QVariant

fields = QgsFields()
fields.append(QgsField("id", QVariant.Int))
fields.append(QgsField("name", QVariant.String))
fields.append(QgsField("area", QVariant.Double))

feature = QgsFeature(fields)
feature.setId(1)
feature.setAttributes([1, "Building A", 125.5])
feature.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(125.6, 10.1)))

print(f"ID: {feature.id()}")
print(f"Valid: {feature.isValid()}")
print(f"Has geometry: {feature.hasGeometry()}")
print(f"Name: {feature.attribute('name')}")
```

### 示例 2: 遍历图层要素
```python
layer = iface.activeLayer()
for feature in layer.getFeatures():
    print(f"Feature ID: {feature.id()}")
    if feature.hasGeometry():
        geom = feature.geometry()
        print(f"Area: {geom.area()}")
```

### 示例 3: 修改要素属性
```python
layer = iface.activeLayer()
layer.startEditing()
for feature in layer.selectedFeatures():
    feature.setAttribute("status", "updated")
    layer.updateFeature(feature)
layer.commitChanges()
```

## 10. 源文件

- **头文件**: `qgsfeature.h`
  - GitHub: https://github.com/qgis/QGIS/blob/final-3_34_0/src/core/qgsfeature.h
  - 源码浏览: https://api.qgis.org/api/3.34/qgsfeature_8h_source.html
- **实现文件**: `qgsfeature.cpp` — https://api.qgis.org/api/3.34/qgsfeature_8cpp_source.html

## 11. 交叉引用(相关类)

| 相关类 | 关系 | 说明 |
|--------|------|------|
| `QgsFields` | 包含 | 要素关联的字段定义集合 |
| `QgsAttributes` | 包含 | 要素的属性值列表 |
| `QgsGeometry` | 包含 | 要素的几何图形 |
| `QgsFeatureId` | 类型 | 要素唯一标识符 (typedef, 在 qgsfeatureid.h) |
| `QgsField` | 间接 | 通过 QgsFields 关联的单个字段 |
| `QgsVectorLayer` | 使用者 | 矢量图层包含要素集合 |
| `QgsFeatureRequest` | 查询 | 用于查询/过滤要素 |
| `QgsFeatureIterator` | 迭代 | 用于迭代图层中的要素 |
| `QgsSymbol` | 可选 | 要素的嵌入符号 |
| `QgsUnsetAttributeValue` | 特殊值 | 未设置的属性值标记 |

## 12. 类型别名

```cpp
typedef QMap<QgsFeatureId, QgsAttributeMap> QgsChangedAttributesMap;
typedef QMap<QgsFeatureId, QgsGeometry> QgsGeometryMap;
typedef QList<QgsFeature> QgsFeatureList;
```

## 13. 开发注意事项

1. **隐式共享**: 复制成本低,修改时发生深拷贝(写时复制)
2. **字段关联**: 使用 `setAttribute(name, value)` 前必须先调用 `setFields()`
3. **属性数量**: `setAttributes()` 的属性数量必须与字段数匹配
4. **ID 警告**: 不要使用 `setId()` 为将添加到图层的要素指定 ID
5. **Python 友好**: 支持 `feature['name']` 和 `feature[0]` 风格访问
