# GEOS C++ API 参考文档

> **版本目标**: GEOS 3.12+
> **官方文档**: https://libgeos.org/doxygen/latest/
> **C++ 接口导览**: https://libgeos.org/doxygen/cpp_iface.html
> **GitHub 仓库**: https://github.com/libgeos/geos
> **关键源码目录**: `include/`（公共头文件）、`src/`（实现）、`examples/`（C/C++ API 用法示例）、`tests/`（单元测试，含大量用法）

---

## 1. 库用途与范围

GEOS（Geometry Engine, Open Source）是 JTS Topology Suite（Java）的 C++ 移植，提供 OGC 简单要素访问规范（SFA）的二维矢量几何操作实现。GEOS 是 PostGIS、Shapely、GDAL（OGR 几何运算）、QGIS（矢量分析）等几乎所有开源 GIS 栈的几何运算引擎。

**核心能力**：

| 类别 | 说明 |
|------|------|
| 几何类型 | Point / LineString / LinearRing / Polygon / MultiPoint / MultiLineString / MultiPolygon / GeometryCollection / CircularString / CompoundCurve / CurvePolygon（3.13+） |
| 空间谓词 | DE-9IM 矩阵、intersects / contains / within / touches / crosses / overlaps / disjoint / equals / covers / coveredBy |
| 集合运算 | intersection / union / difference / symDifference / buffer / convexHull / concaveHull（3.11+）/ boundary / centroid |
| 预处理几何 | `PreparedGeometry` 加速重复谓词测试（同geom对多query） |
| 空间索引 | `STRtree`（Sort-Tile-Recursive R-tree）、`Quadtree`、`TemplateSTRtree` |
| 序列化 | WKT（Well-Known Text）/ WKB（Well-Known Binary） |
| 拓扑 | IsValid / MakeValid / IsSimple / IsRing / Boundary |
| 测量 | distance / isWithinDistance / getArea / getLength / getCentroid |
| 几何构建 | GeometryFactory / GeometricShapeFactory（圆、矩形、弧） |
| 三角剖分 | DelaunayTriangulationBuilder / VoronoiDiagramBuilder |
| 线操作 | LineMerger / LineSequencer / Polygonizer / UnionOp / CascadedPolygonUnion |

**重要警告**：GEOS 的 C++ API **不保证版本间 ABI / API 稳定性**。每个次要版本都会更改 C++ 库名（如 `libgeos.so.3.12`、`libgeos.so.3.13`）。需要稳定 ABI 的场景应使用 **C API**（`geos_c.h`），C API 在主版本内稳定。本文档聚焦 C++ API，但建议库作者暴露 C API 给跨语言/跨编译器使用者。

---

## 2. 安装

### 2.1 Windows — vcpkg

```bash
vcpkg install geos:x64-windows
# 静态库
vcpkg install geos:x64-windows-static
```

### 2.2 Linux — apt / dnf

```bash
# Debian/Ubuntu
sudo apt install libgeos-dev

# Fedora/RHEL
sudo dnf install geos-devel

# 验证
geos-config --version
pkg-config --modversion geos
```

### 2.3 macOS — Homebrew / MacPorts

```bash
brew install geos
sudo port install geos
```

### 2.4 从源码编译

```bash
git clone https://github.com/libgeos/geos.git
cd geos
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/opt/geos-3.13 -DBUILD_TESTING=ON
cmake --build . -j$(nproc)
cmake --install .

# 验证
geos-config --version --cflags --libs
```

---

## 3. CMake 集成

```cmake
cmake_minimum_required(VERSION 3.16)
project(geos_demo LANGUAGES CXX)

# GEOS 3.11+ 提供 CMake Config 模式
find_package(GEOS 3.12 REQUIRED)

add_executable(geos_demo geos_demo.cpp)
target_link_libraries(geos_demo PRIVATE GEOS::geos)
# 或使用 C API：
# target_link_libraries(geos_demo PRIVATE GEOS::geos_c)

# 若旧版本无 Config 文件，回退到 FindModule 或 pkg-config：
# find_package(PkgConfig REQUIRED)
# pkg_check_modules(GEOS REQUIRED geos IMPORTED_TARGET)
# target_link_libraries(geos_demo PRIVATE PkgConfig::GEOS)
```

**重要**：用 C++ API 需定义 `USE_UNSTABLE_GEOS_CPP_API` 宏以消除警告（GEOS 通过该宏显式提醒用户 C++ API 不稳定）：

```cmake
target_compile_definitions(geos_demo PRIVATE USE_UNSTABLE_GEOS_CPP_API)
```

---

## 4. 核心 C++ API 参考表

所有 C++ 类位于 `geos::geom`、`geos::io`、`geos::index`、`geos::util`、`geos::operation`、`geos::triangulate` 等命名空间下。日常使用可只 `#include <geos.h>`（聚合头），更精细可包含单类头。

### 4.1 Geometry 类层次

