# PROJ C++ API 参考文档

> **版本目标**: PROJ 9.3+
> **官方文档**: https://proj.org/en/stable/development/api/
> **C API 参考索引**: https://proj.org/en/stable/development/reference/index.html
> **函数参考**: https://proj.org/en/stable/development/reference/functions.html
> **数据类型参考**: https://proj.org/en/stable/development/reference/datatypes.html
> **GitHub 仓库**: https://github.com/OSGeo/PROJ
> **关键源码目录**: `src/`（实现：`create.cpp`、`trans.cpp`、`info.cpp`、`crs_to_crs.cpp`、`coordinates.cpp`、`coord_operation.cpp`、`iso19111/`）、`include/`（公共头 `proj.h`、`proj_constants.h`、`proj_experimental.h`）、`examples/`（C 用法）、`docs/source/`（ReST 源文档）

---

## 1. 库用途与范围

PROJ 是地理坐标参考系（CRS）与坐标变换的工业标准 C 库（含 C++ 封装）。由 OSGeo 维护，自 9.0 起全部算法基于 ISO 19111 对象模型重构，统一管理 CRS、坐标操作、变换管道。

**核心能力**：

| 类别 | 说明 |
|------|------|
| CRS 定义与解析 | EPSG 代码、WKT（1/2/2019）、PROJ 字符串、ProjJSON、URN、URL、用户输入自动识别 |
| 坐标变换 | 投影正反变换、基准面变换（如 WGS84↔北京54/CGCS2000）、4D 时空变换（位置+时间） |
| 转换管道 | 串联/并联多个操作（pipeline、push、pop、+proj=pipeline +step ...） |
| CRS-to-CRS 自动发现 | 通过 PROJ 数据库查询源/目标 CRS 之间的最佳操作（含区域适配） |
| 高精度变换 | 时变坐标框架（如 ITRF 系列）、EGM 大地水准面、NTv2 网格变换 |
| 数据库访问 | 内置 SQLite 数据库（`proj.db`）查询 EPSG、ESRI、IGNF 等权威定义 |
| 网格文件 | 支持 NTv2、GSB、GTX、DAT 等网格格式；在线 `cdn.proj.org` 自动下载缺失网格 |
| 命令行工具 | `proj`（投影）、`cs2cs`（CRS 变换）、`cct`（通用坐标转换）、`geod`（大地测量）、`projinfo`（CRS 查询）、`projsync`（网格同步）、`gie`（测试） |

PROJ 是 GDAL、QGIS、PostGIS、PostgreSQL、MapServer、GeoTools、ArcGIS Pro（部分）等几乎所有 GIS 软件的坐标变换底层。

**关于 "C++ API"**：PROJ 公共 API 实际是 **C API**（`proj.h`），但完全兼容 C++ 调用。PROJ 在 `proj_experimental.h` 中提供 RAII C++ 包装类（`osgeo::proj::io::WKTParser`、`osgeo::proj::crs::CRS` 等 ISO 19111 对象模型）。**绝大多数 C++ 项目直接使用 C API**，本文档同样以此为主，并补充 ISO 19111 C++ 对象模型概览。

---

## 2. 安装

### 2.1 Windows — vcpkg

```bash
vcpkg install proj:x64-windows
# 带网络/CURL 支持（自动下载网格）
vcpkg install proj[core,curl,netcdf,tiff]:x64-windows
# 静态库
vcpkg install proj:x64-windows-static
```

### 2.2 Linux — apt / dnf

```bash
# Debian/Ubuntu（注意：发行版版本可能较旧；9.3+ 需 OSGeo PPA 或自编译）
sudo apt install libproj-dev proj-bin proj-data

# Fedora/RHEL
sudo dnf install proj-devel proj proj-data

# 验证
projinfo -o PROJ 4326
```

### 2.3 macOS — Homebrew / MacPorts

```bash
brew install proj
sudo port install proj +tiff +curl
```

### 2.4 从源码编译

```bash
git clone https://github.com/OSGeo/PROJ.git
cd PROJ
mkdir build && cd build
cmake .. \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/opt/proj-9.4 \
  -DENABLE_TIFF=ON \
  -DENABLE_CURL=ON \
  -DBUILD_TESTING=ON \
  -DBUILD_PROJSYNC=ON
cmake --build . -j$(nproc)
cmake --install .
# 下载网格数据
projsync --system-directory --all
```

依赖：libtiff（启用 TIFF 网格）、libcurl（启用在线网格下载）、SQLite ≥ 3.11（数据库访问）。

---

## 3. CMake 集成

```cmake
cmake_minimum_required(VERSION 3.16)
project(proj_demo LANGUAGES CXX C)

# PROJ 6.0+ 提供 CMake Config 模式
find_package(PROJ 9.3 REQUIRED)

add_executable(proj_demo proj_demo.cpp)
target_link_libraries(proj_demo PRIVATE ${PROJ_LIBRARIES})
target_include_directories(proj_demo PRIVATE ${PROJ_INCLUDE_DIRS})
# 或使用 imported target（PROJ 9.x+）：
# target_link_libraries(proj_demo PRIVATE PROJ::proj)
```

**pkg-config 兼容**：`pkg_check_modules(PROJ REQUIRED proj IMPORTED_TARGET)` + `target_link_libraries(... PkgConfig::PROJ)`。

