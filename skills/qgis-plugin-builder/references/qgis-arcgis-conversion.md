# ArcGIS → QGIS 工具转换参考

将 ArcGIS（ArcMap / ArcGIS Pro）的地理处理工具转换为 QGIS 插件的完整参考。

---

## 一、转换总览

### 1.1 架构对比

| 维度 | ArcGIS | QGIS | 转换策略 |
|------|--------|------|---------|
| **工具执行框架** | Geoprocessing Framework（arcpy / .NET SDK） | Processing Framework（`QgsProcessingAlgorithm`） | ArcGIS 工具 → `QgsProcessingAlgorithm` 子类 |
| **工具箱** | Toolbox（`.tbx` / `.atbx`） | `QgsProcessingProvider` | ArcGIS Toolbox → QGIS Provider |
| **参数定义** | `getParameterInfo()` + 154 种 GPDataType | `initAlgorithm()` + 42 种 `QgsProcessingParameter*` | 参数类型映射（见第三节） |
| **执行方法** | `execute(parameters, messages)` | `processAlgorithm(parameters, context, feedback)` | 业务逻辑逐行翻译 |
| **许可控制** | `isLicensed()` | 无（QGIS 无许可限制） | 移除许可检查 |
| **参数更新** | `updateParameters()` | `initAlgorithm()` 中设置默认值 | ArcGIS 动态参数 → QGIS 默认值或依赖 |
| **消息反馈** | `messages.addMessage/addWarning/addError` | `feedback.pushInfo/reportError` | 消息方法直接映射 |
| **Python 脚本工具** | `.pyt`（Python Toolbox） | `.py`（`QgsProcessingAlgorithm`） | 类结构转换（见第四节） |
| **模型构建器** | ModelBuilder（`.tbx` 内模型） | Graphical Modeler（`.model3`） | 建模器输出需手动重建 |

### 1.2 ArcGIS 工具箱 → QGIS Provider 映射

ArcGIS 的工具箱（Toolbox）对应 QGIS 的 Processing Provider。以下是主要工具箱的映射关系和转换要点。

#### A. Analysis Tools（分析工具）

| ArcGIS 工具集 | QGIS 对应 Processing 组 | 转换要点 |
|--------------|----------------------|---------|
| Extract（提取分析） | Vector geometry | `Clip`→`native:clip`；`Select`→`native:extractbyexpression`；`Split`→`native:splitvectorlayer` |
| Overlay（叠加分析） | Vector geometry | `Intersect`→`native:intersection`；`Union`→`native:union`；`Erase`→`native:difference`；`Identity`→`native:identity`；`Spatial Join`→`native:joinattributestable` |
| Proximity（邻域分析） | Vector geometry / Vector selection | `Buffer`→`native:buffer`；`Near`→自定义（`QgsGeometry.distance()`）；`Thiessen`→`native:voronoipolygons` |
| Statistics（统计分析） | Vector general | `Frequency`→`qgis:frequencybystatus`；`Summary Statistics`→自定义（`QgsStatisticalSummary`） |

#### B. Data Management Tools（数据管理工具）

| ArcGIS 工具集 | QGIS 对应 Processing 组 | 转换要点 |
|--------------|----------------------|---------|
| Features（要素管理） | Vector general / Vector geometry | `Add XY Coordinates`→`native:addxycoordinates`；`Calculate Geometry`→`native:fieldcalculator`；`Delete Features`→`native:deleteholes` |
| Fields（字段管理） | Vector table | `Add Field`→`native:addfield`；`Alter Field`→`native:renametablefield`；`Calculate Field`→`native:fieldcalculator` |
| General（常规管理） | General | `Merge`→`native:mergevectorlayers`；`Append`→`native:mergevectorlayers`（模式）；`Dissolve`→`native:dissolve` |
| Joins（连接） | Vector general | `Join Field`→`native:joinattributestable`；`Add Join`→QGIS 图层属性面板操作 |
| Projections and Transformations（投影变换） | Vector general | `Project`→`native:reprojectlayer`；`Define Projection`→`native:assignprojection`；`Batch Project`→批处理 |
| Table（表管理） | Vector table | `Table to Table`→自定义；`Table Select`→`native:extractbyexpression` |
| Workspace（工作空间） | General | `Create File Geodatabase`→创建 GeoPackage（`.gpkg`） |

