# GDAL/OGR C++ API 参考文档

> **版本目标**: GDAL 3.8+
> **官方文档**: https://gdal.org/en/stable/api/
> **Doxygen 全量参考**: https://gdal.org/en/stable/doxygen/index.html
> **GitHub 仓库**: https://github.com/OSGeo/gdal
> **关键源码目录**: `apps/`（命令行工具示例）、`autotest/`（回归测试，含大量 API 用法）、`gcore/`（核心栅格）、`ogr/`（矢量）、`frmts/`（栅格驱动）、`ogr/ogrsf_frmts/`（矢量驱动）

---

## 1. 库用途与范围

GDAL（Geospatial Data Abstraction Library）是地理空间数据读写的工业标准 C++ 库，由 OSGeo 维护。它包含两个紧密耦合的子系统：

| 子系统 | 用途 |
|--------|------|
| **GDAL（栅格）** | 读写 200+ 种栅格格式（GeoTIFF、COG、HFA/ERDAS、JPEG2000、NetCDF、HDF5、ENVI、PNG、JPEG 等）；栅格 I/O、波段统计、重采样、裁剪、金字塔、坐标重投影（`gdalwarp`）。 |
| **OGR（矢量）** | 读写 100+ 种矢量格式（Shapefile、GeoPackage、GML、KML、GeoJSON、FlatGeobuf、PostGIS、WFS、Parquet 等）；要素 CRUD、空间/属性过滤、SQL、几何操作。 |
| **OSR（空间参考）** | 坐标参考系定义、WKT 解析、EPSG 查询、坐标变换。 |
| **多维数组 API** | GDAL 2.x+ 引入的多维数组模型（`GDALGroup`、`GDALMDArray`），用于 NetCDF/HDF5/GRIB 等。 |
| **算法 API** | `gdalwarp`、`gdal_polygonize`、`gdal_rasterize`、`gdaldem`、`gdal_contour`、`gdal_proximity` 等可编程调用。 |

GDAL 是 QGIS、GRASS、Orfeo Toolbox、PostGIS Raster、Google Earth Engine 等几乎所有开源 GIS 软件的底层栅格引擎。

---

## 2. 安装

### 2.1 Windows — vcpkg（推荐）

```bash
# 仅核心（无可选依赖）
vcpkg install gdal:x64-windows

# 带全部可选格式驱动（耗时较长，建议在 triplet 中开启 features）
vcpkg install gdal[core,netcdf,hdf5,postgresql,geos,proj,curl,sqlite3,png,jpeg]:x64-windows

# 静态库
vcpkg install gdal:x64-windows-static
```

### 2.2 Linux — apt / dnf

```bash
# Debian/Ubuntu（GDAL 3.6 在 Ubuntu 24.04 LTS；3.8 需 ubuntugis-unstable 或自编译）
sudo apt update
sudo apt install libgdal-dev gdal-bin

# Fedora/RHEL
sudo dnf install gdal-devel gdal

# 查看版本
gdal-config --version      # 或 ogrinfo --version
pkg-config --modversion gdal
```

### 2.3 macOS — Homebrew / MacPorts

```bash
# Homebrew（默认带 GEOS/PROJ/CURL/SQLite/NetCDF 等）
brew install gdal

# MacPorts
sudo port install gdal +geos +proj +netcdf +hdf5
```

### 2.4 从源码编译（获取最新 3.8+）

```bash
git clone https://github.com/OSGeo/gdal.git
cd gdal
mkdir build && cd build
cmake .. \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/opt/gdal-3.10 \
  -DGDAL_USE_GEOS=ON \
  -DGDAL_USE_PROJ=ON \
  -DGDAL_USE_POSTGRESQL=ON \
  -DGDAL_USE_NETCDF=ON \
  -DGDAL_USE_HDF5=ON \
  -DGDAL_BUILD_OPTIONAL_DRIVERS=ON \
  -DBUILD_TESTING=ON
cmake --build . -j$(nproc)
cmake --install .
```

GDAL 自 3.5 起从 autotools 迁移到 CMake；`gdal-config` 脚本仍保留用于 pkg-config 风格查询。

---

## 3. CMake 集成

```cmake
cmake_minimum_required(VERSION 3.16)
project(gdal_demo LANGUAGES CXX)

find_package(GDAL 3.8 REQUIRED)        # 自 GDAL 3.5 起官方提供 Config 模式
# 等价旧写法：find_package(GDAL REQUIRED)  /  pkg-config gdal

add_executable(read_raster read_raster.cpp)
target_link_libraries(read_raster PRIVATE GDAL::GDAL)
target_compile_definitions(read_raster PRIVATE USE_GDAL=1)

# 若需要 OGR / OSR，符号已全部包含在 GDAL::GDAL 目标内，无需额外 link
```

**vcpkg 工具链下**：直接 `find_package(GDAL CONFIG REQUIRED)` + `target_link_libraries(... GDAL::GDAL)`。

**pkg-config 兼容**：`pkg_check_modules(GDAL REQUIRED gdal IMPORTED_TARGET)` + `target_link_libraries(... PkgConfig::GDAL)`。

**链接顺序**：GDAL 静态链接时通常需要顺带 `-lproj -lgeos -lgeos_c -lnetcdf -lhdf5 -lcurl -lsqlite3 -lpq -ljpeg -lpng -lz`。使用 CMake imported target 会自动处理。

---

## 4. 核心 C++ API 参考表

### 4.1 栅格数据集打开函数（C API 风格，返回 `GDALDatasetH`/`GDALDataset*`）

| 函数 | 签名 | 说明 |
|------|------|------|
| `GDALOpen` | `GDALDatasetH GDALOpen(const char* pszFilename, GDALAccess eAccess)` | 基本打开，`GA_ReadOnly` / `GA_Update` |
| `GDALOpenShared` | `GDALDatasetH GDALOpenShared(const char*, GDALAccess)` | 共享打开（同文件复用句柄） |
| `GDALOpenEx` | `GDALDatasetH GDALOpenEx(const char* pszFilename, unsigned int nOpenFlags, const char* const* papszAllowedDrivers, const char* const* papszOpenOptions, const char* const* papszSiblingFiles)` | **推荐**：支持驱动白名单、打开选项、共享、栅格/矢量模式分离 |