```
geos::geom::Geometry  (抽象基类)
├── Point
├── GeometryCollection
│   ├── MultiPoint
│   ├── MultiLineString
│   ├── MultiPolygon
│   └── MultiCurve / MultiSurface  (3.13+)
├── LineString                       (OGC 弧线继承自 Curve)
│   └── LinearRing
├── Polygon
├── CircularString                   (3.13+ SQL/MM)
├── CompoundCurve                    (3.13+)
└── CurvePolygon                     (3.13+)
```

`GeometryTypeId` 枚举值：`GEOS_POINT`、`GEOS_LINESTRING`、`GEOS_LINEARRING`、`GEOS_POLYGON`、`GEOS_MULTIPOINT`、`GEOS_MULTILINESTRING`、`GEOS_MULTIPOLYGON`、`GEOS_GEOMETRYCOLLECTION`。

### 4.2 Geometry 基类关键方法

#### 4.2.1 空间谓词（不抛异常，返回 `bool`）

| 方法 | 签名 |
|------|------|
| `disjoint` | `virtual bool disjoint(const Geometry* other) const` |
| `touches` | `virtual bool touches(const Geometry* other) const` |
| `intersects` | `virtual bool intersects(const Geometry* g) const` |
| `crosses` | `virtual bool crosses(const Geometry* g) const` |
| `within` | `virtual bool within(const Geometry* g) const` |
| `contains` | `virtual bool contains(const Geometry* g) const` |
| `overlaps` | `virtual bool overlaps(const Geometry* g) const` |
| `equals` | `bool equals(const Geometry* g) const` |
| `covers` | `bool covers(const Geometry* g) const` |
| `coveredBy` | `bool coveredBy(const Geometry* g) const` |
| `relate(pattern)` | `bool relate(const Geometry* g, const std::string& intersectionPattern) const` |
| `relate(matrix)` | `std::unique_ptr<IntersectionMatrix> relate(const Geometry* g) const`（返回 DE-9IM 矩阵） |

#### 4.2.2 集合运算（返回 `std::unique_ptr<Geometry>`，可能抛 `TopologyException` / `IllegalArgumentException`）

| 方法 | 签名 | 异常 |
|------|------|------|
| `intersection` | `std::unique_ptr<Geometry> intersection(const Geometry* other) const` | TopologyException, IllegalArgumentException |
| `Union` (二元) | `std::unique_ptr<Geometry> Union(const Geometry* other) const` | TopologyException, IllegalArgumentException |
| `Union` (一元/整体) | `Ptr Union() const` — 多个多边形一体化合并 | 无 |
| `difference` | `std::unique_ptr<Geometry> difference(const Geometry* other) const` | TopologyException, IllegalArgumentException |
| `symDifference` | `std::unique_ptr<Geometry> symDifference(const Geometry* other) const` | TopologyException, IllegalArgumentException |
| `buffer` | `std::unique_ptr<Geometry> buffer(double distance) const` | TopologyException |
| `buffer` | `std::unique_ptr<Geometry> buffer(double distance, int quadrantSegments) const` | TopologyException |
| `buffer` | `std::unique_ptr<Geometry> buffer(double distance, int quadrantSegments, int endCapStyle) const` | TopologyException |
| `convexHull` | `virtual std::unique_ptr<Geometry> convexHull() const` | 无 |
| `getCentroid` | `virtual std::unique_ptr<Point> getCentroid() const` | 无 |
| `getEnvelope` | `virtual std::unique_ptr<Geometry> getEnvelope() const` | 无 |
| `getInteriorPoint` | `std::unique_ptr<Point> getInteriorPoint() const` — 用于标注定位 | 无 |
| `getBoundary` | `virtual std::unique_ptr<Geometry> getBoundary() const = 0` | 无 |

#### 4.2.3 度量与属性

| 方法 | 签名 |
|------|------|
| `getArea` | `virtual double getArea() const` |
| `getLength` | `virtual double getLength() const` |
| `getDimension` | `virtual Dimension::DimensionType getDimension() const = 0` |
| `getCoordinateDimension` | `virtual uint8_t getCoordinateDimension() const = 0` |
| `getGeometryType` | `virtual std::string getGeometryType() const = 0` |
| `getGeometryTypeId` | `virtual GeometryTypeId getGeometryTypeId() const = 0` |
| `getNumPoints` | `virtual std::size_t getNumPoints() const = 0` |
| `getNumGeometries` | `virtual std::size_t getNumGeometries() const`（集合类） |
| `getGeometryN` | `virtual const Geometry* getGeometryN(std::size_t) const`（集合类） |
| `getCoordinates` | `virtual std::unique_ptr<CoordinateSequence> getCoordinates() const = 0` |
| `getCoordinate` | `virtual const CoordinateXY* getCoordinate() const = 0` |
| `getEnvelopeInternal` | `virtual const Envelope* getEnvelopeInternal() const = 0` |
| `distance` | `virtual double distance(const Geometry* g) const` |
| `isWithinDistance` | `virtual bool isWithinDistance(const Geometry* geom, double cDistance) const` |

#### 4.2.4 状态判断