链接顺序：`-lproj -ltiff -lcurl -lsqlite3 -lz`（静态链接时）；动态链接只需 `-lproj`。

---

## 4. 核心 C API 参考表

所有函数声明在 `proj.h`。命名空间为全局 C 函数（无前缀，仅 `proj_` / `pj_`）。

### 4.1 关键数据类型

#### `PJ_CONTEXT`（线程上下文）

```c
typedef struct PJ_CONTEXT PJ_CONTEXT;
```

线程上下文，隔离错误状态、日志、数据库连接、网格缓存。**每个使用 PROJ 的线程应有独立 context**。`NULL` context 表示使用默认上下文（线程局部），但不推荐生产使用。

#### `PJ`（转换对象 / CRS 对象）

```c
typedef struct PJ PJ;
```

不透明句柄，可表示：
- 单个投影或变换（如 `+proj=utm +zone=33`）
- CRS 对象（EPSG:4326 等）
- 坐标操作管道
- CRS-to-CRS 组合变换

`PJ` 的具体语义由创建函数决定。`proj_create` 返回的 `PJ` 是 CRS 还是操作，取决于 `definition` 内容；`proj_create_crs_to_crs` 返回的是操作对象。

#### `PJ_COORD`（通用坐标联合体）

```c
typedef union PJ_COORD {
    double v[4];        // 索引访问
    struct { double x, y, z, t; } xyzt;
    struct { double x, y, z; }    xyz;
    struct { double x, y; }       xy;
    struct { double u, v, w, t; } uvwt;
    struct { double u, v, w; }    uvw;
    struct { double u, v; }       uv;
    struct { double lam, phi, z, t; } lpzt;   // 经纬度+高+时
    struct { double lam, phi, z; }    lpz;
    struct { double lam, phi; }       lp;
    struct { double east, north, up, t; } enu;   // 局部 ENU
    struct { double o, p, k; }             opk;  // 偏航/俯仰/翻滚
    struct { double geod, az, rev_az; }    geod; // 大地测量
} PJ_COORD;
```

**初始化助手**：

```c
PJ_COORD proj_coord(double x, double y, double z, double t);
```

按 `(x, y, z, t)` 顺序填充，可直接赋给任意 `PJ_COORD`。其他成员是同一内存的不同视图。

#### `PJ_AREA`（变换使用区域）

```c
typedef struct PJ_AREA PJ_AREA;

PJ_AREA* proj_area_create(void);
void     proj_area_destroy(PJ_AREA* area);
int      proj_area_set_bbox(PJ_AREA* area,
                            double west_lon_degree,
                            double south_lat_degree,
                            double east_lon_degree,
                            double north_lat_degree);
```

用于 `proj_create_crs_to_crs` 的区域适配，选择该区域内的最佳变换（如中国境内 WGS84↔CGCS2000 用特定七参）。

#### `PJ_INFO`（PROJ 库信息）

```c
typedef struct {
    int         major;        // 主版本号
    int         minor;        // 次版本号
    int         patch;        // 补丁号
    const char* release;      // 完整版本字符串 "9.3.1 [NETWORK_ENABLED]"
    const char* version;      // "9.3.1"
    const char* searchpath;   // PROJ 数据搜索路径
} PJ_INFO;
```

通过 `proj_info()` 取得。

#### `PJ_PROJ_INFO`（PJ 对象信息）

```c
typedef struct {
    const char* id;           // 操作标识（如 "utm+zone=33"）
    const char* description;  // 描述
    const char* definition;   // PROJ 字符串或 WKT
    int         has_inverse;  // 是否有反变换
    double      accuracy;     // 精度（米），-1 未知
} PJ_PROJ_INFO;
```

通过 `proj_pj_info(P)` 取得。

### 4.2 枚举

#### `PJ_DIRECTION`（变换方向）

| 枚举值 | 数值 | 含义 |
|--------|------|------|
| `PJ_IDENT` | `0` | 恒等变换 |
| `PJ_FWD` | `1` | 正向（投影方向） |
| `PJ_INV` | `-1` | 逆向（反投影方向） |

```c
typedef int PJ_DIRECTION;
```

#### 其他枚举

| 枚举 | 用途 |
|------|------|
| `PJ_TYPE` | 对象类型（CRS/操作/参数等，含 `PJ_TYPE_CRS`、`PJ_TYPE_PROJ`、`PJ_TYPE_TRANSFORMATION` 等） |
| `PJ_CATEGORY` | 数据库对象类别（`PJ_CATEGORY_ELLIPSOID`、`PJ_CATEGORY_CRS`、`PJ_CATEGORY_COORDINATE_OPERATION` 等） |
| `PJ_COMPARISON_CRITERION` | 等价比较准则 |
| `PJ_LOG_LEVEL` | 日志级别（`PJ_LOG_NONE`/`PJ_LOG_ERROR`/`PJ_LOG_DEBUG`/`PJ_LOG_TRACE`/`PJ_LOG_TELL`） |
| `PJ_GUESSED_WKT_DIALECT` | WKT 方言（`PJ_GUESSED_WKT2_2019`、`PJ_GUESSED_WKT1_GDAL`、`PJ_GUESSED_WKT1_ESRI`） |

### 4.3 上下文管理

