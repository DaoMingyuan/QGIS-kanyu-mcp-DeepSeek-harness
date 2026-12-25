# QGIS 插件工具创建向导

当用户请求创建新工具时，按以下三个步骤逐步引导收集信息，确认后再进入实际编码阶段。

每一步均基于 QGIS 官方文档（PyQGIS Cookbook 3.44、PyQGIS API Reference）定义的术语和分类体系。

---

## 第零步：确定工具创建方式（Creation Mode）

**目的**：明确用户是从零创建新工具，还是将现有 ArcGIS 工具转换为 QGIS 工具，决定后续流程分支。

### 选项

| 选项 | 适用场景 | 后续流程 |
|------|---------|---------|
| **A. 新建工具** | 从零设计一个 QGIS 原生工具 | 直接进入第一步（交互位置）→ 第二步 → 第三步 → 编码 |
| **B. 转换工具** | 将 ArcGIS（ArcMap / ArcGIS Pro）的地理处理工具转换为 QGIS Processing 算法 | 进入转换流程（见下方）→ 第一步（交互位置自动确定）→ 第二步 → 第三步 → 编码 |

### 引导话术（中文）

> 请选择工具创建方式：
>
> - **A. 新建工具** — 从零开始设计一个全新的 QGIS 工具，由你描述功能需求
> - **B. 转换工具** — 将现有的 ArcGIS 工具（ArcMap / ArcGIS Pro / arcpy 脚本 / .pyt 工具箱 / .tbx 模型）转换为 QGIS Processing 算法

### 转换流程（选项 B）

当用户选择「转换工具」时，执行以下子步骤：

#### B.1 识别源工具

- 如果用户提供了 ArcGIS 工具名称：在 `references/qgis-arcgis-conversion.md` 第二节中查找映射表
- 如果用户提供了 `.pyt` 源码或 arcpy 脚本：解析代码结构（`Toolbox` 类、`Tool` 类、`getParameterInfo()`、`execute()`）
- 如果用户描述了 ArcGIS 工具功能：根据描述在 ArcGIS 工具映射表中匹配
- 如果提供了 `.tbx` / `.atbx` 工具箱文件：解析 XML 结构获取工具列表

输出：**ArcGIS 源工具识别结果**（工具箱、工具集、工具名、ArcGIS 版本、源码状态）

#### B.2 查找 QGIS 对应

- 在 `references/qgis-arcgis-conversion.md` 第二节映射表中查找 QGIS 直接对应的 Processing 算法
- 对标注为「需自定义」的工具，规划自定义实现方案
- 对无对应的功能，评估实现复杂度并告知用户

输出：**QGIS 转换方案**（直接对应 / 部分对应需自定义 / 无对应需完整重写）+ 复杂度评估

#### B.3 映射参数

- 使用 `references/qgis-arcgis-conversion.md` 第三节的参数类型映射表，将每个 ArcGIS 参数映射到 QGIS Processing 参数
- 对 ArcGIS 特有参数（如 `GPNALayer`、`GPGALayer`），寻找 QGIS 替代方案或告知用户

输出：**参数映射表**（ArcGIS 参数 → QGIS 参数）

#### B.4 确认转换方案

输出转换摘要供用户确认：

```
## 转换方案摘要

### 源工具信息
- **ArcGIS 工具箱**：{toolbox_name}
- **ArcGIS 工具集**：{toolset_name}
- **ArcGIS 工具名**：{tool_name}
- **ArcGIS 版本**：{ArcMap / ArcGIS Pro}
- **源码可用**：{是/否}

### QGIS 转换方案
- **对应方式**：{直接对应 / 部分对应 / 无对应}
- **QGIS 算法**：{algorithm_name}（如直接对应）
- **自定义实现**：{description}（如需自定义）
- **实现复杂度**：{低/中/高}

### 参数映射
| ArcGIS 参数 | 类型 | QGIS 参数 | 类型 |
|------------|------|----------|------|
| {arcgis_param} | {GPDataType} | {qgis_param} | {ProcessingParameter} |

### 交互位置（自动确定）
- **推荐位置**：处理工具箱（Processing Toolbox）
- **推荐理由**：ArcGIS 工具转换为 QGIS Processing 算法，自动注册到处理工具箱

### 运行类型（自动确定）
- **推荐类型**：处理算法（Processing Algorithm）
- **推荐理由**：Processing 框架提供批处理、建模器、命令行集成
```