| 方法 | 签名 |
|------|------|
| `isEmpty` | `virtual bool isEmpty() const = 0` |
| `isSimple` | `virtual bool isSimple() const` |
| `isValid` | `bool isValid() const` |
| `normalize` | `virtual void normalize() = 0` |
| `reverse` | `std::unique_ptr<Geometry> reverse() const` |
| `clone` | `std::unique_ptr<Geometry> clone() const` |

### 4.3 GeometryFactory 关键方法

`GeometryFactory` 是创建几何对象的唯一入口。所有几何对象由 factory 创建并由 factory 共享 `PrecisionModel`。所有 `createXxx` 方法返回 `std::unique_ptr<Xxx>`（调用方拥有），唯一例外是 `createPolygon(const LinearRing&, const std::vector<LinearRing*>&)` 返回原始指针。

#### Point

```cpp
std::unique_ptr<Point> createPoint(std::size_t coordinateDimension=2) const;
std::unique_ptr<Point> createPoint(bool hasZ, bool hasM) const;
std::unique_ptr<Point> createPoint(const Coordinate& c) const;
std::unique_ptr<Point> createPoint(const CoordinateXY& c) const;
std::unique_ptr<Point> createPoint(const CoordinateXYM& c) const;
std::unique_ptr<Point> createPoint(const CoordinateXYZM& c) const;
std::unique_ptr<Point> createPoint(std::unique_ptr<CoordinateSequence>&& coords) const;  // 转移所有权
std::unique_ptr<Point> createPoint(const CoordinateSequence& coords) const;              // 深拷贝
```

#### LineString / LinearRing

```cpp
std::unique_ptr<LineString> createLineString(std::size_t coordinateDimension=2) const;
std::unique_ptr<LineString> createLineString(const LineString& ls) const;
std::unique_ptr<LineString> createLineString(std::unique_ptr<CoordinateSequence>&& coords) const;
std::unique_ptr<LineString> createLineString(const CoordinateSequence& coords) const;
std::unique_ptr<LineString> createLineString(const std::shared_ptr<const CoordinateSequence>&) const;

std::unique_ptr<LinearRing> createLinearRing(std::unique_ptr<CoordinateSequence>&& newCoords) const;
std::unique_ptr<LinearRing> createLinearRing(const CoordinateSequence& coords) const;
std::unique_ptr<LinearRing> createLinearRing(const std::shared_ptr<const CoordinateSequence>&) const;
```

#### Polygon

```cpp
std::unique_ptr<Polygon> createPolygon(std::size_t coordinateDimension=2) const;
std::unique_ptr<Polygon> createPolygon(std::unique_ptr<LinearRing>&& shell) const;
std::unique_ptr<Polygon> createPolygon(std::unique_ptr<LinearRing>&& shell,
                                       std::vector<std::unique_ptr<LinearRing>>&& holes) const;
std::unique_ptr<Polygon> createPolygon(CoordinateSequence&& coords) const;
Polygon* createPolygon(const LinearRing& shell, const std::vector<LinearRing*>& holes) const;  // 唯一返回 raw
```

#### Multi 几何

```cpp
std::unique_ptr<MultiPoint> createMultiPoint() const;
std::unique_ptr<MultiPoint> createMultiPoint(std::vector<std::unique_ptr<Point>>&&) const;
std::unique_ptr<MultiPoint> createMultiPoint(const CoordinateSequence& coords) const;

std::unique_ptr<MultiLineString> createMultiLineString() const;
std::unique_ptr<MultiLineString> createMultiLineString(std::vector<std::unique_ptr<LineString>>&&) const;
std::unique_ptr<MultiLineString> createMultiLineString(const std::vector<const Geometry*>&) const;

std::unique_ptr<MultiPolygon> createMultiPolygon() const;
std::unique_ptr<MultiPolygon> createMultiPolygon(std::vector<std::unique_ptr<Polygon>>&&) const;
std::unique_ptr<MultiPolygon> createMultiPolygon(const std::vector<const Geometry*>&) const;

std::unique_ptr<GeometryCollection> createGeometryCollection() const;
template<typename T>
std::unique_ptr<GeometryCollection> createGeometryCollection(std::vector<std::unique_ptr<T>>&&) const;
std::unique_ptr<GeometryCollection> createGeometryCollection(const std::vector<const Geometry*>&) const;
```

#### 其他

```cpp
std::unique_ptr<Geometry> createEmptyGeometry(GeometryTypeId type=GEOS_GEOMETRYCOLLECTION, bool hasZ=false, bool hasM=false) const;
std::unique_ptr<Geometry> createGeometry(const Geometry* g) const;             // 克隆
std::unique_ptr<Geometry> createMulti(std::unique_ptr<Geometry>&& geom) const; // 单 geom 转 Multi
std::unique_ptr<Geometry> buildGeometry(std::vector<std::unique_ptr<Geometry>>&& geoms) const;  // 自动推断类型
static std::unique_ptr<Point> createPointFromInternalCoord(const Coordinate* coord, const Geometry* exemplar);
```