| 函数 | 签名 | 说明 |
|------|------|------|
| `proj_context_create` | `PJ_CONTEXT* proj_context_create(void)` | 创建默认 context |
| `proj_context_clone` | `PJ_CONTEXT* proj_context_clone(PJ_CONTEXT* ctx)` | 克隆 context（自 7.2） |
| `proj_context_destroy` | `void proj_context_destroy(PJ_CONTEXT* ctx)` | 销毁 context |
| `proj_assign_context` | `void proj_assign_context(PJ* obj, PJ_CONTEXT* ctx)` | 重新分配 PJ 的 context（跨线程使用克隆对象时） |

### 4.4 对象创建与销毁

| 函数 | 签名 | 说明 |
|------|------|------|
| `proj_create` | `PJ* proj_create(PJ_CONTEXT* ctx, const char* definition)` | 从字符串创建（PROJ / WKT / EPSG:code / 名称 / URN） |
| `proj_create_argv` | `PJ* proj_create_argv(PJ_CONTEXT* ctx, int argc, char** argv)` | argc/argv 形式创建 |
| `proj_create_crs_to_crs` | `PJ* proj_create_crs_to_crs(PJ_CONTEXT* ctx, const char* source_crs, const char* target_crs, PJ_AREA* area)` | CRS-to-CRS 自动管道 |
| `proj_create_crs_to_crs_from_pj` | `PJ* proj_create_crs_to_crs_from_pj(PJ_CONTEXT* ctx, PJ* source_crs, PJ* target_crs, PJ_AREA* area, const char* const* options)` | 同上但用 `PJ*` 输入 CRS（自 6.2） |
| `proj_normalize_for_visualization` | `PJ* proj_normalize_for_visualization(PJ_CONTEXT* ctx, const PJ* obj)` | 返回轴序符合可视化（x=东, y=北）的版本 |
| `proj_destroy` | `PJ* proj_destroy(PJ* P)` | 销毁 PJ（返回 NULL 便于 `p = proj_destroy(p);`） |

**`proj_create_crs_to_crs_from_pj` 选项**：

| 选项 | 取值 | 说明 |
|------|------|------|
| `AUTHORITY` | `EPSG`/`PROJ`/`OGC` 等 | 输出操作标识的权威 |
| `ACCURACY` | 米数（double） | 期望精度上限 |
| `ALLOW_BALLPARK` | `YES`/`NO` | 是否允许 ballpark 变换（无精确变换时的近似） |
| `ONLY_BEST` | `YES`/`NO` | 仅使用最佳可用变换（PROJ 9.4+ 默认 YES） |
| `FORCE_OVER` | `YES`/`NO` | 强制跨越反子午线处理 |

### 4.5 坐标转换

| 函数 | 签名 | 说明 |
|------|------|------|
| `proj_trans` | `PJ_COORD proj_trans(PJ* P, PJ_DIRECTION direction, PJ_COORD coord)` | 转换单个坐标 |
| `proj_trans_array` | `int proj_trans_array(PJ* P, PJ_DIRECTION direction, size_t n, PJ_COORD* coord)` | 批量转换 `PJ_COORD[]`，失败点置 `HUGE_VAL`，返回 0 全成功否则错误号 |
| `proj_trans_generic` | `size_t proj_trans_generic(PJ* P, PJ_DIRECTION direction, double* x, size_t sx, size_t nx, double* y, size_t sy, size_t ny, double* z, size_t sz, size_t nz, double* t, size_t st, size_t nt)` | 通用批量转换，支持 stride（步长字节）以适配自定义结构体；返回成功数 |
| `proj_roundtrip` | `int proj_roundtrip(PJ* P, PJ_DIRECTION direction, int n, PJ_COORD* coord)` | 测试往返精度（P 正向再逆向 n 次） |

**`proj_trans_generic` 的步长参数**：`sx` 是相邻元素的字节间距。若 x 是结构体首字段，`sx = sizeof(MyStruct)`，可一次性变换 SoA/AoS 数据；若仅变换一部分点，`sx = 0` 视为"广播"（所有点共用同一个值）。

### 4.6 信息查询

| 函数 | 签名 | 说明 |
|------|------|------|
| `proj_info` | `PJ_INFO proj_info(void)` | PROJ 库信息（版本、搜索路径） |
| `proj_pj_info` | `PJ_PROJ_INFO proj_pj_info(const PJ* P)` | PJ 对象信息（id、定义、精度、是否有反变换） |
| `proj_get_name` | `const char* proj_get_name(const PJ* obj)` | 对象名称 |
| `proj_get_id_code` | `const char* proj_get_id_code(const PJ* obj, int index)` | 对象标识代码（index 从 0 起） |
| `proj_get_type` | `PJ_TYPE proj_get_type(const PJ* obj)` | 对象类型 |
| `proj_get_area_of_use` | `int proj_get_area_of_use(PJ_CONTEXT* ctx, const PJ* obj, double* out_west_lon_degree, double* out_south_lat_degree, double* out_east_lon_degree, double* out_north_lat_degree, const char** out_area_name)` | 使用区域 |
| `proj_context_get_database_path` | `const char* proj_context_get_database_path(PJ_CONTEXT* ctx)` | 当前数据库路径（`proj.db`） |

### 4.7 错误处理

