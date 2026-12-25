# QgsCoordinateReferenceSystem

> **库**: qgis.core | **头文件**: `#include <qgscoordinatereferencesystem.h>` (位于 `src/core/proj/`)
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub**: https://github.com/qgis/QGIS/blob/master/src/core/proj/qgscoordinatereferencesystem.h
> **API**: https://api.qgis.org/api/3.34/classQgsCoordinateReferenceSystem.html

## 1. 类用途

表示坐标参考系统(CRS)。CRS 可通过 WKT、PROJ 字符串或权威机构+代码(如 EPSG:4326)定义。QGIS 自带内部 CRS 数据库(SQLite),内部使用 PROJ 库进行坐标变换。

两种常见类型:
- **地理坐标系统**: 基于大地基准面,经纬度坐标(度),如 WGS 84
- **投影坐标系统**: 基于大地基准面,投影到平面,米/英尺为单位,如 UTM

## 2. 继承链

```
QgsCoordinateReferenceSystem  (Q_GADGET, 无基类, 隐式共享 Since 2.16)
```

## 3. 关键枚举

### CrsType
| 值 | 描述 |
|----|------|
| `InternalCrsId` | QGIS 本地 SQLite 内部 ID |
| `PostgisCrsId` | PostGIS SRID (**已弃用**) |
| `EpsgCrsId` | EPSG 代码 |

### IdentifierType (Since 3.10.3)
| 值 | 描述 |
|----|------|
| `ShortString` | 高度缩写字符串 |
| `MediumString` | 中等长度(推荐) |
| `FullString` | 完整定义 |

### WktVariant
| 值 | 描述 |
|----|------|
| `WKT1_GDAL` | GDAL 传统 WKT1 |
| `WKT1_ESRI` | ESRI WKT1 |
| `WKT2_2015` / `WKT2_2015_SIMPLIFIED` | ISO 19162:2015 |
| `WKT2_2019` / `WKT2_2019_SIMPLIFIED` | ISO 19162:2019 |
| `WKT_PREFERRED` | 首选(当前为 WKT2_2019) |
| `WKT_PREFERRED_SIMPLIFIED` | 首选简化 |
| `WKT_PREFERRED_GDAL` | GDAL 首选 |

## 4. 构造函数

| 构造函数 | 签名 | 描述 |
|----------|------|------|
| 默认 | `QgsCoordinateReferenceSystem()` | 构造无效 CRS |
| 从字符串 | `explicit QgsCoordinateReferenceSystem(const QString &definition)` | 从字符串定义构造(自动识别格式) |
| 从ID(弃用) | `Q_DECL_DEPRECATED explicit QgsCoordinateReferenceSystem(long id, CrsType type = PostgisCrsId)` | 通过 ID+类型构造 |
| 拷贝 | `QgsCoordinateReferenceSystem(const QgsCoordinateReferenceSystem &srs)` | 拷贝构造 |

字符串定义支持格式: `"EPSG:<code>"`, `"POSTGIS:<srid>"`, `"INTERNAL:<srsid>"`, `"PROJ:<proj>"`, `"WKT:<wkt>"`

## 5. 公共方法

### 5.1 创建/初始化

| 方法 | 签名 | 描述 |
|------|------|------|
| `createFromOgcWmsCrs()` | `bool createFromOgcWmsCrs(const QString &crs)` | 从 OGC WMS 格式设置(如 "EPSG:4326") |
| `createFromSrid()` | `bool createFromSrid(long srid)` | 从 PostGIS SRID 设置(**已弃用**) |
| `createFromSrsId()` | `bool createFromSrsId(long srsId)` | 从内部 QGIS CRS ID 设置 |
| `createFromWkt()` | `bool createFromWkt(const QString &wkt)` | 从 WKT 设置 |
| `createFromProj()` | `bool createFromProj(const QString &projString, bool identify = true)` | 从 PROJ 字符串设置 (Since 3.10.3) |
| `createFromString()` | `bool createFromString(const QString &definition)` | 从字符串设置(自动识别格式) |
| `createFromUserInput()` | `bool createFromUserInput(const QString &definition)` | 从多种文本格式设置 |

