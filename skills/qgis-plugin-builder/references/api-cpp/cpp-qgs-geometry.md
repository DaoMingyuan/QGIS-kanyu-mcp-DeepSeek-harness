# QgsGeometry (C++ API Reference)

> **QGIS 3.34.0-Prizren** | core library | Header: `qgsgeometry.h`

## 类用途

`QgsGeometry` 是要素的空间表示，作为几何对象的通用容器。几何对象采用隐式共享，复制开销很小，可存储在 `QVariant` 中。内部实际几何表示存储为 `QgsAbstractGeometry`，通过 `get()` / `constGet()` 访问，通过 `set()` 设置。

**重要**: `QgsGeometry` 对象本质上是**笛卡尔/平面几何**，不涉及大地测量学。`length()`、`area()`、`buffer()` 等方法均使用严格的笛卡尔数学计算。如需考虑地球曲率的测地计算，应使用 `QgsDistanceArea` 类。

## 继承链

```
(独立类 — 无 C++ 父类)
QgsGeometry
  └── class Error  // 内部错误类
```

## GitHub 源文件

- 头文件: https://github.com/qgis/QGIS/blob/master/src/core/geometry/qgsgeometry.h
- 源文件: https://github.com/qgis/QGIS/blob/master/src/core/geometry/qgsgeometry.cpp
- API 文档: https://api.qgis.org/api/3.34/classQgsGeometry.html

## 关联枚举（Qgis 命名空间）

| 枚举 | 用途 |
|------|------|
| `Qgis::GeometryType` | 几何类型（Point, Line, Polygon, Unknown, NoGeometry） |
| `Qgis::WkbType` | WKB 类型 |
| `Qgis::GeometryOperationResult` | 几何操作结果码 |
| `Qgis::EndCapStyle` | 缓冲区端部样式 |
| `Qgis::JoinStyle` | 连接样式 |
| `Qgis::BufferSide` | 缓冲区侧 |
| `Qgis::TransformDirection` | 坐标变换方向 |
| `Qgis::MakeValidMethod` | 修复无效几何的方法 |
| `Qgis::GeometryValidationEngine` | 几何验证引擎 |

## 构造函数

```cpp
QgsGeometry();
QgsGeometry(const QgsGeometry &other);
explicit QgsGeometry(QgsAbstractGeometry *geom);
explicit QgsGeometry(std::unique_ptr<QgsAbstractGeometry> geom);
virtual ~QgsGeometry();
```

## 重要公共方法（完整 C++ 签名）

### 几何类型与状态查询

```cpp
Qgis::GeometryType type() const;
Qgis::WkbType wkbType() const;
bool isNull() const;
bool isEmpty() const;
bool isMultipart() const;
bool isGeosValid(Qgis::GeometryValidityFlags flags = Qgis::GeometryValidityFlags()) const;
bool isGeosEqual(const QgsGeometry &) const;
bool isSimple() const;
int wkbSize(QgsAbstractGeometry::WkbFlags flags = QgsAbstractGeometry::WkbFlags()) const;
```

### 底层几何访问与设置

```cpp
QgsAbstractGeometry *get();
const QgsAbstractGeometry *constGet() const;
void set(QgsAbstractGeometry *geometry);
```

### 静态工厂方法（导入）

```cpp
static QgsGeometry fromWkt(const QString &wkt);
static QgsGeometry fromPointXY(const QgsPointXY &point);
static QgsGeometry fromPoint(const QgsPoint &point);
static QgsGeometry fromPolylineXY(const QgsPolylineXY &polyline);
static QgsGeometry fromPolyline(const QgsPolyline &polyline);
static QgsGeometry fromMultiPointXY(const QgsMultiPointXY &multipoint);
static QgsGeometry fromMultiPolylineXY(const QgsMultiPolylineXY &multiline);
static QgsGeometry fromPolygonXY(const QgsPolygonXY &polygon);
static QgsGeometry fromMultiPolygonXY(const QgsMultiPolygonXY &multipoly);
static QgsGeometry fromRect(const QgsRectangle &rect);
static QgsGeometry fromBox3D(const QgsBox3D &box);
static QgsGeometry fromQPointF(QPointF point);
static QgsGeometry fromQPolygonF(const QPolygonF &polygon);
```

### WKB 导入

```cpp
void fromWkb(const QByteArray &wkb);
void fromWkb(unsigned char *wkb, int length);
```

### 导出方法

```cpp
QString asWkt(int precision = 17) const;
QByteArray asWkb(QgsAbstractGeometry::WkbFlags flags = QgsAbstractGeometry::WkbFlags()) const;
QString asJson(int precision = 17) const;
QgsPointXY asPoint() const;
QgsPolylineXY asPolyline() const;
QgsPolygonXY asPolygon() const;
QgsMultiPointXY asMultiPoint() const;
QgsMultiPolylineXY asMultiPolyline() const;
QgsMultiPolygonXY asMultiPolygon() const;
QPointF asQPointF() const;
QPolygonF asQPolygonF() const;
QVector<QgsGeometry> asGeometryCollection() const;
```

### 空间分析 — 度量

