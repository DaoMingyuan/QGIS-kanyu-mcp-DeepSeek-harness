# QgsField

> **库**: qgis.core (core library)
> **头文件**: `#include <qgsfield.h>` (位于 `src/core/fields/`)
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub 源码**: https://github.com/qgis/QGIS/blob/master/src/core/fields/qgsfield.h
> **API 文档**: https://api.qgis.org/api/3.34/classQgsField.html

## 1. 类用途与描述

`QgsField` 类封装了单个字段的定义，包括字段名、类型、长度、精度、约束条件等元数据。它是 QGIS 数据模型中字段级别的核心抽象。

一个 `QgsField` 包含：
- 字段名 (`name`)
- 显示名 / 别名 (`alias`)
- 数据类型 (`type` / `typeName`) — 基于 QVariant 类型
- 长度和精度 (`length` / `precision`)
- 默认值 (`defaultValueDefinition`)
- 约束条件 (`constraints`) — NOT NULL、UNIQUE、表达式约束
- 配置标志 (`configurationFlags`) — 可编辑性、可记忆性等
- 评论 (`comment`)
- 元数据 (`metadata`)
- 分割 / 合并策略 (`splitPolicy` / `mergePolicy`)

## 2. 继承链

```
QgsField  (Q_GADGET, 无基类继承, 隐式共享)
```

- 使用 `Q_GADGET` 宏，支持 `Q_PROPERTY` 但不引入信号/槽机制
- 标记为 `CORE_EXPORT`
- 通过 `QSharedDataPointer<QgsFieldPrivate> d` 实现隐式共享

## 3. 关键枚举

### ConfigurationFlag（在 Qgis 命名空间中，Since 3.24）

| 值 | 描述 |
|----|------|
| `NoFlag` | 无标志 |
| `NotEditable` | 字段不可编辑 |
| `Removable` | 字段可从属性表中移除 |
| `Inaccessible` | 字段在属性表和表单中不可见 |

### Constraints（QgsField::Constraints）

| 值 | 描述 |
|----|------|
| `ConstraintNotNull` | NOT NULL 约束 |
| `ConstraintUnique` | UNIQUE 约束 |
| `ConstraintExpression` | 表达式约束 |

### ConstraintOrigin

| 值 | 描述 |
|----|------|
| `ConstraintOriginNotSet` | 未设置 |
| `ConstraintOriginLayer` | 图层级约束 |
| `ConstraintOriginProvider` | 数据提供者级约束 |

### ConstraintStrength

| 值 | 描述 |
|----|------|
| `ConstraintStrengthNotSet` | 未设置 |
| `ConstraintStrengthHard` | 硬约束（必须满足） |
| `ConstraintStrengthSoft` | 软约束（建议满足） |

### SplitPolicy（Since 3.30）

| 值 | 描述 |
|----|------|
| `Duplicate` | 分割时复制值 |
| `GeometryRatio` | 按几何比例分配 |
| `DefaultRatio` | 使用默认比例 |

### MergePolicy（Since 3.30）

| 值 | 描述 |
|----|------|
| `DefaultValue` | 合并时使用默认值 |
| `Sum` | 合并时求和 |
| `GeometryWeighted` | 按几何权重合并 |

## 4. 属性 (Q_PROPERTY)

| 属性名 | 类型 | 可读 | 可写 |
|--------|------|------|------|
| `name` | `QString` | 是 | 是 |
| `type` | `QVariant::Type` | 是 | 是 |
| `typeName` | `QString` | 是 | 是 |
| `length` | `int` | 是 | 是 |
| `precision` | `int` | 是 | 是 |
| `comment` | `QString` | 是 | 是 |
| `alias` | `QString` | 是 | 是 |
| `defaultValueDefinition` | `QgsDefaultValue` | 是 | 是 |
| `constraints` | `QgsFieldConstraints` | 是 | 是 |
| `domain` | `QgsFieldDomain` | 是 | 是 |

## 5. 构造函数

| 构造函数 | 签名 | 描述 |
|----------|------|------|
| [1/4] 默认 | `QgsField()` | 构造空字段 |
| [2/4] 完整 | `QgsField(const QString &name, QVariant::Type type = QVariant::Invalid, const QString &typeName = QString(), int len = 0, int prec = 0, const QString &comment = QString(), Qgis::FieldConfigurationFlags flags = ...)` | 完整参数构造 |
| [3/4] 带子类型 | `QgsField(const QString &name, QVariant::Type type, const QString &typeName, int len, int prec, const QString &comment, Qgis::FieldConfigurationFlags flags, QVariant::Type subType)` | 带子类型 |
| [4/4] 拷贝 | `QgsField(const QgsField &other)` | 拷贝构造 |
| 析构 | `virtual ~QgsField()` | 虚析构函数 |