### 5.2 属性查询

| 方法 | 签名 | 描述 |
|------|------|------|
| `authid()` | `QString authid() const` | 返回权威标识符(如 "EPSG:4326") |
| `description()` | `QString description() const` | 返回描述性名称(如 "WGS 84") |
| `projectionAcronym()` | `QString projectionAcronym() const` | 返回投影缩写 |
| `ellipsoidAcronym()` | `QString ellipsoidAcronym() const` | 返回椭球缩写 |
| `isGeographic()` | `bool isGeographic() const` | 是否为地理 CRS |
| `isValid()` | `bool isValid() const` | 是否有效 |
| `mapUnits()` | `Qgis::DistanceUnit mapUnits() const` | 返回投影单位 |
| `srsid()` | `long srsid() const` | 返回内部 CRS ID |
| `postgisSrid()` | `long postgisSrid() const` | 返回 PostGIS SRID |
| `isDynamic()` | `bool isDynamic() const` | 是否为动态 CRS (Since 3.20) |
| `hasAxisInverted()` | `bool hasAxisInverted() const` | 轴顺序是否反转 |
| `bounds()` | `QgsRectangle bounds() const` | CRS 可用区域边界 (Since 3.0) |
| `axisOrdering()` | `QList<Qgis::CrsAxisDirection> axisOrdering() const` | 轴方向列表 (Since 3.26) |
| `coordinateEpoch()` | `double coordinateEpoch() const` | 坐标历元(十进制年) (Since 3.20) |
| `celestialBodyName()` | `QString celestialBodyName() const` | 天体名称 (Since 3.20, 需 PROJ 8.1+) |

### 5.3 输出/转换

| 方法 | 签名 | 描述 |
|------|------|------|
| `toWkt()` | `QString toWkt(WktVariant variant = WKT1_GDAL, bool multiline = false, int indentationWidth = 4) const` | 返回 WKT 表示 |
| `toProj()` | `QString toProj() const` | 返回 PROJ 字符串 (Since 3.10.3) |
| `toOgcUri()` | `QString toOgcUri() const` | 返回 OGC URI (Since 3.30) (**注意**: 不是 toOgcWmsCrs()) |
| `toGeographicCrs()` | `QgsCoordinateReferenceSystem toGeographicCrs() const` | 返回关联的地理 CRS (Since 3.24) |
| `userFriendlyIdentifier()` | `QString userFriendlyIdentifier(IdentifierType type = MediumString) const` | 用户友好标识符 |

### 5.4 验证与管理

| 方法 | 签名 | 描述 |
|------|------|------|
| `validate()` | `void validate()` | 验证 CRS,无效则调用验证函数或分配 WGS84 |
| `setCoordinateEpoch()` | `void setCoordinateEpoch(double epoch)` | 设置坐标历元 (Since 3.20) |
| `readXml()` | `bool readXml(const QDomNode &node)` | 从 DOM 节点恢复 |
| `writeXml()` | `bool writeXml(QDomNode &node, QDomDocument &doc) const` | 存储到 DOM 节点 |
| `saveAsUserCrs()` | `long saveAsUserCrs(const QString &name, Qgis::CrsDefinitionFormat nativeFormat = ...)` | 保存为自定义 CRS |

### 5.5 运算符

| 运算符 | 描述 |
|--------|------|
| `operator==()` | 比较两个 CRS |
| `operator!=()` | 比较不等 |
| `operator=()` | 赋值 |
| `operator QVariant()` | 构造 QVariant |
| `operator<()`, `<=`, `>`, `>=` | 排序比较 |

## 6. 静态方法