#### C. Conversion Tools（转换工具）

| ArcGIS 工具集 | QGIS 对应 Processing 组 | 转换要点 |
|--------------|----------------------|---------|
| Excel（Excel 转换） | Vector table | `Excel to Table`→`native:importexcel spreadsheet` |
| From Raster（从栅格转换） | Raster conversion | `Raster to Polygon`→`gdal:polygonize`；`Raster to Point`→自定义（GDAL） |
| To Geodatabase（到地理数据库） | General | `Feature Class to Feature Class`→`native:package layers`（GeoPackage） |
| To Raster（到栅格转换） | Raster conversion | `Polygon to Raster`→`gdal:rasterize`；`Feature to Raster`→`gdal:rasterize` |
| To Shapefile（到 Shapefile） | General | `Feature Class to Shapefile`→`native:save features` |
| JSON（JSON 转换） | General | `Features to JSON`→`native:exporttogeopackage` 或 `ogr2ogr` |
| KML（KML 转换） | General | `Layer to KML`→`native:package layers` 或 `qgis:exporttogeopackage` |

#### D. Spatial Analyst Tools（空间分析工具）

| ArcGIS 工具集 | QGIS 对应 Processing 组 | 转换要点 |
|--------------|----------------------|---------|
| Conditional（条件分析） | Raster analysis | `Con`→`gdal:calculus`；`Pick`→`gdal:merge` |
| Density（密度分析） | Heatmap | `Kernel Density`→`qgis:kerneldensityestimation` |
| Distance（距离分析） | Raster analysis | `Euclidean Distance`→`gdal:proximity`；`Cost Distance`→自定义（`gdal:proximity` + 费用面） |
| Extraction（提取分析） | Raster extraction | `Extract by Mask`→`gdal:cliprasterbymasklayer`；`Extract Values to Points`→`qgis:rastersampling` |
| Hydrology（水文分析） | Raster analysis | `Fill`→`saga:fillsinkswanglietz`；`Flow Direction`→`saga:flowaccumulation`；`Watershed`→自定义 |
| Interpolation（插值分析） | Interpolation | `IDW`→`qgis:idwinterpolation`；`Kriging`→`saga:kriging`；`Spline`→`qgis:tininterpolation` |
| Map Algebra（地图代数） | Raster calculator | Raster Calculator→`gdal:rastercalculator` 或 Processing Python 脚本 |
| Reclass（重分类） | Raster analysis | `Reclassify`→`gdal:reclassifybytable`；`Slice`→自定义 |
| Surface（表面分析） | Raster analysis | `Slope`→`qgis:slope`；`Aspect`→`qgis:aspect`；`Hillshade`→`qgis:hillshade`；`Curvature`→`qgis:curvature` |
| Zonal（区域分析） | Raster analysis | `Zonal Statistics`→`qgis:zonalstatistics`；`Zonal Histogram`→自定义 |

#### E. 3D Analyst Tools（3D 分析工具）

| ArcGIS 工具集 | QGIS 对应 | 转换要点 |
|--------------|----------|---------|
| 3D Features（3D 要素） | Vector geometry | `Add Z Information`→自定义（`QgsGeometry` Z 值操作）；`Interpolate Shape`→自定义 |
| Raster Surface（栅格表面） | Raster analysis | `Slope/Aspect/Hillshade`→同 Spatial Analyst；`Contour`→`qgis:contour` |
| Raster Interpolation（栅格插值） | Interpolation | `IDW/Kriging/Natural Neighbor`→同 Spatial Analyst |
| TIN Surface（TIN 表面） | Mesh | `TIN Domain`→自定义（TIN→Mesh）；`Surface Volume`→自定义 |
| Visibility（可见性） | Visibility | `Viewshed`→`qgis:viewshed`（需 GRASS） |

#### F. Network Analyst Tools（网络分析工具）

| ArcGIS 工具集 | QGIS 对应 | 转换要点 |
|--------------|----------|---------|
| Analysis（分析） | Network | `Route`→`native:shortestpath`（需路网图层）；`Service Area`→自定义（`qgis:servicearea` 需网络插件）；`Closest Facility`→自定义；`OD Cost Matrix`→自定义 |
| Network Dataset（网络数据集） | Network | `Build Network`→`native:createlinebuffervisibility` 或自定义拓扑构建 |

#### G. Spatial Statistics Tools（空间统计工具）