```cpp
double area() const;
double length() const;
double distance(const QgsGeometry &geom) const;
double hausdorffDistance(const QgsGeometry &geom) const;
double hausdorffDistanceDensify(const QgsGeometry &geom, double densifyFraction) const;
double frechetDistance(const QgsGeometry &geom) const;
double frechetDistanceDensify(const QgsGeometry &geom, double densifyFraction) const;
```

### 空间分析 — 关系判断

```cpp
bool intersects(const QgsGeometry &geometry) const;
bool intersects(const QgsRectangle &rectangle) const;
bool contains(const QgsGeometry &geometry) const;
bool contains(const QgsPointXY *p) const;
bool crosses(const QgsGeometry &geometry) const;
bool overlaps(const QgsGeometry &geometry) const;
bool disjoint(const QgsGeometry &geometry) const;
bool touches(const QgsGeometry &geometry) const;
bool within(const QgsGeometry &geometry) const;
bool equals(const QgsGeometry &geometry) const;
bool boundingBoxIntersects(const QgsGeometry &geometry) const;
bool boundingBoxIntersects(const QgsRectangle &rectangle) const;
```

### 空间分析 — 集合运算

```cpp
QgsGeometry intersection(const QgsGeometry &geometry,
                         const QgsGeometryParameters &parameters = QgsGeometryParameters()) const;
QgsGeometry combine(const QgsGeometry &geometry,
                    const QgsGeometryParameters &parameters = QgsGeometryParameters()) const;
QgsGeometry difference(const QgsGeometry &geometry,
                       const QgsGeometryParameters &parameters = QgsGeometryParameters()) const;
QgsGeometry symDifference(const QgsGeometry &geometry,
                          const QgsGeometryParameters &parameters = QgsGeometryParameters()) const;
QgsGeometry makeDifference(const QgsGeometry &other) const;
static QgsGeometry unaryUnion(const QVector<QgsGeometry> &geometries,
                              const QgsGeometryParameters &parameters = QgsGeometryParameters());
```

> **注意**: `combine()` 即并集运算（用户文档中提到的 `union_()` 不存在，请使用 `combine()`）。

### 缓冲与简化

```cpp
QgsGeometry buffer(double distance, int segments) const;
QgsGeometry buffer(double distance, int segments,
                   Qgis::EndCapStyle endCapStyle,
                   Qgis::JoinStyle joinStyle, double miterLimit) const;
QgsGeometry singleSidedBuffer(double distance, int segments, Qgis::BufferSide side,
                              Qgis::JoinStyle joinStyle = Qgis::JoinStyle::Round,
                              double miterLimit = 2.0) const;
QgsGeometry simplify(double tolerance) const;
QgsGeometry convexHull() const;
QgsGeometry concaveHull(double targetPercent, bool allowHoles = false) const;
```

### 边界框与中心

```cpp
QgsRectangle boundingBox() const;
QgsBox3D boundingBox3D() const;
QgsGeometry centroid() const;
QgsGeometry pointOnSurface() const;
QgsGeometry orientedMinimumBoundingBox() const;
QgsGeometry minimalEnclosingCircle(unsigned int segments = 36) const;
```

### 顶点操作

```cpp
QgsPoint vertexAt(int atVertex) const;
QgsPointXY closestVertex(const QgsPointXY &point, int &closestVertexIndex,
                         int &previousVertexIndex, int &nextVertexIndex,
                         double &sqrDist) const;
double closestSegmentWithContext(const QgsPointXY &point, QgsPointXY &minDistPoint,
                                 int &nextVertexIndex,
                                 int *leftOrRightOfSegment = nullptr,
                                 double epsilon = DEFAULT_SEGMENT_EPSILON) const;
bool insertVertex(const QgsPoint &point, int beforeVertex);
bool insertVertex(double x, double y, int beforeVertex);
bool moveVertex(const QgsPoint &p, int atVertex);
bool moveVertex(double x, double y, int atVertex);
bool deleteVertex(int atVertex);
void adjacentVertices(int atVertex, int &beforeVertex, int &afterVertex) const;
double angleAtVertex(int vertex) const;
QgsVertexIterator vertices() const;
```

### 部分(Part)与环(Ring)操作

```cpp
Qgis::GeometryOperationResult addPart(const QgsGeometry &newPart);
Qgis::GeometryOperationResult addPart(const QgsPointSequence &points,
                                      Qgis::GeometryType geomType = Qgis::GeometryType::Unknown);
Qgis::GeometryOperationResult addRing(const QVector<QgsPointXY> &ring);
Qgis::GeometryOperationResult addRing(QgsCurve *ring);
bool deletePart(int partNum);
bool deleteRing(int ringNum, int partNum = 0);
QgsGeometryPartIterator parts();
```

### 几何修复与转换

```cpp
QgsGeometry makeValid(Qgis::MakeValidMethod method = Qgis::MakeValidMethod::Linework,
                      bool keepCollapsed = false) const;
bool removeDuplicateNodes(double epsilon = 4 * std::numeric_limits<double>::epsilon(),
                          bool useZValues = false);
void convertToStraightSegment(double tolerance = M_PI/180.,
    QgsAbstractGeometry::SegmentationToleranceType toleranceType = QgsAbstractGeometry::MaximumAngle);
QgsGeometry forceRHR() const;
QgsGeometry forcePolygonClockwise() const;
QgsGeometry forcePolygonCounterClockwise() const;
bool convertToMultiType();
bool convertToSingleType();
void normalize();
```

