# QgsCoordinateTransform

> **库**: qgis.core | **头文件**: `#include <qgscoordinatetransform.h>` (位于 `src/core/proj/`)
> **QGIS 版本**: 3.34.0-Prizren
> **GitHub**: https://github.com/qgis/QGIS/blob/master/src/core/proj/qgscoordinatetransform.h
> **API**: https://api.qgis.org/api/3.34/classQgsCoordinateTransform.html

## 1. 类用途

在两个地图坐标系统之间执行坐标变换。通常与地图图层关联,用于在图层坐标系和地图画布坐标系之间变换,也可用于一般坐标变换。

> **注意**: 自 QGIS 3.20 起支持静态 CRS 与动态 CRS 之间基于坐标历元的时间相关变换,但**不支持**动态 CRS 到动态 CRS 的变换。

## 2. 继承链

```
QgsCoordinateTransform  (无基类继承)
```

## 3. 构造函数

| 构造函数 | 签名 | 描述 |
|----------|------|------|
| 默认 | `QgsCoordinateTransform()` | 创建无效变换 |
| 带上下文 | `explicit QgsCoordinateTransform(const QgsCoordinateReferenceSystem &source, const QgsCoordinateReferenceSystem &destination, const QgsCoordinateTransformContext &context, Qgis::CoordinateTransformationFlags flags = ...)` | 从源/目标 CRS + 上下文构造 |
| 带 Project | `explicit QgsCoordinateTransform(const QgsCoordinateReferenceSystem &source, const QgsCoordinateReferenceSystem &destination, const QgsProject *project, Qgis::CoordinateTransformationFlags flags = ...)` | 从源/目标 CRS + 项目构造(**推荐 Python 使用**) |
| 带基准面ID(弃用) | `Q_DECL_DEPRECATED explicit QgsCoordinateTransform(..., int sourceDatumTransformId, int destinationDatumTransformId)` | 已弃用 |
| 拷贝 | `QgsCoordinateTransform(const QgsCoordinateTransform &o)` | 拷贝构造 |

> **警告**: 不要使用空的 `QgsCoordinateTransformContext()` 对象,会阻止正确的基准面变换处理。

## 4. 公共方法

### 4.1 CRS 管理

| 方法 | 签名 | 描述 |
|------|------|------|
| `sourceCrs()` | `QgsCoordinateReferenceSystem sourceCrs() const` | 返回源 CRS |
| `setSourceCrs()` | `void setSourceCrs(const QgsCoordinateReferenceSystem &crs)` | 设置源 CRS |
| `destinationCrs()` | `QgsCoordinateReferenceSystem destinationCrs() const` | 返回目标 CRS |
| `setDestinationCrs()` | `void setDestinationCrs(const QgsCoordinateReferenceSystem &crs)` | 设置目标 CRS |

### 4.2 状态与验证

| 方法 | 签名 | 描述 |
|------|------|------|
| `isValid()` | `bool isValid() const` | 变换是否有效(源和目标 CRS 都有效) |
| `isShortCircuited()` | `bool isShortCircuited() const` | 是否短路(源和目标等效) |

### 4.3 变换上下文

| 方法 | 签名 | 描述 |
|------|------|------|
| `context()` | `QgsCoordinateTransformContext context() const` | 返回变换上下文 |
| `setContext()` | `void setContext(const QgsCoordinateTransformContext &context)` | 设置变换上下文 |

### 4.4 坐标操作

| 方法 | 签名 | 描述 |
|------|------|------|
| `coordinateOperation()` | `QString coordinateOperation() const` | 返回 Proj 坐标操作字符串 |
| `setCoordinateOperation()` | `void setCoordinateOperation(const QString &operation) const` | 设置坐标操作 |
| `instantiatedCoordinateOperationDetails()` | `QgsDatumTransform::TransformDetails instantiatedCoordinateOperationDetails() const` | 返回实际使用的操作详情 |

### 4.5 回退变换

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `allowFallbackTransforms()` | `bool allowFallbackTransforms() const` | 是否允许回退变换 | 3.12 |
| `setAllowFallbackTransforms()` | `void setAllowFallbackTransforms(bool allowed)` | 设置是否允许回退 | 3.12 |
| `setBallparkTransformsAreAppropriate()` | `void setBallparkTransformsAreAppropriate(bool appropriate)` | 设置 ballpark 是否合适 | 3.12 |
| `fallbackOperationOccurred()` | `bool fallbackOperationOccurred() const` | 最近是否发生回退 | 3.12 |
| `disableFallbackOperationHandler()` | `void disableFallbackOperationHandler(bool disabled)` | 禁用回退处理器 | 3.12 |

### 4.6 坐标变换方法