| ArcGIS 工具集 | QGIS 对应 | 转换要点 |
|--------------|----------|---------|
| Analyzing Patterns（分析模式） | Spatial statistics | `Moran's I`→自定义（`PySAL`）；`Nearest Neighbor`→自定义；`Ripley's K`→自定义 |
| Mapping Clusters（聚类分布） | Heatmap | `Hot Spot Analysis`→自定义（`PySAL`）；`Cluster and Outlier Analysis`→自定义 |
| Measuring Geographic Distributions（度量地理分布） | Vector general | `Mean Center`→自定义（`QgsPointXY` 统计）；`Standard Distance`→自定义 |
| Modeling Spatial Relationships（空间关系建模） | — | `OLS/GWR`→无直接对应，需 Python 自定义 |

#### H. Geostatistical Analyst Tools（地统计分析工具）

| ArcGIS 工具集 | QGIS 对应 | 转换要点 |
|--------------|----------|---------|
| Interpolation（插值分析） | Interpolation | `Empirical Bayesian Kriging`→`saga:kriging`（简化版）；`IDW`→`qgis:idwinterpolation` |

#### I. Editing Tools（编辑工具）

| ArcGIS 工具集 | QGIS 对应 | 转换要点 |
|--------------|----------|---------|
| General Editing | Vector geometry | `Buffer`→`native:buffer`；`Clip`→`native:clip`；`Dissolve`→`native:dissolve` |
| Topology | Topology | `Build Topology`→`native:checkvalidity`（验证）；`Validate Topology`→`native:fixgeometries`（修复） |

---

## 二、ArcGIS 工具箱 → QGIS 完整工具映射表

以下是最常用的 ArcGIS 工具到 QGIS Processing 算法的逐工具映射。标注为「无直接对应」的工具需要自定义 Python 实现。

### 2.1 分析工具（Analysis）

| ArcGIS 工具 | QGIS 算法名 | Processing Provider | 备注 |
|------------|------------|-------------------|------|
| Buffer | `native:buffer` | QGIS (native) | 参数名和单位基本一致 |
| Clip | `native:clip` | QGIS (native) | |
| Intersect | `native:intersection` | QGIS (native) | |
| Union | `native:union` | QGIS (native) | |
| Dissolve | `native:dissolve` | QGIS (native) | |
| Merge | `native:mergevectorlayers` | QGIS (native) | |
| Erase | `native:difference` | QGIS (native) | ArcGIS 的 Erase = QGIS 的 Difference |
| Identity | `native:identity` | QGIS (native) | |
| Update | `native:union` + 后处理 | QGIS (native) | 无直接对应，需组合工具 |
| Spatial Join | `native:joinattributestable` | QGIS (native) | |
| Select (by attribute) | `native:extractbyexpression` | QGIS (native) | |
| Select (by location) | `native:extractbylocation` | QGIS (native) | |
| Split | `native:splitvectorlayer` | QGIS (native) | |
| Table Select | `native:extractbyexpression` | QGIS (native) | |
| Near | 无直接对应 | — | 需用 `QgsGeometry.distance()` 自定义 |
| Point Distance | 无直接对应 | — | 需用 `QgsGeometry.distance()` 自定义 |
| Frequency | `qgis:frequencybystatus` | QGIS (qgis) | |
| Summary Statistics | 无直接对应 | — | 需用 `QgsStatisticalSummary` 自定义 |

### 2.2 数据管理工具（Data Management）