| 函数 | 签名 | 说明 |
|------|------|------|
| `proj_errno` | `int proj_errno(PJ* P)` | PJ 当前错误号（0 = 无错） |
| `proj_context_errno` | `int proj_context_errno(PJ_CONTEXT* ctx)` | context 当前错误号 |
| `proj_errno_string` | `const char* proj_errno_string(int err)` ⚠️ **已弃用**（线程不安全） | 错误号转描述 |
| `proj_context_errno_string` | `const char* proj_context_errno_string(PJ_CONTEXT* ctx, int err)` | 错误号转描述（线程安全，自 8.0） |
| `proj_errno_reset` | `int proj_errno_reset(PJ* P)` | 重置错误号为 0 并返回原值 |
| `proj_context_errno_reset` | `int proj_context_errno_reset(PJ_CONTEXT* ctx)` | 重置 context 错误号 |

**常见错误号**（`PJD_ERR_*` / `PROJ_ERR_*`）：

| 错误号常量 | 含义 |
|-----------|------|
| `PROJ_ERR_OTHER` | 其他错误 |
| `PROJ_ERR_INVALID_OP` | 操作非法 |
| `PROJ_ERR_INVALID_OP_WRONG_SYNTAX` | PROJ 字符串语法错误 |
| `PROJ_ERR_INVALID_OP_MISSING_ARG` | 缺少参数 |
| `PROJ_ERR_INVALID_OP_ILLEGAL_ARG_VALUE` | 参数值非法 |
| `PROJ_ERR_INVALID_OP_MUTUALLY_EXCLUSIVE_ARGS` | 参数互斥 |
| `PROJ_ERR_INVALID_OP_FILE_NOT_FOUND_OR_INVALID` | 文件未找到或非法 |
| `PROJ_ERR_COORD_TRANSFM` | 坐标变换错误 |
| `PROJ_ERR_COORD_TRANSFM_INVALID_COORD` | 坐标值非法（超出投影域） |
| `PROJ_ERR_COORD_TRANSFM_OUTSIDE_PROJECTION_DOMAIN` | 坐标在投影有效域外 |
| `PROJ_ERR_COORD_TRANSFM_NO_CONVERGENCE` | 迭代不收敛 |
| `PROJ_ERR_COORD_TRANSFM_OUTSIDE_GRID` | 坐标在网格变换覆盖域外 |
| `PROJ_ERR_COORD_TRANSFM_GRID_AT_NODATA` | 网格该处为 nodata |

---

## 5. 完整 C++ 代码示例

### 5.1 EPSG:4326 → EPSG:32633（WGS84 → UTM Zone 33N）

```cpp
// file: reproject_point.cpp
#include <proj.h>
#include <iostream>
#include <memory>
#include <vector>

struct PJDestructor {
    void operator()(PJ* p) const { if (p) proj_destroy(p); }
};
struct ContextDestructor {
    void operator()(PJ_CONTEXT* c) const { if (c) proj_context_destroy(c); }
};
using PJPtr = std::unique_ptr<PJ, PJDestructor>;
using ContextPtr = std::unique_ptr<PJ_CONTEXT, ContextDestructor>;

int main() {
    ContextPtr ctx(proj_context_create());
    if (!ctx) { std::cerr << "ctx create failed\n"; return 1; }

    // 创建 CRS-to-CRS 变换：WGS84 经纬度 -> UTM 33N
    PJPtr P(proj_create_crs_to_crs(ctx.get(), "EPSG:4326", "EPSG:32633", nullptr));
    if (!P) {
        std::cerr << "proj_create_crs_to_crs failed: "
                  << proj_context_errno_string(ctx.get(), proj_context_errno(ctx.get()))
                  << "\n";
        return 2;
    }

    // 关键：proj_create_crs_to_crs 默认遵循 CRS 的轴序（EPSG:4326 是 lat,lon）
    // 想用 (lon, lat) 顺序必须用 proj_normalize_for_visualization
    PJPtr norm(proj_normalize_for_visualization(ctx.get(), P.get()));
    if (!norm) { std::cerr << "normalize failed\n"; return 3; }
    P.reset(norm.release());   // 用归一化版本替换

    // 北京 (lon=116.40, lat=39.90) -> UTM 33N
    // 注意：归一化后输入顺序是 (lon, lat) = (x, y)
    PJ_COORD in;
    in.lpzt.lam = 116.40;      // lon
    in.lpzt.phi = 39.90;       // lat
    in.lpzt.z   = 0.0;
    in.lpzt.t   = 0.0;

    PJ_COORD out = proj_trans(P.get(), PJ_FWD, in);
    if (proj_errno(P.get()) != 0) {
        std::cerr << "trans failed: "
                  << proj_context_errno_string(ctx.get(), proj_errno(P.get())) << "\n";
        return 4;
    }
    std::cout << "UTM 33N Easting:  " << out.xy.x << "\n";
    std::cout << "UTM 33N Northing: " << out.xy.y << "\n";

    // 反变换验证
    PJ_COORD back = proj_trans(P.get(), PJ_INV, out);
    std::cout << "Back to WGS84: (" << back.lp.lam << ", " << back.lp.phi << ")\n";

    // 检查往返精度
    PJ_COORD rt[1] = {in};
    proj_roundtrip(P.get(), PJ_FWD, 1, rt);
    std::cout << "Roundtrip error (m): "
              << std::hypot(rt[0].lp.lam - in.lp.lam, rt[0].lp.phi - in.lp.phi) * 1e5
              << " (approx)\n";

    return 0;
}
```

**编译**：