**所有权语义**：

- 参数为 `std::unique_ptr<T>&&`（右值引用）：工厂**获取所有权**，调用方需 `std::move`。
- 参数为 `const T&` 或 `const std::vector<const T*>&`：工厂执行**深拷贝**，调用方保留所有权。
- 返回 `std::unique_ptr<T>`：调用方拥有；不释放会泄漏。

### 4.4 Coordinate / CoordinateSequence

```cpp
// geos::geom::Coordinate (XY, 默认 2D)
Coordinate(double x=0, double y=0);                  // 隐式 2D
Coordinate(double x, double y, double z);            // XYZ
Coordinate(const CoordinateXY& other);
Coordinate(const CoordinateXYM& other);
Coordinate(const CoordinateXYZM& other);

double x, y, z;       // 公开成员
bool equals(const Coordinate& other) const;
bool equals2D(const Coordinate& other) const;
int compareTo(const Coordinate& other) const;
void setNull(); static bool isNull(); double distance(const Coordinate& p) const;

// 3D / M 变体：CoordinateXY / CoordinateXYZ / CoordinateXYM / CoordinateXYZM
// 通过模板与 CoordinateSequence 统一管理

// geos::geom::CoordinateSequence
CoordinateSequence(std::size_t size=0, std::size_t dim=2);
void add(const Coordinate& c); void add(Coordinate&& c);
void add(std::size_t i, const Coordinate& c);
const CoordinateXY& getAt(std::size_t i) const;
void setAt(const Coordinate& c, std::size_t i);
void setAt(const CoordinateXY& c, std::size_t i);
std::size_t getSize() const;     // 或 size()
std::size_t getDimension() const;
bool isEmpty() const;
void clear();
std::vector<Coordinate> toVector() const;
std::unique_ptr<CoordinateSequence> clone() const;
void closeRing();                // 闭合为环：追加首点
```

`CoordinateSequence` 是几何对象内部坐标的容器；通过 `Geometry::getCoordinates()` 取得副本，通过 `GeometryFactory::createLineString(unique_ptr<CoordinateSequence>&&)` 构造几何。

### 4.5 PreparedGeometry（重复谓词加速）

`PreparedGeometry` 缓存几何内部结构（如空间索引、单调链），针对**同一几何反复做空间查询**的场景可加速 5–100 倍。

```cpp
// geos::geom::prep
class PreparedGeometryFactory {
public:
    static std::unique_ptr<PreparedGeometry> prepare(const Geometry* g);
    std::unique_ptr<PreparedGeometry> create(const Geometry* g) const;
};

class PreparedGeometry {
public:
    bool contains(const Geometry* g) const;
    bool containsProperly(const Geometry* g) const;
    bool covers(const Geometry* g) const;
    bool crosses(const Geometry* g) const;
    bool disjoint(const Geometry* g) const;
    bool intersects(const Geometry* g) const;
    bool overlaps(const Geometry* g) const;
    bool touches(const Geometry* g) const;
    bool within(const Geometry* g) const;
    const Geometry* getGeometry() const;
};
```

**仅支持谓词**，不支持集合运算（`intersection` 等）。

### 4.6 STRtree 空间索引

`geos::index::strtree::STRtree` 是 Sort-Tile-Recursive 算法实现的 R-tree，适合静态数据集的批量查询。

```cpp
template<typename ItemType>
class STRtree {
public:
    STRtree(std::size_t nodeCapacity=10);
    void insert(const Envelope* itemEnv, ItemType item);
    void query(const Envelope* searchEnv, std::vector<ItemType>& results) const;
    template<typename Visitor>
    void query(const Envelope* searchEnv, Visitor&& visitor) const;   // 3.10+
    bool remove(const Envelope* itemEnv, ItemType item);              // 仅当叶子容量充足时
    std::size_t size() const;
    std::size_t depth() const;
    void iterate(ItemVisitor& visitor) const;
    // 构建后只能查询，不能修改结构（remove 受限）
};
```

`TemplateSTRtree<ItemType>`（3.10+）是模板化、避免 `void*` 强转的现代版本，推荐用于新代码。

其他索引：`Quadtree`（动态插入友好）、`StaticSTRtree`（一次性构建后只读）、`IndexedPointInAreaLocator`（点在多边形内快速测试）。

### 4.7 WKT / WKB 读写

```cpp
// geos::io
class WKTReader {
public:
    explicit WKTReader(const GeometryFactory* gf);
    std::unique_ptr<Geometry> read(const std::string& wkt);
};

class WKTWriter {
public:
    WKTWriter();
    void setOutputDimension(uint8_t dims);   // 2 or 3
    void setTrim(bool);                       // 去尾零
    void setRoundingPrecision(int precision);
    std::string write(const Geometry* geom);
    std::string writeFormatted(const Geometry* geom);
};

class WKBReader {
public:
    WKBReader(const GeometryFactory* gf);
    std::unique_ptr<Geometry> read(std::istream& is);
    std::unique_ptr<Geometry> read(const unsigned char* hexOrBin, std::size_t size);
    // 从 HEX 字符串读取
    std::unique_ptr<Geometry> readHEX(std::istream& is);
    static void printHEX(const Geometry* g, std::ostream& os);  // 调试
};

class WKBWriter {
public:
    WKBWriter(int dims=2, int byteOrder=2);   // 2 = big-endian(XDR), 1 = little-endian(NDR)
    void write(const Geometry& g, std::ostream& os);
    void writeHEX(const Geometry& g, std::ostream& os);
    void setOutputDimension(int dims);
};
```