| ArcGIS 工具 | QGIS 算法名 | Processing Provider | 备注 |
|------------|------------|-------------------|------|
| Add Field | `native:addfield` | QGIS (native) | |
| Alter Field | `native:renametablefield` | QGIS (native) | |
| Calculate Field | `native:fieldcalculator` | QGIS (native) | |
| Delete Field | `native:deletecolumn` | QGIS (native) | |
| Add XY Coordinates | `native:addxycoordinates` | QGIS (native) | |
| Project | `native:reprojectlayer` | QGIS (native) | |
| Define Projection | `native:assignprojection` | QGIS (native) | |
| Feature to Point | `native:centroids` | QGIS (native) | |
| Feature to Polygon | `gdal:polygonize` | GDAL | |
| Feature to Line | `native:polygonstolines` | QGIS (native) | |
| Feature Vertices to Points | `native:extractvertices` | QGIS (native) | |
| Multipart to Singlepart | `native:multiparttosingleparts` | QGIS (native) | |
| Simplify Polygon | `native:simplifygeometries` | QGIS (native) | |
| Simplify Line | `native:simplifygeometries` | QGIS (native) | |
| Check Geometry | `native:checkvalidity` | QGIS (native) | |
| Repair Geometry | `native:fixgeometries` | QGIS (native) | |
| Create Feature Class | 无直接对应 | — | 使用 `QgsVectorLayer()` 或 `QgsMemoryProviderUtils` |
| Feature Class to Feature Class | `native:save features` | QGIS (native) | |
| Feature Class to Shapefile | `native:save features` | QGIS (native) | |
| Table to Table | `native:save features` | QGIS (native) | |
| Copy Features | `native:save features` | QGIS (native) | |
| Append | `native:mergevectorlayers` | QGIS (native) | |
| Integrate | 无直接对应 | — | 需自定义（`QgsGeometry.snapping()` + 缓冲区合并） |
| Generalize | `native:simplifygeometries` | QGIS (native) | |
| Flip Line | 无直接对应 | — | 需自定义（`QgsGeometry.reverse()`） |
| Create File Geodatabase | 无对应（QGIS 使用 GeoPackage） | — | 用 `native:package layers` 创建 `.gpkg` |

### 2.3 空间分析工具（Spatial Analyst）

| ArcGIS 工具 | QGIS 算法名 | Processing Provider | 备注 |
|------------|------------|-------------------|------|
| Slope | `qgis:slope` | QGIS (qgis) | |
| Aspect | `qgis:aspect` | QGIS (qgis) | |
| Hillshade | `qgis:hillshade` | QGIS (qgis) | |
| Curvature | `qgis:curvature` | QGIS (qgis) | |
| Contour | `qgis:contour` | QGIS (qgis) | |
| IDW Interpolation | `qgis:idwinterpolation` | QGIS (qgis) | |
| Kriging | `saga:kriging` | SAGA | |
| Natural Neighbor | `qgis:tininterpolation` | QGIS (qgis) | |
| Spline | `saga:thinplatesplines` | SAGA | |
| Fill (Sink) | `saga:fillsinkswanglietz` | SAGA | |
| Flow Direction | `saga:flowaccumulation` (TopDown) | SAGA | SAGA 的 Flow Accumulation 包含方向 |
| Flow Accumulation | `saga:flowaccumulation` | SAGA | |
| Watershed | `saga:snakesraster` 或自定义 | SAGA | QGIS 无完全对应 |
| Euclidean Distance | `gdal:proximity` | GDAL | |
| Euclidean Allocation | `gdal:proximity` | GDAL | |
| Extract by Mask | `gdal:cliprasterbymasklayer` | GDAL | |
| Extract Values to Points | `qgis:rastersampling` | QGIS (qgis) | |
| Reclassify | `gdal:reclassifybytable` | GDAL | |
| Raster Calculator | `gdal:rastercalculator` | GDAL | 或 Processing Python 脚本 |
| Kernel Density | `qgis:kerneldensityestimation` | QGIS (qgis) | |
| Zonal Statistics | `qgis:zonalstatistics` | QGIS (qgis) | |
| Zonal Histogram | 无直接对应 | — | 需自定义 |
| Focal Statistics | `gdal:neighborhoodpixels` | GDAL | 简化版 |
| Cell Statistics | `gdal:merge` + 自定义 | GDAL | 无完全对应 |
| Resample | `gdal:warpreproject` | GDAL | |
| Mosaic to New Raster | `gdal:merge` | GDAL | |
| Cut/Fill | 无直接对应 | — | 需自定义（栅格差值计算） |

### 2.4 转换工具（Conversion）

| ArcGIS 工具 | QGIS 算法名 | Processing Provider | 备注 |
|------------|------------|-------------------|------|
| Feature Class to Shapefile | `native:save features` | QGIS (native) | 输出 `.shp` |
| Feature Class to Geodatabase | `native:package layers` | QGIS (native) | 输出 `.gpkg` |
| Feature Class to GeoJSON | `ogr2ogr` | GDAL/OGR | `ogr:exportvector` |
| Raster to Polygon | `gdal:polygonize` | GDAL | |
| Raster to Point | 无直接对应 | — | 需自定义 GDAL |
| Polygon to Raster | `gdal:rasterize` | GDAL | |
| Excel to Table | `native:importexcelspreadsheet` | QGIS (native) | |
| Table to Excel | 无直接对应 | — | 需用 `pandas` 导出 |
| Layer to KML | `native:packagelayers` | QGIS (native) | 输出 `.gpkg` 内含 KML |
| KML to Layer | `ogr2ogr` | GDAL/OGR | `ogr:importvector` |
| JSON to Features | `native:geojsonalloctopoints` / ogr2ogr | — | |