## 6. 公共方法

### 6.1 基本属性

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `name()` | `QString name() const` | 返回字段名 | - |
| `setName()` | `void setName(const QString &name)` | 设置字段名 | - |
| `type()` | `QVariant::Type type() const` | 返回 QVariant 类型 | - |
| `setType()` | `void setType(QVariant::Type type)` | 设置类型 | - |
| `subType()` | `QVariant::Type subType() const` | 返回子类型（容器元素类型） | 3.24 |
| `setSubType()` | `void setSubType(QVariant::Type subType)` | 设置子类型 | 3.24 |
| `typeName()` | `QString typeName() const` | 返回类型名（数据库类型名） | - |
| `setTypeName()` | `void setTypeName(const QString &typeName)` | 设置类型名 | - |
| `length()` | `int length() const` | 返回字段长度 | - |
| `setLength()` | `void setLength(int len)` | 设置长度 | - |
| `precision()` | `int precision() const` | 返回精度 | - |
| `setPrecision()` | `void setPrecision(int precision)` | 设置精度 | - |
| `comment()` | `QString comment() const` | 返回注释 | - |
| `setComment()` | `void setComment(const QString &comment)` | 设置注释 | - |
| `displayType()` | `QString displayType(bool showOrigin = false) const` | 返回用户友好的类型名 | 3.14 |
| `displayName()` | `QString displayName() const` | 返回显示名（别名或字段名） | 3.0 |
| `displayNameWithAlias()` | `QString displayNameWithAlias() const` | 返回带别名的显示名 | 3.24 |

### 6.2 别名

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `alias()` | `QString alias() const` | 返回别名 | - |
| `setAlias()` | `void setAlias(const QString &alias)` | 设置别名 | - |

### 6.3 类型判断

| 方法 | 签名 | 描述 |
|------|------|------|
| `isNumeric()` | `bool isNumeric() const` | 是否为数值类型 |
| `isDateOrTime()` | `bool isDateOrTime() const` | 是否为日期/时间类型 |
| `isText()` | `bool isText() const` | 是否为文本类型 |
| `isReadOnly()` | `bool isReadOnly() const` | 是否为只读（不可编辑） |

### 6.4 约束条件

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `constraints()` | `QgsFieldConstraints constraints() const` | 返回约束条件集 | 3.0 |
| `setConstraints()` | `void setConstraints(const QgsFieldConstraints &constraints)` | 设置约束条件 | 3.0 |
| `constraintExpression()` | `QString constraintExpression() const` | 返回表达式约束 | - |
| `setConstraintExpression()` | `void setConstraintExpression(const QString &expression, const QString &description = QString())` | 设置表达式约束 | 3.0 |
| `constraintDescription()` | `QString constraintDescription() const` | 返回约束描述 | - |

### 6.5 配置标志

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `configurationFlags()` | `Qgis::FieldConfigurationFlags configurationFlags() const` | 返回配置标志 | 3.24 |
| `setConfigurationFlags()` | `void setConfigurationFlags(Qgis::FieldConfigurationFlags flags)` | 设置配置标志 | 3.24 |

### 6.6 默认值

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `defaultValueDefinition()` | `QgsDefaultValue defaultValueDefinition() const` | 返回默认值定义 | 3.0 |
| `setDefaultValueDefinition()` | `void setDefaultValueDefinition(const QgsDefaultValue &defaultValue)` | 设置默认值定义 | 3.0 |

### 6.7 元数据

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `metadata()` | `QVariantMap metadata() const` | 返回所有元数据 | 3.30 |
| `setMetadata()` | `void setMetadata(const QVariantMap &metadata)` | 设置元数据 | 3.30 |
| `metadataProperty()` | `QVariant metadataProperty(Qgis::FieldMetadataProperty key) const` | 获取指定元数据属性 | 3.30 |
| `setMetadataProperty()` | `void setMetadataProperty(Qgis::FieldMetadataProperty key, const QVariant &value)` | 设置指定元数据属性 | 3.30 |

### 6.8 分割 / 合并策略

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `splitPolicy()` | `Qgis::FieldDomainSplitPolicy splitPolicy() const` | 返回分割策略 | 3.30 |
| `setSplitPolicy()` | `void setSplitPolicy(Qgis::FieldDomainSplitPolicy policy)` | 设置分割策略 | 3.30 |
| `mergePolicy()` | `Qgis::FieldDomainMergePolicy mergePolicy() const` | 返回合并策略 | 3.30 |
| `setMergePolicy()` | `void setMergePolicy(Qgis::FieldDomainMergePolicy policy)` | 设置合并策略 | 3.30 |

