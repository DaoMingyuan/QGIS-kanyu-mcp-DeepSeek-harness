# QgsExpression

> **库**: qgis.core | **头文件**: `#include <qgsexpression.h>` (位于 `src/core/expression/`)
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub**: https://github.com/qgis/QGIS/blob/master/src/core/expression/qgsexpression.h
> **API**: https://api.qgis.org/api/3.34/classQgsExpression.html

## 1. 类用途

解析和评估表达式( formerly "search strings")。表达式遵循 SQL 表达式的语法和语义。

### 关键概念
- **三值逻辑**: 类似 SQL,支持 true/false/unknown。NULL 不同于零或空字符串
- **隐式共享**: 自 QGIS 2.14 起,复制成本低。深拷贝仅在调用 `prepare()` 时发生
- **性能优化**: 大量评估时先调用 `prepare(fields)`,再重复 `evaluate(feature)`

### 类型转换
- 期望特定类型的运算符和函数会自动转换参数(如 `sin('2.1')` 转为 double)
- 显式转换: `to_int`, `to_real`, `to_string`

## 2. 继承链

```
QgsExpression  (无基类继承, Q_DECLARE_TR_FUNCTIONS, 隐式共享 Since 2.14)
```

## 3. 关键枚举

### SpatialOperator
| 值 | 描述 |
|----|------|
| `soBbox` | 包围盒运算 |
| `soIntersects` | 相交 |
| `soContains` | 包含 |
| `soCrosses` | 交叉 |
| `soEquals` | 相等 |
| `soDisjoint` | 不相交 |
| `soOverlaps` | 重叠 |
| `soTouches` | 接触 |
| `soWithin` | 在内部 |

### ParserError::ParserErrorType (嵌套结构体)
| 值 | 描述 |
|----|------|
| `Unknown` | 未知错误 |
| `FunctionUnknown` | 未知函数 |
| `FunctionWrongArgs` | 函数参数错误 |
| `FunctionInvalidParams` | 函数参数无效 |
| `FunctionNamedArgsError` | 命名参数错误 |

## 4. 构造函数

| 构造函数 | 签名 | 描述 |
|----------|------|------|
| 从字符串 | `QgsExpression(const QString &expr)` | 基于字符串创建(立即解析) |
| 拷贝 | `QgsExpression(const QgsExpression &other)` | 创建副本(优于从字符串重建,无需重新解析) |
| 空 | `QgsExpression()` | 创建空表达式 (Since 3.0) |

## 5. 公共方法

### 5.1 解析与错误处理

| 方法 | 签名 | 描述 |
|------|------|------|
| `hasParserError()` | `bool hasParserError() const` | 解析时是否发生错误 |
| `parserErrorString()` | `QString parserErrorString() const` | 返回解析器错误信息 |
| `parserErrors()` | `QList<ParserError> parserErrors() const` | 返回解析器错误详情(含位置) (Since 3.0) |
| `isValid()` | `bool isValid() const` | 表达式是否有效(可解析但不一定评估正确) (Since 3.0) |
| `rootNode()` | `const QgsExpressionNode *rootNode() const` | 返回根节点(解析失败为 nullptr) |

### 5.2 准备与求值

| 方法 | 签名 | 描述 |
|------|------|------|
| `prepare()` | `bool prepare(const QgsExpressionContext *context)` | 为评估准备(查找列索引) (Since 2.12) |
| `evaluate()` [1/2] | `QVariant evaluate()` | 评估并返回结果(无需 prepare) (Since 2.12) |
| `evaluate()` [2/2] | `QVariant evaluate(const QgsExpressionContext *context)` | 针对上下文评估(应先 prepare) (Since 2.12) |
| `hasEvalError()` | `bool hasEvalError() const` | 上次评估是否发生错误 |
| `evalErrorString()` | `QString evalErrorString() const` | 返回评估错误信息 |
| `setEvalErrorString()` | `void setEvalErrorString(const QString &str)` | 设置评估错误 |

### 5.3 引用信息查询

| 方法 | 签名 | 描述 |
|------|------|------|
| `referencedColumns()` | `QSet<QString> referencedColumns() const` | 获取引用的列名列表 |
| `referencedVariables()` | `QSet<QString> referencedVariables() const` | 返回使用的变量列表(含 NULL 表示运行时确定) (Since 3.0) |
| `referencedFunctions()` | `QSet<QString> referencedFunctions() const` | 返回使用的函数名列表 (Since 3.2) |
| `referencedAttributeIndexes()` | `QSet<int> referencedAttributeIndexes(const QgsFields &fields) const` | 从字段获取引用的索引 (Since 3.0) |
| `needsGeometry()` | `bool needsGeometry() const` | 是否使用要素几何 |
| `isField()` | `bool isField() const` | 是否仅包含单个字段引用 (Since 2.9) |

