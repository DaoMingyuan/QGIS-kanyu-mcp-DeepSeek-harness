# QgsGeometry

> **库**: qgis.core (core library)
> **头文件**: `#include <qgsgeometry.h>` (位于 `src/core/geometry/`)
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub 源码**: https://github.com/qgis/QGIS/blob/master/src/core/geometry/qgsgeometry.h
> **API 文档**: https://api.qgis.org/api/3.34/classQgsGeometry.html

## 1. 类用途与描述

`QgsGeometry` 类封装了 geometries（几何图形），是 QGIS 中所有几何操作的统一入口。它使用隐式共享机制管理内部的 `QgsAbstractGeometry` 指针。

`QgsGeometry` 本身是对 `QgsAbstractGeometry` 的浅封装，真正的几何实现类包括：
- `QgsPoint` — 点
- `QgsMultiPoint` — 多点
- `QgsLineString` — 线
- `QgsMultiLineString` — 多线
- `QgsPolygon` — 多边形
- `QgsMultiPolygon` — 多多边形
- `QgsGeometryCollection` — 几何集合

## 2. 继承链

```
QgsGeometry  (Q_GADGET, 无基类继承, 隐式共享)
```

- 使用 `Q_GADGET` 宏，支持 `Q_PROPERTY` 但不引入信号/槽机制
- 标记为 `CORE_EXPORT`
- 内部通过 `QgsAbstractGeometry *d` 管理几何数据（非 shared pointer，自行管理所有权）

## 3. 关键枚举

`QgsGeometry` 类本身没有定义公共枚举。几何类型相关枚举定义在 `Qgis` 命名空间中。

### Qgis::GeometryType（在 Qgis 命名空间中）

| 值 | 描述 |
|----|------|
| `Point` | 点几何 |
| `Line` | 线几何 |
| `Polygon` | 面几何 |
| `Unknown` | 未知类型 |
| `Null` | 无几何 |

### Qgis::WkbType（在 Qgis 命名空间中，部分常用值）

| 值 | 描述 |
|----|------|
| `Point` | WKB 点 |
| `LineString` | WKB 线 |
| `Polygon` | WKB 多边形 |
| `MultiPoint` | WKB 多点 |
| `MultiLineString` | WKB 多线 |
| `MultiPolygon` | WKB 多多边形 |
| `GeometryCollection` | WKB 几何集合 |

## 4. 属性 (Q_PROPERTY)

| 属性名 | 类型 | 可读 | 可写 |
|--------|------|------|------|
| `wkbType` | `Qgis::WkbType` | 是 | 否 |
| `wkt` | `QString` | 是 | 否 |

## 5. 构造函数

| 构造函数 | 签名 | 描述 |
|----------|------|------|
| [1/4] 默认 | `QgsGeometry()` | 构造空几何 |
| [2/4] 从 WKB | `QgsGeometry(const QByteArray &wkb)` | 从 WKB 字节构造 |
| [3/4] 从抽象几何 | `QgsGeometry(QgsAbstractGeometry *geom)` | 从抽象几何对象构造（接管所有权） |
| [4/4] 拷贝 | `QgsGeometry(const QgsGeometry &rhs)` | 拷贝构造 |
| 析构 | `~QgsGeometry()` | 析构函数 |

## 6. 公共方法

### 6.1 几何类型查询

| 方法 | 签名 | 描述 |
|------|------|------|
| `type()` | `Qgis::GeometryType type() const` | 返回几何类型 |
| `wkbType()` | `Qgis::WkbType wkbType() const` | 返回 WKB 类型 |
| `isNull()` | `bool isNull() const` | 是否为空几何（无底层数据） |
| `isEmpty()` | `bool isEmpty() const` | 是否为空（有类型但无坐标） |
| `isMultipart()` | `bool isMultipart() const` | 是否为多部件几何 |
| `is3D()` | `bool is3D() const` | 是否有 Z 值 |
| `isMeasure()` | `bool isMeasure() const` | 是否有 M 值 |
| `constGet()` | `const QgsAbstractGeometry* constGet() const` | 返回底层抽象几何指针 |
| `get()` | `QgsAbstractGeometry* get()` | 返回底层抽象几何指针（可修改） |

