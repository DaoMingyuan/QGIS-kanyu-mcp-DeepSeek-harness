# QgsApplication (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgsapplication.h`

## 类用途

`QgsApplication` 继承自 `QApplication`，是 QGIS 的应用单例类，提供对 QGIS 特定资源（如主题路径、数据库路径、插件路径、设置目录等）的访问。它隐藏了平台相关的路径信息，为引用 QGIS 特定文件提供可移植的方式。在实例化时应替代 `QApplication`，并通过 `initQgis()` 加载 provider、`exitQgis()` 清理资源。大多数方法为静态方法，符合 `QApplication` 的设计模式。

## 继承链

```
QApplication (Qt)
  └── QgsApplication
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsapplication.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/qgsapplication.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsApplication.html

## 关键枚举

### `Cursor` 枚举
定义 QGIS 自定义光标常量：

| 枚举值 | 说明 |
|--------|------|
| `ZoomIn` | 放大 |
| `ZoomOut` | 缩小 |
| `Identify` | 识别 |
| `CrossHair` | 精确识别画布上的点 |
| `CapturePoint` | 选择并捕获点或要素 |
| `Select` | 选择矩形 |
| `Sampler` | 颜色/值拾取器 |

### `endian_t` 枚举
| 枚举值 | 值 | 说明 |
|--------|----|------|
| `XDR` | 0 | 大端序 |
| `NDR` | 1 | 小端序 |

### `StyleSheetType` 枚举
| 枚举值 | 说明 |
|--------|------|
| `Qt` | Qt GUI 控件样式表 |
| `WebBrowser` | Web 浏览器样式表 |

## 关键信号

```cpp
void customVariablesChanged();
void localeChanged();
void nullRepresentationChanged();
void preNotify(QObject *receiver, QEvent *event, bool *done);
void requestForTranslatableObjects(QgsTranslationContext *translationContext);
```

## 重要公共方法（完整 C++ 签名）

### 构造与析构

```cpp
QgsApplication(int &argc, char **argv, bool GUIenabled,
               const QString &profileFolder = QString(),
               const QString &platformName = "external");
~QgsApplication() override;
```

### 用户重点关注的方法

```cpp
static void setPrefixPath(const QString &prefixPath, bool useDefaultPaths = false);
static QString prefixPath();
static QString pkgDataPath();
static void setPkgDataPath(const QString &pkgDataPath);
static QString pluginPath();
static void setPluginPath(const QString &pluginPath);
static QString showSettings();
static void initQgis();
static void exitQgis();
static QgsApplication *instance();
static QString qgisSettingsDirPath();
static QString qgisUserDatabaseFilePath();
static QString platform();
static QString buildOutputPath();
static QString themeName();
static void setThemeName(const QString &themeName);
static void init(QString profileFolder = QString());
static QString qgisMasterDatabaseFilePath();
static QString qgisAuthDatabaseFilePath();
static QString srsDatabaseFilePath();
```

### 主题与图标方法

```cpp
static QString activeThemePath();
static QString defaultThemePath();
static QIcon getThemeIcon(const QString &name,
                          const QColor &fillColor = QColor(),
                          const QColor &strokeColor = QColor());
static QPixmap getThemePixmap(const QString &name,
                              const QColor &foreColor = QColor(),
                              const QColor &backColor = QColor(),
                              int size = 16);