### 5.4 表达式字符串管理

| 方法 | 签名 | 描述 |
|------|------|------|
| `expression()` | `QString expression() const` | 返回原始表达式字符串 |
| `setExpression()` | `void setExpression(const QString &expression)` | 设置表达式(重置内部结构) (Since 3.0) |
| `dump()` | `QString dump() const` | 从 AST 构造表达式字符串(通常优先用 expression()) |

### 5.5 几何计算器与单位

| 方法 | 签名 | 描述 |
|------|------|------|
| `geomCalculator()` | `QgsDistanceArea *geomCalculator()` | 返回几何计算器(用于 $length/$area/$perimeter) |
| `setGeomCalculator()` | `void setGeomCalculator(const QgsDistanceArea *calc)` | 设置几何计算器(**注意**: 不是 setDistanceArea()) |
| `distanceUnits()` | `Qgis::DistanceUnit distanceUnits() const` | 返回距离单位 (Since 2.14) |
| `setDistanceUnits()` | `void setDistanceUnits(Qgis::DistanceUnit unit)` | 设置距离单位 (Since 2.14) |
| `areaUnits()` | `Qgis::AreaUnit areaUnits() const` | 返回面积单位 (Since 2.14) |
| `setAreaUnits()` | `void setAreaUnits(Qgis::AreaUnit unit)` | 设置面积单位 (Since 2.14) |

### 5.6 节点遍历(C++ only)

| 方法 | 签名 | 描述 |
|------|------|------|
| `nodes()` | `QList<const QgsExpressionNode *> nodes() const` | 返回所有节点列表 (Since 3.2, Python 不可用) |
| `findNodes()` | `template<class T> QList<const T *> findNodes() const` | 返回指定类型节点 (Since 3.2, Python 不可用) |

### 5.7 运算符

| 运算符 | 描述 |
|--------|------|
| `operator=()` | 创建副本(优于从字符串重建) |
| `operator==()` | 比较表达式字符串 (Since 3.0) |
| `operator QString()` | 自动转换为字符串 (Since 3.0) |

## 6. 静态方法

### 6.1 函数管理

| 方法 | 签名 | 描述 |
|------|------|------|
| `Functions()` | `static const QList<QgsExpressionFunction *> &Functions()` | 返回所有已注册函数列表 |
| `BuiltinFunctions()` | `static const QStringList &BuiltinFunctions()` | 返回内置函数列表 |
| `registerFunction()` | `static bool registerFunction(QgsExpressionFunction *function, bool transferOwnership = false)` | 注册函数 |
| `unregisterFunction()` | `static bool unregisterFunction(const QString &name)` | 注销函数 |
| `cleanRegisteredFunctions()` | `static void cleanRegisteredFunctions()` | 清理已注册函数 (Since 2.12) |
| `isFunctionName()` | `static bool isFunctionName(const QString &name)` | 判断是否为函数名 |
| `functionIndex()` | `static int functionIndex(const QString &name)` | 返回函数索引 |
| `functionCount()` | `static int functionCount()` | 返回函数数量 |

### 6.2 引用与引号工具

| 方法 | 签名 | 描述 |
|------|------|------|
| `quotedColumnRef()` | `static QString quotedColumnRef(QString name)` | 返回引用列名(双引号)(**注意**: 不是 quoteFieldRef()) |
| `quotedString()` | `static QString quotedString(QString text)` | 返回引用字符串(单引号) |
| `quotedValue()` [1/2] | `static QString quotedValue(const QVariant &value)` | 返回引用的字面值 (Since 2.14) |
| `quotedValue()` [2/2] | `static QString quotedValue(const QVariant &value, QVariant::Type type)` | 返回指定类型的引用值 (Since 2.14) |
| `quoteFieldExpression()` | `static QString quoteFieldExpression(const QString &expression, const QgsVectorLayer *layer)` | 验证并引用字段表达式 (Since 3.24) |