### 6.2 序列化 / 反序列化

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `asWkb()` | `QByteArray asWkb(QgsAbstractGeometry::WkbFlags flags = ...) const` | 导出为 WKB 字节 | 3.0 |
| `asWkt()` | `QString asWkt(int precision = 17) const` | 导出为 WKT 字符串 | - |
| `asJson()` | `QString asJson(int precision = 17) const` | 导出为 GeoJSON 字符串 | - |
| `asGml()` | `QString asGml(int precision = 17, ...) const` | 导出为 GML | - |
| `fromWkb()` | `bool fromWkb(const QByteArray &wkb)` | 从 WKB 字节设置几何 | - |
| `fromWkt()` | `bool fromWkt(const QString &wkt)` | 从 WKT 字符串设置几何 | - |

### 6.3 静态工厂方法

| 方法 | 签名 | 描述 |
|------|------|------|
| `fromWkt()` | `static QgsGeometry fromWkt(const QString &wkt)` | 从 WKT 创建几何 |
| `fromPointXY()` | `static QgsGeometry fromPointXY(const QgsPointXY &point)` | 从 QgsPointXY 创建点几何 |
| `fromMultiPointXY()` | `static QgsGeometry fromMultiPointXY(const QgsMultiPointXY &points)` | 创建多点几何 |
| `fromPolylineXY()` | `static QgsGeometry fromPolylineXY(const QgsPolylineXY &polyline)` | 创建线几何 |
| `fromMultiPolylineXY()` | `static QgsGeometry fromMultiPolylineXY(const QgsMultiPolylineXY &multiline)` | 创建多线几何 |
| `fromPolygonXY()` | `static QgsGeometry fromPolygonXY(const QgsPolygonXY &polygon)` | 创建多边形几何 |
| `fromMultiPolygonXY()` | `static QgsGeometry fromMultiPolygonXY(const QgsMultiPolygonXY &multipoly)` | 创建多多边形几何 |
| `fromRect()` | `static QgsGeometry fromRect(const QgsRectangle &rect)` | 从矩形创建多边形几何 |

### 6.4 空间关系

| 方法 | 签名 | 描述 |
|------|------|------|
| `intersects(rect)` | `bool intersects(const QgsRectangle &r) const` | 是否与矩形相交 |
| `intersects(geom)` | `bool intersects(const QgsGeometry &geometry) const` | 是否与另一几何相交 |
| `contains(point)` | `bool contains(const QgsPointXY *p) const` | 是否包含点 |
| `contains(geom)` | `bool contains(const QgsGeometry &geometry) const` | 是否包含另一几何 |
| `disjoint()` | `bool disjoint(const QgsGeometry &geometry) const` | 是否不相交 |
| `equals()` | `bool equals(const QgsGeometry &geometry) const` | 是否相等（几何） |
| `touches()` | `bool touches(const QgsGeometry &geometry) const` | 是否相切 |
| `overlaps()` | `bool overlaps(const QgsGeometry &geometry) const` | 是否重叠 |
| `within()` | `bool within(const QgsGeometry &geometry) const` | 是否在另一几何内部 |
| `crosses()` | `bool crosses(const QgsGeometry &geometry) const` | 是否交叉 |
| `distance()` | `double distance(const QgsGeometry &geom) const` | 到另一几何的距离 |
| `hausdorffDistance()` | `double hausdorffDistance(const QgsGeometry &geom) const` | Hausdorff 距离 |

### 6.5 集合运算

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `intersection()` | `QgsGeometry intersection(const QgsGeometry &geometry) const` | 交集 | 3.0 |
| `combine(geom)` | `QgsGeometry combine(const QgsGeometry &geometry) const` | 并集（**不是** union_） | 3.0 |
| `difference()` | `QgsGeometry difference(const QgsGeometry &geometry) const` | 差集 | 3.0 |
| `symDifference()` | `QgsGeometry symDifference(const QgsGeometry &geometry) const` | 对称差集 | 3.0 |
| `unaryUnion()` | `static QgsGeometry unaryUnion(const QVector<QgsGeometry> &geometries)` | 静态方法：多点并集 | 3.0 |
| `combine(list)` | `QgsGeometry combine(const QVector<QgsGeometry> &geometries)` | 多个几何的并集 | 3.0 |