---

## 三、参数类型映射（ArcGIS GPDataType → QGIS ProcessingParameter）

### 3.1 常用参数映射表

| ArcGIS GPDataType | QGIS ProcessingParameter | 映射说明 |
|-------------------|------------------------|---------|
| `DEFeatureClass` | `QgsProcessingParameterFeatureSource` | 输入要素类 |
| `DEFeatureClass`（输出） | `QgsProcessingParameterFeatureSink` | 输出要素类 |
| `GPFeatureLayer` | `QgsProcessingParameterFeatureSource` | 输入要素图层 |
| `GPFeatureRecordSetLayer`（Feature Set） | `QgsProcessingParameterFeatureSource` | 交互式绘制要素 |
| `DERasterDataset` | `QgsProcessingParameterRasterLayer` | 栅格数据集 |
| `GPRasterLayer` | `QgsProcessingParameterRasterLayer` | 栅格图层 |
| `GPTable / DETable` | `QgsProcessingParameterVectorLayer` | 表（QGIS 表也是矢量图层） |
| `GPTableView` | `QgsProcessingParameterVectorLayer` | 表视图 |
| `GPLong` | `QgsProcessingParameterNumber` (type=Integer) | 整数参数 |
| `GPDouble` | `QgsProcessingParameterNumber` (type=Double) | 浮点数参数 |
| `GPString` | `QgsProcessingParameterString` | 字符串参数 |
| `GPBoolean` | `QgsProcessingParameterBoolean` | 布尔参数 |
| `GPLinearUnit` | `QgsProcessingParameterDistance` | 线性距离参数 |
| `GPArealUnit` | `QgsProcessingParameterNumber` (type=Double) | 面积参数（QGIS 无专用面积类型） |
| `GPExtent` | `QgsProcessingParameterExtent` | 范围参数 |
| `GPCoordinateSystem` | `QgsProcessingParameterCrs` | 坐标系参数 |
| `Field` | `QgsProcessingParameterField` | 字段参数 |
| `GPFieldMapping` | `QgsProcessingParameterFieldMapping` | 字段映射参数 |
| `DEFile` | `QgsProcessingParameterFile` | 文件参数 |
| `DEFolder` | `QgsProcessingParameterFolderDestination` | 文件夹参数 |
| `GPDate` | `QgsProcessingParameterDateTime` | 日期参数 |
| `GPPoint` | `QgsProcessingParameterPoint` | 坐标点参数 |
| `GPEnum` | `QgsProcessingParameterEnum` | 枚举参数 |
| `GPCalculatorExpression` | `QgsProcessingParameterExpression` | 计算器表达式 |
| `GPSQLExpression` | `QgsProcessingParameterExpression` | SQL 表达式 |
| `GPEncryptedString` | `QgsProcessingParameterAuthConfig` | 加密字符串（认证配置） |
| `DEWorkspace` | `QgsProcessingParameterFolderDestination` | 工作空间（QGIS 用文件夹代替 GDB） |
| `GPValueTable` | `QgsProcessingParameterMatrix` | 值表参数 |
| `GPColor` | `QgsProcessingParameterColor` | 颜色参数 |
| `GPRasterFormulated` | `QgsProcessingParameterRasterDestination` | 公式化栅格输出 |
| `GPNALayer`（Network Analyst） | `QgsProcessingParameterVectorLayer` | 网络分析图层（QGIS 无专用类型） |
| `GPGALayer`（Geostatistical） | 无直接对应 | — | QGIS 无地统计图层类型 |

### 3.2 特殊转换规则