### 4.8 异常类

所有 GEOS 异常继承自 `geos::util::GEOSException`（继承自 `std::exception`）：

```cpp
namespace geos::util {
    class GEOSException : public std::exception {
    public:
        GEOSException(const std::string& msg);
        GEOSException(const std::string& name, const std::string& msg);
        const char* what() const noexcept override;
    };
    class TopologyException : public GEOSException { ... };       // 集合运算鲁棒性问题
    class IllegalArgumentException : public GEOSException { ... };// 参数非法
    class ParseException : public GEOSException { ... };          // WKT/WKB 解析
    class UnsupportedOperationException : public GEOSException { ... };
    class AssertionFailedException : public GEOSException { ... };
}
```

GEOS 3.0+ 全部抛异常**对象**（非指针）。捕获用 `catch (const geos::util::GEOSException& e)` 或 `catch (const std::exception& e)`。

### 4.9 其他工具类

| 类 | 用途 |
|----|------|
| `PrecisionModel` | 浮点精度模型（FIXED / FLOATING / FLOATING_SINGLE） |
| `Envelope` | 双精度矩形包围盒，支持 intersects/contains/expandToInclude/distance |
| `IntersectionMatrix` | DE-9IM 9 字符矩阵 |
| `GeometricShapeFactory` | 创建圆、椭圆、矩形、弧线（用 LineString 近似） |
| `DelaunayTriangulationBuilder` | Delaunay 三角剖分 |
| `VoronoiDiagramBuilder` | Voronoi 图 |
| `Polygonizer` | 由线段集合构建多边形 |
| `LineMerger` / `LineSequencer` | 线合并与方向化 |
| `BufferOp` | 高级缓冲区操作（指定端点样式、连接样式、miter 限制） |
| `BufferParameters` | 缓冲参数（quadrantSegments / endCapStyle / joinStyle / singleSided） |
| `IsValidOp` | 几何有效性详细诊断 |
| `MakeValid` | 修复无效几何 |
| `CascadedPolygonUnion` | 大量多边形高效 union |

---

## 5. 完整 C++ 代码示例

### 5.1 创建几何、空间谓词、缓冲

```cpp
// file: geos_predicates.cpp
#define USE_UNSTABLE_GEOS_CPP_API   // 抑制 C++ API 不稳定警告
#include <geos/geom/GeometryFactory.h>
#include <geos/geom/Coordinate.h>
#include <geos/geom/CoordinateSequence.h>
#include <geos/geom/Point.h>
#include <geos/geom/LineString.h>
#include <geos/geom/Polygon.h>
#include <geos/geom/LinearRing.h>
#include <geos/geom/Geometry.h>
#include <geos/io/WKTReader.h>
#include <geos/io/WKTWriter.h>
#include <geos/util/GEOSException.h>
#include <iostream>
#include <memory>

using namespace geos::geom;
using namespace geos::io;

int main() {
    auto factory = GeometryFactory::create();      // 默认 FLOATING PrecisionModel

    // 创建两个点
    auto p1 = factory->createPoint(Coordinate(0, 0));
    auto p2 = factory->createPoint(Coordinate(5, 5));

    std::cout << "p1 == p2 ? " << (p1->equals(p2.get()) ? "yes" : "no") << "\n";
    std::cout << "distance: " << p1->distance(p2.get()) << "\n";

    // WKT 读取
    WKTReader reader(factory.get());
    try {
        auto polyA = reader.read("POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))");
        auto polyB = reader.read("POLYGON ((5 5, 15 5, 15 15, 5 15, 5 5))");

        std::cout << "intersects: " << polyA->intersects(polyB.get()) << "\n";
        std::cout << "contains(0,0 in A): " << polyA->contains(p1.get()) << "\n";

        auto inter = polyA->intersection(polyB.get());
        auto uni   = polyA->Union(polyB.get());
        auto diff  = polyA->difference(polyB.get());

        WKTWriter writer;
        writer.setRoundingPrecision(2);
        writer.setTrim(true);
        std::cout << "intersection: " << writer.write(inter.get()) << "\n";
        std::cout << "union area:    " << uni->getArea() << "\n";
        std::cout << "difference:    " << writer.write(diff.get()) << "\n";

        // 缓冲
        auto buf = p1->buffer(2.0, 16);    // 半径 2，16 段
        std::cout << "buffer area:   " << buf->getArea()
                  << " (theoretical " << 3.14159265 * 4 << ")\n";
    } catch (const geos::util::GEOSException& e) {
        std::cerr << "GEOS error: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
```

