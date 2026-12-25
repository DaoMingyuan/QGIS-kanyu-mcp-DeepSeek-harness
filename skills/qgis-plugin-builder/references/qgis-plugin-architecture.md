# 公共 QGIS 插件架构

## 分层职责

- Python 插件层：`metadata.txt`、生命周期、Qt6 UI、参数收集、Processing 注册、QGIS 对象编排与结果展示。
- QGIS C++ 运行时：几何、统计、渲染、数据提供者和 Processing 算法。Python 通过公开 PyQGIS 调用这些实现。
- 可选自有原生核心：仅在确有独立算法需求时使用 C++17，并通过一种明确的桥接方式接收纯数据。不要让原生核心直接访问 QGIS 对象，也不要用 Python 重复实现同一算法。

## 目录约定

```text
PluginName/
├── metadata.txt
├── __init__.py
├── plugin_main.py
├── processing_provider.py
├── ui/
├── features/
├── assets/
└── docs/
```

开发与测试代码放在仓库的 `tests/`、`scripts/`、`docs/superpowers/`，不要放入安装 ZIP。若包含经批准的原生核心，源码与构建脚本留在开发目录，安装包只包含已验证的平台运行库和对应许可声明。

## 生命周期与线程

- `classFactory(iface)` 返回主插件对象。
- `initGui()` 创建并注册资源；`unload()` 对称停止服务、断开信号、注销类型和移除 UI。
- GUI、工程写操作和依赖主线程的 API 在 QGIS 主线程执行。文件和网络 IO 不阻塞 GUI；耗时后台任务使用明确的取消与错误状态。
- Processing provider 的 ID、算法名称、参数和输出应保持稳定，避免破坏会话历史和用户模型。

## 公开边界

使用公开 QGIS API 和公开第三方实现。不要把商业授权、许可证、加密、混淆、用户私有配置或私有原生桥接复制进公共插件。发布前扫描源码、文档、技能、Git 历史和最终 ZIP，确认没有这些实现或本机私密路径。