| ArcGIS 特性 | QGIS 对应 | 转换说明 |
|------------|----------|---------|
| `parameterDependencies` | `setParentLayerParameterName()` | ArcGIS 的参数依赖 → QGIS 的父参数关联 |
| `filter.list = ["Polyline"]` | `QgsProcessingParameterFeatureSource` 的 `setDataTypes([Qgis.ProcessingSourceType.VectorLine])` | 几何类型过滤 |
| `schema.clone` | 无直接对应 | QGIS 输出图层 schema 在 `initAlgorithm` 中独立定义 |
| `multiValue = True` | `setIsMultiline(True)` (QGIS 3.x) 或 `setAllowMultiple(True)` | 多值参数 |
| `parameterType = "Derived"` | 输出参数自动变为派生 | ArcGIS Derived → QGIS 无 `setIsDerived()` 方法 |
| `direction = "Output"` + `DEFeatureClass` | `QgsProcessingParameterFeatureSink` | 输出要素 |
| `GPCompositeLayer` | 无直接对应 | QGIS 图层组不作为 Processing 参数类型 |

---

## 四、ArcGIS Python 工具箱（.pyt）→ QGIS Processing 算法转换模板

### 4.1 结构对照

```
ArcGIS .pyt 结构                    QGIS Processing 结构
─────────────────                    ───────────────────
class Toolbox:                       class MyProvider(QgsProcessingProvider):
  self.label / self.alias              name() / displayName()
  self.tools = [ToolA, ToolB]          loadAlgorithms() → [ToolA, ToolB]

class MyTool:                         class MyAlgorithm(QgsProcessingAlgorithm):
  __init__(self)                       initAlgorithm(self, config)
    self.label / self.description       (在 initAlgorithm 中设置 name/displayName/group)
  getParameterInfo(self)               initAlgorithm(self, config)
    arcpy.Parameter(...)                 addParameter(QgsProcessingParameter...)
  isLicensed(self)                     (移除，QGIS 无许可)
  updateParameters(self, params)       (逻辑合并到 initAlgorithm 或 processAlgorithm 开头)
  updateMessages(self, params)          (逻辑合并到 processAlgorithm 的验证阶段)
  execute(self, params, messages)       processAlgorithm(self, params, context, feedback)
    arcpy.management.XXX(...)            (QGIS API 替代 arcpy 调用)
    messages.addWarning(...)             feedback.reportError(...) / feedback.pushInfo(...)
  postExecute(self, params)            (移除或合并到 processAlgorithm 末尾)
```

### 4.2 转换模板代码

```python
# ===== QGIS 转换后的代码 =====
from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterString,
    QgsProcessingParameterNumber,
    QgsProcessing,
    QgsProcessingOutputVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsField,
    QgsFields,
    QgsWkbTypes,
)
from qgis.PyQt.QtCore import QVariant


class ConvertedFromArcGIS(QgsProcessingAlgorithm):
    """转换自 ArcGIS Python 工具箱的算法"""

    # 1. 必须实现的静态方法
    def createInstance(self):
        return ConvertedFromArcGIS()

    def name(self):
        return 'converted_algorithm'       # 对应 ArcGIS 的 Tool.name

    def displayName(self):
        return '转换后的工具名称'              # 对应 ArcGIS 的 Tool.label

    def group(self):
        return '转换工具组'                    # 对应 ArcGIS 的工具集名称

    def groupId(self):
        return 'converted_tools'

    def shortHelpString(self):
        return '转换自 ArcGIS 的工具描述'

    # 2. 参数定义（对应 getParameterInfo）
    def initAlgorithm(self, config=None):
        # ArcGIS: arcpy.Parameter(displayName="Input Features",
        #   datatype="GPFeatureLayer", parameterType="Required", direction="Input")
        self.addParameter(
            QgsProcessingParameterFeatureSource(
                'INPUT',
                '输入要素',                          # 对应 displayName
                [Qgis.ProcessingSourceType.VectorAnyGeometry],  # 对应 filter.list
            )
        )

        # ArcGIS: arcpy.Parameter(displayName="Buffer Distance",
        #   datatype="GPDouble", parameterType="Required", direction="Input")
        self.addParameter(
            QgsProcessingParameterNumber(
                'DISTANCE',
                '缓冲距离',
                type=QgsProcessingParameterNumber.Double,
                defaultValue=100.0,                  # 对应 ArcGIS default value
            )
        )

        # ArcGIS: arcpy.Parameter(displayName="Output Features",
        #   datatype="DEFeatureClass", parameterType="Derived", direction="Output")
        self.addParameter(
            QgsProcessingParameterFeatureSink(
                'OUTPUT',
                '输出要素',
            )
        )

    # 3. 核心执行（对应 execute）
    def processAlgorithm(self, parameters, context, feedback):
        # 获取输入参数（对应 ArcGIS 的 parameters[i].valueAsText）
        source = self.parameterAsSource(parameters, 'INPUT', context)
        distance = self.parameterAsDouble(parameters, 'DISTANCE', context)

        # 执行业务逻辑
        # ArcGIS: arcpy.analysis.Buffer(in_features, out_features, distance)
        # QGIS: 使用 QgsGeometry.buffer()
        sink_fields = source.fields()
        (sink, dest_id) = self.parameterAsSink(
            parameters, 'OUTPUT', context,
            sink_fields, source.wkbType(), source.sourceCrs()
        )

        total = source.featureCount()
        for i, feature in enumerate(source.getFeatures()):
            if feedback.isCanceled():
                break
            geometry = feature.geometry()
            buffered = geometry.buffer(distance, 5)  # 5 段
            feature.setGeometry(buffered)
            sink.addFeature(feature)
            feedback.setProgress(int(i / total * 100))

        return {'OUTPUT': dest_id}
```

