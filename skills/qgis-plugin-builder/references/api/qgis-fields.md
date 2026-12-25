# QgsFields

> **库**: qgis.core (core library)
> **头文件**: `#include <qgsfields.h>` (位于 `src/core/fields/`)
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub 源码**: https://github.com/qgis/QGIS/blob/master/src/core/fields/qgsfields.h
> **API 文档**: https://api.qgis.org/api/3.34/classQgsFields.html

## 1. 类用途与描述

`QgsFields` 类是一个字段容器，管理一组 `QgsField` 对象及其来源信息。它是 `QgsField` 的集合抽象，用于在要素、图层和数据提供者之间传递完整的字段定义。

`QgsFields` 记录每个字段的来源（Origin），区分：
- **Provider 字段** — 来自数据源（如 Shapefile、PostGIS）
- **Join 字段** — 通过连接（Join）添加的字段
- **Edit 字段** — 在编辑会话中添加的字段
- **Expression 字段** — 计算字段（基于表达式）

## 2. 继承链

```
QgsFields  (无 Q_GADGET/Q_OBJECT, 无基类继承, 隐式共享)
```

- 标记为 `CORE_EXPORT`
- 通过 `QSharedDataPointer<QgsFieldsPrivate> d` 实现隐式共享
- `Q_DECLARE_METATYPE(QgsFields)` 可存储在 QVariant 中

## 3. 关键枚举

### FieldOrigin

| 值 | 描述 |
|----|------|
| `OriginUnknown` | 未知来源（值为 -1） |
| `OriginProvider` | 来自数据提供者 |
| `OriginJoin` | 来自连接 |
| `OriginEdit` | 来自编辑会话 |
| `OriginExpression` | 来自表达式 |

## 4. 属性

无 Q_PROPERTY 定义。

## 5. 构造函数

| 构造函数 | 签名 | 描述 |
|----------|------|------|
| [1/2] 默认 | `QgsFields()` | 构造空字段集合 |
| [2/2] 拷贝 | `QgsFields(const QgsFields &other)` | 拷贝构造（隐式共享） |
| 析构 | `virtual ~QgsFields()` | 虚析构函数 |

## 6. 公共方法

### 6.1 字段操作

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `append()` | `bool append(const QgsField &field, FieldOrigin origin = OriginProvider, int originIndex = -1)` | 添加字段 | - |
| `append()` | `bool append(const QgsField &field, const QString &originProviderName)` | 添加字段（带提供者名） | 3.30 |
| `appendExpressionField()` | `bool appendExpressionField(const QgsField &field, const QString &exp)` | 添加表达式字段 | - |
| `remove()` | `void remove(int fieldIdx)` | 移除指定索引字段（**不是** removeAt） | - |
| `extend()` | `void extend(const QgsFields &other)` | 追加另一个字段集合 | - |
| `clear()` | `void clear()` | 清空所有字段 | - |
| `exists()` | `bool exists(int i) const` | 检查索引是否存在 | - |
| `count()` | `int count() const` | 返回字段数量 | - |
| `size()` | `int size() const` | 返回字段数量（同 count） | - |
| `isEmpty()` | `bool isEmpty() const` | 是否为空 | - |

### 6.2 索引查找

| 方法 | 签名 | 描述 |
|------|------|------|
| `indexFromName()` | `int indexFromName(const QString &fieldName) const` | 从字段名获取索引（找不到返回 -1） |
| `indexOf()` | `int indexOf(const QString &fieldName) const` | 同上（别名） |
| `lookupField()` | `int lookupField(const QString &fieldName) const` | 查找字段（支持别名匹配） |
| `names()` | `QStringList names() const` | 返回所有字段名列表 |

### 6.3 字段访问

| 方法 | 签名 | 描述 |
|------|------|------|
| `at()` | `const QgsField &at(int i) const` | 按索引返回字段引用 |
| `field(idx)` | `QgsField field(int fieldIdx) const` | 按索引返回字段副本 |
| `field(name)` | `QgsField field(const QString &name) const` | 按名称返回字段副本 |
| `fieldOrigin()` | `FieldOrigin fieldOrigin(int fieldIdx) const` | 返回字段来源 |
| `fieldOriginIndex()` | `int fieldOriginIndex(int fieldIdx) const` | 返回来源索引 |
| `iconForField()` | `QIcon iconForField(int fieldIdx) const` | 返回字段图标（按来源区分） |
| `toList()` | `QList<QgsField> toList() const` | 返回字段列表 |