**编译**：

```bash
# Linux/macOS
g++ -std=c++17 -DUSE_UNSTABLE_GEOS_CPP_API geos_predicates.cpp -o geos_predicates $(geos-config --cflags --libs)

# CMake
# target_link_libraries(geos_predicates PRIVATE GEOS::geos)
# target_compile_definitions(geos_predicates PRIVATE USE_UNSTABLE_GEOS_CPP_API)
```

### 5.2 PreparedGeometry + STRtree 批量空间连接

```cpp
// file: spatial_join.cpp
#define USE_UNSTABLE_GEOS_CPP_API
#include <geos/geom/GeometryFactory.h>
#include <geos/geom/prep/PreparedGeometryFactory.h>
#include <geos/index/strtree/TemplateSTRtree.h>
#include <geos/io/WKTReader.h>
#include <iostream>
#include <vector>
#include <memory>

using namespace geos::geom;
using namespace geos::io;
using namespace geos::index::strtree;

int main() {
    auto factory = GeometryFactory::create();
    WKTReader reader(factory.get());

    // 模拟 1000 个点 + 5 个查询多边形
    std::vector<std::unique_ptr<Geometry>> points;
    for (int i = 0; i < 1000; ++i) {
        points.push_back(factory->createPoint(Coordinate(i % 100, i / 100)));
    }

    TemplateSTRtree<Geometry*> tree;
    for (auto& p : points) {
        tree.insert(p->getEnvelopeInternal(), p.get());
    }

    // 5 个查询窗口
    const char* wkts[] = {
        "POLYGON ((10 0, 30 0, 30 20, 10 20, 10 0))",
        "POLYGON ((50 5, 60 5, 60 15, 50 15, 50 5))",
        "POLYGON ((70 7, 90 7, 90 9, 70 9, 70 7))",
        "POLYGON ((0 0, 100 0, 100 10, 0 10, 0 0))",
        "POLYGON ((40 4, 45 4, 45 6, 40 6, 40 4))",
    };

    for (auto wkt : wkts) {
        auto poly = reader.read(wkt);
        auto prepared = prep::PreparedGeometryFactory::prepare(poly.get());

        std::vector<Geometry*> candidates;
        tree.query(poly->getEnvelopeInternal(), candidates);

        int hits = 0;
        for (auto* c : candidates) {
            if (prepared->contains(c)) ++hits;     // PreparedGeometry 加速 contains
        }
        std::cout << "Query " << wkt << " -> " << hits << " points inside\n";
    }
    return 0;
}
```

### 5.3 WKB 读写、有效性修复

```cpp
// file: wkb_demo.cpp
#define USE_UNSTABLE_GEOS_CPP_API
#include <geos/geom/GeometryFactory.h>
#include <geos/io/WKBReader.h>
#include <geos/io/WKBWriter.h>
#include <geos/operation/valid/IsValidOp.h>
#include <geos/operation/valid/TopologyValidationError.h>
#include <sstream>
#include <iostream>
#include <vector>

using namespace geos::geom;
using namespace geos::io;
using namespace geos::operation::valid;

int main() {
    auto factory = GeometryFactory::create();
    WKBReader reader(factory.get());
    WKBWriter writer(2, 1);  // 2D, little-endian (NDR, 与 OGC 默认一致)

    // 从 WKB 字节构造（示例：手写一个无效的自相交多边形）
    // 这里用 WKT 转 WKB 简化：
    std::stringstream ss;
    // POLYGON ((0 0, 10 0, 0 10, 10 10, 0 0)) 是蝴蝶形自相交
    auto bad = reader.read(std::string(
        "\x01\x06\x00\x00\x00\x01\x00\x00\x00\x05\x00\x00\x00"
        "\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"
        "\x00\x00\x24\x40\x00\x00\x00\x00\x00\x00\x00\x00"
        "\x00\x00\x00\x00\x00\x00\x24\x40\x00\x00\x00\x00"
        "\x00\x00\x24\x40\x00\x00\x00\x00\x00\x00\x24\x40"
        "\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00",
        73));  // 简化演示，实际应使用真实 WKB

    // 真实场景下通常从 PostGIS/GDAL 取得 WKB 字节：
    std::vector<unsigned char> wkb;
    {
        std::ostringstream os;
        // writer.write(*goodGeom, os);
        // wkb.assign(...);
    }
    std::istringstream is(std::string(wkb.begin(), wkb.end()));
    auto geom = reader.read(is);

    IsValidOp validator(geom.get());
    if (!validator.isValid()) {
        auto& err = validator.getValidationError();
        std::cout << "Invalid: " << err.toString() << "\n";
        auto fixed = geom->buffer(0);          // 经典修复技巧：buffer(0) 重拓扑
        std::cout << "After buffer(0) valid: " << (fixed->isValid() ? "yes" : "no") << "\n";
    }

    return 0;
}
```

---

## 6. 错误处理模式