### 4.3 ArcGIS arcpy → QGIS PyQGIS API 映射

#### 数据访问

| ArcGIS (arcpy) | QGIS (PyQGIS) | 说明 |
|---------------|---------------|------|
| `arcpy.da.SearchCursor(fc, fields)` | `layer.getFeatures()` / `layer.getFeatures(request)` | 遍历要素 |
| `arcpy.da.UpdateCursor(fc, fields)` | `layer.dataProvider().changeAttributeValues()` / `changeGeometryValues()` | 更新要素 |
| `arcpy.da.InsertCursor(fc, fields)` | `layer.dataProvider().addFeatures()` | 插入要素 |
| `row[0]`（字段值） | `feature['field_name']` 或 `feature['field_index']` | 读取字段值 |
| `row[0] = value`（写入） | `feature.setAttribute('field', value)` | 写入字段值 |
| `row[1]`（几何） | `feature.geometry()` | 读取几何 |
| `arcpy.Describe(fc).shapeType` | `layer.wkbType()` → `QgsWkbTypes` 枚举 | 几何类型 |
| `arcpy.Describe(fc).spatialReference` | `layer.crs()` → `QgsCoordinateReferenceSystem` | 坐标系 |

#### 几何操作

| ArcGIS (arcpy) | QGIS (PyQGIS) | 说明 |
|---------------|---------------|------|
| `arcpy.Buffer_analysis(fc, out, dist)` | `QgsGeometry.buffer(distance, segments)` | 缓冲 |
| `arcpy.Intersect_analysis([fc1, fc2], out)` | `geom1.intersection(geom2)` | 相交 |
| `arcpy.Union_analysis([fc1, fc2], out)` | `geom1.combine(geom2)` | 联合 |
| `arcpy.Dissolve_management(fc, out, field)` | `native:dissolve` 算法 | 溶解 |
| `arcpy.Difference_analysis(fc1, fc2, out)` | `geom1.difference(geom2)` | 差值 |
| `arcpy.Clip_analysis(fc, clip_fc, out)` | `geom1.intersection(geom2)` | 裁剪 |
| `row.shape.area` | `feature.geometry().area()` | 面积 |
| `row.shape.length` | `feature.geometry().length()` | 长度 |
| `row.shape.firstPoint.X/Y` | `feature.geometry().boundingBox().xMinimum()` | 坐标 |
| `arcpy.Point(X, Y)` | `QgsPointXY(x, y)` | 创建点 |

#### 字段操作

| ArcGIS (arcpy) | QGIS (PyQGIS) | 说明 |
|---------------|---------------|------|
| `arcpy.AddField_management(fc, name, type)` | `layer.dataProvider().addAttributes([QgsField(name, type)])` | 添加字段 |
| `arcpy.CalculateField_management(fc, field, expr)` | `layer.dataProvider().changeAttributeValues()` + 表达式 | 计算字段 |
| `arcpy.DeleteField_management(fc, field)` | `layer.dataProvider().deleteAttributes([idx])` | 删除字段 |
| `arcpy.ListFields(fc)` | `layer.fields()` | 列出字段 |
| `arcpy.AlterField_management(fc, field, new_name)` | `layer.dataProvider().renameAttributes({idx: new_name})` | 重命名字段 |
| `"DOUBLE"` / `"TEXT"` / `"LONG"` / `"DATE"` | `QVariant.Double` / `QVariant.String` / `QVariant.Int` / `QVariant.DateTime` | 字段类型 |