`nOpenFlags` 取值（位掩码）：

| 标志 | 值 | 含义 |
|------|----|------|
| `GDAL_OF_RASTER` | 0x02 | 仅栅格驱动 |
| `GDAL_OF_VECTOR` | 0x04 | 仅矢量驱动 |
| `GDAL_OF_GNM` | 0x08 | 地理网络模型 |
| `GDAL_OF_MULTIDIM_RASTER` | 0x10 | 多维数组 |
| `GDAL_OF_READONLY` | 0x00 | 只读 |
| `GDAL_OF_UPDATE` | 0x01 | 可写 |
| `GDAL_OF_SHARED` | 0x20 | 共享模式 |
| `GDAL_OF_VERBOSE_ERROR` | 0x40 | 出错时打印驱动尝试日志 |

C++ 推荐用 `std::unique_ptr` 配合自定义删除器（见 §7）。

### 4.2 `GDALDataset` 关键方法

| 分类 | 方法 | 签名摘要 |
|------|------|----------|
| 生命周期 | `Reference` / `Dereference` / `ReleaseRef` | `int Reference(); int Dereference(); int ReleaseRef();` |
| 关闭 | `Close` | `virtual CPLErr Close(GDALProgressFunc=nullptr, void*=nullptr);` |
| 缓存 | `FlushCache` | `virtual CPLErr FlushCache(bool bAtClosing=false);` |
| 维度 | `GetRasterXSize / GetRasterYSize / GetRasterCount` | 返回 `int` |
| 波段 | `GetRasterBand(int nBandId)` | 索引从 1 开始；返回 `GDALRasterBand*`（_dataset 拥有） |
| 地理变换 | `GetGeoTransform(double[6])` / `SetGeoTransform(const double*)` | 仿射变换 `[x0, dx, rot_x, y0, rot_y, dy]` |
| 投影 | `GetSpatialRef()` / `SetSpatialRef(const OGRSpatialReference*)` | GDAL 3.0+；旧 `GetProjectionRef()` 是兼容层 |
| 驱动 | `GetDriver()` / `GetDriverName()` | 返回 `GDALDriver*` / `const char*` |
| 矢量图层 | `GetLayerCount()` / `GetLayer(int)` / `GetLayerByName(const char*)` | 矢量数据集访问 |
| 创建图层 | `CreateLayer(name, srs, geomType, options)` | 返回 `OGRLayer*`（数据集拥有） |
| 删除图层 | `DeleteLayer(int)` | 返回 `OGRErr` |
| SQL | `ExecuteSQL(stmt, spatialFilter, dialect)` / `ReleaseResultSet(layer)` | 必须配对调用 |
| 文件列表 | `GetFileList()` | 返回 `char**`，调用方需 `CSLDestroy` |
| 线程安全 | `IsThreadSafe(int nScopeFlags)` | GDAL 3.10+，仅限 `GDAL_OF_RASTER` 只读栅格 |

### 4.3 `GDALRasterBand` 关键方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `GetXSize / GetYSize` | `int GetXSize() const; int GetYSize() const;` | 波段宽高（与 dataset 可能不同） |
| `GetRasterDataType` | `GDALDataType GetRasterDataType() const` | GDT_Byte / Int16 / UInt16 / Int32 / Float32 / Float64 / CInt16 / CFloat32 / CFloat64 等 |
| `GetBlockSize` | `void GetBlockSize(int* pnXSize, int* pnYSize) const` | 块大小；条带存储下 ysize=1 |
| `GetBlockXSize / GetBlockYSize` | `int GetBlockXSize(); int GetBlockYSize();` | 单独获取块维度 |
| **`ReadBlock`** | `CPLErr ReadBlock(int nXBlockOff, int nYBlockOff, void* pImage)` | 按 block 偏移读 |
| **`WriteBlock`** | `CPLErr WriteBlock(int nXBlockOff, int nYBlockOff, void* pImage)` | 按 block 偏移写 |
| **`RasterIO`** | `CPLErr RasterIO(GDALRWFlag eRWFlag, int nXOff, int nYOff, int nXSize, int nYSize, void* pData, int nBufXSize, int nBufYSize, GDALDataType eBufType, GSpacing nPixelSpace, GSpacing nLineSpace, GDALRasterIOExtraArg* psExtraArg)` | 通用 I/O，支持重采样、类型转换、稀疏步长 |
| **`ReadRaster`**（模板，GDAL 3.10+） | `template<class T> CPLErr ReadRaster(T* pData, size_t nArrayEltCount=0, double dfXOff=0, double dfYOff=0, double dfXSize=0, double dfYSize=0, size_t nBufXSize=0, size_t nBufYSize=0, GDALRIOResampleAlg=GRIORA_NearestNeighbour, GDALProgressFunc=nullptr, void*=nullptr)` | 类型安全模板版本，支持 `std::vector<T>` |
| **`WriteRaster`** | 通过 `RasterIO(GF_Write, ...)` 实现 | — |
| `GetNoDataValue` | `virtual double GetNoDataValue(int* pbSuccess=nullptr)` | 失败时 `*pbSuccess=FALSE` |
| `SetNoDataValue` | `virtual CPLErr SetNoDataValue(double)` | — |
| `GetMinimum / GetMaximum` | `virtual double GetMinimum(int* pbSuccess=nullptr)` | 可能返回统计值或 0 |
| `GetStatistics` | `virtual CPLErr GetStatistics(int bApproxOK, int bForce, double* pdfMin, double* pdfMax, double* pdfMean, double* pdfStdDev)` | 读 cached 统计；`bForce=FALSE` 时不扫描 |
| `ComputeStatistics` | `virtual CPLErr ComputeStatistics(int bApproxOK, double* min, double* max, double* mean, double* stddev, GDALProgressFunc, void*)` | 强制计算并写入元数据 |
| `GetColorInterpretation` | `virtual GDALColorInterp GetColorInterpretation()` | GCI_RedBand / GreenBand / BlueBand / AlphaBand / GrayIndex / PaletteIndex 等 |
| `SetColorInterpretation` | `virtual CPLErr SetColorInterpretation(GDALColorInterp)` | — |
| `GetColorTable` | `virtual GDALColorTable* GetColorTable()` | 调色板波段使用 |
| `Fill` | `virtual CPLErr Fill(double dfRealValue, double dfImaginaryValue=0)` | 整波段填充 |
| `GetOverviewCount / GetOverview` | `int GetOverviewCount(); GDALRasterBand* GetOverview(int)` | 金字塔访问 |

