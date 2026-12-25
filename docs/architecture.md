# 架构 / Architecture

## 组件

```text
DeepSeek Harness Desktop / Web
  └─ qgis-kanyu Agent preset
      ├─ GIS persona + qgis-plugin-builder skill
      ├─ DSH native tools, approvals and attachments
      └─ dsh-mcp-client: serverName=QGISMCP
                    │ Streamable HTTP 127.0.0.1:18765/mcp
                    ▼
QGIS 4.x QGISMCP plugin
  ├─ plugin lifecycle and settings
  ├─ bounded JSON-RPC HTTP server
  ├─ Qt main-thread tool executor
  └─ ToolRegistry → public QGIS APIs and C++ Processing runtime
```

## DSH bundle

`package.json` 的 `dsh.bundle.patch` 指向 `cordis.patch.yml`。同一 patch 声明：

- `preset-qgis-kanyu`：`@deepseek-ai/dsh-agent-preset`，包含 GIS 提示词、文件/终端/网页工具、目标/计划、技能目录和按需 MCP 工具。
- `mcp-qgis-kanyu`：`@deepseek-ai/dsh-mcp-client`，使用 `QGISMCP` namespace、回环 URL、5 秒启动预算、120 秒工具超时、自动重连和 `on-demand` 加载。

不使用 `install`、`prepare` 或 `postinstall` 脚本，不修改 DSH 桌面端源码。`desktop` profile 由 Electron 管理，CLI 组合验证使用隔离 `web` profile。

## QGIS 服务

- `qgis_mcp_plugin.py`：QGIS 插件生命周期、设置和服务启动/停止。
- `qgis_mcp/mcp_server.py`：4 MiB 请求上限、回环 Host 检查、JSON Content-Type、JSON-RPC 与有界方法历史。
- `qgis_mcp/main_thread.py`：后台 HTTP 工作线程通过 Qt queued invocation 调用主线程；关闭后拒绝新调用。
- `qgis_mcp/tools/`：230 个公开工具的名称、schema、权限和执行函数。
- `qgis_mcp/public_processing.py`：公开 provider 集合 `3d/gdal/grass/model/native/pdal/project/qgis/script`。
- `qgis_mcp/settings.py`：`QGISMCP/{enabled,port,permission_level}`，默认 `true/18765/1`。

Python 负责 QGIS 对象编排，GIS 几何、统计和 Processing 使用 QGIS C++ 实现。批量统计使用 `QgsStatisticalSummary`，不依赖原项目私有原生桥接。

## 技能与发布

`skills/qgis-plugin-builder/` 提供公开插件开发参考。`scripts/package-release.mjs` 生成预构建 DSH tarball、QGIS ZIP 和 SHA-256。发布物不包含原仓库 Git 历史、私有配置、商业算法、授权/加密实现、原生二进制、用户数据或本机缓存。

验证入口：

```bash
python -m unittest discover -s tests -p 'test_*.py'
npm test
QGIS_E2E=1 node tests/dsh_qgis_e2e.mjs
node scripts/package-release.mjs
```

真实 QGIS 验证还需在 4.0.3 和 4.4.0 的 `python-qgis.bat` 中运行 `tests/qgis_mcp_integration.py` 与 `tests/qgis_processing_integration.py`。