### 6.6 缓冲区 / 偏移

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `buffer(dist,seg)` | `QgsGeometry buffer(double distance, int segments) const` | 圆形缓冲区 | - |
| `buffer(full)` | `QgsGeometry buffer(double distance, int segments, Qgis::EndCapStyle endCapStyle, Qgis::JoinStyle joinStyle, double miterLimit) const` | 带样式的缓冲区 | - |
| `taperedBuffer()` | `QgsGeometry taperedBuffer(double startWidth, double endWidth, int segments) const` | 锥形缓冲区 | 3.20 |
| `offsetCurve()` | `QgsGeometry offsetCurve(double distance, int segments, Qgis::JoinStyle joinStyle, double miterLimit) const` | 偏移曲线 | - |
| `singleSidedBuffer()` | `QgsGeometry singleSidedBuffer(double distance, int segments, Qgis::BufferSide side, ...) const` | 单侧缓冲区 | 3.0 |

### 6.7 简化 / 平滑

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `simplify()` | `QgsGeometry simplify(double tolerance) const` | Douglas-Peucker 简化 | - |
| `simplifyVW()` | `QgsGeometry simplifyVW(double tolerance) const` | Visvalingam-Whyatt 简化 | 3.0 |
| `smooth()` | `QgsGeometry smooth(unsigned int iterations = 1, double offset = 0.25, ...) const` | 平滑几何 | 3.0 |
| `densifyByCount()` | `QgsGeometry densifyByCount(int additionalNodesPerSegment) const` | 按数量加密顶点 | 3.0 |
| `densifyByDistance()` | `QgsGeometry densifyByDistance(double distance) const` | 按距离加密顶点 | 3.0 |

### 6.8 几何变换

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `centroid()` | `QgsGeometry centroid() const` | 返回质心 | - |
| `pointOnSurface()` | `QgsGeometry pointOnSurface() const` | 返回表面上的点（保证在内部） | - |
| `poleOfInaccessibility()` | `QgsGeometry poleOfInaccessibility(double precision) const` | 不可及极点 | 3.0 |
| `convexHull()` | `QgsGeometry convexHull() const` | 凸包 | - |
| `orientedBoundingBox()` | `QgsGeometry orientedBoundingBox() const` | 最小定向包围盒 | 3.0 |
| `orthogonalize()` | `QgsGeometry orthogonalize(double tolerance = 1.0E-8, ...) const` | 正交化 | 3.0 |
| `triangulate()` | `QgsGeometry triangulate(double tolerance = 0.01, bool edgesOnly = false) const` | 三角化 | 3.0 |
| `makeValid()` | `QgsGeometry makeValid() const` | 修复无效几何 | 3.0 |
| `forceRHR()` | `QgsGeometry forceRHR() const` | 强制右手定则 | 3.6 |
| `removeDuplicateNodes()` | `bool removeDuplicateNodes(double epsilon = ..., bool useZValues = false)` | 移除重复顶点 | 3.0 |

### 6.9 类型转换

| 方法 | 签名 | 描述 |
|------|------|------|
| `convertToType()` | `QgsGeometry convertToType(Qgis::GeometryType destType, bool destMultipart = false) const` | 转换几何类型 |
| `convertToSingleType()` | `QgsGeometry convertToSingleType() const` | 转为单部件 |
| `convertToMultiType()` | `QgsGeometry convertToMultiType() const` | 转为多部件 |

### 6.10 顶点操作

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `vertexAt()` | `QgsPointXY vertexAt(int atVertex) const` | 返回指定索引顶点 | - |
| `moveVertex(x,y,idx)` | `bool moveVertex(double x, double y, int atVertex)` | 移动顶点 | - |
| `insertVertex()` | `bool insertVertex(double x, double y, int beforeVertex)` | 插入顶点 | - |
| `deleteVertex()` | `bool deleteVertex(int atVertex)` | 删除顶点 | - |
| `addPart()` | `bool addPart(const QVector<QgsPointXY> &points, Qgis::GeometryType geomType)` | 添加部件 | 3.0 |
| `removeInteriorRings()` | `QgsGeometry removeInteriorRings(double minimumAllowedArea = -1) const` | 移除内环 | 3.0 |

### 6.11 度量

| 方法 | 签名 | 描述 |
|------|------|------|
| `area()` | `double area() const` | 返回面积 |
| `length()` | `double length() const` | 返回长度 |
| `perimeter()` | `double perimeter() const` | 返回周长 |
| `boundingBox()` | `QgsRectangle boundingBox() const` | 返回包围盒 |
| `boundingBox3D()` | `QgsBox3d boundingBox3D() const` | 返回 3D 包围盒 |