### 4.4 `GDALDriver` 关键方法

| 方法 | 签名 |
|------|------|
| `Create` | `GDALDataset* Create(const char* pszName, int nXSize, int nYSize, int nBands, GDALDataType eType, CSLConstList papszOptions=nullptr)` |
| `CreateMultiDimensional` | `GDALDataset* CreateMultiDimensional(const char*, CSLConstList, CSLConstList)` |
| `CreateCopy` | `GDALDataset* CreateCopy(const char* pszName, GDALDataset* poSrcDS, int bStrict, CSLConstList papszOptions, GDALProgressFunc pfnProgress, void* pProgressData)` |
| `Delete` | `CPLErr Delete(const char* pszName)` |
| `Rename` | `CPLErr Rename(const char* pszNewName, const char* pszOldName)` |
| `GetMetadataItem` / `GetMetadata` | 查询 `DCAP_RASTER` / `DCAP_VECTOR` / `DCAP_CREATE` / `DCAP_CREATECOPY` 等能力 |
| `GetDescription` / `SetDescription` | 驱动短名（如 "GTiff"） |

`GDALGetDriverByName("GTiff")` 或 `GDALDriverManager::GetDriverByName()` 获取驱动。

### 4.5 `OGRGeometry` 类层次与关键方法

```
OGRGeometry (抽象基类)
├── OGRPoint
├── OGRCurve (抽象)
│   ├── OGRSimpleCurve
│   │   ├── OGRLineString
│   │   └── OGRLinearRing
│   ├── OGRCircularString
│   └── OGRCompoundCurve
├── OGRCurvePolygon (抽象)
│   └── OGRPolygon
├── OGRGeometryCollection
│   ├── OGRMultiPoint
│   ├── OGRMultiCurve
│   │   └── OGRMultiLineString
│   └── OGRMultiSurface
│       └── OGRMultiPolygon
└── OGRPolyhedralSurface
    ├── OGRTIN
    └── OGRMultiPatch
```

**空间谓词**（依赖 GEOS；无 GEOS 时返回 FALSE）：

| 方法 | 签名 |
|------|------|
| `Intersects` | `virtual OGRBoolean Intersects(const OGRGeometry*) const` |
| `Equals` | `virtual OGRBoolean Equals(const OGRGeometry*) const = 0` |
| `Disjoint` | `OGRBoolean Disjoint(const OGRGeometry*) const` |
| `Touches` | `OGRBoolean Touches(const OGRGeometry*) const` |
| `Crosses` | `OGRBoolean Crosses(const OGRGeometry*) const` |
| `Contains` | `virtual OGRBoolean Contains(const OGRGeometry*) const` |
| `Within` | `virtual OGRBoolean Within(const OGRGeometry*) const` |
| `Overlaps` | `OGRBoolean Overlaps(const OGRGeometry*) const` |

**集合运算**（依赖 GEOS，返回新对象，调用方拥有）：

| 方法 | 签名 |
|------|------|
| `Intersection` | `OGRGeometry* Intersection(const OGRGeometry*) const` |
| `Union` | `OGRGeometry* Union(const OGRGeometry*) const` |
| `Difference` | `OGRGeometry* Difference(const OGRGeometry*) const` |
| `SymDifference` | `OGRGeometry* SymDifference(const OGRGeometry*) const` |
| `Buffer` | `OGRGeometry* Buffer(double dfDist, int nQuadSegs=30) const` |
| `ConvexHull` | `OGRGeometry* ConvexHull() const` |
| `ConcaveHull` | `OGRGeometry* ConcaveHull(double dfRatio, bool bAllowHoles) const`（GEOS ≥ 3.11） |
| `Boundary` | `OGRGeometry* Boundary() const` |
| `Centroid` / `getCentroid` | `OGRGeometry* Centroid() const` |

**度量与属性**：

| 方法 | 说明 |
|------|------|
| `Distance(const OGRGeometry*)` | 最近距离（依赖 GEOS） |
| `Area()` / `Length()` | 面积/长度 |
| `IsValid()` / `IsSimple()` / `IsRing()` | 有效性（GEOS） |
| `MakeValid(CSLConstList papszOptions=nullptr)` | GEOS ≥ 3.8 |
| `Normalize()` | 几何规范化 |
| `transform(OGRCoordinateTransformation*)` | 应用坐标变换 |
| `transformTo(const OGRSpatialReference*)` | 变换到指定 CRS |

**WKT/WKB I/O**：

```cpp
OGRErr importFromWkb(const void*, size_t=-1, OGRwkbVariant=wkbVariantOldOgc);
OGRErr exportToWkb(OGRwkbByteOrder, unsigned char*, OGRwkbVariant=wkbVariantOldOgc) const;
OGRErr importFromWkt(const char**);
OGRErr exportToWkt(char**) const;                       // C 风格，调用方 CPLFree
std::string exportToWkt(const OGRWktOptions&={}, OGRErr* err=nullptr) const;   // GDAL 3.x
```

### 4.6 `OGRGeometryFactory` 静态方法