#### B.5 进入后续步骤

转换方案确认后，跳过第一步（交互位置和运行类型已自动确定为 Processing 工具箱 + 处理算法），直接进入第三步补充功能细节，然后进入编码阶段。

转换编码时使用 `references/qgis-arcgis-conversion.md` 第四节的代码模板和 API 映射表。

---

## 第一步：确定工具交互位置（UI Entry Point）

**目的**：明确工具在 QGIS 中出现在哪里，决定注册方式（`initGui()` 中的注册代码）和用户发现路径。

**分类体系**：基于 QGIS 官方 `QgisInterface` API 和 Processing 框架注册机制，将入口位置分为 **3 大功能域、10 类入口**：

### A. 操作入口域（Operations）

用户主动触发工具执行的核心位置。

| 编号 | 入口类型 | 官方 API / 类 | 官方中文术语 | 适用场景 |
|------|----------|---------------|-------------|----------|
| A1 | 工具栏 | `iface.addToolBarIcon()` / `iface.addToolBar()` | 工具栏（插件工具栏 / 自定义工具栏） | 常用快捷操作，需一键触达的图标按钮 |
| A2 | 顶部菜单 | `iface.addPluginToMenu()` / `iface.addPluginToVectorMenu()` / `iface.addPluginToRasterMenu()` / `iface.addPluginToDatabaseMenu()` / `iface.addPluginToWebMenu()` / `QMenu` | 顶部菜单（插件菜单 / 矢量菜单 / 栅格菜单 / 数据库菜单 / Mesh 菜单 / Web 菜单 / 自定义菜单组 / 帮助菜单） | 按功能域归类的操作入口，与 `metadata.txt` 的 `category` 字段对应 |
| A3 | 处理工具箱 | `QgsProcessingProvider` + `QgsProcessingAlgorithm` + `metadata.txt` 中 `hasProcessingProvider=yes` | 处理工具箱（Processing Toolbox / 图形化建模器 / 批处理界面 / `qgis_process` 命令行） | 地理数据处理和分析算法，需批量处理、建模器组合、命令行调用 |
| A4 | 定位器过滤器 | `QgsLocatorFilter` + `iface.registerLocatorFilter()` | 定位器过滤器（Ctrl+K 定位器栏） | 全局快捷命令入口，用户通过前缀关键词触发 |

### B. 上下文入口域（Context）

用户在特定目标上右键触发的位置，工具对选中目标执行操作。

| 编号 | 入口类型 | 官方 API / 类 | 官方中文术语 | 适用场景 |
|------|----------|---------------|-------------|----------|
| B1 | 图层右键菜单 | `QgsMapLayerAction` + `QgsMapLayerActionRegistry.addAction()` | 图层右键菜单（图层面板 / 属性表 / 图层属性对话框） | 针对图层或要素的上下文操作，支持单图层/多图层/单个要素/多选要素 |
| B2 | 地图画布交互 | `QgsMapTool`（含 `Transient`/`EditTool`/`ShowContextMenu` 标志） + `QgsMapCanvas` 信号 | 地图画布交互工具（点击拾取 / 绘制几何 / 框选区域 / 右键菜单） | 需要用户在地图画布上进行交互操作的工具 |
| B3 | 浏览器面板右键菜单 | `QgsDataItemGuiProvider` + `QgsApplication.dataItemGuiProviderRegistry().addProvider()` | 浏览器面板右键菜单（Browser Panel / 数据源管理） | 数据源导入导出、数据库连接管理、数据项批量操作 |