### 6.12 运算符重载

| 运算符 | 签名 | 描述 |
|--------|------|------|
| `operator=()` | `QgsGeometry& operator=(const QgsGeometry &rhs)` | 赋值运算符 |
| `operator==()` | `bool operator==(const QgsGeometry &other) const` | 比较 |
| `operator!=()` | `bool operator!=(const QgsGeometry &other) const` | 不等 |

### 6.13 几何有效性

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `validateGeometry()` | `QVector<QgsGeometry::Error> validateGeometry(Qgis::GeometryValidationEngine method) const` | 验证几何 | 3.0 |
| `isGeosValid()` | `bool isGeosValid() const` | GEOS 有效性检查 | 3.0 |

## 7. 信号

`QgsGeometry` 类**没有定义任何 Qt 信号**。不继承自 `QObject`（使用 `Q_GADGET`）。

## 8. 代码示例

### 示例 1: 创建几何并查询属性

```python
from qgis.core import QgsGeometry, QgsPointXY, QgsRectangle

# 从 WKT 创建
geom = QgsGeometry.fromWkt("POINT(125.6 10.1)")
print(f"Type: {geom.type()}")
print(f"WKB Type: {geom.wkbType()}")
print(f"Is null: {geom.isNull()}")

# 从点创建
point_geom = QgsGeometry.fromPointXY(QgsPointXY(125.6, 10.1))

# 从矩形创建多边形
rect = QgsRectangle(0, 0, 10, 10)
poly_geom = QgsGeometry.fromRect(rect)
print(f"Area: {poly_geom.area()}")
```

### 示例 2: 空间分析与集合运算

```python
from qgis.core import QgsGeometry

# 创建两个多边形
poly1 = QgsGeometry.fromWkt("POLYGON((0 0, 0 10, 10 10, 10 0, 0 0))")
poly2 = QgsGeometry.fromWkt("POLYGON((5 5, 5 15, 15 15, 15 5, 5 5))")

# 空间关系
print(f"Intersects: {poly1.intersects(poly2)}")
print(f"Contains: {poly1.contains(poly2)}")

# 集合运算（注意：使用 combine 而非 union_）
intersection = poly1.intersection(poly2)
union = poly1.combine(poly2)
difference = poly1.difference(poly2)

print(f"Intersection area: {intersection.area()}")
print(f"Union area: {union.area()}")
```

## 9. 源文件

- **头文件**: `qgsgeometry.h`
  - GitHub: https://github.com/qgis/QGIS/blob/master/src/core/geometry/qgsgeometry.h
  - 源码浏览: https://api.qgis.org/api/3.34/qgsgeometry_8h_source.html

## 10. 交叉引用（相关类）

| 相关类 | 关系 | 说明 |
|--------|------|------|
| `QgsAbstractGeometry` | 底层实现 | QgsGeometry 包装的抽象几何基类 |
| `QgsPoint` / `QgsPointXY` | 组成 | 几何的基本点单元 |
| `QgsLineString` | 实现 | 线几何实现类 |
| `QgsPolygon` | 实现 | 多边形几何实现类 |
| `QgsGeometryCollection` | 实现 | 几何集合实现类 |
| `QgsFeature` | 包含 | 要素通过 setGeometry 包含几何 |
| `QgsVectorLayer` | 使用者 | 矢量图层的几何操作 |
| `QgsRectangle` | 关联 | 包围盒 / 空间过滤 |
| `QgsCoordinateTransform` | 变换 | 几何坐标变换 |
| `Qgis::GeometryType` | 枚举 | 几何类型枚举 |
| `Qgis::WkbType` | 枚举 | WKB 类型枚举 |

## 11. 开发注意事项

1. **隐式共享**: QgsGeometry 使用隐式共享，复制成本低，修改时发生深拷贝
2. **方法名注意**: 使用 `combine()` 而非 `union_()` 或 `unite()` 进行并集操作
3. **空几何**: `isNull()` 表示无底层数据，`isEmpty()` 表示有类型但无坐标
4. **fromJson 不存在**: QGIS 3.34 中没有 `fromJson()` 方法，通过 `fromWkt()` 或 `fromWkb()` 实现
5. **性能**: 几何操作（如 buffer、intersection）在底层使用 GEOS 库
6. **3D 几何**: 使用 `is3D()` 检查是否有 Z 值，QgsPoint 支持 Z/M 维度