| 方法 | 签名 |
|------|------|
| `createFromWkb` | `static OGRErr createFromWkb(const void*, const OGRSpatialReference*, OGRGeometry**, size_t=-1, OGRwkbVariant=wkbVariantOldOgc)` |
| `createFromWkt` | `static OGRErr createFromWkt(const char*, const OGRSpatialReference*, OGRGeometry**)` |
| `createFromWkt` (GDAL 3.11+) | `static std::pair<std::unique_ptr<OGRGeometry>, OGRErr> createFromWkt(const char*, const OGRSpatialReference*=nullptr)` |
| `createFromGML` | `static OGRGeometry* createFromGML(const char*)` |
| `createFromGeoJson` | `static OGRGeometry* createFromGeoJson(const char*, int=-1)` |
| `createFromGEOS` | `static OGRGeometry* createFromGEOS(GEOSContextHandle_t, GEOSGeom)` |
| `createGeometry` | `static OGRGeometry* createGeometry(OGRwkbGeometryType)` |
| `destroyGeometry` | `static void destroyGeometry(OGRGeometry*)` |
| `forceToPolygon` / `forceToLineString` / `forceToMultiPolygon` / `forceToMultiPoint` / `forceToMultiLineString` | 类型强制转换 |
| `forceTo` | `static OGRGeometry* forceTo(OGRGeometry*, OGRwkbGeometryType, CSLConstList=nullptr)` |
| `haveGEOS` | `static bool haveGEOS()` — 检测是否编译了 GEOS |
| `transformWithOptions` | `static OGRGeometry* transformWithOptions(const OGRGeometry*, OGRCoordinateTransformation*, CSLConstList, const TransformWithOptionsCache&) = TransformWithOptionsCache())` |

### 4.7 `OGRFeature` 关键方法

```cpp
explicit OGRFeature(const OGRFeatureDefn*);
static OGRFeature* CreateFeature(const OGRFeatureDefn*);
static void DestroyFeature(OGRFeature*);

GIntBig GetFID() const;
OGRErr SetFID(GIntBig);

OGRGeometry* GetGeometryRef();
OGRErr SetGeometry(const OGRGeometry*);              // 拷贝
OGRErr SetGeometryDirectly(OGRGeometry*);            // 转移所有权
OGRGeometry* StealGeometry();                        // 取走所有权

// 字段访问（按索引或字段名）
int    GetFieldAsInteger(int) const;
GIntBig GetFieldAsInteger64(int) const;
double GetFieldAsDouble(int) const;
const char* GetFieldAsString(int) const;
const int*  GetFieldAsIntegerList(int, int* pnCount) const;
const double* GetFieldAsDoubleList(int, int* pnCount) const;
GByte* GetFieldAsBinary(int, int* pnCount) const;
int    GetFieldAsDateTime(int, int*, int*, int*, int*, int*, int*, int*) const;

void SetField(int, int); void SetField(int, GIntBig);
void SetField(int, double); void SetField(int, const char*);
void SetField(int, int nCount, const int*);       // list
void SetField(int, int nCount, const double*);    // list
void SetField(int, int nCount, const void*);      // binary
void SetFieldNull(int); void UnsetField(int);

bool IsFieldSet(int) const; bool IsFieldNull(int) const; bool IsFieldSetAndNotNull(int) const;

OGRFeature* Clone() const;
OGRErr SetFrom(const OGRFeature*, int bForgiving=TRUE);
```

### 4.8 `OGRLayer` 关键方法

| 分类 | 方法 | 签名 |
|------|------|------|
| 遍历 | `ResetReading` | `virtual void ResetReading() = 0` |
| 遍历 | `GetNextFeature` | `virtual OGRFeature* GetNextFeature() = 0` |
| 随机访问 | `GetFeature` | `virtual OGRFeature* GetFeature(GIntBig nFID)` |
| 写入 | `CreateFeature` | `OGRErr CreateFeature(OGRFeature*)` |
| 写入 | `SetFeature` | `OGRErr SetFeature(OGRFeature*)` |
| 写入 | `DeleteFeature` | `virtual OGRErr DeleteFeature(GIntBig nFID)` |
| 空间过滤 | `SetSpatialFilter` | `OGRErr SetSpatialFilter(const OGRGeometry*)` |
| 空间过滤 | `SetSpatialFilterRect` | `OGRErr SetSpatialFilterRect(double minX, double minY, double maxX, double maxY)` |
| 属性过滤 | `SetAttributeFilter` | `virtual OGRErr SetAttributeFilter(const char* pszQuery)`（OGR SQL） |
| 元数据 | `GetLayerDefn` | `virtual const OGRFeatureDefn* GetLayerDefn() const` |
| 元数据 | `GetFeatureCount` | `virtual GIntBig GetFeatureCount(int bForce=TRUE)` |
| 元数据 | `GetSpatialRef` | `virtual const OGRSpatialReference* GetSpatialRef() const` |
| 范围 | `GetExtent` | `OGRErr GetExtent(OGREnvelope* psExtent, bool bForce=true)` |
| 事务 | `StartTransaction` / `CommitTransaction` / `RollbackTransaction` | 返回 `OGRErr` |
| 同步 | `SyncToDisk` | `virtual OGRErr SyncToDisk()` |
| 能力 | `TestCapability` | `virtual int TestCapability(const char*) const = 0`（OLCRandomRead / OLCSequentialWrite / OLCFastSpatialFilter 等） |

### 4.9 `OGRSpatialReference` 与 `OGRCoordinateTransformation`

