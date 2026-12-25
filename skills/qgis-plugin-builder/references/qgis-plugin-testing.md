# 公共 QGIS 插件测试指南

## 测试层级

### 静态与单元测试

- 使用 `python -m compileall -q qgis_plugin tests` 检查语法。
- 校验工具 schema、权限、错误输入、生命周期和序列化。
- 用 `python -m unittest discover -s tests -p 'test_*.py'` 执行测试，不为每个分支只检查 mock 是否存在。
- 对 Windows 命令行进程要测试真实启动，不只用 runner 替身。

### QGIS 真实运行时

分别使用最低支持版本和当前版本的 `python-qgis.bat`。脚本应打印 `Qgis.QGIS_VERSION`，并在失败时返回非零退出码。

```powershell
& 'C:\Program Files\QGIS 4.0.3\bin\python-qgis.bat' -u tests/qgis_mcp_integration.py
& 'C:\Program Files\QGIS 4.4.0\bin\python-qgis.bat' -u tests/qgis_mcp_integration.py
& 'C:\Program Files\QGIS 4.0.3\bin\python-qgis.bat' -u tests/qgis_processing_integration.py
& 'C:\Program Files\QGIS 4.4.0\bin\python-qgis.bat' -u tests/qgis_processing_integration.py
```

覆盖：

- 插件加载、卸载和重载；
- 工具 schema、只读/可写/完全控制权限；
- HTTP initialize、tools/list、tools/call 与错误结果；
- 工程、图层、画布、布局和真实 Processing 执行；
- GUI 与后台 HTTP 工作线程之间的主线程调度；
- 公开 provider 边界与私有配置隔离。

### DSH 与发布包

使用隔离 DSH_HOME 执行 bundle 安装、`--dump-config` 和真实 MCP 连接。QGIS 离线时 DSH 应仍能启动；启动 QGISMCP 后验证自动重连和实际工具结果。真实 Desktop 会话不能由 dump-config 替代。

发布前运行：

```bash
python scripts/audit_release.py
node scripts/package-release.mjs
```

检查 ZIP 根目录、工具文件与源码一致性、tarball 技能文件、SHA-256 和 Git 历史。QGIS 不可用时相关测试必须明确标记为未验证，不能用跳过结果冒充通过。