static QCursor getThemeCursor(Cursor cursor);
static QString iconPath(const QString &iconFile);
static void setUITheme(const QString &themeName);
```

### 路径与文件方法

```cpp
static QString libraryPath();
static QString libexecPath();
static QString i18nPath();
static QString iconsPath();
static QString metadataPath();
static QString splashPath();
static QString serverResourcesPath();
static QString buildSourcePath();
static QString defaultStylePath();
static QString userStylePath();
static QString userThemesFolder();
static QString defaultThemesFolder();
static QStringList svgPaths();
static void setSvgPaths(const QStringList &svgPaths);
static QStringList layoutTemplatePaths();
static QString qmlImportPath();
```

### 路径转换方法

```cpp
static QString absolutePathToRelativePath(const QString &apath, const QString &targetPath);
static QString relativePathToAbsolutePath(const QString &rpath, const QString &targetPath);
static QString resolvePkgPath();
```

### 区域设置与翻译

```cpp
static QString locale();
static void setLocale(const QLocale &locale);
static QString translation();
static void setTranslation(const QString &translation);
void collectTranslatableObjects(QgsTranslationContext *translationContext);
```

### 其他重要方法

```cpp
static QgsApplication::endian_t endian();
static bool isRunningFromBuildDir();
static int maxThreads();
static void setMaxThreads(int maxThreads);
static QString applicationFullName();
static QString nullRepresentation();
static void setNullRepresentation(const QString &nullRepresentation);
static QVariantMap customVariables();
static void setCustomVariable(const QString &name, const QVariant &value);
static void setCustomVariables(const QVariantMap &customVariables);
static bool createDatabase(QString *errorMessage = nullptr);
static bool createThemeFolder();
static int maxConcurrentConnectionsPerPool();
static int scaleIconSize(int standardSize, bool applyDevicePixelRatio = false);
static QString osName();
static QString userLoginName();
static QString userFullName();
static int systemMemorySizeMb();
bool event(QEvent *event) override;
bool notify(QObject *receiver, QEvent *event) override;
```

### 注册表（Registry）方法

```cpp
static QgsProcessingRegistry *processingRegistry();
static QgsRendererRegistry *rendererRegistry();
static QgsColorSchemeRegistry *colorSchemeRegistry();
static QgsCoordinateReferenceSystemRegistry *coordinateReferenceSystemRegistry();
static QgsProviderRegistry *providerRegistry();
static QgsAuthManager *authManager();
static QgsBookmarkManager *bookmarkManager();
static QgsSymbolLayerRegistry *symbolLayerRegistry();
static QgsDataItemProviderRegistry *dataItemProviderRegistry();
static QgsProjectStorageRegistry *projectStorageRegistry();
static QgsLayoutItemRegistry *layoutItemRegistry();
static QgsNumericFormatRegistry *numericFormatRegistry();
static QgsPaintEffectRegistry *paintEffectRegistry();
```

## 静态公共属性

```cpp
static const char *QGIS_APPLICATION_NAME = "QGIS3";
static const char *QGIS_ORGANIZATION_DOMAIN = "qgis.org";
static const char *QGIS_ORGANIZATION_NAME = "QGIS";
```

## C++ 代码示例

### 示例 1：初始化 QGIS 应用（独立程序）

```cpp
#include <qgsapplication.h>

int main(int argc, char **argv)
{
    // 创建 QgsApplication 实例（替代 QApplication）
    QgsApplication app(argc, argv, true);

    // 设置前缀路径（QGIS 安装目录）
    QgsApplication::setPrefixPath("/usr", true);

    // 初始化 QGIS：加载 providers 等
    QgsApplication::initQgis();

    // 在此处执行 QGIS 相关操作...
    qDebug() << "QGIS version:" << Qgis::version();
    qDebug() << "Plugin path:" << QgsApplication::pluginPath();
    qDebug() << "Settings dir:" << QgsApplication::qgisSettingsDirPath();

    // 清理
    QgsApplication::exitQgis();
    return 0;
}
```

### 示例 2：获取主题图标与路径

```cpp
// 获取当前主题名
QString theme = QgsApplication::themeName();

// 获取图标
QIcon icon = QgsApplication::getThemeIcon("/mActionOpen.svg");

// 获取默认样式路径
QString stylePath = QgsApplication::defaultStylePath();

// 打印应用设置摘要
qDebug() << QgsApplication::showSettings();
```

## 交叉引用

- `QgsProject` — 项目管理单例（通过 `QgsProject::instance()`）
- `QgsProviderRegistry` — 数据提供者注册表
- `QgsProcessingRegistry` — 处理算法注册表
- `QgsCoordinateReferenceSystemRegistry` — CRS 注册表
- `Qgis` — 全局命名空间（版本号、枚举等）

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。`QgsApplication` 是整个 QGIS 应用的根，初始化时必须在任何其他 QGIS 类使用前调用 `initQgis()`，退出前调用 `exitQgis()`。