```cpp
explicit OGRSpatialReference(const char* = nullptr);
OGRErr importFromEPSG(int);              // 如 4326 (WGS84)
OGRErr importFromEPSGA(int);
OGRErr importFromWkt(const char*);
OGRErr importFromProj4(const char*);
OGRErr importFromURN(const char*);        // "urn:ogc:def:crs:EPSG::4326"
OGRErr importFromUrl(const char*);
OGRErr SetFromUserInput(const char*);     // 自动识别 EPSG/WKT/PROJ/URN/URL
OGRErr exportToWkt(char**) const;
std::string exportToWkt(const char* const* papszOptions=nullptr) const;
OGRErr exportToProj4(char**) const;
OGRErr exportToPROJJSON(char**, const char* const* papszOptions) const;

OGRSpatialReference* Clone() const;
int IsGeographic() const; int IsProjected() const; int IsCompound() const; int IsVertical() const;
int IsSame(const OGRSpatialReference*, const char* const* papszOptions=nullptr) const;
const char* GetAuthorityCode(const char* pszTargetKey=nullptr) const;
const char* GetAuthorityName(const char* pszTargetKey=nullptr) const;
OSRAxisMappingStrategy GetAxisMappingStrategy() const;
void SetAxisMappingStrategy(OSRAxisMappingStrategy);   // OAMS_TRADITIONAL_GIS_ORDER 推荐

// 创建坐标变换
OGRCoordinateTransformation* OGRCreateCoordinateTransformation(
    const OGRSpatialReference* poSource, const OGRSpatialReference* poTarget);
OGRCoordinateTransformation* OGRCreateCoordinateTransformation(
    const OGRSpatialReference* poSource, const OGRSpatialReference* poTarget,
    const OGRCoordinateTransformationOptions& options);   // GDAL 3.0+

// 变换 API
virtual int Transform(int nCount, double* x, double* y, double* z=nullptr, double* t=nullptr,
                      int* pabSuccess=nullptr) = 0;
```

**关键变化（GDAL 3.0+）**：默认轴顺序为"权威合规"（lat, lon for EPSG:4326）。设 `SetAxisMappingStrategy(OAMS_TRADITIONAL_GIS_ORDER)` 可恢复 (x=lon, y=lat)。

---

## 5. 完整 C++ 代码示例

### 5.1 读取 GeoTIFF 并打印基本信息

```cpp
// file: read_raster.cpp
#include <gdal/gdal_priv.h>          // GDALDataset, GDALRasterBand
#include <gdal/cpl_conv.h>           // CPLFree
#include <gdal/ogr_spatialref.h>     // OGRSpatialReference
#include <iostream>
#include <memory>

struct GDALDatasetCloser {
    void operator()(GDALDataset* ds) const {
        if (ds) GDALClose(ds);
    }
};
using DatasetPtr = std::unique_ptr<GDALDataset, GDALDatasetCloser>;

int main(int argc, char** argv) {
    if (argc < 2) { std::cerr << "Usage: " << argv[0] << " <raster.tif>\n"; return 1; }

    GDALAllRegister();                         // 注册全部内置驱动（C API）
    // GDAL 3.x+ 推荐：GDALOpenEx + nOpenFlags，但 GDALOpen 仍可用

    DatasetPtr ds(static_cast<GDALDataset*>(
        GDALOpenEx(argv[1], GDAL_OF_RASTER | GDAL_OF_READONLY, nullptr, nullptr, nullptr)));
    if (!ds) { std::cerr << "Cannot open " << argv[1] << "\n"; return 2; }

    std::cout << "Driver:     " << ds->GetDriverName() << "\n";
    std::cout << "Size:       " << ds->GetRasterXSize() << " x " << ds->GetRasterYSize() << "\n";
    std::cout << "Bands:      " << ds->GetRasterCount() << "\n";

    double gt[6] = {0, 0, 0, 0, 0, 0};
    if (ds->GetGeoTransform(gt) == CE_None) {
        std::cout << "Origin:     (" << gt[0] << ", " << gt[3] << ")\n";
        std::cout << "Pixel size: (" << gt[1] << ", " << gt[5] << ")\n";
    }

    if (auto* srs = ds->GetSpatialRef()) {
        char* wkt = nullptr;
        srs->exportToWkt(&wkt);
        std::cout << "SRS WKT:\n" << (wkt ? wkt : "(null)") << "\n";
        CPLFree(wkt);
    }

    GDALRasterBand* band = ds->GetRasterBand(1);
    std::cout << "Band 1 type: " << GDALGetDataTypeName(band->GetRasterDataType()) << "\n";
    int hasNodata = FALSE;
    double nd = band->GetNoDataValue(&hasNodata);
    if (hasNodata) std::cout << "NoData: " << nd << "\n";

    int bOK = FALSE;
    double minv = band->GetMinimum(&bOK), maxv = band->GetMaximum(&bOK);
    if (bOK) std::cout << "Min/Max: " << minv << " / " << maxv << "\n";

    // 读取 256x256 缩略图为 Byte
    unsigned char thumb[256 * 256] = {0};
    CPLErr err = band->RasterIO(GF_Read, 0, 0,
        band->GetXSize(), band->GetYSize(), thumb, 256, 256, GDT_Byte, 0, 0, nullptr);
    if (err == CE_None) std::cout << "Thumbnail read OK\n";

    return 0;
}
```

**编译命令**：

```bash
# Linux/macOS
g++ -std=c++17 read_raster.cpp -o read_raster $(gdal-config --cflags --libs)

# CMake（推荐）
# 见 §3，target_link_libraries(read_raster PRIVATE GDAL::GDAL)
```

### 5.2 创建 GeoPackage 矢量图层并写入要素

```cpp
// file: write_vector.cpp
#include <gdal/gdal_priv.h>
#include <gdal/ogrsf_frmts.h>
#include <gdal/ogr_geometry.h>
#include <gdal/ogr_spatialref.h>
#include <iostream>
#include <memory>

int main() {
    GDALAllRegister();
    const char* drvName = "GPKG";
    GDALDriver* drv = GetGDALDriverManager()->GetDriverByName(drvName);
    if (!drv) { std::cerr << "GPKG driver missing\n"; return 1; }

    GDALDataset* ds = drv->Create("output.gpkg", 0, 0, 0, GDT_Unknown, nullptr);
    if (!ds) { std::cerr << "Create failed\n"; return 2; }

    OGRSpatialReference srs;
    srs.importFromEPSG(4326);
    srs.SetAxisMappingStrategy(OAMS_TRADITIONAL_GIS_ORDER);

    OGRLayer* layer = ds->CreateLayer("points", &srs, wkbPoint, nullptr);
    if (!layer) { GDALClose(ds); return 3; }

    OGRFieldDefn idField("id", OFTInteger64);
    idField.SetWidth(10);
    layer->CreateField(&idField);

    OGRFieldDefn nameField("name", OFTString);
    nameField.SetWidth(80);
    layer->CreateField(&nameField);

    layer->StartTransaction();
    const char* names[] = {"Beijing", "Shanghai", "Guangzhou"};
    double lons[] = {116.40, 121.47, 113.26};
    double lats[] = {39.90, 31.23, 23.13};
    for (int i = 0; i < 3; ++i) {
        OGRFeature feat(layer->GetLayerDefn());
        feat.SetField(0, (GIntBig)(i + 1));
        feat.SetField(1, names[i]);
        OGRPoint pt(lons[i], lats[i]);
        feat.SetGeometry(&pt);
        if (layer->CreateFeature(&feat) != OGRERR_NONE) {
            std::cerr << "CreateFeature failed at " << i << "\n";
        }
    }
    layer->CommitTransaction();
    layer->SyncToDisk();

    GDALClose(ds);
    std::cout << "Wrote 3 features to output.gpkg\n";
    return 0;
}
```

