# QGIS 插件提示词优化与存留

当用户描述 QGIS 工具需求时，将非正式描述优化为结构化规格，并持久化保存供后续复用。

---

## 一、优化流程

用户输入 → 术语标准化 → 隐含需求推断 → 结构化映射 → 输出优化后规格

### 1.1 术语标准化（Term Normalization）

将用户使用的中文 GIS 术语映射到 QGIS 官方 PyQGIS 类名和参数类型。

#### A. 图层数据类型映射

| 用户常见说法 | 标准 QGIS 术语 | 对应 API 类 / 参数类 |
|-------------|---------------|---------------------|
| 点图层 / 点数据 | 矢量点图层 | `QgsVectorLayer` (geometryType=Point) / `QgsProcessingParameterFeatureSource` |
| 线图层 / 线数据 / 路网 | 矢量线图层 | `QgsVectorLayer` (geometryType=LineString) / `QgsProcessingParameterFeatureSource` |
| 面图层 / 多边形 / 区块 | 矢量面图层 | `QgsVectorLayer` (geometryType=Polygon) / `QgsProcessingParameterFeatureSource` |
| 矢量图层 / 矢量数据 | 矢量图层 | `QgsVectorLayer` / `QgsProcessingParameterVectorLayer` |
| 栅格图层 / 影像 / DEM / 栅格数据 | 栅格图层 | `QgsRasterLayer` / `QgsProcessingParameterRasterLayer` |
| 网格数据 / Mesh | 网格图层 | `QgsMeshLayer` / `QgsProcessingParameterMeshLayer` |
| 点云数据 / 点云 | 点云图层 | `QgsPointCloudLayer` / `QgsProcessingParameterPointCloudLayer` |
| 注记图层 | 注记图层 | `QgsAnnotationLayer` / `QgsProcessingParameterAnnotationLayer` |
| 所有图层 / 任意图层 | 地图图层 | `QgsMapLayer` / `QgsProcessingParameterMapLayer` |

#### B. 空间参考与坐标映射

| 用户常见说法 | 标准 QGIS 术语 | 对应 API 类 / 参数类 |
|-------------|---------------|---------------------|
| 坐标系 / 投影 / 坐标参考系 | 坐标参考系统（CRS） | `QgsCoordinateReferenceSystem` / `QgsProcessingParameterCrs` |
| 范围 / 区域 / 边界框 | 范围（Extent） | `QgsRectangle` / `QgsProcessingParameterExtent` |
| 坐标点 / 位置 / 经纬度 | 坐标点（Point） | `QgsPointXY` / `QgsProcessingParameterPoint` |
| 坐标转换 / 投影转换 | 坐标操作 | `QgsCoordinateOperation` / `QgsProcessingParameterCoordinateOperation` |

#### C. 属性表与字段映射

| 用户常见说法 | 标准 QGIS 术语 | 对应 API 类 / 参数类 |
|-------------|---------------|---------------------|
| 字段 / 列 / 属性 | 字段（Field） | `QgsField` / `QgsProcessingParameterField` |
| 字段映射 / 字段匹配 | 字段映射 | `QgsProcessingParameterFieldMapping` |
| 字段统计 / 聚合 | 聚合表达式 | `QgsProcessingParameterAggregate` |

#### D. 几何操作映射

| 用户常见说法 | 标准 QGIS 术语 | 对应 API 类 |
|-------------|---------------|-----------|
| 缓冲 / 缓冲区 | 缓冲（Buffer） | `QgsGeometry.buffer()` |
| 裁剪 / 裁切 | 裁剪（Clip） | Processing `native:clip` 模式 |
| 合并 / 溶解 | 溶解（Dissolve） | Processing `native:dissolve` 模式 |
| 相交 / 交集 | 相交（Intersection） | Processing `native:intersection` 模式 |
| 擦除 / 扣除 | 差值（Difference） | Processing `native:difference` 模式 |
| 联合 / 合并图层 | 合并（Merge） | Processing `native:mergevectorlayers` 模式 |
| 联合几何体 | 单部件化（Multipart to Singlepart） | Processing `native:multiparttosingleparts` 模式 |
| 重投影 / 投影变换 | 重投影（Reproject） | Processing `native:reprojectlayer` 模式 |
| 中心点 / 质心 | 质心（Centroid） | Processing `native:centroids` 模式 |
| 凸包 | 凸包（Convex Hull） | Processing `native:convexhull` 模式 |
| 简化 / 平滑 | 简化几何（Simplify） | `QgsGeometry.simplify()` |
| 验证 / 修复几何 | 修复几何（Fix Geometry） | Processing `native:fixgeometries` 模式 |

#### E. 分析类型映射