### C. 面板入口域（Panels）

持久显示的辅助界面，不依赖用户主动触发。

| 编号 | 入口类型 | 官方 API / 类 | 官方中文术语 | 适用场景 |
|------|----------|---------------|-------------|----------|
| C1 | 停靠面板 | `iface.addDockWidget(Qt.DockWidgetArea, QDockWidget)` | 停靠面板（左侧 / 右侧 / 底部面板） | 需要持久显示、与用户操作并行的辅助界面 |
| C2 | 图层面板嵌入式控件 | `QgsLayerTreeEmbeddedWidgetProvider` + `QgsGui.layerTreeEmbeddedWidgetRegistry().addProvider()` | 图层面板嵌入式控件（Layer Tree Embedded Widget） | 图层名称下方的快速切换控件（样式、可见性等） |
| C3 | 选项对话框 | `QgsOptionsWidgetFactory` + `iface.registerOptionsWidgetFactory()` | 选项对话框（设置 ► 选项中的配置页） | 插件全局配置页（默认参数、服务器地址、认证配置等） |

### 引导话术（中文）

> 请选择这个工具在 QGIS 中的入口位置（可多选）：
>
> **操作入口**（用户主动触发）：
> - **工具栏** — 工具栏图标按钮，一键触发（`addToolBarIcon`）
> - **顶部菜单** — 添加到矢量/栅格/数据库/Mesh/Web 等分类菜单下（`addPluginTo*Menu`）
> - **处理工具箱** — 注册为 Processing 算法，自动出现在处理工具箱、建模器、批处理界面（`QgsProcessingProvider`）
> - **定位器过滤器** — Ctrl+K 定位器栏中可搜索到（`QgsLocatorFilter`）
>
> **上下文入口**（右键触发）：
> - **图层右键菜单** — 右键点击图层或要素时出现（`QgsMapLayerAction`）
> - **地图画布交互** — 在地图上点击、绘制、选区（`QgsMapTool`）
> - **浏览器面板右键菜单** — 在浏览器面板数据项上右键出现（`QgsDataItemGuiProvider`）
>
> **面板入口**（持久显示）：
> - **停靠面板** — 侧边或底部持久显示的辅助面板（`addDockWidget`）
> - **图层面板嵌入式控件** — 图层名称下方的快速切换控件（`QgsLayerTreeEmbeddedWidgetProvider`）
> - **选项对话框** — 设置 ► 选项中的配置页（`QgsOptionsWidgetFactory`）

### 规则

- 如果用户描述模糊，根据工具用途主动推荐位置并说明理由。
- 允许多位置组合（如「工具栏 + 处理工具箱」），记录每个位置的注册需求。
- `metadata.txt` 的 `category` 字段与顶部菜单位置对应：`Vector`（矢量菜单）、`Raster`（栅格菜单）、`Database`（数据库菜单）、`Mesh`（Mesh 菜单）、`Web`（Web 菜单），未设置时默认为插件菜单（Plugins 菜单）。
- 详细注册/清理 API 参考见 `references/qgis-plugin-ui-locations.md`。

---

## 第二步：确定工具运行类型（Execution Model）

**目的**：明确工具的执行模型，决定代码架构（基类选择、参数收集方式、是否后台运行、是否继承 Processing 框架等）。

**分类体系**：基于 QGIS 官方框架，将运行类型分为 **3 大架构类别、8 种运行模型**：

### A. Processing 框架型（Processing Framework）

通过 Processing 框架实现，享受框架自动构建的参数 UI、批处理、建模器、命令行集成。

| 编号 | 运行模型 | 核心 API | 官方描述 | 适用场景 |
|------|----------|----------|----------|----------|
| A1 | 处理算法（Processing Algorithm） | `QgsProcessingAlgorithm` + `QgsProcessingProvider` | Processing 框架自动构建参数界面；支持批处理界面（Batch Processing）、图形化建模器（Graphical Modeler）、`qgis_process` 命令行调用 | 地理数据处理和分析流程，需要与其他 Processing 算法组合使用 |