**编译命令**：

```bash
g++ -std=c++17 write_vector.cpp -o write_vector $(gdal-config --cflags --libs)
```

### 5.3 用 OGR 空间过滤 + 坐标变换

```cpp
// file: spatial_filter.cpp
#include <gdal/gdal_priv.h>
#include <gdal/ogrsf_frmts.h>
#include <gdal/ogr_spatialref.h>
#include <iostream>

int main(int argc, char** argv) {
    if (argc < 2) { std::cerr << "Usage: " << argv[0] << " <input.gpkg|shp>\n"; return 1; }
    GDALAllRegister();

    GDALDataset* ds = GDALOpenEx(argv[1], GDAL_OF_VECTOR | GDAL_OF_READONLY, nullptr, nullptr, nullptr);
    if (!ds) { std::cerr << "Open failed\n"; return 2; }

    OGRLayer* layer = ds->GetLayer(0);
    if (!layer) { GDALClose(ds); return 3; }

    // 构造 WGS84 范围框 (北京周边)
    OGRSpatialReference wgs84;
    wgs84.importFromEPSG(4326);
    wgs84.SetAxisMappingStrategy(OAMS_TRADITIONAL_GIS_ORDER);

    OGRPolygon box;
    OGRLinearRing ring;
    ring.addPoint(116.0, 39.5);
    ring.addPoint(117.0, 39.5);
    ring.addPoint(117.0, 40.5);
    ring.addPoint(116.0, 40.5);
    ring.addPoint(116.0, 39.5);
    box.addRing(&ring);
    box.assignSpatialReference(&wgs84);

    // 若图层 SRS 不同，需要先变换 box；这里假设同为 EPSG:4326
    layer->SetSpatialFilter(&box);
    layer->ResetReading();

    // 创建 WGS84 Web Mercator (EPSG:3857) 变换
    OGRSpatialReference webm;
    webm.importFromEPSG(3857);
    webm.SetAxisMappingStrategy(OAMS_TRADITIONAL_GIS_ORDER);

    auto* ct = OGRCreateCoordinateTransformation(&wgs84, &webm);
    if (!ct) { std::cerr << "CT failed\n"; GDALClose(ds); return 4; }

    int count = 0;
    while (auto* feat = layer->GetNextFeature()) {
        OGRGeometry* geom = feat->GetGeometryRef();
        if (geom) {
            geom->transform(ct);              // 就地变换到 Web Mercator
            std::cout << "FID " << feat->GetFID() << " -> WebMercator centroid: ";
            OGRPoint c;
            if (geom->Centroid(&c) == OGRERR_NONE) {
                std::cout << c.getX() << ", " << c.getY() << "\n";
            }
        }
        OGRFeature::DestroyFeature(feat);
        ++count;
    }
    std::cout << "Total matched: " << count << "\n";

    OGRCoordinateTransformation::DestroyCT(ct);
    GDALClose(ds);
    return 0;
}
```

---

## 6. 错误处理模式

GDAL 使用 `CPLErr` 枚举与全局错误号机制：

| `CPLErr` 值 | 含义 |
|-------------|------|
| `CE_None` | 成功 |
| `CE_Debug` | 调试信息 |
| `CE_Warning` | 警告，可继续 |
| `CE_Failure` | 操作失败 |
| `CE_Fatal` | 致命错误（进程通常终止） |

```cpp
#include <gdal/cpl_error.h>

// 1. 全局错误处理器
void CPL_STDCALL myErrorHandler(CPLErr eErrClass, CPLErr eErr, const char* msg) {
    fprintf(stderr, "[GDAL %d] %s\n", eErr, msg);
}
// 安装：
CPLSetErrorHandler(myErrorHandler);              // 或 CPLPushErrorHandler

// 2. 编程式查询
CPLErr err = band->ReadBlock(0, 0, buf);
if (err != CE_None) {
    int errNo = CPLGetLastErrorNo();             // CPLE_*
    const char* msg = CPLGetLastErrorMsg();
    CPLErrorNum type = CPLGetLastErrorType();
}

// 3. 矢量 API 用 OGRErr
OGRErr oe = layer->CreateFeature(&feat);
if (oe != OGRERR_NONE) { /* OGRERR_NOT_ENOUGH_DATA / OGRERR_UNSUPPORTED_GEOMETRY_TYPE ... */ }

// 4. 静默错误处理（线程局部栈）
CPLPushErrorHandler(CPLQuietErrorHandler);       // 抑制 stderr
... do work ...
CPLPopErrorHandler();

// 5. 错误上下文（GDAL 3.x 推荐使用 CPLSetCurrentErrorHandlerTarget）
CPLPushErrorHandler(CPLLoggingErrorHandler);
```

**关键 CPLE 错误号**：`CPLE_None`、`CPLE_AppDefined`、`CPLE_OutOfMemory`、`CPLE_FileIO`、`CPLE_OpenFailed`、`CPLE_IllegalArg`、`CPLE_NotSupported`、`CPLE_AssertionFailed`、`CPLE_NoWriteAccess`、`CPLE_UserInterrupt`。

