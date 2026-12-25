# 使用指南 / Usage

## QGIS 堪舆对话模式

该模式使用 DSH 原生会话、审批、附件和工具轨迹。`QGISMCP` 只负责执行 QGIS 工具，不提供第二套聊天窗口。

常用只读操作：

- `get_project_info`、`list_layers`、`describe_layer`：工程和图层状态。
- `list_processing_algorithms`、`get_algorithm_help`：公开 Processing 算法与参数。
- `capture_map_canvas_for_ai`、`export_layout_preview_for_ai`：地图和布局图片预览。
- `list_qgis_interface_references`、`list_pyqgis_methods`：公开 PyQGIS 接口参考。

示例提示词：

```text
先读取工程 CRS 和所有图层的名称、类型、字段及要素数，列出数据问题。不要修改工程。
```

```text
加载 list_processing_algorithms 和 get_algorithm_help，说明 native:buffer 的必需参数，然后只给出调用示例，不执行。
```

```text
请使用 qgis-plugin-builder 检查这个 QGIS 插件结构，先列出兼容性问题，再给出最小修复建议。
```

## 权限与审批

| 权限 | 工具范围 | 默认行为 |
|---|---|---|
| 只读 | 65 个查询、帮助和预览工具 | 默认，不修改工程 |
| 可写/分析 | 图层、布局、Processing 和导出工具 | 需要用户明确选择 |
| 完全控制 | 全部 230 个工具，包括任意 Python、PyQGIS 和系统命令 | 高风险，逐项审批 |

QGISMCP 权限与 DSH 审批是两层约束。提高权限前保存工程，写操作先要求预览和回滚方案。`execute_python_code`、`run_pyqgis_api`、`run_shell_command` 可访问本机文件和进程，只应在明确需要时开启。

## QGIS 插件开发技能

在 QGIS 堪舆模式中直接说“使用 qgis-plugin-builder 创建/检查/测试/打包插件”。技能覆盖：

- `metadata.txt`、`classFactory(iface)`、`initGui()` / `unload()`；
- Processing provider、参数和输出定义；
- Qt6 UI、布局组件、图层树和画布；
- QGIS 4.0–4.4 迁移与真实运行时验证；
- ArcGIS 工具到 QGIS 的公开映射；
- 测试、安装、ZIP 打包和跨平台原生构建参考。

参考文件位于 `skills/qgis-plugin-builder/references/`。只使用公开 QGIS 和第三方开源接口，不包含商业授权、加密或混淆工作流。

## 工具结果与排障

- 真实工具结果出现在 DSH 对话/轨迹中。模型没有工具结果时，不应把描述当作已执行事实。
- QGIS GUI 和工程写操作在主线程执行；HTTP 请求由后台线程接收。
- `PUBLIC_ALGORITHM_REQUIRED` 表示算法不属于公开 QGIS provider 集合。
- 端口被占用时，修改 QGISMCP 端口与 DSH 的 `url`，不要同时启动两个服务强占端口。
- 大图或大批量数据按需分页加载，避免把完整图层属性或 base64 图片长期放入模型上下文。
