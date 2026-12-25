# QGIS kanyu mcp DeepSeek harness 设计

## 目标与交付

为 DeepSeek Harness（DSH）桌面端增加“QGIS 堪舆”Agent preset。用户新建该模式会话后，可通过 DSH 原生消息、审批和工具时间线操作正在运行的 QGIS。安装 DSH bundle 时自动注册名为 `QGISMCP` 的 MCP 服务；QGIS 侧配套插件提供本机 Streamable HTTP MCP 端点。

交付一个独立开源仓库，GitHub slug 为 `QGIS-kanyu-mcp-DeepSeek-harness`，包含：

- 可安装的 DSH bundle、Agent preset、中文/英文说明和社区索引。
- 独立 QGIS 4.x 插件 `QGISMCP`，迁移现有堪舆工具箱的公开 QGIS 工具与 MCP 协议实现。
- `qgis-plugin-builder` 公共开发技能，供该模式辅助创建、检查、测试和打包 QGIS 插件。
- 单元、协议、真实 QGIS、DSH profile 和发布审计。
- MIT 许可、第三方声明、发布 ZIP/tarball 与 GitHub 社区发现配置。

## 约束

- DSH npm `latest` 当前为 `0.3.0-rc.4`，官方源码与 `alpha` 当前为 `0.4.0-alpha.1`；使用二者共有的 `dsh-agent-preset` 和 `dsh-mcp-client` 公共 API，声明兼容范围并实测可用版本。
- DSH 桌面端 profile 名为 `desktop`，由 Electron 独占管理；通过 Desktop 插件管理界面安装。CLI 组合验证使用隔离 `web` profile，不能用 npm CLI 结果冒充桌面验收。
- `QGISMCP` 是 32 字符以内的合法 MCP namespace，工具公开名为 `mcp__QGISMCP__<tool>`。
- QGIS 服务仅绑定 `127.0.0.1`，默认端口 `18765`，支持本机配置端口和自动重连；QGIS 未启动时 DSH 仍可启动。
- QGIS 4.x / Qt6，最低支持 4.0.3，当前验证基线 4.4.0。QGIS Python 层只编排公开 QGIS API；没有自研原生算法或授权模块。
- 不复制原仓库 Git 历史、私有配置、授权/许可证、VIP 算法清单、加密/混淆、原生桥接、原生二进制、用户数据库、日志、密钥和本机路径。
- Processing 仅开放公开 QGIS 提供方，防止开源桥接成为其他商业算法的调用通道。
- 原始堪舆工具箱工作区已有未提交修改；新仓库只复制白名单文件，不修改原仓库。

## 方案比较

### 采用：原生 Agent preset + MCP client + QGIS companion

DSH bundle 的 patch 同时声明 `preset-qgis-kanyu` 和 `mcp-qgis-kanyu`。preset 组合 persona、上下文、技能、文件和 MCP 能力；`QGISMCP` 客户端连接 QGIS companion。对话、审批、会话持久化和图片展示由 DSH 负责，QGIS 只负责执行工具。

优点是完全符合“新模式对话”，无需修改 DSH，兼容桌面和 Web 宿主，开源边界清晰。

### 不采用：修改 DSH 桌面端或嵌入独立 UI

需要长期跟踪 DSH 内部 UI，升级成本高，也会重复原生会话和审批能力。

### 不采用：只发布 MCP 配置片段

不能产生可选择的新模式，也不能满足一键安装、技能融合和社区展示要求。

## 架构

```text
DSH Desktop / Web
  └─ QGIS 堪舆 Agent preset
      ├─ GIS persona + qgis-plugin-builder skill
      ├─ DSH native tools / approval / attachments
      └─ dsh-mcp-client (serverName=QGISMCP)
                    │ Streamable HTTP 127.0.0.1:18765/mcp
                    ▼
QGIS 4.x QGISMCP plugin
  ├─ lifecycle + settings UI
  ├─ MCP JSON-RPC server
  └─ ToolRegistry → public QGIS / Processing APIs
```

### DSH bundle

- `package.json` 声明 `dsh.bundle.patch` 和 DSH engines。
- `cordis.patch.yml` 插入 Agent preset 和 `QGISMCP` 客户端。客户端 `failOnStartupError=false`，`startupTimeoutMs` 有界，启用自动重连，按需加载工具避免 230 个 schema 挤占首轮上下文。
- preset 提供 GIS 工作规则、先读后写、坐标与精度、公开 QGIS API、真实结果、QGIS 主线程与审批规则。
- 提供 `qgis-plugin-builder` skill 目录，由 preset 的 skill-filesystem 挂载。

### QGIS companion

- `metadata.txt`、`__init__.py` 和主插件类实现加载、服务开关、权限等级、端口配置、状态提示与对称卸载。
- `qgis_mcp/` 包含工具注册、权限、MCP 服务、GIS 上下文和公开 API 参考。
- 迁移 230 个公开工具，保持原名称、schema 和目录顺序。将唯一私有统计桥接改为 QGIS 自身 C++ 统计 API；其他工具继续使用 QGIS C++/Processing 实现。
- 默认只读。写操作需要用户把权限级别改为可写，高风险操作由 DSH 原生审批与 QGIS 侧权限共同约束。

### 公共开发技能

- 保留插件结构、QGIS 4.0–4.4 兼容、UI 入口、Processing 参数、测试、安装和打包指南。
- 不包含商业授权、加密或混淆工作流，不包含原项目内部审计与路径。
- 技能只指导公开 QGIS 插件开发，不生成或恢复私有功能。

## 安装与升级

1. 用户安装 DSH bundle，bundle 自动添加新 preset 和 `QGISMCP` 注册。
2. 用户安装 QGIS 插件 ZIP 并启用 `QGISMCP`，或让安装检测脚本复制到明确的 QGIS4 profile。
3. 启动 QGIS，确认健康端点可用；在 DSH 新建“QGIS 堪舆”模式会话。
4. 调用 `mcp__QGISMCP__load_tools` 加载所需工具，随后执行 QGIS 操作。
5. Git 安装使用预构建 JavaScript/声明式 YAML，避免安装时脚本和额外构建授权；同时发布 tarball。

## 验证

- 静态：JSON/YAML、Python compileall、TypeScript/JavaScript 语法、schema、工具数量/顺序、技能链接与包内容。
- 单元：MCP 初始化、tools/list、tools/call、错误、图片、服务生命周期、权限、私有依赖扫描。
- 真实 QGIS：4.0.3 与 4.4.0 的插件加载/卸载、工具目录、图层/工程、Processing、画布、布局、图片和 HTTP JSON-RPC。
- DSH：以实际 npm 包执行 `--dump-config`，安装到隔离的 desktop 兼容 profile，确认 preset 与 `QGISMCP` 出现；真实桌面端可启动时再做 UI 验证。
- 发布：ZIP/tarball 安装后复测、全仓敏感信息/二进制/私有路径扫描、第三方许可检查。
- GitHub：公开仓库、release、topics（含 `dsh-plugin`）、社区索引和可用的社区目录提交。

## 实施决策

- 仓库 slug 使用连字符，展示名称保留空格。
- 默认端口固定为 `18765`，用户可在 QGIS 设置和 DSH profile patch 中同步修改。
- 默认只读，不自动打开完全控制或任意代码执行权限。
- 社区发布优先采用官方认可的 `dsh-plugin` topic、GitHub Release 和可提交索引；第三方目录必须验证其实际提交渠道。