```bash
g++ -std=c++17 reproject_point.cpp -o reproject_point $(pkg-config --cflags --libs proj)

# CMake
# target_link_libraries(reproject_point PRIVATE ${PROJ_LIBRARIES})
```

### 5.2 批量变换 + 区域适配（WGS84↔CGCS2000 在中国境内）

```cpp
// file: batch_transform.cpp
#include <proj.h>
#include <iostream>
#include <memory>
#include <vector>

int main() {
    auto ctx = proj_context_create();
    auto area = proj_area_create();
    // 限定中国境内 bbox（西经/南纬/东经/北纬）
    proj_area_set_bbox(area, 73.0, 18.0, 135.0, 53.0);

    // WGS84 -> CGCS2000 / 3-degree Gauss-Kruger zone 39
    auto P = proj_create_crs_to_crs(ctx,
        "EPSG:4326",                          // WGS84
        "EPSG:4527",                          // CGCS2000 / 3-degree GK zone 39
        area);
    if (!P) {
        std::cerr << "create failed: "
                  << proj_context_errno_string(ctx, proj_context_errno(ctx)) << "\n";
        return 1;
    }
    auto norm = proj_normalize_for_visualization(ctx, P);
    proj_destroy(P);
    P = norm;

    // 1000 个点（北京周边模拟）
    std::vector<PJ_COORD> coords;
    for (int i = 0; i < 1000; ++i) {
        PJ_COORD c = proj_coord(116.0 + (i % 100) * 0.001,
                                 39.5 + (i / 100) * 0.001, 0, 0);
        coords.push_back(c);
    }

    // 批量转换
    int err = proj_trans_array(P, PJ_FWD, coords.size(), coords.data());
    if (err != 0) {
        std::cerr << "trans_array error: "
                  << proj_context_errno_string(ctx, err) << "\n";
    }

    std::cout << "First 3 results (CGCS2000 GK zone 39):\n";
    for (size_t i = 0; i < 3 && i < coords.size(); ++i) {
        std::cout << "  (" << coords[i].xy.x << ", " << coords[i].xy.y << ")\n";
    }

    // 显示精度信息
    PJ_PROJ_INFO info = proj_pj_info(P);
    std::cout << "Operation:    " << (info.id ? info.id : "(null)") << "\n"
              << "Description:  " << (info.description ? info.description : "(null)") << "\n"
              << "Accuracy (m): " << info.accuracy << "\n"
              << "Definition:   " << (info.definition ? info.definition : "(null)") << "\n";

    proj_destroy(P);
    proj_area_destroy(area);
    proj_context_destroy(ctx);
    return 0;
}
```

### 5.3 WKT 解析、网格变换、proj_trans_generic stride

```cpp
// file: advanced.cpp
#include <proj.h>
#include <iostream>
#include <vector>
#include <string>

// 自定义点结构（演示 stride 用法）
struct MyPoint {
    double lon;       // x
    double lat;       // y
    double elevation; // z
    int    id;        // 用户数据
    double out_x;     // 变换结果 x
    double out_y;     // 变换结果 y
};

int main() {
    auto ctx = proj_context_create();

    // 从 WKT2 创建 CRS（示例：自定义投影）
    const char* wkt2 =
        "GEOGCRS[\"WGS 84\","
        "  ENSEMBLE[\"World Geodetic System 1984 ensemble\","
        "    MEMBER[\"World Geodetic System 1984 (Transit)\"],"
        "    MEMBER[\"World Geodetic System 1984 (G730)\"],"
        "    ELLIPSOID[\"WGS 84\",6378137,298.257223563],"
        "    ENSEMBLEACCURACY[2.0]],"
        "  CS[ellipsoidal,2],"
        "    AXIS[\"geodetic latitude (Lat)\",north],"
        "    AXIS[\"geodetic longitude (Lon)\",east],"
        "    UNIT[\"degree\",0.0174532925199433]]";

    auto srcCRS = proj_create(ctx, wkt2);
    auto dstCRS = proj_create(ctx, "EPSG:3857");    // Web Mercator
    if (!srcCRS || !dstCRS) { std::cerr << "CRS create failed\n"; return 1; }

    auto P = proj_create_crs_to_crs_from_pj(ctx, srcCRS, dstCRS, nullptr, nullptr);
    auto norm = proj_normalize_for_visualization(ctx, P);
    proj_destroy(P);
    P = norm;

    std::vector<MyPoint> pts = {
        {116.40, 39.90, 50, 1, 0, 0},
        {121.47, 31.23, 10, 2, 0, 0},
        {113.26, 23.13, 20, 3, 0, 0},
    };

    // 用 stride 将变换结果直接写入 pts[i].out_x/out_y
    size_t n = pts.size();
    proj_trans_generic(P, PJ_FWD,
        &pts[0].lon,   sizeof(MyPoint), n,        // 输入 x
        &pts[0].lat,   sizeof(MyPoint), n,        // 输入 y
        &pts[0].elevation, sizeof(MyPoint), n,    // 输入 z
        nullptr, 0, 0,                            // t 不变换
        // 输出 x
        nullptr, 0, 0,
        nullptr, 0, 0,
        nullptr, 0, 0);
    // 上面将原值就地覆盖，需要分开输入输出。下面是正确的双缓冲做法：
    std::vector<double> xs(n), ys(n);
    for (size_t i = 0; i < n; ++i) { xs[i] = pts[i].lon; ys[i] = pts[i].lat; }
    proj_trans_generic(P, PJ_FWD,
        xs.data(), sizeof(double), n,
        ys.data(), sizeof(double), n,
        nullptr,   0,              0,
        nullptr,   0,              0);
    for (size_t i = 0; i < n; ++i) { pts[i].out_x = xs[i]; pts[i].out_y = ys[i]; }

    for (const auto& p : pts) {
        std::cout << "id=" << p.id << " WebMercator: ("
                  << p.out_x << ", " << p.out_y << ")\n";
    }

    // 显示数据库路径
    const char* db = proj_context_get_database_path(ctx);
    std::cout << "PROJ database: " << (db ? db : "(default)") << "\n";

    PJ_INFO info = proj_info();
    std::cout << "PROJ version: " << info.version
              << " (release: " << info.release << ")\n";

    proj_destroy(P);
    proj_destroy(srcCRS);
    proj_destroy(dstCRS);
    proj_context_destroy(ctx);
    return 0;
}
```