| 用户常见说法 | 标准 QGIS 术语 | 建议实现方式 |
|-------------|---------------|-------------|
| 空间连接 / 空间关联 | 空间连接（Spatial Join） | Processing `native:joinattributestable` 或自定义算法 |
| 最近邻 / 距离分析 | 最近邻分析（Nearest Neighbor） | `QgsGeometry.distance()` / 自定义 Processing 算法 |
| 插值 / 克里金 | 插值（Interpolation） | `QgsInterpolator` / `QgsTinInterpolator` |
| 热力图 / 密度 | 热力图（Heatmap） | Processing `qgis:heatmapkerneldensityestimation` |
| 等值线 | 等值线（Contour） | Processing `qgis:contour` |
| 网络分析 / 最短路径 | 网络分析（Network Analysis） | `QgsNetworkAnalysisStrategy` |
| 地形分析 / 坡度坡向 | 地形分析（Terrain Analysis） | Processing `native:slope` / `native:aspect` / `native:hillshade` |
| 统计分析 / 属性统计 | 属性统计（Attribute Statistics） | `QgsStatisticalSummary` / Processing `native:basicstatisticsforfields` |
| Z值统计 / 高程统计 | Z值直方图 | `QgsProcessingParameterPointCloudAttribute` |

#### F. 输入参数映射

| 用户常见说法 | 标准 QGIS 术语 | 对应参数类 |
|-------------|---------------|-----------|
| 距离 / 半径 / 缓冲距离 | 距离参数 | `QgsProcessingParameterDistance` |
| 角度 / 旋转角度 | 角度参数 | `QgsProcessingParameterNumber` (type=Double) |
| 比例尺 / 缩放比例 | 数值参数 | `QgsProcessingParameterNumber` |
| 选项 / 选择 / 类型 | 枚举参数 | `QgsProcessingParameterEnum` |
| 是/否 / 开关 | 布尔参数 | `QgsProcessingParameterBoolean` |
| 文件路径 / 输入文件 | 文件参数 | `QgsProcessingParameterFile` |
| 输出路径 / 保存位置 | 文件输出参数 | `QgsProcessingParameterFileDestination` |
| 颜色 / 填充颜色 | 颜色参数 | `QgsProcessingParameterColor` |
| 日期 / 时间 | 日期时间参数 | `QgsProcessingParameterDateTime` |
| 范围 / 数值区间 | 范围参数 | `QgsProcessingParameterRange` |
| 矩阵 / 交叉表 | 矩阵参数 | `QgsProcessingParameterMatrix` |
| 表达式 / 公式 | 表达式参数 | `QgsProcessingParameterExpression` |
| 数据库连接 / 服务器 | 连接参数 | `QgsProcessingParameterProviderConnection` |
| 认证 / 密钥 | 认证配置参数 | `QgsProcessingParameterAuthConfig` |

### 1.2 隐含需求推断（Implicit Requirement Inference）

从用户描述中推断未明确说明的需求：

| 用户描述中的关键词 | 推断的隐含需求 | 推断依据 |
|-------------------|---------------|---------|
| "大量数据" / "几万条" / "大数据" | 需要 `QgsTask` 后台执行 + 进度反馈 + 取消支持 | 大数据量操作耗时长，阻塞 UI 会导致 QGIS 无响应 |
| "批量处理" / "多个图层" / "遍历" | 需要批处理支持（Processing 批处理界面或循环遍历） | 批量操作是 QGIS 工作的常见场景 |
| "导出" / "保存" / "输出" | 需要输出参数（`QgsProcessingParameterFileDestination` 或 `VectorDestination`） | 导出操作必须指定输出路径和格式 |
| "导入" / "加载" / "读取" | 需要文件输入参数（`QgsProcessingParameterFile` 或数据源连接） | 导入操作需要文件路径或连接信息 |
| "选择" / "筛选" / "符合条件的" | 需要表达式参数（`QgsProcessingParameterExpression`）或要素过滤器（`QgsFeatureRequest`） | 筛选条件通常是 QGIS 表达式 |
| "计算面积" / "计算长度" / "计算X" | 需要更新字段（`QgsProcessingParameterField`）+ `QgsFieldCalculator` 模式 | 面积/长度计算通常写入属性表字段 |
| "标注" / "显示文字" / "文字标注" | 可能需要注记图层或标注引擎配置 | 标注是 QGIS 渲染管线的一部分 |
| "样式" / "符号" / "颜色分类" | 需要 `QgsSymbolRenderer` / `QgsCategorizedSymbolRenderer` | 样式操作属于渲染范畴 |
| "拓扑" / "重叠" / "缝隙" / "悬挂节点" | 需要拓扑检查（`QgsGeometryValidator` / `QgsTopologyChecker`） | 拓扑检查有专门的 QGIS 工具 |
| "编辑" / "修改" / "删除要素" | 需要 `QgsVectorLayer.startEditing()` + 编辑缓冲区 + `commitChanges()` | 编辑操作需要进入编辑模式 |
| "实时" / "动态" / "跟随地图" | 需要停靠面板 + `QgsMapCanvas.extentChanged` 信号连接 | 实时响应地图变化的工具适合停靠面板 |
| "拖放" / "拖拽" | 需要 `QgsDataItemGuiProvider.dataItemDragDrop()` | 拖放操作属于浏览器面板功能域 |
| "右键" / "快捷操作" | 需要上下文菜单（`QgsMapLayerAction` 或 `QgsDataItemGuiProvider`） | 右键菜单是上下文入口域的典型场景 |
| "一键" / "快捷" / "方便" | 适合一键操作（B3）或工具栏按钮（A1） | 简单快捷操作无需复杂 UI |
| "配置" / "设置" / "选项" | 可能需要选项对话框（`QgsOptionsWidgetFactory`） | 全局配置适合选项对话框 |
| "与其他算法组合" / "建模" / "工作流" | 必须使用 Processing 算法（A1），支持建模器和批处理 | Processing 框架的独有优势 |
| "网络请求" / "API调用" / "在线" | 需要后台任务（`QgsTask`）+ 错误处理（网络超时/重试） | 网络操作不可阻塞 UI，必须后台执行 |
| "坐标" / "经纬度" / "XY" | 需要坐标参考系统参数（`QgsProcessingParameterCrs`） | 坐标操作需要明确 CRS |
| "多个输出" / "同时生成" | 需要多个输出参数（多个 `Sink` 或 `Destination`） | 多输出需要 Processing 框架支持 |