| 方法 | 签名 | 描述 |
|------|------|------|
| `fromEpsgId()` | `static QgsCoordinateReferenceSystem fromEpsgId(long epsg)` | 从 EPSG ID 创建 |
| `fromOgcWmsCrs()` | `static QgsCoordinateReferenceSystem fromOgcWmsCrs(const QString &ogcCrs)` | 从 OGC WMS 格式创建 |
| `fromProj()` | `static QgsCoordinateReferenceSystem fromProj(const QString &proj)` | 从 PROJ 字符串创建 (Since 3.10.3) |
| `fromWkt()` | `static QgsCoordinateReferenceSystem fromWkt(const QString &wkt)` | 从 WKT 创建 |
| `fromSrsId()` | `static QgsCoordinateReferenceSystem fromSrsId(long srsId)` | 从 SRS ID 创建 |
| `recentCoordinateReferenceSystems()` | `static QList<QgsCoordinateReferenceSystem> recentCoordinateReferenceSystems()` | 返回最近使用的 CRS 列表(**注意**: 不是 recentWmsCrs()) |
| `pushRecentCoordinateReferenceSystem()` | `static void pushRecentCoordinateReferenceSystem(const QgsCoordinateReferenceSystem &crs)` | 推送到最近列表 |
| `clearRecentCoordinateReferenceSystems()` | `static void clearRecentCoordinateReferenceSystems()` | 清除最近列表 (Since 3.32) |
| `removeRecentCoordinateReferenceSystem()` | `static void removeRecentCoordinateReferenceSystem(const QgsCoordinateReferenceSystem &crs)` | 移除指定 CRS |
| `invalidateCache()` | `static void invalidateCache(bool disableCache = false)` | 清除内部缓存 |
| `validSrsIds()` | `static QList<long> validSrsIds()` | 返回所有有效 SRS ID |
| `setCustomCrsValidation()` | `static void setCustomCrsValidation(CUSTOM_CRS_VALIDATION f)` | 设置自定义验证函数 |
| `syncDatabase()` | `static int syncDatabase()` | 同步数据库 PROJ 参数 |

> **注意**: 不存在 `isProjected()` — 使用 `!isGeographic()` 间接判断。不存在 `findMatches()`。

## 7. 信号

无 Qt 信号。

## 8. 代码示例

### 示例 1: 创建 CRS
```python
from qgis.core import QgsCoordinateReferenceSystem

# 方法 1: 从 EPSG 创建
crs = QgsCoordinateReferenceSystem("EPSG:4326")
# 或
crs = QgsCoordinateReferenceSystem.fromEpsgId(4326)

# 方法 2: 从 WKT 创建
crs = QgsCoordinateReferenceSystem.fromWkt('GEOGCS["WGS 84",...]')

# 验证和查询
if crs.isValid():
    print(f"AuthID: {crs.authid()}")        # EPSG:4326
    print(f"Description: {crs.description()}")  # WGS 84
    print(f"Is geographic: {crs.isGeographic()}")  # True
    print(f"Map units: {crs.mapUnits()}")
    print(f"PROJ: {crs.toProj()}")
    print(f"WKT: {crs.toWkt()}")
```

### 示例 2: 获取图层 CRS
```python
layer = iface.activeLayer()
crs = layer.crs()
print(f"Layer CRS: {crs.authid()} - {crs.description()}")
if not crs.isGeographic():
    print("这是一个投影坐标系")
```

## 9. 源文件

- GitHub: https://github.com/qgis/QGIS/blob/master/src/core/proj/qgscoordinatereferencesystem.h
- 源码浏览: https://api.qgis.org/api/3.34/qgscoordinatereferencesystem_8h_source.html

## 10. 交叉引用

| 相关类 | 说明 |
|--------|------|
| `QgsCoordinateTransform` | 使用 CRS 进行坐标变换 |
| `QgsCoordinateTransformContext` | 变换上下文 |
| `QgsProject` | 项目持有 CRS 设置 |
| `QgsMapLayer` | 图层关联 CRS |
| `QgsDatumTransform` | 基准面变换 |
| `QgsProjectionFactors` | 制图属性 |
| `QgsDatumEnsemble` | 基准面集合 (Since 3.20) |