---

## 6. 错误处理模式

PROJ 采用"返回错误号 + 全局/context 局部错误状态"模式：

```cpp
auto ctx = proj_context_create();
auto P = proj_create_crs_to_crs(ctx, "EPSG:4326", "EPSG:3857", nullptr);
if (!P) {
    int err = proj_context_errno(ctx);
    const char* msg = proj_context_errno_string(ctx, err);   // 线程安全版本
    std::cerr << "PROJ error " << err << ": " << msg << "\n";
    return 1;
}

PJ_COORD out = proj_trans(P, PJ_FWD, in);
if (proj_errno(P) != 0) {
    int err = proj_errno(P);
    const char* msg = proj_context_errno_string(ctx, err);
    std::cerr << "transform error " << err << ": " << msg << "\n";
    proj_errno_reset(P);                  // 重置以便后续调用
}
```

**日志回调**：

```c
typedef void (*PJ_LOG_FUNCTION)(void* user_data, int level, const char* message);

void proj_log_func(PJ_CONTEXT* ctx, void* user_data, PJ_LOG_FUNCTION logf);
void proj_log_level(PJ_CONTEXT* ctx, PJ_LOG_LEVEL level);

// 示例
void my_log(void* ud, int level, const char* msg) {
    if (level == PJ_LOG_ERROR) fprintf(stderr, "[PROJ ERROR] %s\n", msg);
}
proj_log_func(ctx, nullptr, my_log);
proj_log_level(ctx, PJ_LOG_ERROR);
```

---

## 7. 内存管理规则

| 对象 | 创建 | 释放 | 说明 |
|------|------|------|------|
| `PJ_CONTEXT*` | `proj_context_create` / `proj_context_clone` | `proj_context_destroy(ctx)` | 每线程独立 |
| `PJ*` | `proj_create` / `proj_create_argv` / `proj_create_crs_to_crs` / `proj_create_crs_to_crs_from_pj` / `proj_normalize_for_visualization` | `proj_destroy(P)` | 返回 NULL 失败 |
| `PJ_AREA*` | `proj_area_create` | `proj_area_destroy(area)` | 区域适配 |
| `PJ_COORD` | 栈对象或堆对象，用 `proj_coord(x,y,z,t)` 初始化 | 无需释放（值类型） | — |
| `const char*`（来自 `proj_get_name`、`proj_get_id_code`、`proj_context_get_database_path` 等） | 函数返回 | **不要 free**（PJ 内部拥有） | 仅在 PJ 存活期间有效 |
| `PJ_INFO` / `PJ_PROJ_INFO` | 函数返回（值类型，含 `const char*` 指针） | 不释放结构体；指针在 PJ / context 存活期间有效 | 复制需深拷贝字符串 |

**RAII 包装**：

```cpp
struct PJDeleter {
    void operator()(PJ* p) const { if (p) proj_destroy(p); }
};
struct ContextDeleter {
    void operator()(PJ_CONTEXT* c) const { if (c) proj_context_destroy(c); }
};
struct AreaDeleter {
    void operator()(PJ_AREA* a) const { if (a) proj_area_destroy(a); }
};
using PJPtr        = std::unique_ptr<PJ, PJDeleter>;
using ContextPtr   = std::unique_ptr<PJ_CONTEXT, ContextDeleter>;
using AreaPtr      = std::unique_ptr<PJ_AREA, AreaDeleter>;
```

**关键规则**：

- `proj_normalize_for_visualization` 返回**新对象**，原 PJ 不被释放，需手动 `proj_destroy`。
- `proj_create_crs_to_crs_from_pj` 接收的 `PJ*` CRS 对象仅用于查询定义，**不被拥有**，仍需调用方销毁。
- `PJ_CONTEXT` 必须比所有用其创建的 `PJ` 长寿。建议销毁顺序：`PJ` → `PJ_CONTEXT`。
- `proj_assign_context(P, ctx)` 将 `P` 从原 context 移到新 context；之后 `P` 只能在新 context 所属线程使用。

---

## 8. 线程安全说明

PROJ 的线程模型：

| 对象 | 线程安全性 |
|------|------------|
| `PJ_CONTEXT*` | **每线程独立**。默认 context（`NULL`）实际是线程局部存储，但仍建议显式创建 |
| `PJ*` | 绑定到其 context；只能在该 context 所属线程使用 |
| `proj_trans` 等 | 安全（前提：每线程独立 context + PJ） |
| 全局 `proj_info()` | 线程安全（返回值） |
| `proj_context_get_database_path` | 线程安全（前提：context 独立） |
| 数据库访问（`proj.db`） | SQLite 多线程模式，安全 |
| 网格文件下载 | 仅当 context 启用了 `proj_context_set_network_enabled(ctx, 1)` 且 CURL 编译入；下载缓存跨线程共享需谨慎 |