---

## 7. 内存管理规则

GDAL 对象模型采用**引用计数 + 集中所有权**模式，规则如下：

| 对象 | 所有权 | 释放方式 |
|------|--------|----------|
| `GDALDataset*`（来自 `GDALOpen*`） | 调用方拥有 1 引用 | `GDALClose(ds)` 或 `ds->Close()` |
| `GDALDataset*`（来自 `driver->Create`） | 调用方拥有 | `GDALClose(ds)`（会 FlushCache） |
| `GDALRasterBand*`（来自 `GetRasterBand`） | dataset 拥有 | 不要 `delete`；dataset 关闭时自动 |
| `GDALDriver*` | `GDALDriverManager` 拥有 | 永不 `delete` |
| `OGRGeometry*`（来自 `Intersection`/`Buffer` 等） | 调用方拥有 | `OGRGeometryFactory::destroyGeometry(g)` 或 `delete g` |
| `OGRGeometry*`（来自 `feature->GetGeometryRef`） | feature 拥有 | 不要 `delete`；要转移用 `StealGeometry()` |
| `OGRFeature*`（来自 `GetNextFeature`） | 调用方拥有 | `OGRFeature::DestroyFeature(f)` 或 `delete f` |
| `OGRLayer*`（来自 `GetLayer` / `CreateLayer`） | dataset 拥有 | 不要 `delete` |
| `OGRLayer*`（来自 `ExecuteSQL`） | 调用方拥有（必须配对） | `ds->ReleaseResultSet(layer)` |
| `OGRSpatialReference*`（来自 `GetSpatialRef`） | dataset/layer 拥有 | 不要 `delete`；要独立用 `Clone()` |
| `OGRCoordinateTransformation*` | 调用方拥有 | `OGRCoordinateTransformation::DestroyCT(ct)` |
| `char**`（来自 `GetMetadata` / `GetFileList`） | 调用方拥有副本 | `CSLDestroy(papsz)` |
| `char*`（来自 `exportToWkt`） | 调用方拥有 | `CPLFree(p)` |

**Dereference vs delete**：

- `GDALDataset::Dereference()` 仅减少引用计数；**只有**引用计数归零时才销毁。`GDALClose()` 等价于"减少引用 + 在归零时销毁"的封装，是首选。
- `ReleaseRef()` 返回 TRUE 表示对象已被销毁。
- 不要对 `GDALRasterBand`、`OGRLayer`、`GDALDriver` 调用 `delete`，会破坏内部状态。

**RAII 包装**（推荐）：

```cpp
struct GDALCloser { void operator()(GDALDataset* p) const { if (p) GDALClose(p); } };
using DatasetUPtr = std::unique_ptr<GDALDataset, GDALCloser>;

struct OGRFeatureDeleter { void operator()(OGRFeature* p) const { OGRFeature::DestroyFeature(p); } };
using FeatureUPtr = std::unique_ptr<OGRFeature, OGRFeatureDeleter>;

struct OGRGeomDeleter { void operator()(OGRGeometry* p) const { OGRGeometryFactory::destroyGeometry(p); } };
using GeomUPtr = std::unique_ptr<OGRGeometry, OGRGeomDeleter>;

// GDAL 3.11+ 部分方法已直接返回 std::unique_ptr / std::pair<unique_ptr, OGRErr>
```

---

## 8. 线程安全说明

GDAL 文档对线程模型的明确规定：

| 操作 | 线程安全性 |
|------|------------|
| 同一 `GDALDataset` 并发读 | **不安全**（除非 `IsThreadSafe(GDAL_OF_RASTER)` 返回 true，GDAL 3.10+ 仅限只读栅格） |
| 不同 `GDALDataset` 在不同线程读 | 安全（每个 dataset 应在一个线程内使用） |
| 同一 `GDALDataset` 在多线程写 | 不安全 |
| 全局 `GDALAllRegister()` | 进程启动时调用一次即可；多次调用安全但无意义 |
| `OGRSpatialReference` 单实例 | 不可变查询方法线程安全；修改方法非线程安全。多线程使用前用 `AssignAndSetThreadSafe()` 克隆 |
| `OGRCoordinateTransformation` | 单实例非线程安全。每线程创建独立实例 |
| `CPLSetErrorHandler` | 操作线程局部错误栈；每线程可独立安装 |
| 全局配置 `CPLSetConfigOption` | 进程级；建议在主线程初始化时设置一次 |

**最佳实践**：

- 一线程一 dataset。批量并行处理时为每个工作线程打开独立 dataset。
- 共享只读 dataset 必须自行加锁，或使用 `GDAL_OF_SHARED` + 引用计数（仍非真正并行）。
- 跨线程传递 `OGRSpatialReference` 用 `AssignAndSetThreadSafe()` 创建线程安全副本。
- 不要跨线程共享 `OGRCoordinateTransformation`。

---

## 9. QGIS C++ 插件集成

QGIS 自身基于 GDAL/OGR 构建，C++ 插件可直接链接 GDAL：

### 9.1 独立 C++ 算法库（推荐架构）

`qgis-plugin-builder` 推荐将算法核心拆为独立 C++ 库（不依赖 QGIS），插件层仅做 UI 与数据桥接。该核心库可直接链接 GDAL/GEOS/PROJ：

```cmake
# core/CMakeLists.txt
find_package(GDAL 3.8 REQUIRED)
find_package(GEOS 3.12 REQUIRED)
find_package(PROJ 9.3 REQUIRED)

add_library(mygis_core SHARED
    raster_io.cpp
    vector_io.cpp
    reproject.cpp
    geometry_ops.cpp
)
target_link_libraries(mygis_core PRIVATE
    GDAL::GDAL
    GEOS::geos
    ${PROJ_LIBRARIES}
)
target_include_directories(mygis_core PUBLIC
    ${GDAL_INCLUDE_DIRS}
    ${GEOS_INCLUDE_DIRS}
    ${PROJ_INCLUDE_DIRS}
)
```

### 9.2 在 QGIS 插件内直接使用 GDAL