**处理算法的参数类型**（`QgsProcessingParameterDefinition` 子类，共 42 种）：

| 参数大类 | 官方参数类 | 用途 |
|----------|-----------|------|
| **图层输入** | `QgsProcessingParameterFeatureSource`、`QgsProcessingParameterVectorLayer`、`QgsProcessingParameterRasterLayer`、`QgsProcessingParameterMeshLayer`、`QgsProcessingParameterPointCloudLayer`、`QgsProcessingParameterMapLayer`、`QgsProcessingParameterMultipleLayers`、`QgsProcessingParameterAnnotationLayer` | 各类型图层的输入参数 |
| **图层输出** | `QgsProcessingParameterFeatureSink`、`QgsProcessingParameterVectorDestination`、`QgsProcessingParameterRasterDestination`、`QgsProcessingParameterFileDestination`、`QgsProcessingParameterFolderDestination`、`QgsProcessingParameterMeshDestination`、`QgsProcessingParameterPointCloudDestination`、`QgsProcessingParameterVectorTileWriterLayers` | 各类型图层的输出参数 |
| **字段** | `QgsProcessingParameterField`、`QgsProcessingParameterFieldMapping`、`QgsProcessingParameterAggregate` | 字段选择和字段映射 |
| **基础类型** | `QgsProcessingParameterBoolean`、`QgsProcessingParameterNumber`、`QgsProcessingParameterString`、`QgsProcessingParameterEnum`、`QgsProcessingParameterExpression` | 基本数据类型参数 |
| **空间** | `QgsProcessingParameterExtent`、`QgsProcessingParameterPoint`、`QgsProcessingParameterCoordinateOperation`、`QgsProcessingParameterCrs` | 空间参考和坐标相关参数 |
| **文件/连接** | `QgsProcessingParameterFile`、`QgsProcessingParameterAuthConfig`、`QgsProcessingParameterProviderConnection`、`QgsProcessingParameterDatabaseSchema`、`QgsProcessingParameterDatabaseTable` | 文件和数据库连接参数 |
| **其他** | `QgsProcessingParameterColor`、`QgsProcessingParameterDateTime`、`QgsProcessingParameterRange`、`QgsProcessingParameterMatrix`、`QgsProcessingParameterBand`、`QgsProcessingParameterLayout`、`QgsProcessingParameterLayoutItem`、`QgsProcessingParameterMapTheme`、`QgsProcessingParameterMeshDatasetGroups`、`QgsProcessingParameterMeshDatasetTime`、`QgsProcessingParameterPointCloudAttribute`、`QgsProcessingParameterTinInputLayers`、`QgsProcessingParameterAlignRasterLayers`、`QgsProcessingParameterDxfLayers`、`QgsProcessingParameterGeometry` | 其他类型参数 |

### B. Qt 交互型（Qt Interactive）

通过 Qt Widget 体系构建自定义 UI，控制用户交互流程。

| 编号 | 运行模型 | 核心 API | 官方描述 | 适用场景 |
|------|----------|----------|----------|----------|
| B1 | 交互式对话框（Interactive Dialog） | `QDialog`（由 Qt Designer `.ui` 编译或代码构建） | 点击后打开自定义对话框，用户填写参数后执行 | 需要复杂输入、实时预览、多步配置的场景 |
| B2 | 地图画布工具（Map Canvas Tool） | `QgsMapTool`（含 `Transient`/`EditTool`/`AllowZoomRect`/`ShowContextMenu` 标志） | 用户在地图画布上交互操作：`canvasPressEvent`、`canvasMoveEvent`、`canvasReleaseEvent`、`canvasDoubleClickEvent` | 地图选区、要素拾取、坐标采集、绘制标注、测量工具 |
| B3 | 一键操作（One-click Action） | `QAction.triggered` 信号直接绑定处理函数 | 无对话框，点击后直接执行操作 | 简单、参数固定的快捷功能 |
| B4 | 停靠面板工具（Dock Widget Tool） | `QDockWidget` 内的自定义 `QWidget` | 在停靠面板中持续运行，实时响应地图状态变化和用户操作 | 属性检查器、坐标显示、实时日志、定制图层列表 |