**跨线程使用 PJ 的正确方式**：

```cpp
// 线程 A 创建 PJ
auto ctxA = proj_context_create();
auto P = proj_create_crs_to_crs(ctxA, "EPSG:4326", "EPSG:3857", nullptr);

// 线程 B 接管：克隆 context 并重新分配
auto ctxB = proj_context_clone(ctxA);   // 或新建
proj_assign_context(P, ctxB);
// 现在可在 B 线程用 P

// 清理（B 线程）
proj_destroy(P);
proj_context_destroy(ctxB);
proj_context_destroy(ctxA);
```

**网络访问配置**：

```c
// 启用网络下载缺失网格
proj_context_set_network_enabled(ctx, 1);
int enabled = proj_context_is_network_enabled(ctx);

// 自定义网格缓存目录
proj_context_set_file_finder(ctx, my_finder_func, user_data);
proj_grid_cache_set_enable(ctx, 1);
proj_grid_cache_set_filename(ctx, "/path/to/cache.db");
proj_grid_cache_set_max_size(ctx, 300 * 1024 * 1024);
proj_grid_cache_set_ttl(ctx, 86400);
proj_grid_cache_clear(ctx);
```

---

## 9. ISO 19111 C++ 对象模型（高层 API）

PROJ 在 `proj_experimental.h` 与 `include/proj/io.hpp`、`include/proj/crs.hpp`、`include/proj/coordinateoperation.hpp` 等头文件中暴露了完整的 ISO 19111 C++ 对象模型。命名空间 `osgeo::proj`。

**主要类**：

| 命名空间 | 类 | 用途 |
|----------|----|------|
| `osgeo::proj::io` | `DatabaseContext` | PROJ 数据库连接 |
| `osgeo::proj::io` | `WKTParser` | WKT 解析为 CRS 对象 |
| `osgeo::proj::io` | `WKTFormatter` | CRS 序列化为 WKT |
| `osgeo::proj::io` | `PROJStringParser` / `PROJStringFormatter` | PROJ 字符串解析/格式化 |
| `osgeo::proj::io` | `JSONFormatter` / `JSONParser` | ProjJSON 处理 |
| `osgeo::proj::crs` | `CRS` / `GeodeticCRS` / `ProjectedCRS` / `CompoundCRS` / `VerticalCRS` / `EngineeringCRS` | CRS 类型 |
| `osgeo::proj::datum` | `GeodeticReferenceFrame` / `DatumEnsemble` | 基准面 |
| `osgeo::proj::cs` | `EllipsoidalCS` / `CartesianCS` / `VerticalCS` | 坐标系 |
| `osgeo::proj::operation` | `CoordinateOperation` / `Transformation` / `Conversion` / `ConcatenatedOperation` | 坐标操作 |
| `osgeo::proj::operation` | `CoordinateOperationContext` | 操作上下文（区域、精度） |
| `osgeo::proj::operation` | `CoordinateOperationFactory` | 操作工厂（CRS-to-CRS 发现） |
| `osgeo::proj::common` | `UnitOfMeasure` / `Length` / `Angle` | 单位与量 |

**示例**：用 C++ 对象模型发现 CRS-to-CRS 操作：

```cpp
#include <proj/io.hpp>
#include <proj/crs.hpp>
#include <proj/coordinateoperation.hpp>
#include <proj/util.hpp>

using namespace osgeo::proj;
using namespace osgeo::proj::io;
using namespace osgeo::proj::crs;
using namespace osgeo::proj::operation;
using namespace osgeo::proj::util;

// 1. 创建数据库上下文
auto dbContext = DatabaseContext::create();

// 2. 从 EPSG 创建 CRS
auto src = crs::CRS::createFromUserInput("EPSG:4326", dbContext);
auto dst = crs::CRS::createFromUserInput("EPSG:32633", dbContext);

// 3. 创建操作上下文与工厂
auto opCtx = CoordinateOperationContext::create(dbContext, nullptr, 0.0);
opCtx->setSourceAndTargetCRS(src, dst);
opCtx->setSpatialCriterion(CoordinateOperationContext::SpatialCriterion::PARTIAL_INTERSECTION);

auto factory = CoordinateOperationFactory::create();
auto ops = factory->createOperations(opCtx);

for (auto& op : ops) {
    std::cout << "Operation: " << op->nameStr()
              << " accuracy: " << op->coordinateOperationAccuracy().value_or(0)
              << "\n";
}
```

C++ 对象模型优势：完整 ISO 19111 语义、可在内存修改 CRS 定义、强类型；劣势：API 仍在演化（实验性），文档不如 C API 完整，跨平台编译可能遇到 ABI 问题。**生产代码仍推荐 C API**，仅在需要复杂 CRS 构造时使用 C++ 模型。

---

## 10. QGIS C++ 插件集成

QGIS 通过 `QgsCoordinateReferenceSystem` 与 `QgsCoordinateTransform` 包装 PROJ。C++ 插件通常无需直接调用 PROJ；但以下场景需要直接用 PROJ API：