### 1.3 结构化映射（Structured Mapping）

将优化后的术语映射到三步向导的对应规格项：

1. **交互位置推断**：根据描述中的关键词推荐最佳入口位置
2. **运行类型推断**：根据数据量、交互模式、与其他算法的关系推断执行模型
3. **功能描述补全**：根据推断的隐含需求自动填充规格项的默认值

---

## 二、存留机制（Prompt Preservation）

### 2.1 存储位置

优化后的提示词保存到用户工作区的 `.qgis-prompts/` 目录下：

```
{workspace}/
└── .qgis-prompts/
    ├── index.json          ← 提示词索引（所有已保存的提示词摘要）
    └── {YYYY-MM-DD}/
        ├── {HH-MM-SS}_{slug}.md    ← 完整的优化后提示词（含原始输入、优化结果、规格摘要）
        └── ...
```

**路径说明**：
- 存放在插件工作区根目录下，与 `.workbuddy/` 平级
- 按日期分子目录，文件名以时间戳 + slug 命名，便于按时间线浏览
- `index.json` 提供跨日期的全局索引，支持快速搜索

### 2.2 单条记录格式

每条优化后的提示词保存为独立的 Markdown 文件，格式如下：

```markdown
# {工具名称}

## 元信息

- **创建时间**：{YYYY-MM-DD HH:MM:SS}
- **状态**：草稿 / 已确认 / 已实现
- **关联插件**：{plugin_name}（如在工作区中）
- **标签**：{tag1, tag2, ...}（自动从描述中提取）

## 原始用户输入

{用户的原始描述文字，不做修改}

## 术语优化记录

| 原始术语 | 优化为 | 对应 API / 参数类 |
|---------|--------|-----------------|
| {用户原话} | {标准术语} | {QGIS API 类名} |

## 隐含需求推断

| 触发关键词 | 推断的需求 | 推断依据 |
|-----------|-----------|---------|
| {关键词} | {推断结果} | {规则编号} |

## 向导规格摘要

### 第一步：交互位置
- **推荐位置**：{位置类型}（{官方 API 类名}）
- **推荐理由**：{从描述中推断的理由}

### 第二步：运行类型
- **推荐类型**：{运行模型}（{核心 API 类名}）
- **推荐理由**：{从描述中推断的理由}

### 第三步：功能描述
- **工具名称**：{displayName}（ID: {name}）
- **功能描述**：{description}
- **输入数据**：{input_types} → {parameter_classes}
- **输入参数**：{parameters} → {parameter_classes}
- **输出数据**：{output_types} → {parameter_classes}
- **用户反馈**：{feedback}
- **错误处理**：{error_handling}
- **作用范围**：{scope}
- **性能预期**：{performance}
- **线程安全**：{thread_safety}

## 实现文件规划

| 文件 | 用途 | 备注 |
|------|------|------|
| {file_path} | {description} | {notes} |

## 实现记录（确认后填写）

- **开始时间**：{time}
- **完成时间**：{time}
- **实际修改的文件**：{file_list}
- **测试结果**：{pass/fail + notes}
- **打包结果**：{zip_name + path}
```

### 2.3 索引文件格式（index.json）

