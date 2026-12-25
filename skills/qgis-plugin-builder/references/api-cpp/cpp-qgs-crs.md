# QgsCoordinateReferenceSystem (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgscoordinatereferencesystem.h`

## 类用途

`QgsCoordinateReferenceSystem` 表示坐标参考系统（CRS），定义具体的地图投影以及不同坐标参考系统之间的转换。该类支持隐式共享，可直接转换为 `QVariant`。CRS 可从 EPSG 代码、OGC WMS CRS 字符串、WKT、PROJ 字符串、QGIS 内部 SRS ID 等多种格式创建。

## 继承链

```
(独立类 — 无父类，支持隐式共享)
QgsCoordinateReferenceSystem
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/qgscoordinatereferencesystem.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/qgscoordinatereferencesystem.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsCoordinateReferenceSystem.html

## 关键枚举

### `CrsType`
```cpp
enum CrsType {
    InternalCrsId,   // QGIS 内部 SQLite 数据库 ID
    PostgisCrsId,    // PostGIS SRID（已弃用）
    EpsgCrsId        // EPSG 代码
};
```

### `IdentifierType` (Since 3.10.3)
```cpp
enum IdentifierType {
    ShortString,    // 高度缩写的字符串
    MediumString,   // 中等长度，推荐通用
    FullString      // 完整定义
};
```

### `WktVariant` (PROJ >= 6)
```cpp
enum WktVariant {
    WKT1_GDAL,
    WKT1_ESRI,
    WKT2_2015,
    WKT2_2015_SIMPLIFIED,
    WKT2_2018,                // WKT2_2019 别名
    WKT2_2018_SIMPLIFIED,     // WKT2_2019_SIMPLIFIED 别名
    WKT2_2019,
    WKT2_2019_SIMPLIFIED,
    WKT_PREFERRED = WKT2_2019,
    WKT_PREFERRED_SIMPLIFIED = WKT2_2019_SIMPLIFIED,
    WKT_PREFERRED_GDAL = WKT2_2019
};
```

## 重要公共方法（完整 C++ 签名）

### 构造函数

```cpp
QgsCoordinateReferenceSystem();
explicit QgsCoordinateReferenceSystem(const QString &definition);
Q_DECL_DEPRECATED explicit QgsCoordinateReferenceSystem(long id, CrsType type = PostgisCrsId);
QgsCoordinateReferenceSystem(const QgsCoordinateReferenceSystem &srs);
~QgsCoordinateReferenceSystem();
```

### CRS 创建与设置方法

```cpp
static Q_INVOKABLE QgsCoordinateReferenceSystem fromEpsgId(long epsg);
static QgsCoordinateReferenceSystem fromOgcWmsCrs(const QString &ogcCrs);
static QgsCoordinateReferenceSystem fromProj(const QString &proj);
static QgsCoordinateReferenceSystem fromProjObject(PJ *object);
static QgsCoordinateReferenceSystem fromSrsId(long srsId);
static QgsCoordinateReferenceSystem fromWkt(const QString &wkt);

bool createFromOgcWmsCrs(const QString &crs);
Q_DECL_DEPRECATED bool createFromSrid(long srid);
bool createFromSrsId(long srsId);
bool createFromWkt(const QString &wkt);
bool createFromProj(const QString &projString, bool identify = true);
bool createFromProjObject(PJ *object);
bool createFromString(const QString &definition);
bool createFromUserInput(const QString &definition);
Q_DECL_DEPRECATED bool createFromId(long id, CrsType type = PostgisCrsId);
```

### 属性查询方法

```cpp
QString authid() const;
QString description() const;
bool isGeographic() const;
bool isDynamic() const;
bool isValid() const;
Qgis::DistanceUnit mapUnits() const;
Qgis::CrsDefinitionFormat nativeFormat() const;
bool hasAxisInverted() const;
QString projectionAcronym() const;
QString ellipsoidAcronym() const;
long postgisSrid() const;
long srsid() const;
Qgis::CrsType type() const;
QString geographicCrsAuthId() const;
QString celestialBodyName() const;
double coordinateEpoch() const;
QgsRectangle bounds() const;
QList<Qgis::CrsAxisDirection> axisOrdering() const;
QString userFriendlyIdentifier(IdentifierType type = MediumString) const;
```

> **注意**: 文档中未列出 `isProjected()` 方法。可用 `isGeographic()` 判断是否为地理坐标系（地理坐标系返回 `true`，投影坐标系返回 `false`）。

### 输出与转换方法

```cpp
QString toWkt(WktVariant variant = WKT1_GDAL,
               bool multiline = false, int indentationWidth = 4) const;
QString toProj() const;
QString toOgcUri() const;
QgsCoordinateReferenceSystem toGeographicCrs() const;
operator QVariant() const;
```

### 操作与信息方法

```cpp
QgsProjOperation operation() const;
QgsDatumEnsemble datumEnsemble() const;
QgsProjectionFactors factors(const QgsPoint &point) const;
Q_DECL_DEPRECATED long findMatchingProj();
void updateDefinition();
```

### 验证方法

```cpp
void validate();
void setValidationHint(const QString &html);
QString validationHint() const;
```

### XML 序列化

```cpp
bool readXml(const QDomNode &node);
bool writeXml(QDomNode &node, QDomDocument &doc) const;
```

### 自定义 CRS 管理

```cpp
long saveAsUserCrs(const QString &name,
                   Qgis::CrsDefinitionFormat nativeFormat = Qgis::CrsDefinitionFormat::Wkt);