1. 需要 PROJ 特性而 QGIS 未封装（如 4D 时空变换、PROJ 数据库查询）。
2. 算法核心库独立于 QGIS（推荐架构），直接用 PROJ C API 保证可移植性。

```cmake
find_package(QGIS 3.34 REQUIRED)
find_package(PROJ 9.3 REQUIRED)

add_library(myst-plugin MODULE myst_plugin.cpp)
target_link_libraries(myst-plugin PRIVATE
    ${QGIS_CORE_LIBRARIES}
    ${PROJ_LIBRARIES}
)
target_include_directories(myst-plugin PRIVATE ${PROJ_INCLUDE_DIRS})
```

**QGIS 与 PROJ 的对应关系**：

| QGIS 类 | PROJ 对应 |
|---------|-----------|
| `QgsCoordinateReferenceSystem` | `PJ*`（CRS） |
| `QgsCoordinateTransform` | `PJ*`（CRS-to-CRS 操作） |
| `QgsPointXY` | `PJ_COORD` 的 `xy` |
| `QgsCoordinateTransformContext` | `PJ_CONTEXT*` |

**桥接**：

```cpp
#include <qgscoordinatereferencesystem.h>
#include <qgscoordinatetransform.h>
#include <proj.h>

void directProjTransform(QgsCoordinateReferenceSystem src, QgsCoordinateReferenceSystem dst) {
    auto ctx = proj_context_create();
    // 从 QGIS CRS 取 WKT2 喂给 PROJ
    QString wkt = src.toWkt(QgsCoordinateReferenceSystem::WKT2_2019);
    auto srcPJ = proj_create(ctx, wkt.toUtf8().constData());
    auto dstPJ = proj_create(ctx, dst.toWkt(QgsCoordinateReferenceSystem::WKT2_2019).toUtf8().constData());
    auto P = proj_create_crs_to_crs_from_pj(ctx, srcPJ, dstPJ, nullptr, nullptr);
    auto norm = proj_normalize_for_visualization(ctx, P);
    proj_destroy(P);
    P = norm;
    // ... 使用 P ...
    proj_destroy(P);
    proj_destroy(srcPJ);
    proj_destroy(dstPJ);
    proj_context_destroy(ctx);
}
```

**注意**：QGIS 内部维护自己的 `PJ_CONTEXT`（通过 `QgsProjUtils::getProjectContext()`）。插件不应假设可以共享 QGIS 的 context；建议自建 context。

---

## 11. 性能技巧

1. **复用 PJ**：`proj_create_crs_to_crs` 较昂贵（涉及数据库查询、操作选择）。在循环外创建一次 PJ，循环内反复 `proj_trans`。
2. **批量转换用 `proj_trans_array` 或 `proj_trans_generic`**：避免单点 `proj_trans` 的开销，部分操作内部有向量化优化。
3. **`proj_trans_generic` stride 模式**：可避免数据拷贝，直接在自定义结构体上变换。
4. **不要在热循环查询错误**：`proj_errno` 仅在结果异常（如 `HUGE_VAL`）时调用。
5. **网格缓存**：启用 `proj_grid_cache_set_enable`，避免重复下载/读取网格。
6. **CRS 字符串缓存**：EPSG:code 解析每次都查数据库，建议缓存 `PJ*` 而非代码字符串。
7. **`ONLY_BEST=YES`**（PROJ 9.4+）：避免选择低精度变换；默认值在 10.0 将变为 YES。
8. **`ALLOW_BALLPARK=NO`**：明确拒绝 ballpark 变换，确保精度。
9. **`proj_normalize_for_visualization`** 调用一次即可，结果 PJ 可长期复用。
10. **并行处理**：每线程独立 context + 独立 PJ；网格缓存跨线程共享安全（SQLite 多线程模式）。
11. **关闭日志**：生产代码 `proj_log_level(ctx, PJ_LOG_NONE)` 或仅 ERROR。
12. **预热**：PROJ 首次变换某 CRS 对可能有懒加载开销；启动时执行一次预热。

---

## 12. 官方资源

| 资源 | URL |
|------|-----|
| PROJ 主文档 | https://proj.org/en/stable/ |
| C/C++ API 索引 | https://proj.org/en/stable/development/api/ |
| API 参考索引 | https://proj.org/en/stable/development/reference/index.html |
| 函数参考 | https://proj.org/en/stable/development/reference/functions.html |
| 数据类型参考 | https://proj.org/en/stable/development/reference/datatypes.html |
| 教程（C API） | https://proj.org/en/stable/development/quickstart.html |
| PROJ 字符串语法 | https://proj.org/en/stable/usage/proj_cli.html |
| CRS 变换指南 | https://proj.org/en/stable/operations/index.html |
| GitHub 仓库 | https://github.com/OSGeo/PROJ |
| include/ 头文件 | https://github.com/OSGeo/PROJ/tree/master/include |
| examples/ | https://github.com/OSGeo/PROJ/tree/master/examples |
| docs/source/ | https://github.com/OSGeo/PROJ/tree/master/docs |
| src/ 实现 | https://github.com/OSGeo/PROJ/tree/master/src |

---

**文档生成时间**: 2026-06-17  
**目标读者**: QGIS C++ 插件开发、独立 GIS 算法库开发  
**配套文档**: `01_gdal_ogr.md`、`02_geos.md`、`04_comparison.md`