```json
{
  "version": 1,
  "last_updated": "YYYY-MM-DD HH:MM:SS",
  "entries": [
    {
      "id": "2026-06-16_14-30-00_buffer_analysis",
      "name": "缓冲区分析工具",
      "status": "confirmed",
      "date": "2026-06-16",
      "file": "2026-06-16/14-30-00_buffer_analysis.md",
      "tags": ["矢量", "缓冲区", "分析", "Processing算法"],
      "location_type": "处理工具箱",
      "execution_type": "处理算法",
      "plugin": "my_plugin"
    }
  ]
}
```

### 2.4 存留触发规则

| 触发场景 | 存留动作 |
|---------|---------|
| 三步向导**第一步完成**后 | 保存草稿记录（仅原始输入 + 第一步结果） |
| 三步向导**全部完成**且用户确认规格摘要 | 更新为「已确认」状态，补全所有三步结果 |
| 用户明确要求"保存需求" / "记住这个" | 立即保存当前所有已收集的信息 |
| 工具实现完成并通过测试后 | 更新为「已实现」状态，补全实现记录 |

### 2.5 状态流转

```
草稿（Draft）
  ↓ 用户完成三步向导并确认
已确认（Confirmed）
  ↓ 实现完成并通过测试
已实现（Implemented）
```

---

## 三、复用机制（Prompt Reuse）

### 3.1 搜索匹配

当用户提交新的工具请求时，执行以下步骤：

1. **解析新请求**：提取关键词（数据类型、操作类型、入口位置相关词）
2. **搜索历史记录**：读取 `index.json`，匹配 `tags` 和 `name` 字段
3. **展示匹配结果**：如找到相似的历史提示词，告知用户并询问是否复用

### 3.2 复用策略

| 匹配场景 | 复用方式 |
|---------|---------|
| 高度相似（同名或同标签 + 同位置 + 同类型） | 直接加载历史规格，仅确认是否需要修改 |
| 部分相似（同操作类型或同数据类型） | 展示历史规格作为参考模板，用户可选择性复用 |
| 无匹配 | 正常走三步向导流程 |

### 3.3 版本管理

- 如果用户在已确认的规格上修改，保留原版本并将新版本标记为「修订」
- 文件命名：`{HH-MM-SS}_{slug}_v2.md`
- 索引中的 `id` 追加 `_v2` 后缀

---

## 四、优化规则汇总

### 4.1 提示词预处理规则

在进入三步向导之前，对用户输入执行以下预处理：

1. **提取关键词**：识别数据类型词（点/线/面/栅格/点云/Mesh）、操作词（缓冲/裁剪/合并/分析）、UI 词（工具栏/菜单/右键/面板）
2. **补全省略的主语**：用户常说"缓冲区10米"，补全为"对矢量面图层创建10米缓冲区"
3. **统一量词**：将"十米"→"10"、"一百"→"100"
4. **识别反向表达**：将"不要XXX"→"排除XXX条件"
5. **拆分复合请求**：将"计算面积并导出到Excel"拆分为"计算面积" + "导出Excel"

### 4.2 自动补全规则

三步向导中，如果用户未提供某项规格，自动补全以下默认值：

| 规格项 | 默认值 | 补全条件 |
|--------|--------|---------|
| 错误处理 | `QgsMessageLog.logMessage()` + 消息栏警告 | 未指定时 |
| 作用范围 | 选中要素（如有选中）或全部要素（如无选中） | 未指定时 |
| 用户反馈 | Processing 框架自动进度条 | Processing 算法类型 |
| 用户反馈 | `QgsMessageBar` 消息栏 | 非 Processing 类型 |
| 线程安全 | 不适用（无后台任务） | 非后台任务类型 |
| CRS | 项目默认 CRS | 未指定且涉及坐标操作时 |
| 输出格式 | GeoPackage（`.gpkg`） | 矢量图层输出未指定格式时 |
| 输出格式 | GeoTIFF（`.tif`） | 栅格图层输出未指定格式时 |

---

## 五、集成到 Core Workflow 的位置

提示词优化与存留贯穿 Core Workflow 的多个步骤：

| 工作流步骤 | 优化/存留动作 |
|-----------|--------------|
| **步骤 1 之前** | 执行提示词预处理（规则 4.1），搜索历史记录复用 |
| **步骤 3 — 第一步** | 术语标准化（映射表 1.1），隐含需求推断（表 1.2），保存草稿 |
| **步骤 3 — 第二步** | 位置-类型兼容性检查，更新草稿 |
| **步骤 3 — 第三步** | 参数类型自动映射，自动补全默认值，更新为「已确认」 |
| **步骤 4（实现）** | 从存留记录中读取规格，指导代码生成 |
| **步骤 7（测试）** | 更新存留记录为「已实现」，补全测试和打包结果 |