#### 图层管理

| ArcGIS (arcpy) | QGIS (PyQGIS) | 说明 |
|---------------|---------------|------|
| `arcpy.MakeFeatureLayer_management(fc, name)` | `QgsVectorLayer(fc, name)` | 创建图层 |
| `arcpy.SelectLayerByAttribute_management(layer, query)` | `layer.selectByExpression(expr)` | 属性选择 |
| `arcpy.SelectLayerByLocation_management(...)` | `layer.selectByGeometry(geometry)` | 空间选择 |
| `arcpy.GetCount_management(fc)` | `layer.featureCount()` | 要素计数 |
| `arcpy.CopyFeatures_management(fc, out)` | `processing.run("native:save features", ...)` | 复制要素 |

#### 消息反馈

| ArcGIS (arcpy) | QGIS (PyQGIS) | 说明 |
|---------------|---------------|------|
| `messages.addMessage("text")` | `feedback.pushInfo("text")` | 信息消息 |
| `messages.addWarning("text")` | `feedback.pushWarning("text")` | 警告消息 |
| `messages.addError("text")` | `feedback.reportError("text")` | 错误消息 |
| `messages.addGPMessages()` | 无直接对应 | — |
| `arcpy.SetProgressor("step", "msg", count)` | `feedback.setProgress(percentage)` | 进度 |
| `arcpy.AddMessage("text")` | `feedback.pushInfo("text")` | 全局消息 |
| `arcpy.AddWarning("text")` | `feedback.pushWarning("text")` | 全局警告 |

#### 路径与文件操作

| ArcGIS (arcpy) | QGIS (PyQGIS) | 说明 |
|---------------|---------------|------|
| `arcpy.env.workspace = r"C:\path"` | 无对应（QGIS 不使用工作空间概念） | — |
| `arcpy.Exists(fc)` | `QgsProject.instance().mapLayersByName(name)` | 检查是否存在 |
| `arcpy.CreateFileGDB_management(path, name)` | 创建 GeoPackage（`QgsVectorLayer(..., "GPKG")`） | GDB→GPKG |

---

## 五、转换流程

### 5.1 转换步骤

1. **识别 ArcGIS 源工具**：从工具名、工具箱、工具集中定位 ArcGIS 原始工具
2. **查找 QGIS 对应算法**：从第二节的映射表中查找是否有直接对应的 Processing 算法
3. **映射参数类型**：使用第三节的参数映射表转换每个参数定义
4. **转换代码结构**：使用第四节的模板将 `.pyt` 代码转换为 `QgsProcessingAlgorithm`
5. **替换 arcpy 调用**：使用第四节的 API 映射表逐行替换 arcpy → PyQGIS
6. **处理无直接对应的功能**：对映射表中标注为「需自定义」的功能，编写原生 PyQGIS 实现
7. **测试验证**：使用相同的测试数据对比 ArcGIS 原始工具和 QGIS 转换工具的输出

### 5.2 转换注意事项

| 事项 | 说明 |
|------|------|
| **坐标系** | ArcGIS 默认使用 File Geodatabase 内坐标系；QGIS 需明确指定 CRS（`QgsCoordinateReferenceSystem`） |
| **字段类型** | ArcGIS 的 `TEXT` → QGIS `QVariant.String`；`DOUBLE` → `QVariant.Double`；`DATE` → `QVariant.DateTime` |
| **输出格式** | ArcGIS File Geodatabase → QGIS GeoPackage（`.gpkg`）；Shapefile（`.shp`）兼容 |
| **许可** | ArcGIS 的 3D/Network/Spatial/Geostatistical Analyst 许可限制在 QGIS 中不存在 |
| **模型工具** | ArcGIS ModelBuilder 模型需手动在 QGIS Graphical Modeler 中重建 |
| **Python 版本** | ArcGIS Pro 使用 Python 3.x；QGIS 也使用 Python 3.x，语法基本兼容 |
| **arcpy 依赖** | 转换后必须完全移除 arcpy 依赖，使用 PyQGIS API 替代 |
