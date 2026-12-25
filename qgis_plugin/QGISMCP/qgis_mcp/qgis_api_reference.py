from __future__ import annotations

from typing import Any


QGIS_REFERENCE_SOURCES = [
    {
        "name": "QGIS source",
        "url": "https://github.com/qgis/QGIS",
        "note": "用于核对 QgisInterface、QgsProject、QgsTaskManager、Processing 等实际 API 声明。",
    },
    {
        "name": "QGIS Documentation",
        "url": "https://github.com/qgis/QGIS-Documentation",
        "note": "用于核对 PyQGIS Cookbook、插件开发、图层、Processing 和任务文档。",
    },
    {
        "name": "PyQGIS Developer Cookbook",
        "url": "https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/",
        "note": "用于生成堪舆 Code 技能提示与 MCP 参考说明。",
    },
]


QGIS_INTERFACE_REFERENCES: dict[str, dict[str, Any]] = {
    "plugin_lifecycle": {
        "title": "插件生命周期与 QgisInterface",
        "classes": ["QgisInterface", "QAction", "QDockWidget"],
        "methods": [
            "classFactory(iface)",
            "initGui()",
            "unload()",
            "iface.mainWindow()",
            "iface.addPluginToMenu()",
            "iface.addToolBarIcon()",
            "iface.addDockWidget()",
            "iface.messageBar()",
            "iface.layerTreeView()",
            "iface.mapCanvas()",
        ],
        "guidance": [
            "所有 QAction、菜单、dock、信号连接必须在 unload 中对称清理。",
            "GUI 操作必须留在主线程；耗时读取、Processing 和网络请求使用 QgsTask 或插件已有异步层。",
            "新增 UI 工具只做参数收集、上下文展示和 QGIS 编排，不把核心 GIS 算法写进 UI。",
        ],
        "skill_hooks": ["general", "project_control", "coding"],
    },
    "project_layers": {
        "title": "工程、图层与图层树",
        "classes": ["QgsProject", "QgsMapLayer", "QgsLayerTreeGroup", "QgsLayerTreeLayer"],
        "methods": [
            "QgsProject.instance()",
            "project.mapLayers()",
            "project.addMapLayer()",
            "project.removeMapLayer()",
            "project.layerTreeRoot()",
            "project.layoutManager()",
            "project.mapThemeCollection()",
            "layer.id()",
            "layer.name()",
            "layer.crs()",
            "layer.extent()",
            "layer.source()",
        ],
        "guidance": [
            "图层树节点由 QGIS C++ 管理生命周期；移动/重组前优先 clone 或取得稳定引用。",
            "AI 修改工程前先调用 list_layer_tree/get_project_info，避免误改同名图层。",
            "写入类工具必须返回 layer_id、layer_name、feature_count 或项目 dirty 状态，便于审批与回滚提示。",
        ],
        "skill_hooks": ["general", "project_control", "data_sources"],
    },
    "vector_layers": {
        "title": "矢量图层、要素、字段与编辑缓冲",
        "classes": ["QgsVectorLayer", "QgsFeature", "QgsGeometry", "QgsField", "QgsFields"],
        "methods": [
            "layer.getFeatures()",
            "layer.selectedFeatureIds()",
            "layer.fields()",
            "layer.featureCount()",
            "layer.startEditing()",
            "layer.commitChanges()",
            "layer.rollBack()",
            "layer.changeAttributeValue()",
            "layer.changeGeometry()",
            "QgsGeometry.fromWkt()",
            "geometry.buffer()",
            "geometry.intersection()",
        ],
        "guidance": [
            "批量编辑前检查 layer.isEditable/startEditing，失败时明确回滚或返回错误。",
            "几何核心算法优先走 C++/ctypes；Python 工具只做 QGIS 图层读写、参数转换和结果写回。",
            "大数据量遍历必须控制字段、范围和 feature request，避免把全量属性塞进模型上下文。",
        ],
        "skill_hooks": ["analysis", "coding"],
    },
    "raster_layers": {
        "title": "栅格图层、波段与数据源",
        "classes": ["QgsRasterLayer", "QgsRasterDataProvider", "QgsRasterRenderer"],
        "methods": [
            "layer.width()",
            "layer.height()",
            "layer.bandCount()",
            "layer.dataProvider()",
            "provider.identify()",
            "provider.histogram()",
            "layer.renderer()",
            "layer.extent()",
            "layer.source()",
        ],
        "guidance": [
            "栅格分析先确认波段、数据类型、nodata 和 CRS；需要图片预览时导出有限尺寸图片并保留 extent/CRS。",
            "GDAL/栅格计算属于核心算法或 Processing；Python 层只选择波段、输出路径和样式。",
            "虚拟/数据库栅格可能无法直接读取源文件，应提供画布导出 fallback 并明确精度边界。",
        ],
        "skill_hooks": ["analysis"],
    },
    "processing": {
        "title": "Processing 提供者、算法和模型",
        "classes": ["QgsProcessingProvider", "QgsProcessingAlgorithm", "QgsProcessingContext", "QgsProcessingFeedback"],
        "methods": [
            "QgsApplication.processingRegistry()",
            "registry.providerById()",
            "algorithm.parameterDefinitions()",
            "algorithm.processAlgorithm()",
            "processing.run()",
            "QgsProcessingContext.setProject()",
            "QgsProcessingFeedback.setProgress()",
        ],
        "guidance": [
            "AI 调用 Processing 前必须先 describe/get_algorithm_help，再 validate_processing_parameters。",
            "Processing 算法适配器只负责参数定义、调用 C++/原生 provider 和写回输出。",
            "长任务使用 QgsProcessingFeedback 或 QgsTask，取消时返回明确状态。",
        ],
        "skill_hooks": ["analysis", "processing_models"],
    },
    "tasks": {
        "title": "后台任务与线程安全",
        "classes": ["QgsTask", "QgsTaskManager", "QgsFeedback"],
        "methods": [
            "QgsApplication.taskManager()",
            "taskManager.addTask()",
            "QgsTask.fromFunction()",
            "task.setProgress()",
            "task.isCanceled()",
            "finished()",
        ],
        "guidance": [
            "QGIS GUI 对象不能在后台线程直接读写；后台只处理纯数据，完成后回主线程更新 UI。",
            "网络请求、模型调用、长 Processing 可以后台化；项目写入和图层树操作必须走主线程。",
            "MCP 工具若不可后台化，应保持短小并返回可解释的错误。",
        ],
        "skill_hooks": ["general", "processing_models"],
    },
    "canvas_tools": {
        "title": "地图画布、地图工具与渲染状态",
        "classes": ["QgsMapCanvas", "QgsMapTool", "QgsMapSettings"],
        "methods": [
            "iface.mapCanvas()",
            "canvas.extent()",
            "canvas.setExtent()",
            "canvas.scale()",
            "canvas.setScale()",
            "canvas.mapSettings()",
            "canvas.saveAsImage()",
            "canvas.setMapTool()",
            "QgsMapMouseEvent.mapPoint()",
        ],
        "guidance": [
            "点/框提示应从 mapPoint 转像素坐标，并保存截图范围、CRS、宽高。",
            "修改画布范围、比例、旋转或预览模式前先读取当前状态，结果返回新状态。",
            "截图工具要限制输出尺寸和临时路径，避免把敏感路径写进日志。",
        ],
        "skill_hooks": ["project_control"],
    },
    "layouts": {
        "title": "打印布局、布局项与导出",
        "classes": ["QgsLayoutManager", "QgsPrintLayout", "QgsLayoutItemMap", "QgsLayoutExporter"],
        "methods": [
            "project.layoutManager()",
            "manager.layoutByName()",
            "manager.addLayout()",
            "layout.itemById()",
            "layout.addLayoutItem()",
            "item.attemptMove()",
            "item.attemptResize()",
            "QgsLayoutExporter.exportToPdf()",
            "QgsLayoutExporter.exportToImage()",
        ],
        "guidance": [
            "布局写入工具必须可预览：布局名、项目类型、位置、尺寸、导出路径。",
            "布局导出前检查布局存在、地图项范围和输出路径；失败时返回中文原因。",
            "Atlas、HTML、表格等高级项要动态导入，QGIS4 构建缺失类时不能让插件加载崩溃。",
        ],
        "skill_hooks": ["layout"],
    },
    "settings_messages": {
        "title": "QGIS 设置、消息条与日志",
        "classes": ["QgsSettings", "QgsMessageLog", "QgisInterface"],
        "methods": [
            "QgsSettings.value()",
            "QgsSettings.setValue()",
            "QgsSettings.childKeys()",
            "QgsSettings.remove()",
            "iface.messageBar().pushMessage()",
            "QgsMessageLog.logMessage()",
        ],
        "guidance": [
            "设置写入工具必须限制 key 范围并走审批；不要让模型任意清空 QGIS 全局设置。",
            "用户可见错误使用 iface.messageBar 或中文 QMessageBox；开发诊断写 QgsMessageLog。",
            "API Key、token、授权码不得进入日志、摘要、MCP 结果或错误弹窗。",
        ],
        "skill_hooks": ["project_control"],
    },
}