GEOS 异常层次：

```
std::exception
└── geos::util::GEOSException
    ├── TopologyException               // 集合运算的鲁棒性问题
    ├── IllegalArgumentException        // 非法参数（如 GeometryCollection 传入 intersection）
    ├── ParseException                  // WKT/WKB 解析失败
    ├── UnsupportedOperationException
    └── AssertionFailedException
```

**推荐捕获模式**：

```cpp
try {
    auto result = geomA->intersection(geomB.get());
    use(result);
} catch (const geos::util::TopologyException& e) {
    // 鲁棒性问题：尝试 buffer(0) 修复、或换用 BufferOp 设置 CAP_ROUND
    std::cerr << "topology error: " << e.what() << "\n";
    auto fixed = geomA->buffer(0)->intersection(geomB.get());
} catch (const geos::util::IllegalArgumentException& e) {
    // 参数非法：如几何为空、维度不匹配
} catch (const geos::util::GEOSException& e) {
    // 兜底
} catch (const std::exception& e) {
    // 标准异常
}
```

**关键鲁棒性技巧**：

1. 输入几何先用 `isValid()` 检查；无效时 `buffer(0)` 或 `MakeValid` 修复。
2. 集合运算抛 `TopologyException` 时，尝试设置 `PrecisionModel` 为 FIXED 模式并降低精度（消除近共线/共点导致的浮点抖动）。
3. 多个多边形 union 用 `CascadedPolygonUnion::Union()` 而非循环 `Union()`，性能更佳且鲁棒性更好。
4. 几何运算前用 `geometry->normalize()` 规范化坐标顺序，可提升某些算法稳定性。

---

## 7. 内存管理规则

GEOS C++ API 在 3.x 后已基本统一为 `std::unique_ptr` 语义：

| 创建来源 | 所有权 | 释放方式 |
|----------|--------|----------|
| `GeometryFactory::createXxx(...)` | 调用方（unique_ptr 自动释放） | `unique_ptr` 析构 |
| `GeometryFactory::createPolygon(const LinearRing&, const std::vector<LinearRing*>&)` | 调用方（raw pointer，唯一例外） | `delete` |
| `Geometry::intersection/Union/buffer/...` | 调用方（unique_ptr） | 析构 |
| `Geometry::clone()` / `reverse()` | 调用方（unique_ptr） | 析构 |
| `Geometry::getCoordinates()` | 调用方（unique_ptr<CoordinateSequence>） | 析构 |
| `Geometry::getCentroid/getEnvelope/getBoundary` | 调用方（unique_ptr） | 析构 |
| `Geometry::getGeometryN(i)` / `getExteriorRing()` / `getInteriorRingN(i)` | 几何本身拥有，返回 `const Geometry*` | **不要 delete** |
| `Geometry::getEnvelopeInternal()` | 几何本身拥有，返回 `const Envelope*` | 不要 delete |
| `Geometry::getCoordinate()` | 几何本身拥有，返回 `const CoordinateXY*` | 不要 delete |
| `WKTReader::read()` / `WKBReader::read()` | 调用方（unique_ptr） | 析构 |
| `PreparedGeometryFactory::prepare(g)` | 调用方（unique_ptr） | 析构；底层 Geometry 不被拥有 |
| `GeometryFactory::create()` 返回 `std::unique_ptr<GeometryFactory>` | 调用方 | 析构 |

**重要**：`GeometryFactory` 不拥有其创建的几何对象（自 3.x 起），但几何对象内部共享 `PrecisionModel` 指针。**只要还有几何对象使用 factory，factory 就不能析构**。建议将 factory 作为应用级单例持有，或确保所有几何先析构再析构 factory。

---

## 8. 线程安全说明

GEOS 文档明确：

| 对象 | 线程安全性 |
|------|------------|
| `Geometry`（只读方法） | 安全：多个线程并发调用 `intersects` / `getArea` / `getCentroid` 等只读方法是安全的 |
| `Geometry`（修改方法） | 非线程安全：`normalize` / 析构不可与其他操作并发 |
| `GeometryFactory` | 创建几何可并发，但建议每线程独立 factory 或共享只读 factory |
| `WKTReader` / `WKBReader` | 单实例非线程安全，每线程独立 |
| `WKTWriter` / `WKBWriter` | 单实例非线程安全，每线程独立 |
| `PreparedGeometry` | 谓词查询线程安全（只读） |
| `STRtree` | 构建后查询线程安全；插入/删除非线程安全 |
| `PrecisionModel` | 不可变，线程安全 |

**关键约定**：GEOS 内部使用线程局部 `GeometryFactory` 默认实例（通过 `GeometryFactory::getDefaultInstance()`），但显式创建的 factory 共享需谨慎。PostGIS 在多线程 SQL 查询中为每后端线程维护独立上下文。

---

## 9. QGIS C++ 插件集成

QGIS 通过 `QgsGeometry` 类内部包装 GEOS 几何（`geos::geom::Geometry` 的 `unique_ptr`）。C++ 插件如需直接调用 GEOS（例如使用 QGIS 暂未封装的 `TemplateSTRtree`、`CascadedPolygonUnion`）：