void setNativeFormat(Qgis::CrsDefinitionFormat format);
void setCoordinateEpoch(double epoch);
```

### 运算符重载

```cpp
QgsCoordinateReferenceSystem &operator=(const QgsCoordinateReferenceSystem &srs);
bool operator==(const QgsCoordinateReferenceSystem &srs) const;
bool operator!=(const QgsCoordinateReferenceSystem &srs) const;
```

### 静态实用方法

```cpp
static void clearRecentCoordinateReferenceSystems();
static CUSTOM_CRS_VALIDATION customCrsValidation();
static void setCustomCrsValidation(CUSTOM_CRS_VALIDATION f);
static void invalidateCache(bool disableCache = false);
static void pushRecentCoordinateReferenceSystem(const QgsCoordinateReferenceSystem &crs);
static QList<QgsCoordinateReferenceSystem> recentCoordinateReferenceSystems();
static void removeRecentCoordinateReferenceSystem(const QgsCoordinateReferenceSystem &crs);
static QList<long> validSrsIds();
static int syncDatabase();
```

## 属性（Properties）

```cpp
QString authid;
QString description;
bool isGeographic;
Qgis::DistanceUnit mapUnits;
```

## CRS 定义格式说明

| 格式 | 示例 | 说明 |
|------|------|------|
| Authority:Code | `EPSG:4326` | 最常用，如 WGS84 |
| OGC URN | `urn:ogc:def:crs:OGC:1.3:CRS84` | OGC 标准扩展格式 |
| PROJ string | `+proj=longlat +datum=WGS84 +no_defs` | PROJ 库原生格式 |
| WKT | `GEOGCS["WGS 84", ...]` | OGC 定义格式 |

### `createFromString()` 支持的前缀
- `"EPSG:<code>"` — 通过 `createFromOgcWms()` 处理
- `"POSTGIS:<srid>"` — 通过 `createFromSrid()` 处理
- `"INTERNAL:<srsid>"` — 通过 `createFromSrsId()` 处理
- `"PROJ:<proj>"` — 通过 `createFromProj()` 处理
- `"WKT:<wkt>"` — 通过 `createFromWkt()` 处理
- 无前缀 — 默认假定为 WKT 定义

## C++ 代码示例

### 示例 1：创建 CRS 并查询属性

```cpp
#include <qgscoordinatereferencesystem.h>

// 通过 EPSG 代码创建（WGS84）
QgsCoordinateReferenceSystem crs = QgsCoordinateReferenceSystem::fromEpsgId(4326);

if (crs.isValid()) {
    qDebug() << "Auth ID:" << crs.authid();              // "EPSG:4326"
    qDebug() << "Description:" << crs.description();     // "WGS 84"
    qDebug() << "Is geographic:" << crs.isGeographic();  // true
    qDebug() << "Map units:" << static_cast<int>(crs.mapUnits());  // Degrees
    qDebug() << "Projection:" << crs.projectionAcronym();
    qDebug() << "PROJ:" << crs.toProj();
}

// 通过 OGC WMS CRS 创建（Web Mercator）
QgsCoordinateReferenceSystem webMerc =
    QgsCoordinateReferenceSystem::fromOgcWmsCrs("EPSG:3857");

// 通过 WKT 创建
QString wkt = "GEOGCS[\"WGS 84\",DATUM[...]]";
QgsCoordinateReferenceSystem fromWkt = QgsCoordinateReferenceSystem::fromWkt(wkt);
```

### 示例 2：坐标变换

```cpp
#include <qgscoordinatetransform.h>
#include <qgspointxy.h>
#include <qgsproject.h>

QgsCoordinateReferenceSystem srcCrs = QgsCoordinateReferenceSystem::fromEpsgId(4326);
QgsCoordinateReferenceSystem destCrs = QgsCoordinateReferenceSystem::fromEpsgId(3857);

QgsCoordinateTransform transform(srcCrs, destCrs,
                                  QgsProject::instance()->transformContext());

QgsPointXY point(10.0, 50.0);
try {
    QgsPointXY transformed = transform.transform(point);
    qDebug() << "Transformed:" << transformed.x() << transformed.y();
} catch (const QgsCsException &e) {
    qWarning() << "Transform failed:" << e.what();
}
```

## 交叉引用

- `QgsCoordinateTransform` — 坐标变换
- `QgsCoordinateTransformContext` — 变换上下文
- `QgsCoordinateReferenceSystemRegistry` — CRS 注册表
- `QgsProjOperation` — PROJ 操作信息
- `QgsDatumEnsemble` — 基准集合
- `Qgis::DistanceUnit` — 距离单位枚举
- `Qgis::CrsDefinitionFormat` — CRS 定义格式

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。内部 QGIS CRS ID 不保证永久不变，建议使用 EPSG 代码或 WKT 描述 CRS 以保证可移植性。