**地图画布工具的标志分类**（`QgsMapTool.Flag`）：

| 标志 | 含义 | 适用场景 |
|------|------|----------|
| `Transient`（临时） | 一次性使用，完成后自动切换回先前工具 | 缩放、拾取等短期操作 |
| `EditTool`（编辑） | 涉及矢量图层几何编辑 | 绘制、修改、裁剪等编辑操作 |
| `AllowZoomRect`（允许缩放矩形） | 用户可拖拽矩形进行缩放 | 选区工具 |
| `ShowContextMenu`（显示右键菜单） | 右键时显示自定义上下文菜单（`populateContextMenu`） | 需要右键操作的工具 |

### C. 后台执行型（Background Execution）

耗时操作在后台线程中执行，不阻塞 UI 线程。

| 编号 | 运行模型 | 核心 API | 官方描述 | 适用场景 |
|------|----------|----------|----------|----------|
| C1 | 后台任务（Background Task） | `QgsTask` + `QgsApplication.taskManager().addTask()` | 在后台线程执行耗时操作，通过 `setProgress()` 报告进度，通过 `isCanceled()` 检查取消 | 大数据处理、网络请求、复杂计算 |
| C2 | 上下文操作（Context Action） | `QgsMapLayerAction.triggeredForLayerV2()` / `QgsDataItemGuiProvider.populateContextMenu()` 中创建的 `QAction` | 从右键菜单触发，对选中的图层/要素/数据项执行操作，无独立 UI | 轻量级上下文操作 |

**后台任务的三种创建方式**：

| 方式 | API | 说明 |
|------|-----|------|
| 子类化 `QgsTask` | `class MyTask(QgsTask): run() / finished()` | 最灵活，适合复杂逻辑，支持子任务依赖（`addSubTask`） |
| 从函数创建 | `QgsTask.fromFunction(description, function, on_finished)` | 简洁，适合简单后台函数 |
| 从处理算法创建 | `QgsProcessingAlgRunnerTask(alg, params, context, feedback)` | 在后台运行 Processing 算法 |

### 引导话术（中文）

> 请选择工具的运行方式：
>
> **Processing 框架型**：
> - **处理算法** — Processing 框架自动构建参数界面，支持批处理、建模器、命令行（`qgis_process`）
>
> **Qt 交互型**：
> - **交互式对话框** — 打开自定义对话框收集参数，适合需要复杂配置的工具
> - **地图画布工具** — 用户在地图上交互操作（点击/绘制/选区），适合地图编辑类工具
> - **一键操作** — 点击即执行，无需参数输入，适合简单快捷功能
> - **停靠面板工具** — 侧边持续显示的交互面板，适合实时辅助工具
>
> **后台执行型**：
> - **后台任务** — 耗时操作不阻塞界面，支持进度反馈（`setProgress`）和取消（`isCanceled`）
> - **上下文操作** — 右键菜单触发，对选中目标执行操作，无独立 UI

### 位置与类型的兼容性约束

| 入口位置（第一步） | 允许的运行类型（第二步） |
|--------------------|--------------------------|
| 工具栏（A1） | 一键操作（B3）、交互式对话框（B1）、地图画布工具（B2）、后台任务（C1） |
| 顶部菜单（A2） | 所有类型均可 |
| 处理工具箱（A3） | 仅处理算法（A1） |
| 定位器过滤器（A4） | 一键操作（B3）、交互式对话框（B1） |
| 图层右键菜单（B1→B1） | 上下文操作（C2）、交互式对话框（B1）、后台任务（C1） |
| 地图画布交互（B2→B2） | 地图画布工具（B2） |
| 浏览器面板右键菜单（B3→B3） | 上下文操作（C2） |
| 停靠面板（C1） | 停靠面板工具（B4） |
| 图层面板嵌入式控件（C2） | 停靠面板工具（B4）（嵌入式变体） |
| 选项对话框（C3） | 交互式对话框（B1）（配置型） |