| 方法 | 签名 | 描述 |
|------|------|------|
| `transform(point)` | `QgsPointXY transform(const QgsPointXY &point, Qgis::TransformDirection direction = Forward) const` | 变换点(**抛出 QgsCsException**) |
| `transform(x,y)` | `QgsPointXY transform(double x, double y = 0.0, Qgis::TransformDirection direction = Forward) const` | 变换 x,y 坐标 |
| `transform(rect)` | `QgsRectangle transform(const QgsRectangle &rectangle, Qgis::TransformDirection direction = Forward) const` | 变换矩形 |
| `transform(3d)` | `QgsVector3D transform(const QgsVector3D &point, Qgis::TransformDirection direction = Forward) const` | 变换 3D 点 (Since 3.18) |
| `transformBoundingBox()` | `QgsRectangle transformBoundingBox(const QgsRectangle &rectangle, Qgis::TransformDirection direction = Forward, bool handle180Crossover = false) const` | 变换边界框(确保所有点在返回矩形内) |
| `transformPolygon()` | `void transformPolygon(QPolygonF &polygon, Qgis::TransformDirection direction = Forward) const` | 就地变换多边形 |
| `transformCoords()` | `void transformCoords(int numPoint, double *x, double *y, double *z, Qgis::TransformDirection direction = Forward) const` | 变换坐标数组 |
| `transformInPlace(dbl)` | `void transformInPlace(double &x, double &y, double &z, Qgis::TransformDirection direction = Forward) const` | 就地变换 double |
| `transformInPlace(vec)` | `void transformInPlace(QVector<double> &x, QVector<double> &y, QVector<double> &z, ...)` | 就地变换向量(Python 不可用) |
| `scaleFactor()` | `double scaleFactor(const QgsRectangle &referenceExtent) const` | 估计单位转换因子 (Since 3.4) |

> **变换方向**: `Qgis::TransformDirection::Forward`(源→目标,默认), `Qgis::TransformDirection::Reverse`(目标→源)
> **异常**: 所有 transform 方法在失败时抛出 `QgsCsException`

## 5. 静态方法

| 方法 | 签名 | 描述 | Since |
|------|------|------|-------|
| `invalidateCache()` | `static void invalidateCache(bool disableCache = false)` | 清除内部缓存 | 3.0 |
| `isTransformationPossible()` | `static bool isTransformationPossible(const QgsCoordinateReferenceSystem &source, const QgsCoordinateReferenceSystem &destination)` | 理论上是否可变换 | 3.26 |
| `setCustomMissingRequiredGridHandler()` | `static void setCustomMissingRequiredGridHandler(...)` | 设置缺少必需网格处理器 | 3.8 |
| `setFallbackOperationOccurredHandler()` | `static void setFallbackOperationOccurredHandler(...)` | 设置回退发生处理器 | 3.10.3 |

## 6. 信号

无 Qt 信号。

## 7. 代码示例

### 示例 1: 变换点
```python
from qgis.core import QgsCoordinateTransform, QgsCoordinateReferenceSystem, QgsProject, QgsPointXY

# 创建变换(推荐使用 QgsProject.instance())
transform = QgsCoordinateTransform(
    QgsCoordinateReferenceSystem("EPSG:4326"),   # 源 CRS (WGS84)
    QgsCoordinateReferenceSystem("EPSG:3857"),   # 目标 CRS (Web Mercator)
    QgsProject.instance()
)

# 变换点
point = transform.transform(QgsPointXY(10.0, 50.0))
print(f"x={point.x()}, y={point.y()}")

# 反向变换
point_back = transform.transform(point, Qgis.TransformDirection.Reverse)
```

### 示例 2: 变换矩形和几何体
```python
from qgis.core import QgsRectangle, QgsGeometry

# 变换矩形
rect = QgsRectangle(10, 50, 11, 51)
transformed_rect = transform.transform(rect)

# 变换边界框(确保所有点在返回矩形内)
bbox = transform.transformBoundingBox(rect, Qgis.TransformDirection.Forward, True)

# 变换几何体(通过 QgsGeometry.transform())
geom = QgsGeometry.fromWkt("POINT(10 50)")
geom.transform(transform)
```

### 示例 3: 检查有效性
```python
if transform.isValid() and not transform.isShortCircuited():
    # 执行变换...
    pass
```

## 8. 源文件

- GitHub: https://github.com/qgis/QGIS/blob/master/src/core/proj/qgscoordinatetransform.h
- 源码浏览: https://api.qgis.org/api/3.34/qgscoordinatetransform_8h_source.html

## 9. 交叉引用

| 相关类 | 说明 |
|--------|------|
| `QgsCoordinateReferenceSystem` | 源/目标 CRS |
| `QgsCoordinateTransformContext` | 变换上下文 |
| `QgsProject` | 提供变换上下文 |
| `QgsCsException` | 变换异常 |
| `QgsDatumTransform` | 基准面变换详情 |
| `QgsGeometry` | transform() 方法使用此类 |
| `QgsPointXY` / `QgsRectangle` | 变换目标类型 |