QGIS 已提供 `QgsGdalProvider`、`QgsOgrProvider`，但若需要直接调用 GDAL API（例如处理 QGIS 暂未封装的特性）：

```cmake
# 在 QGIS 插件 CMakeLists.txt 中
find_package(QGIS 3.34 REQUIRED)
find_package(GDAL 3.8 REQUIRED)

add_library(myst-plugin MODULE myst_plugin.cpp)
target_link_libraries(myst-plugin PRIVATE
    ${QGIS_CORE_LIBRARIES}
    ${QGIS_GUI_LIBRARIES}
    GDAL::GDAL
)
```

```cpp
#include <qgsproject.h>
#include <qgsvectorlayer.h>
#include <gdal/gdal_priv.h>
#include <gdal/ogrsf_frmts.h>

void exportLayerToGpkg(QgsVectorLayer* layer, const QString& path) {
    GDALAllRegister();
    GDALDriver* drv = GetGDALDriverManager()->GetDriverByName("GPKG");
    GDALDataset* ds = drv->Create(path.toUtf8().constData(), 0, 0, 0, GDT_Unknown, nullptr);
    // ... 用 layer->dataProvider() 迭代 features 写入 ds ...
    GDALClose(ds);
}
```

### 9.3 GDAL 与 QGIS 数据流的桥接

QGIS 通过 `QgsGdalUtils::gdalOpen()`、`QgsOgrUtils::ogrLayerToQgsFeature()` 等工具函数在内部类型与 GDAL 类型间转换。插件作者可直接复用这些工具，避免重复造轮子：

| QGIS 类 | GDAL 对应 |
|---------|-----------|
| `QgsRasterLayer` | `GDALDataset` + `GDALRasterBand` |
| `QgsVectorLayer` | `OGRLayer` |
| `QgsFeature` | `OGRFeature` |
| `QgsGeometry` | `OGRGeometry`（通过 `QgsGeometry::asWkb()` 桥接） |
| `QgsCoordinateReferenceSystem` | `OGRSpatialReference`（`toWkt()` / `fromWkt()`） |
| `QgsCoordinateTransform` | `OGRCoordinateTransformation` |

---

## 10. 性能技巧

1. **批量 I/O 用 `RasterIO` 而非 `ReadBlock`**：`RasterIO` 自动合并块请求、支持重采样与类型转换；`ReadBlock` 仅适用于按块流式处理。
2. **使用 `ReadRaster` 模板版本（GDAL 3.10+）**：避免手算缓冲区大小，编译期类型检查。
3. **关闭不必要的驱动**：`GDALOpenEx` 传 `papszAllowedDrivers` 限定驱动，加速探测。
4. **打开选项**：GeoTIFF 传 `GEOREF_SOURCES=INTERNAL,PAM,INTERNAL`、COG 传 `LEVEL=<n>`；通过 `papszOpenOptions` 数组传键值对。
5. **写入用事务**：对 GeoPackage/SQLite/PostGIS，每个 `CreateFeature` 都触发磁盘 I/O；用 `StartTransaction` / `CommitTransaction` 包裹批量。
6. **内存文件**：用 `MEM:::` 驱动创建内存栅格，避免临时磁盘 I/O。`GDALCreateMultiDimensional` 也支持 `MEM`。
7. **流式读 + 释放**：`GetNextFeature` 后立即 `DestroyFeature`，避免一次性载入整个图层。
8. **禁用 PAM 持久化**（用于临时文件）：`CPLSetConfigOption("GDAL_PAM_ENABLED", "NO")`。
9. **并行处理大栅格**：将栅格切分为行块，每块开独立 `GDALDataset` 句柄，多线程处理；用 `GDAL_OF_SHARED` 让 GDAL 共享块缓存（仍需自行加锁或独占 dataset）。
10. **SQL 走索引**：在 `SetAttributeFilter` 前确保字段有索引（GeoPackage/SQLite 自动建索引）；空间过滤会走 R-Tree（如 GeoPackage `gpkg_geometry_columns` 启用了 spatial index）。
11. **避免 `OGRCreateCoordinateTransformation` 在热循环内**：缓存 `OGRCoordinateTransformation` 实例（但不可跨线程）。
12. **统计信息预计算**：写完栅格后调用 `ComputeStatistics`，后续 `GetStatistics(bForce=FALSE)` 直接读元数据。

---

## 11. 官方资源

| 资源 | URL |
|------|-----|
| GDAL 主文档 | https://gdal.org/en/stable/ |
| C++ API 索引 | https://gdal.org/en/stable/api/ |
| Doxygen 全量 | https://gdal.org/en/stable/doxygen/index.html |
| Raster C++ API 入口 | https://gdal.org/en/stable/api/gdal_raster_cpp.html |
| Vector C++ API 入口 | https://gdal.org/en/stable/api/gdal_vector_cpp.html |
| OGRGeometry C++ | https://gdal.org/en/stable/api/ogrgeometry_cpp.html |
| OGRLayer C++ | https://gdal.org/en/stable/api/ogrlayer_cpp.html |
| OGRFeature C++ | https://gdal.org/en/stable/api/ogrfeature_cpp.html |
| SRS C++ | https://gdal.org/en/stable/api/ogrspatialref.html |
| 错误处理 | https://gdal.org/en/stable/api/error_handling.html |
| GitHub 仓库 | https://github.com/OSGeo/gdal |
| apps/ 源码（示例） | https://github.com/OSGeo/gdal/tree/master/apps |
| autotest/（API 用例） | https://github.com/OSGeo/gdal/tree/master/autotest |
| 教程（Raster） | https://gdal.org/en/stable/tutorials/raster_api_tut.html |
| 教程（Vector） | https://github.com/OSGeo/gdal/blob/master/doc/source/tutorials/vector_api_tut.rst |

---

**文档生成时间**: 2026-06-17  
**目标读者**: QGIS C++ 插件开发、独立 GIS 算法库开发  
**配套文档**: `02_geos.md`、`03_proj.md`、`04_comparison.md`