### 规则

- **处理工具箱位置只能使用「处理算法」（A1）类型**，这是 Processing 框架的硬性约束。
- 如果用户选择的位置与类型不兼容，明确指出矛盾并建议调整。
- 如果用户不清楚运行类型，根据第一步选择的交互位置给出推荐类型和理由。
- 后台任务（C1）不能使用任何主线程 QObject（包括 `QgsVectorLayer`、`QgsProject`、GUI 操作），必须在任务启动前复制所需数据。

---

## 第三步：收集工具功能描述（Functional Specification）

**目的**：完整了解工具的业务逻辑、输入输出、边界条件和用户预期，为编码提供明确规格。

**分类体系**：基于 QGIS 官方 Processing 参数类型体系和地图交互模式，将功能描述分为 **4 个维度、12 项规格**：

### 维度一：基本信息（Identity）

| 编号 | 规格项 | 中文名称 | 收集说明 |
|------|--------|----------|----------|
| 1 | 工具名称 | 工具名称 | 在 QGIS 中显示的名称（支持中英文）。处理算法的 `displayName()` 和 `name()` 应分开定义：前者为用户可见的本地化名称，后者为不可本地化的唯一标识符 |
| 2 | 功能描述 | 功能描述 | 工具做什么、解决什么问题、适用的工作流 |
| 3 | 归属分组 | 分组与归属 | 处理算法的 `group()` / `groupId()`；菜单的子菜单名称；工具箱中的组织层级 |

### 维度二：输入规格（Input）

| 编号 | 规格项 | 中文名称 | 收集说明 |
|------|--------|----------|----------|
| 4 | 输入数据 | 输入数据 | 根据数据类型映射到 Processing 参数类：矢量图层（`QgsProcessingParameterFeatureSource` / `QgsProcessingParameterVectorLayer`）、栅格图层（`QgsProcessingParameterRasterLayer`）、网格图层（`QgsProcessingParameterMeshLayer`）、点云图层（`QgsProcessingParameterPointCloudLayer`）、文件（`QgsProcessingParameterFile`）、数据库连接（`QgsProcessingParameterProviderConnection`）、坐标范围（`QgsProcessingParameterExtent`）、坐标点（`QgsProcessingParameterPoint`） |
| 5 | 输入参数 | 输入参数 | 数值（`QgsProcessingParameterNumber`）、布尔（`QgsProcessingParameterBoolean`）、字符串（`QgsProcessingParameterString`）、枚举（`QgsProcessingParameterEnum`）、表达式（`QgsProcessingParameterExpression`）、颜色（`QgsProcessingParameterColor`）、日期时间（`QgsProcessingParameterDateTime`）、CRS（`QgsProcessingParameterCrs`）、坐标操作（`QgsProcessingParameterCoordinateOperation`）、字段（`QgsProcessingParameterField`）、字段映射（`QgsProcessingParameterFieldMapping`）、距离（`QgsProcessingParameterDistance`）、范围（`QgsProcessingParameterRange`）等 |
| 6 | 前置条件 | 前置条件 | 运行前需满足的条件：图层类型约束（矢量/栅格/点云/网格）、几何类型约束（点/线/多边形）、坐标系要求、字段存在性、拓扑完整性等 |

### 维度三：输出规格（Output）

| 编号 | 规格项 | 中文名称 | 收集说明 |
|------|--------|----------|----------|
| 7 | 输出数据 | 输出数据 | 映射到 Processing 输出类：要素图层（`QgsProcessingParameterFeatureSink` / `QgsProcessingParameterVectorDestination`）、栅格文件（`QgsProcessingParameterRasterDestination`）、文件（`QgsProcessingParameterFileDestination`）、文件夹（`QgsProcessingParameterFolderDestination`）、或仅修改输入图层不产生新输出 |
| 8 | 用户反馈 | 用户反馈 | 执行过程中的反馈方式：Processing 框架自动进度条（`QgsProcessingFeedback`）、消息栏（`Qgis.MessageLevel`）、日志（`QgsMessageLog`）、停靠面板日志、自定义进度对话框 |