def list_qgis_interface_references(topic: str = "") -> list[dict[str, Any]]:
    topic_text = str(topic or "").strip().lower()
    rows: list[dict[str, Any]] = []
    for key, item in QGIS_INTERFACE_REFERENCES.items():
        haystack = " ".join(
            [
                key,
                item.get("title", ""),
                " ".join(item.get("classes", [])),
                " ".join(item.get("skill_hooks", [])),
            ]
        ).lower()
        if topic_text and topic_text not in haystack:
            continue
        rows.append(
            {
                "topic": key,
                "title": item.get("title", key),
                "classes": item.get("classes", []),
                "skill_hooks": item.get("skill_hooks", []),
                "guidance_count": len(item.get("guidance", [])),
            }
        )
    return rows


def get_qgis_interface_reference(topic: str) -> dict[str, Any]:
    key = str(topic or "").strip()
    if key not in QGIS_INTERFACE_REFERENCES:
        matches = list_qgis_interface_references(key)
        if len(matches) == 1:
            key = matches[0]["topic"]
    item = QGIS_INTERFACE_REFERENCES.get(key)
    if not item:
        return {
            "error": f"未找到 QGIS 接口主题：{topic}",
            "available_topics": [row["topic"] for row in list_qgis_interface_references()],
        }
    return {"topic": key, **item, "sources": QGIS_REFERENCE_SOURCES}
