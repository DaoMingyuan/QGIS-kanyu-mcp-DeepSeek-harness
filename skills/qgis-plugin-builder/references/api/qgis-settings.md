# QgsSettings

> **库**: qgis.core | **头文件**: `#include <qgssettings.h>` (位于 `src/core/settings/`)
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub**: https://github.com/qgis/QGIS/blob/master/src/core/settings/qgssettings.h
> **API**: https://api.qgis.org/api/3.34/classQgsSettings.html

## 1. 类用途

`QgsSettings` 是两个 `QSettings` 实例的组合:
1. **主 QSettings 实例**(用户设置): 标准用户设置
2. **第二个实例**(全局设置): 提供只读预配置和默认值

### 值查找顺序
对于 `value(key, default)` 调用,按以下顺序返回第一个存在的设置:
1. **用户设置** → 2. **全局设置** → 3. **默认值**

## 2. 继承链

```
QgsSettings : public QObject  (Q_OBJECT, CORE_EXPORT)
```

- **继承自 QObject**,使用 `Q_OBJECT` 宏(支持信号/槽,但未定义信号)
- 私有成员: `std::unique_ptr<QSettings> mUserSettings` 和 `mGlobalSettings`

## 3. 关键枚举

### Section 枚举

```cpp
enum Section {
    NoSection, Core, Gui, Server, Plugins, Auth, App,
    Providers, Expressions, Misc, Gps  // Gps since 3.22
};
```

| 值 | 描述 |
|----|------|
| `NoSection` | 无分区 |
| `Core` | 核心分区 |
| `Gui` | GUI 分区 |
| `Server` | 服务分区 |
| `Plugins` | 插件分区 |
| `Auth` | 认证分区 |
| `App` | 应用分区 |
| `Providers` | 提供者分区 |
| `Expressions` | 表达式分区 |
| `Misc` | 杂项分区 |
| `Gps` | GPS 分区 (Since 3.22) |

## 4. 构造函数

| 构造函数 | 签名 | 描述 |
|----------|------|------|
| 组织+应用 | `QgsSettings(const QString &organization, const QString &application = QString(), QObject *parent = nullptr)` | 基于组织和应用名 |
| 作用域+组织+应用 | `QgsSettings(QSettings::Scope scope, const QString &organization, const QString &application = QString(), QObject *parent = nullptr)` | 指定作用域 |
| 格式+作用域+组织+应用 | `QgsSettings(QSettings::Format format, QSettings::Scope scope, const QString &organization, const QString &application = QString(), QObject *parent = nullptr)` | 指定格式 |
| 文件名 | `QgsSettings(const QString &fileName, QSettings::Format format, QObject *parent = nullptr)` | 基于文件名 |
| 默认 | `QgsSettings(QObject *parent = nullptr)` | 使用 QCoreApplication 设置,UserScope,默认格式 |

## 5. 公共方法

### 5.1 值操作

| 方法 | 签名 | 描述 |
|------|------|------|
| `value()` | `QVariant value(const QString &key, const QVariant &defaultValue = QVariant(), Section section = NoSection) const` | 返回键值(查找顺序: 用户→全局→默认) |
| `setValue()` | `void setValue(const QString &key, const QVariant &value, Section section = NoSection)` | 设置键值 |
| `contains()` | `bool contains(const QString &key, Section section = NoSection) const` | 检查键是否存在 |
| `remove()` | `void remove(const QString &key, Section section = NoSection)` | 移除键及其子设置 |

### 5.2 枚举/标志值(模板方法)

| 方法 | 签名 | 描述 |
|------|------|------|
| `enumValue()` | `template<class T> T enumValue(const QString &key, const T &defaultValue, Section section = NoSection)` | 返回枚举设置值(先尝试字符串名,再整数) |
| `setEnumValue()` | `template<class T> void setEnumValue(const QString &key, const T &value, Section section = NoSection)` | 设置枚举值(保存为字符串) |
| `flagValue()` | `template<class T> T flagValue(const QString &key, const T &defaultValue, Section section = NoSection)` | 返回标志设置值 |
| `setFlagValue()` | `template<class T> void setFlagValue(const QString &key, const T &value, Section section = NoSection)` | 设置标志值 |

> **注意**: 枚举需用 `Q_ENUM` 声明,标志需用 `Q_FLAG`(非 `Q_FLAGS`)。Python 中有自定义实现。

### 5.3 分组与数组