### 维度四：执行规格（Execution）

| 编号 | 规格项 | 中文名称 | 收集说明 |
|------|--------|----------|----------|
| 9 | 错误处理 | 错误处理 | 失败时的行为：处理算法返回空输出 + 消息栏警告；自定义 `QgsMessageLog` 日志；异常捕获与用户提示；数据回滚策略 |
| 10 | 作用范围 | 作用范围 | 当前图层 / 所有选中图层 / 选中要素（`QgsFeatureRequest`） / 整个项目 / 指定范围（`QgsProcessingParameterExtent`） |
| 11 | 性能预期 | 性能预期 | 数据量级（要素数/文件大小）、是否需要后台执行（`QgsTask`）、是否需要中断支持（`QgsTask.CanCancel`）、是否需要子任务并行（`addSubTask`） |
| 12 | 线程安全 | 线程安全约束 | 后台任务中禁止使用主线程 QObject（`QgsVectorLayer`、`QgsProject`），必须在任务启动前通过 `QgsProcessingContext` 复制数据 |

### 引导话术（中文）

> 请描述这个工具的详细功能：
>
> **基本信息**：
> 1. **工具名称** — 在 QGIS 中显示的名称？（处理算法需提供唯一 ID 和显示名称）
> 2. **功能描述** — 这个工具具体做什么？解决什么问题？
> 3. **分组与归属** — 属于哪个处理算法分组 / 菜单子菜单？
>
> **输入规格**：
> 4. **输入数据** — 需要什么输入？（矢量图层/栅格图层/文件/数据库等）
> 5. **输入参数** — 需要哪些参数？（数值/布尔/枚举/表达式/CRS 等）
> 6. **前置条件** — 运行前需满足什么条件？（图层类型/几何类型/坐标系/字段存在性）
>
> **输出规格**：
> 7. **输出数据** — 产生什么结果？（新图层/文件/属性修改/仅统计结果）
> 8. **用户反馈** — 执行过程中如何反馈进度？（自动进度条/消息栏/日志面板）
>
> **执行规格**：
> 9. **错误处理** — 失败时如何提示用户？（消息栏/日志/回滚）
> 10. **作用范围** — 作用于当前图层/选中要素/所有图层/指定范围？
> 11. **性能预期** — 预期数据量级？是否需要后台执行？是否需要取消支持？
> 12. **线程安全** — 如需后台执行，输入数据是否可在任务启动前完整复制？

### 规则

- 如果用户描述不完整，根据已有信息推断合理默认值并确认。
- Processing 算法类型的工具，根据用户描述的输入输出自动映射到最匹配的 `QgsProcessingParameter*` 类型。
- 确认后输出一份工具规格摘要供用户核对，再进入编码阶段。

---

## 第三步后：架构分配（Architecture Allocation）

**目的**：根据功能描述，严格分配代码到 Python 层和 C++ 层，确保符合 `references/qgis-plugin-architecture.md` 的强制架构。

### 分配规则

| 功能类型 | 归属层 | 说明 |
|----------|--------|------|
| 核心算法（GIS 算法、数学计算、数据处理） | **C++ 核心库** | 必须 C++ 实现 |
| 授权校验 / 许可证检查 / 试用期管理 | **C++ 核心库** | 必须 C++ 实现 |
| 加密 / 解密 / 密钥管理 | **C++ 核心库** | 必须 C++ 实现 |
| 受保护的业务规则 / 商业逻辑 | **C++ 核心库** | 必须 C++ 实现 |
| 大数据量高性能计算 | **C++ 核心库** | 推荐 C++ 实现 |
| UI 对话框 / 停靠面板 / 工具栏 | **Python 插件层** | 必须 Python 实现 |
| 菜单注册 / Processing 注册 / 工具栏注册 | **Python 插件层** | 必须 Python 实现 |
| 图层交互 / 地图交互 / 浏览器交互 | **Python 插件层** | 必须 Python 实现 |
| 参数收集 / Processing 参数定义 | **Python 插件层** | 必须 Python 实现 |
| 结果展示 / 消息反馈 / 进度显示 | **Python 插件层** | 必须 Python 实现 |
| Python → C++ 库加载和 API 暴露 | **桥接层** | 必须 bridge 实现 |