### 6.9 字段域

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `domain()` | `const QgsFieldDomain* domain() const` | 返回字段域 | 3.28 |
| `setDomain()` | `void setDomain(const QgsFieldDomain *domain)` | 设置字段域 | 3.28 |

### 6.10 值转换

| 方法 | 签名 | 描述 |
|------|------|------|
| `convertCompatible()` | `bool convertCompatible(QVariant &v, QString *errorMessage = nullptr) const` | 将值转换为兼容类型（**不是** convertValue） |

### 6.11 运算符重载

| 运算符 | 签名 | 描述 |
|--------|------|------|
| `operator QVariant()` | `operator QVariant() const` | 转为 QVariant |
| `operator==()` | `bool operator==(const QgsField &other) const` | 比较相等 |
| `operator!=()` | `bool operator!=(const QgsField &other) const` | 比较不等 |
| `operator=()` | `QgsField& operator=(const QgsField &other)` | 赋值运算符 |

## 7. 信号

`QgsField` 类**没有定义任何 Qt 信号**。不继承自 `QObject`（使用 `Q_GADGET`）。

## 8. 代码示例

### 示例 1: 创建字段并设置属性

```python
from qgis.core import QgsField, QgsFieldConstraints
from PyQt5.QtCore import QVariant

# 创建字段
field = QgsField("population", QVariant.Int, "int", 10, 0, "人口数量")

# 设置别名
field.setAlias("人口")

# 设置约束
constraints = QgsFieldConstraints()
constraints.setConstraint(QgsFieldConstraints.ConstraintNotNull,
                          QgsFieldConstraints.ConstraintStrengthHard)
field.setConstraints(constraints)

# 设置表达式约束
field.setConstraintExpression("population > 0", "人口必须为正数")

# 查询属性
print(f"Name: {field.name()}")
print(f"Type: {field.type()}")
print(f"TypeName: {field.typeName()}")
print(f"Alias: {field.alias()}")
print(f"Is numeric: {field.isNumeric()}")
print(f"Display name: {field.displayName()}")
```

### 示例 2: 值兼容性转换

```python
from qgis.core import QgsField
from PyQt5.QtCore import QVariant

# 创建双精度字段
field = QgsField("area", QVariant.Double, "double", 10, 2)

# 尝试转换不兼容的值
value = QVariant("not_a_number")
error_msg = ""
if field.convertCompatible(value, error_msg):
    print(f"Converted: {value}")
else:
    print(f"Error: {error_msg}")

# 转换兼容的值
value2 = QVariant("123.456")
if field.convertCompatible(value2):
    print(f"Converted: {value2}")
```

## 9. 源文件

- **头文件**: `qgsfield.h`
  - GitHub: https://github.com/qgis/QGIS/blob/master/src/core/fields/qgsfield.h
  - 源码浏览: https://api.qgis.org/api/3.34/qgsfield_8h_source.html

## 10. 交叉引用（相关类）

| 相关类 | 关系 | 说明 |
|--------|------|------|
| `QgsFields` | 容器 | QgsFields 是 QgsField 的集合容器 |
| `QgsFieldConstraints` | 包含 | 字段的约束条件 |
| `QgsDefaultValue` | 包含 | 字段的默认值定义 |
| `QgsFieldDomain` | 关联 | 字段域（值范围约束） |
| `QgsFeature` | 使用者 | 要素通过 QgsFields 间接使用 |
| `QgsVectorLayer` | 使用者 | 图层包含字段定义 |
| `QgsVectorDataProvider` | 使用者 | 数据提供者管理字段 |
| `Qgis::FieldConfigurationFlags` | 枚举 | 字段配置标志 |
| `Qgis::FieldDomainSplitPolicy` | 枚举 | 分割策略 |
| `Qgis::FieldDomainMergePolicy` | 枚举 | 合并策略 |
| `QgsEditorWidgetSetup` | 关联 | 字段的编辑器控件配置 |

## 11. 开发注意事项

1. **隐式共享**: QgsField 使用隐式共享，复制成本低
2. **方法名注意**: 使用 `convertCompatible()` 而非 `convertValue()` 进行值转换
3. **枚举位置**: `ConfigurationFlag` 在 QGIS 3.24+ 中迁移到 `Qgis::FieldConfigurationFlags`
4. **子类型**: 对于容器类型（如列表），使用 `subType()` 指定元素类型
5. **约束层次**: 约束有来源（Layer/Provider）和强度（Hard/Soft）之分
6. **分割/合并策略**: 自 QGIS 3.30 起，字段可定义分割和合并时的值处理策略