### 坐标变换

```cpp
Qgis::GeometryOperationResult transform(const QgsCoordinateTransform &ct,
    Qgis::TransformDirection direction = Qgis::TransformDirection::Forward,
    bool transformZ = false);
Qgis::GeometryOperationResult transform(const QTransform &t,
    double zTranslate = 0.0, double zScale = 1.0,
    double mTranslate = 0.0, double mScale = 1.0);
Qgis::GeometryOperationResult translate(double dx, double dy, double dz = 0.0, double dm = 0.0);
Qgis::GeometryOperationResult rotate(double rotation, const QgsPointXY &center);
void mapToPixel(const QgsMapToPixel &mtp);
```

### 其他几何操作

```cpp
QgsGeometry clipped(const QgsRectangle &rectangle);
QgsGeometry node() const;
QgsGeometry mergeLines() const;
QgsGeometry densifyByCount(int extraNodesPerSegment) const;
QgsGeometry densifyByDistance(double distance) const;
QgsGeometry smooth(unsigned int iterations = 1, double offset = 0.25,
                   double minimumDistance = -1.0, double maxAngle = 180.0) const;
QgsGeometry snappedToGrid(double hSpacing, double vSpacing, double dSpacing = 0, double mSpacing = 0) const;
QgsGeometry subdivide(int maxNodes = 256,
                      const QgsGeometryParameters &parameters = QgsGeometryParameters()) const;
QgsGeometry interpolate(double distance) const;
QgsGeometry offsetCurve(double distance, int segments,
                        Qgis::JoinStyle joinStyle, double miterLimit) const;
QgsGeometry shortestLine(const QgsGeometry &other) const;
QgsGeometry nearestPoint(const QgsGeometry &other) const;
void draw(QPainter &p) const;
void validateGeometry(QVector<QgsGeometry::Error> &errors,
                      Qgis::GeometryValidationEngine method = Qgis::GeometryValidationEngine::QgisInternal,
                      Qgis::GeometryValidityFlags flags = Qgis::GeometryValidityFlags()) const;
QString lastError() const;
```

### 运算符

```cpp
operator QVariant() const;
QgsGeometry &operator=(QgsGeometry const &rhs);
```

## C++ 代码示例

### 示例 1：创建几何并执行空间分析

```cpp
#include <qgsgeometry.h>
#include <qgspointxy.h>
#include <qgsrectangle.h>

// 从 WKT 创建
QgsGeometry poly = QgsGeometry::fromWkt(
    "POLYGON((0 0, 10 0, 10 10, 0 10, 0 0))");

// 创建点
QgsGeometry point = QgsGeometry::fromPointXY(QgsPointXY(5, 5));

// 空间判断
qDebug() << "Contains:" << poly.contains(point);       // true
qDebug() << "Intersects:" << poly.intersects(point);    // true

// 缓冲区
QgsGeometry buffer = point.buffer(100.0, 8);
qDebug() << "Buffer area:" << buffer.area();

// 求交
QgsGeometry intersect = poly.intersection(buffer);
qDebug() << "Intersection area:" << intersect.area();

// 凸包
QgsGeometry hull = poly.convexHull();

// 质心
QgsGeometry centroid = poly.centroid();
qDebug() << "Centroid:" << centroid.asWkt();
```

### 示例 2：坐标变换

```cpp
#include <qgscoordinatereferencesystem.h>
#include <qgscoordinatetransform.h>

QgsGeometry geom = QgsGeometry::fromWkt("POINT(10 50)");

QgsCoordinateReferenceSystem srcCrs = QgsCoordinateReferenceSystem::fromEpsgId(4326);
QgsCoordinateReferenceSystem destCrs = QgsCoordinateReferenceSystem::fromEpsgId(3857);

QgsCoordinateTransform ct(srcCrs, destCrs, QgsProject::instance()->transformContext());
geom.transform(ct);

qDebug() << "Transformed:" << geom.asWkt();
```

## 交叉引用

- `QgsAbstractGeometry` — 底层抽象几何基类
- `QgsPoint` / `QgsPointXY` — 点类型
- `QgsRectangle` — 矩形范围
- `QgsCoordinateTransform` — 坐标变换
- `QgsDistanceArea` — 测地距离/面积计算
- `QgsFeature` — 持有几何的要素
- `QgsGeometryEngine` — 几何引擎接口

## 说明

> **当在遵循 qgis-plugin-builder 架构的 C++ 核心库中使用此类时**，请记住 C++ 核心库**不应**依赖 QGIS 头文件 —— 这些参考用于理解 QGIS 内部实现或用于特殊深度集成场景。`QgsGeometry` 是几何容器的封装层，底层实际几何操作需通过 `get()` / `constGet()` 访问 `QgsAbstractGeometry` 子类实例。所有计算均为笛卡尔/平面数学。