### 6.3 字段表达式工具

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `expressionToLayerFieldIndex()` | `static int expressionToLayerFieldIndex(const QString &expression, const QgsVectorLayer *layer)` | 将表达式解析为字段索引 | 3.22 |
| `createFieldEqualityExpression()` | `static QString createFieldEqualityExpression(const QString &fieldName, const QVariant &value, QVariant::Type fieldType = ...)` | 创建字段相等表达式 | 3.0 |
| `isFieldEqualityExpression()` | `static bool isFieldEqualityExpression(const QString &expression, QString &field, QVariant &value)` | 是否为字段相等表达式 | 3.18 |
| `attemptReduceToInClause()` | `static bool attemptReduceToInClause(const QStringList &expressions, QString &result)` | 尝试缩减为 IN 子句 | 3.18 |
| `checkExpression()` | `static bool checkExpression(const QString &text, const QgsExpressionContext *context, QString &errorMessage)` | 测试字符串是否为有效表达式 | 2.12 |

### 6.4 文本替换与求值

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `replaceExpressionText()` | `static QString replaceExpressionText(const QString &action, const QgsExpressionContext *context, const QgsDistanceArea *distanceArea = nullptr)` | 替换 [%...%] 中的表达式 | 2.12 |
| `referencedVariables(text)` | `static QSet<QString> referencedVariables(const QString &text)` | 返回 [%...%] 中的变量 | 3.2 |
| `evaluateToDouble()` | `static double evaluateToDouble(const QString &text, double fallbackValue)` | 将文本评估为 double | 2.7 |

### 6.5 帮助文本

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `helpText()` | `static QString helpText(QString name)` | 返回函数帮助文本 | - |
| `variableHelpText()` | `static QString variableHelpText(const QString &variableName)` | 返回变量帮助文本 | - |
| `formatVariableHelp()` | `static QString formatVariableHelp(const QString &description, bool showValue = true, const QVariant &value = QVariant())` | 格式化变量帮助 | 3.0 |
| `addVariableHelpText()` | `static bool addVariableHelpText(const QString name, const QString &description)` | 添加自定义变量帮助 | 3.22 |
| `group()` | `static QString group(const QString &group)` | 返回翻译的组名 | - |
| `tags()` | `static QStringList tags(const QString &name)` | 返回函数搜索标签 | - |
| `formatPreviewString()` | `static QString formatPreviewString(const QVariant &value, bool htmlOutput = true, int maximumPreviewLength = 60)` | 格式化预览字符串 | 2.14 |

> **注意**: 不存在 `specialColumn()`/`setSpecialColumn()` — 在 3.34 中已移除。

## 7. 信号

无 Qt 信号。

## 8. 代码示例

### 示例 1: 基本表达式评估
```python
from qgis.core import QgsExpression, QgsExpressionContext, QgsExpressionContextUtils

# 创建表达式
exp = QgsExpression("gid * 2 > 10 and type not in ('D', 'F')")

if exp.hasParserError():
    print(f"解析错误: {exp.parserErrorString()}")
else:
    # 准备上下文
    context = QgsExpressionContext()
    context.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(layer))

    if exp.prepare(context):
        for feature in layer.getFeatures():
            context.setFeature(feature)
            result = exp.evaluate(context)
            if exp.hasEvalError():
                print(f"评估错误: {exp.evalErrorString()}")
            else:
                print(f"结果: {result}")
```

### 示例 2: 引用信息和引号
```python
exp = QgsExpression("$area > 1000 and \"name\" LIKE 'A%'")

# 获取引用信息
print(f"引用列: {exp.referencedColumns()}")    # {'$area', 'name'}
print(f"引用变量: {exp.referencedVariables()}")
print(f"引用函数: {exp.referencedFunctions()}")
print(f"需要几何: {exp.needsGeometry()}")       # True

# 引号工具
field_ref = QgsExpression.quotedColumnRef("my_field")  # "\"my_field\""
str_val = QgsExpression.quotedString("it's a test")    # "'it''s a test'"
```

### 示例 3: 替换表达式文本
```python
context = QgsExpressionContext()
context.setFeature(feature)
# 替换模板中的 [%...%] 表达式
template = "Name: [% \"name\" %], Area: [% $area %]"
result = QgsExpression.replaceExpressionText(template, context)
```

## 9. 源文件

- GitHub: https://github.com/qgis/QGIS/blob/master/src/core/expression/qgsexpression.h
- 源码浏览: https://api.qgis.org/api/3.34/qgsexpression_8h_source.html

## 10. 交叉引用

| 相关类 | 说明 |
|--------|------|
| `QgsExpressionContext` | 表达式评估上下文 |
| `QgsExpressionNode` | AST 节点 |
| `QgsExpressionFunction` | 表达式函数 |
| `QgsDistanceArea` | 几何计算(用于 $area 等) |
| `QgsFields` | referencedAttributeIndexes() 参数 |
| `QgsVectorLayer` | 字段表达式验证 |
| `QgsFeatureRequest` | setFilterExpression() 使用表达式 |