| 方法 | 签名 | 描述 |
|------|------|------|
| `beginGroup()` | `void beginGroup(const QString &prefix, Section section = NoSection)` | 追加前缀到当前组 |
| `endGroup()` | `void endGroup()` | 重置组到之前状态 |
| `group()` | `QString group() const` | 返回当前组 (Since 3.6) |
| `beginReadArray()` | `int beginReadArray(const QString &prefix)` | 开始读取数组,返回大小 |
| `beginWriteArray()` | `void beginWriteArray(const QString &prefix, int size = -1)` | 开始写入数组 |
| `endArray()` | `void endArray()` | 关闭数组 |
| `setArrayIndex()` | `void setArrayIndex(int i)` | 设置当前数组索引 |

### 5.4 查询方法

| 方法 | 签名 | 描述 |
|------|------|------|
| `allKeys()` | `QStringList allKeys() const` | 返回所有键(含子键) |
| `childKeys()` | `QStringList childKeys() const` | 返回顶级子键 |
| `childGroups()` | `QStringList childGroups(Qgis::SettingsOrigin origin = ...) const` | 返回顶级子组 |
| `globalChildGroups()` | `QStringList globalChildGroups() const` | 返回全局设置中的子组 |
| `origin()` | `Qgis::SettingsOrigin origin(const QString &key) const` | 返回设置来源 (Since 3.30) |
| `fileName()` | `QString fileName() const` | 返回设置文件路径 |
| `prefixedKey()` | `QString prefixedKey(const QString &key, Section section) const` | 返回清理并添加前缀的键 |

### 5.5 其他

| 方法 | 签名 | 描述 |
|------|------|------|
| `sync()` | `void sync()` | 同步到永久存储 |
| `clear()` | `void clear()` | 清除所有用户设置 |

## 6. 静态方法

| 方法 | 签名 | 描述 |
|------|------|------|
| `globalSettingsPath()` | `static QString globalSettingsPath()` | 返回全局设置文件路径 |
| `setGlobalSettingsPath()` | `static bool setGlobalSettingsPath(const QString &path)` | 设置全局设置文件路径 |

> **注意**: `defaultFormat()`/`setDefaultFormat()` 继承自 QSettings。`setSectionValue()`/`sectionValue()` 不存在 — 使用 `setValue(key, value, section)`。

## 7. 信号

`QgsSettings` 继承自 `QObject` 但**未定义任何信号**。

## 8. 代码示例

### 示例 1: 插件设置基本操作
```python
from qgis.core import QgsSettings

settings = QgsSettings()

# 设置值
settings.setValue("myPlugin/mySetting", 42)
settings.setValue("myPlugin/windowSize", "800x600")

# 读取值(带默认值)
value = settings.value("myPlugin/mySetting", 0).toInt()
size = settings.value("myPlugin/windowSize", "default").toString()

# 检查键是否存在
if settings.contains("myPlugin/mySetting"):
    print("设置存在")
```

### 示例 2: 使用组
```python
settings = QgsSettings()
settings.beginGroup("myPlugin")
try:
    settings.setValue("setting1", 1)
    settings.setValue("setting2", 2)
    keys = settings.childKeys()
    current_group = settings.group()  # "myPlugin"
finally:
    settings.endGroup()
```

### 示例 3: 使用数组和分区
```python
settings = QgsSettings()

# 写入数组
settings.beginWriteArray("items")
for i in range(5):
    settings.setArrayIndex(i)
    settings.setValue("name", f"Item {i}")
settings.endArray()

# 读取数组
size = settings.beginReadArray("items")
for i in range(size):
    settings.setArrayIndex(i)
    name = settings.value("name").toString()
settings.endArray()

# 使用 Section 分区
settings.setValue("mySetting", "hello", QgsSettings.Core)
val = settings.value("mySetting", "", QgsSettings.Core).toString()
```

### 示例 4: 枚举值
```python
settings = QgsSettings()
# 设置枚举值(保存为字符串)
settings.setEnumValue("myEnumSetting", MyEnum.OptionB)
# 读取枚举值
val = settings.enumValue("myEnumSetting", MyEnum.OptionA)
```

## 9. 源文件

- GitHub: https://github.com/qgis/QGIS/blob/master/src/core/settings/qgssettings.h
- 源码浏览: https://api.qgis.org/api/3.34/qgssettings_8h_source.html

## 10. 交叉引用

| 相关类 | 说明 |
|--------|------|
| `QSettings` | Qt 基础设置类(QgsSettings 组合两个 QSettings) |
| `Qgis::SettingsOrigin` | 设置来源枚举 |
| `QgsSettingsEntryAbstract` | 设置条目基类(更高级的设置 API) |
| `QgsProject` | 项目级设置 |