### 6.4 来源信息查询

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `originProviderName()` | `QString originProviderName(int fieldIdx) const` | 返回来源提供者名 | 3.30 |
| `allAttributesList()` | `QgsAttributeList allAttributesList() const` | 返回所有属性索引列表 | 3.0 |

### 6.5 运算符重载

| 运算符 | 签名 | 描述 |
|--------|------|------|
| `operator[]()` | `QgsField operator[](int i) const` | 按索引访问字段 |
| `operator QVariant()` | `operator QVariant() const` | 转为 QVariant |
| `operator==()` | `bool operator==(const QgsFields &other) const` | 比较相等 |
| `operator!=()` | `bool operator!=(const QgsFields &other) const` | 比较不等 |
| `operator=()` | `QgsFields& operator=(const QgsFields &other)` | 赋值运算符 |

### 6.6 Python 迭代支持

通过 SIP 绑定支持：
- `__iter__` — 迭代字段
- `__getitem__` / `__setitem__` — 按索引或名称访问
- `__len__` — 返回字段数量
- `__contains__` — 检查字段名是否存在

## 7. 信号

`QgsFields` 类**没有定义任何 Qt 信号**。不继承自 `QObject`。

## 8. 代码示例

### 示例 1: 创建字段集合并操作

```python
from qgis.core import QgsFields, QgsField
from PyQt5.QtCore import QVariant

# 创建字段集合
fields = QgsFields()

# 添加字段
fields.append(QgsField("id", QVariant.Int))
fields.append(QgsField("name", QVariant.String))
fields.append(QgsField("area", QVariant.Double))

# 查询
print(f"Count: {fields.count()}")
print(f"Index of name: {fields.indexFromName('name')}")

# 访问字段
field = fields.at(0)
print(f"Field[0]: {field.name()} ({field.typeName()})")

# 添加表达式字段
fields.appendExpressionField(
    QgsField("area_km2", QVariant.Double),
    "$area / 1000000"
)
print(f"After expression: {fields.count()}")

# 移除字段（注意：使用 remove 而非 removeAt）
fields.remove(2)
print(f"After remove: {fields.count()}")
```

### 示例 2: 从图层获取字段信息

```python
layer = iface.activeLayer()
if layer:
    fields = layer.fields()
    
    # 遍历所有字段
    for i, field in enumerate(fields):
        origin = fields.fieldOrigin(i)
        origin_names = {
            0: "Unknown", 1: "Provider", 2: "Join",
            3: "Edit", 4: "Expression"
        }
        print(f"[{i}] {field.name()} ({field.typeName()}) "
              f"Origin: {origin_names.get(origin, '?')}")
    
    # 按名称查找
    idx = fields.lookupField("population")
    if idx >= 0:
        print(f"Found at index: {idx}")
```

## 9. 源文件

- **头文件**: `qgsfields.h`
  - GitHub: https://github.com/qgis/QGIS/blob/master/src/core/fields/qgsfields.h
  - 源码浏览: https://api.qgis.org/api/3.34/qgsfields_8h_source.html

## 10. 交叉引用（相关类）

| 相关类 | 关系 | 说明 |
|--------|------|------|
| `QgsField` | 元素 | QgsFields 是 QgsField 的集合容器 |
| `QgsFeature` | 关联 | 要素通过 setFields 关联字段集合 |
| `QgsVectorLayer` | 使用者 | 图层的字段定义 |
| `QgsVectorDataProvider` | 提供者 | 数据提供者管理 Provider 字段 |
| `QgsAttributeTableConfig` | 配置 | 属性表配置引用字段 |
| `QgsEditFormConfig` | 配置 | 编辑表单配置引用字段 |
| `QgsAttributeList` | 类型 | 属性索引列表 (QList<int>) |

## 11. 开发注意事项

1. **隐式共享**: QgsFields 使用隐式共享，复制成本低
2. **方法名注意**: 使用 `remove()` 而非 `removeAt()` 移除字段
3. **字段来源**: 通过 `fieldOrigin()` 区分字段来源（Provider/Join/Edit/Expression）
4. **表达式字段**: 使用 `appendExpressionField()` 添加计算字段，需提供表达式字符串
5. **索引安全**: 使用 `exists()` 或 `indexFromName()` 检查索引有效性后再访问
6. **Python 友好**: 支持 `fields['name']` 风格访问和 `for field in fields` 迭代
7. **查找方法**: `lookupField()` 支持别名匹配，比 `indexFromName()` 更灵活