```cmake
find_package(QGIS 3.34 REQUIRED)
find_package(GEOS 3.12 REQUIRED)

add_library(myst-plugin MODULE myst_plugin.cpp)
target_link_libraries(myst-plugin PRIVATE
    ${QGIS_CORE_LIBRARIES}
    GEOS::geos
)
target_compile_definitions(myst-plugin PRIVATE USE_UNSTABLE_GEOS_CPP_API)
```

```cpp
#include <qgsgeometry.h>
#include <geos/geom/Geometry.h>
#include <geos/index/strtree/TemplateSTRtree.h>

void processLayer(QgsVectorLayer* layer) {
    geos::index::strtree::TemplateSTRtree<const geos::geom::Geometry*> tree;
    // 将 QgsGeometry 内部 GEOS 句柄插入 tree
    QgsFeature feat;
    QgsFeatureIterator it = layer->getFeatures();
    while (it.nextFeature(feat)) {
        const geos::geom::Geometry* g = feat.geometry().constGet()->geos();  // QGIS API
        if (g) tree.insert(g->getEnvelopeInternal(), g);
    }
    // ...
}
```

**注意**：QGIS 内部通常使用 GEOS **C API**（`geos_c.h`）以保证 ABI 稳定。直接用 C++ API 时需保证编译 QGIS 与编译插件的 GEOS 版本完全一致，否则 `std::unique_ptr` 跨 ABI 边界不安全。

`qgis-plugin-builder` 推荐架构：将算法核心抽成独立 C++ 库（静态或动态链接 GEOS C++），QGIS 插件层通过稳定接口（C ABI 或 Qt 信号槽）调用，避免插件与 QGIS 共用 GEOS 的 ABI 冲突。

---

## 10. 性能技巧

1. **PreparedGeometry 是关键**：当对同一几何做 ≥3 次谓词测试时，先用 `PreparedGeometryFactory::prepare()` 包装，加速通常 5–50 倍。
2. **STRtree 批量构建**：插入所有数据后再查询；插入过程中查询性能差。
3. **TemplateSTRtree 优于 STRtree**：避免 `void*` 强转，类型安全。
4. **CascadedPolygonUnion**：N 个多边形合并时复杂度从 O(N²) 降至接近 O(N log N)。
5. **BufferOp 替代 buffer()**：需要细控端点样式、连接样式时使用 `BufferOp`，避免多次重设参数。
6. **PrecisionModel FIXED**：处理接近重合/共线的几何时，设 FIXED 模型（如 0.0001 米精度）可消除 TopologyException。
7. **空几何短路**：`isEmpty()` 检查廉价，避免空几何传入耗时运算。
8. **几何压缩存储**：长期存储用 WKB 而非 WKT，体积减少 50%+。
9. **复用 factory**：批量创建几何复用同一 `GeometryFactory`，减少 PrecisionModel 实例化开销。
10. **避免 GeometryCollection 传入集合运算**：GEOS 对 `GeometryCollection` 抛 `IllegalArgumentException`，需先 `UnaryUnionOp::Union()` 展平。
11. **IndexedPointInAreaLocator**：对同一多边形反复做"点是否在内部"测试时，比 `polygon->contains(point)` 快 10–100 倍。
12. **函数级并行**：`intersection` 等纯函数可并行（不同线程操作不同几何）；`UnaryUnionOp::Union()` 内部已并行化。

---

## 11. 官方资源

| 资源 | URL |
|------|-----|
| GEOS 主文档 | https://libgeos.org/ |
| C++ API Doxygen（最新） | https://libgeos.org/doxygen/latest/ |
| C++ 接口导览 | https://libgeos.org/doxygen/cpp_iface.html |
| C API（geos_c.h） | https://libgeos.org/doxygen/geos__c_8h.html |
| GeometryFactory | https://libgeos.org/doxygen/classgeos_1_1geom_1_1GeometryFactory.html |
| Geometry | https://libgeos.org/doxygen/classgeos_1_1geom_1_1Geometry.html |
| PreparedGeometry | https://libgeos.org/doxygen/classgeos_1_1geom_1_1prep_1_1PreparedGeometry.html |
| STRtree | https://libgeos.org/doxygen/classgeos_1_1index_1_1strtree_1_1STRtree.html |
| GitHub 仓库 | https://github.com/libgeos/geos |
| include/ 头文件 | https://github.com/libgeos/geos/tree/main/include |
| examples/ | https://github.com/libgeos/geos/tree/main/examples |
| tests/ | https://github.com/libgeos/geos/tree/main/tests |
| geosop CLI 工具 | https://github.com/libgeos/geos/tree/main/util/geosop |

---

**文档生成时间**: 2026-06-17  
**目标读者**: QGIS C++ 插件开发、独立 GIS 算法库开发  
**配套文档**: `01_gdal_ogr.md`、`03_proj.md`、`04_comparison.md`