### 架构分配检查

在工具规格摘要的「代码文件规划」部分，明确标注每个文件的层级归属：

```
### 代码文件规划（架构分配）

#### Python 插件层
- 主插件类：{main_plugin_file}（`initGui()` / `unload()` 注册与清理）
- Processing 算法（薄适配器）：{algorithm_file}（仅定义参数 + 调用 C++ + 写回结果）
- Processing 提供器：{provider_file}（注册/注销）
- UI 定义：{ui_file}（Qt Designer `.ui` 或代码构建）
- 交互辅助：{interaction_file}（图层/地图/浏览器交互）

#### 桥接层
- 桥接入口：{bridge_file}（加载 C++ 库、暴露 API、异常定义）

#### C++ 核心库（需要编译，源码不随插件分发）
- 核心算法实现：native/src/{algorithm}.cpp
- 授权校验：native/src/{license}.cpp
- 桥接模块定义：native/src/core.cpp（pybind11 module definition）
- CMake 构建配置：native/CMakeLists.txt
```

### 硬性约束

- **禁止**在 Python 层实现核心算法的"回退"或"替代"实现
- **禁止**在 Python 层包含授权校验逻辑（即使是被桥接调用的包装）
- **C++ 层禁止**依赖 QGIS 头文件
- **Python → C++ 通信**必须通过纯数据类型（int, double, string, byte[], struct）

---

## 工具规格摘要模板

三步完成后，输出以下格式的摘要供用户确认：

```
## 工具规格摘要

### 基本信息
- **工具名称**：{displayName}（ID: {name}）
- **交互位置**：{location}（{官方 API 类名}）
- **运行类型**：{execution_type}（{核心 API 类名}）
- **功能描述**：{description}
- **归属分组**：{group} / {groupId}

### 输入规格
- **输入数据**：
  - {input_1}: {Processing 参数类名}
  - {input_2}: {Processing 参数类名}
- **输入参数**：
  - {param_1}: {Processing 参数类名}, 默认值={default}
- **前置条件**：
  - {precondition_1}

### 输出规格
- **输出数据**：
  - {output_1}: {Processing 参数类名}
- **用户反馈**：{feedback_mechanism}

### 执行规格
- **错误处理**：{error_handling}
- **作用范围**：{scope}
- **性能预期**：{performance}（{是否后台} / {是否可取消}）
- **线程安全**：{thread_safety_notes}

### 代码文件规划（架构分配）

#### Python 插件层
- 主插件类：{main_plugin_file}（`initGui()` / `unload()` 注册与清理）
- Processing 算法（薄适配器）：{algorithm_file}（仅定义参数 + 调用 C++ + 写回结果）
- Processing 提供器：{provider_file}（`QgsProcessingProvider` 子类）
- UI 定义：{ui_file}（Qt Designer `.ui` 或代码构建）
- 资源文件：{resources_file}（图标、`.qrc` 资源文件）

#### 桥接层
- 桥接入口：{bridge_file}（加载 C++ 库、暴露 API）

#### C++ 核心库
- 核心算法：native/src/{algorithm_name}.cpp
- 授权校验：native/src/license_check.cpp（如适用）
- 模块定义：native/src/core.cpp（pybind11）
- 编译配置：native/CMakeLists.txt
```

用户确认摘要后，进入 Core Workflow 的后续步骤（架构、依赖、文档、测试、打包）。
