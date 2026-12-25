# QGIS kanyu mcp DeepSeek harness Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 交付可选择“QGIS 堪舆”新对话模式、自动注册 `QGISMCP`、公开 QGIS 工具服务和 QGIS 插件开发技能的独立开源插件仓库。

**Architecture:** DSH bundle 声明 Agent preset 与 `dsh-mcp-client`，QGIS 4.x companion 在回环地址提供 MCP。230 个工具从白名单源码迁移并保持公开名称；DSH 负责会话/审批，QGIS 负责执行。公共 `qgis-plugin-builder` 技能只包含开源开发与发布知识。

**Tech Stack:** TypeScript 配置生态中的声明式 YAML/JSON、Node.js 22+、Python 3.11+、PyQGIS/QGIS 4.x、Qt6、unittest、DSH 0.3/0.4 公共 API。

**Spec:** `docs/superpowers/specs/2026-12-25-qgis-kanyu-dsh-design.md`

## Global Constraints

- DSH npm `latest=0.3.0-rc.4`，官方 `alpha=0.4.0-alpha.1`；实测后确定 engines，禁止仅凭文档声明兼容。
- GitHub slug 为 `QGIS-kanyu-mcp-DeepSeek-harness`；MCP namespace 必须为 `QGISMCP`。
- QGIS 最低 4.0.3、当前基线 4.4.0，实际打印 `Qgis.QGIS_VERSION` 和退出码。
- 默认 `127.0.0.1:18765/mcp`、只读权限、按需加载工具；DSH 在 QGIS 离线时仍可启动。
- 仅复制白名单公开实现；原仓库已有脏工作区，禁止修改、暂存或提交原仓库。
- 不发布 VIP/授权/许可证/加密/混淆/私有原生桥接及二进制、用户数据、密钥、日志和本机私有路径。
- Python 只做 QGIS API 编排；统计私有桥接替换为 QGIS C++ 统计 API，不写 Python 数值核心回退。
- Git 安装无需 prepare/build 脚本；发布 tarball 与 QGIS ZIP 都是预构建产物。

## Review Focus

- QGIS 未启动或端口占用：DSH 可启动，QGIS 端明确报错并可恢复；Task 2、5 覆盖。
- HTTP 工作线程访问 GUI：所有工具执行必须回到 QGIS 主线程；Task 2 覆盖真实跨线程调用。
- Processing 商业算法被间接调用：公开 provider 策略必须过滤列表、帮助和执行；Task 3 覆盖。
- 230 个工具过大导致上下文浪费：客户端按需加载且仍能加载任意公开工具；Task 4、5 覆盖。
- 私有源码经测试、技能、文档或 Git 历史泄露：白名单复制和最终全仓/ZIP/提交历史扫描；Task 6、7 覆盖。

---

### Task 1: 独立仓库骨架与公开源码白名单迁移

**Files:**
- Create: `.gitignore`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `README.md`, `README.zh.md`
- Create: `qgis_plugin/QGISMCP/{metadata.txt,__init__.py,qgis_mcp.py}`
- Create: `qgis_plugin/QGISMCP/qgis_mcp/**`（白名单 Python 模块）
- Test: `tests/test_source_boundary.py`, `tests/test_tool_schemas.py`

**Interfaces:**
- Consumes: 原仓库 `features/ai_code/{tools,mcp_server.py,approval.py,permissions.py,gis_knowledge.py,python_toolbox.py,qgis_api_reference.py}` 与 `ui/harness_code_language.py`。
- Produces: `qgis_mcp.tools.ToolRegistry(iface, permission_level)`、`qgis_mcp.mcp_server.MCPServer(registry, port=0)`；保持 230 个工具名。

- [ ] **Step 1: 写公开边界与 schema 失败测试**
  - 断言仓库不存在原私有目录、二进制、密钥文件和私有绝对路径；工具数为 230，名称唯一，`_TOOL_ORDER` 与注册集合一致，required 均在 properties 中。
- [ ] **Step 2: 运行测试并确认失败**
  - `python -m unittest tests.test_source_boundary tests.test_tool_schemas`，预期插件模块尚不存在。
- [ ] **Step 3: 初始化独立 Git 仓库并复制白名单**
  - 使用新目录和全新 `git init`，不复制 `.git`、内部文档或私有模块。Python import 改为插件内相对 import；复制公开 QGIS API/Processing 实现。
- [ ] **Step 4: 实现 QGIS 插件入口**
  - `classFactory(iface)` 返回主插件；`initGui()` 读取设置、创建动作并按需启动；`unload()` 停止服务和移除动作。
- [ ] **Step 5: 运行边界/schema 测试**
  - 预期全部 PASS；统计原始工具数保持 230。
- [ ] **Step 6: 提交**
  - `git add ... && git commit -m "feat: import public QGIS MCP tool runtime"`

### Task 2: MCP 协议、QGIS 主线程与生命周期

**Files:**
- Create: `qgis_plugin/QGISMCP/qgis_mcp/main_thread.py`, `qgis_plugin/QGISMCP/qgis_mcp/settings.py`
- Modify: `qgis_plugin/QGISMCP/qgis_mcp/mcp_server.py`, `qgis_plugin/QGISMCP/qgis_mcp.py`
- Test: `tests/test_mcp_server.py`, `tests/test_main_thread.py`, `tests/qgis_mcp_integration.py`

**Interfaces:**
- Produces: `MainThreadToolExecutor.call(name, arguments) -> dict`；`MCPServer(..., tool_executor=None)`；`QgisMcpPlugin.start_server()/stop_server()/show_settings()`。

- [ ] **Step 1: 写协议与线程失败测试**
  - 覆盖 initialize、notifications/initialized、ping、tools/list、tools/call、错误 JSON、4 MiB 上限、Host/Content-Type、stop 幂等；跨工作线程调用在主线程执行且异常可返回。
- [ ] **Step 2: 运行测试确认失败**
- [ ] **Step 3: 实现有界协议与主线程执行**
  - HTTP 只绑定回环；拒绝非本机 Host 和非 JSON POST；通过 Qt queued invocation 执行工具，主线程内直接执行，避免 `BlockingQueuedConnection` 自死锁。
- [ ] **Step 4: 实现端口、只读/可写/完全控制设置与状态动作**
  - `QGISMCP/{enabled,port,permission_level}` 使用 `QgsSettings`；默认 enabled=true、port=18765、permission=1。端口冲突显示真实错误，不悄悄换端口。
- [ ] **Step 5: 运行单元与 QGIS 4.0.3/4.4.0 集成测试**
  - `python -m unittest tests.test_mcp_server tests.test_main_thread`
  - 两个 `python-qgis.bat -u tests/qgis_mcp_integration.py`，断言插件加载→HTTP 调用→卸载→重载及实际版本。
- [ ] **Step 6: 提交**
  - `git commit -m "feat: add safe QGISMCP service lifecycle"`

### Task 3: 公开 Processing 边界与私有统计替换

**Files:**
- Create: `qgis_plugin/QGISMCP/qgis_mcp/public_processing.py`
- Modify: `qgis_plugin/QGISMCP/qgis_mcp/tools/{processing.py,attributes.py}`
- Test: `tests/test_public_processing.py`, `tests/qgis_processing_integration.py`

**Interfaces:**
- Produces: `is_public_algorithm(algorithm_id, algorithm=None) -> bool`、`require_public_algorithm(algorithm_id, algorithm=None)`；仅允许 QGIS 公开内置 provider，过滤列表/帮助/运行/批处理。

- [ ] **Step 1: 写商业 provider 与统计失败测试**
  - 模拟私有 provider 被列表、帮助、执行统一拒绝；公开 `native:buffer` 可用。批量统计断言使用 `QgsStatisticalSummary`，无 `core_bridge` import。
- [ ] **Step 2: 运行测试确认失败**
- [ ] **Step 3: 实现 provider 过滤和 QGIS C++ 统计适配**
  - `native/gdal/qgis/grass/script/model/project` 按实测注册表确定精确公开集合；不读取或复制任何商业算法清单。
- [ ] **Step 4: 运行单元与双 QGIS 集成测试**
  - 实际调用公开算法帮助和一个小型公开算法；断言私有依赖扫描为零。
- [ ] **Step 5: 提交**
  - `git commit -m "feat: restrict processing to public QGIS providers"`

### Task 4: DSH 新对话模式与自动 QGISMCP 注册

**Files:**
- Create: `package.json`, `cordis.patch.yml`, `src/persona.js`, `src/qgis-context.js`, `scripts/check-config.mjs`
- Test: `tests/dsh-config.test.mjs`, `tests/fixtures/*.yml`

**Interfaces:**
- Produces: `dsh.bundle.patch=./cordis.patch.yml`；preset `id=qgis-kanyu`、`name=QGIS 堪舆`；MCP `serverName=QGISMCP`、Streamable HTTP、`toolLoading=on-demand`。

- [ ] **Step 1: 写 bundle 失败测试**
  - 解析 manifest/YAML，断言两类注册、合法 namespace、回环 URL、有界超时、自动重连和公开 skill 目录；禁止 install/prepare 脚本。
- [ ] **Step 2: 运行测试确认失败**
- [ ] **Step 3: 实现 preset 与 MCP patch**
  - 以官方 `standard.patch.yml` 的公共插件组合为基线，加入 GIS persona、公开 API 先读后写规则和 QGIS 主线程规则；`QGISMCP` 配置 failOnStartupError=false、startupTimeoutMs=5000、toolCallTimeoutMs=120000、toolLoading=on-demand。
- [ ] **Step 4: 运行配置测试与真实 DSH 版本检查**
  - `node --test tests/dsh-config.test.mjs`
  - 在隔离 DSH_HOME 中对 npm latest 与 alpha 执行 `--dump-config`，确认 preset 与 `QGISMCP` 行出现且 engines 被接受；记录实际版本。
- [ ] **Step 5: 提交**
  - `git commit -m "feat: add QGIS conversation mode and QGISMCP registration"`

### Task 5: DSH ↔ QGIS 端到端连接与安装器

**Files:**
- Create: `scripts/install-qgis-plugin.py`, `scripts/install.mjs`, `scripts/detect-dsh.mjs`, `scripts/package-release.mjs`
- Test: `tests/dsh_qgis_e2e.mjs`, `tests/test_install.py`

**Interfaces:**
- Consumes: Task 2 HTTP 服务和 Task 4 bundle。
- Produces: 幂等 QGIS 插件安装、隔离 DSH profile 安装、健康检查与 `mcp__QGISMCP__load_tools` 验证。

- [ ] **Step 1: 写安装与端到端失败测试**
  - 使用临时 QGIS4 profile 与 DSH_HOME；重复安装不重复 patch；无 QGIS 时 DSH 启动不失败；启动 QGIS 后工具加载成功。
- [ ] **Step 2: 运行测试确认失败**
- [ ] **Step 3: 实现无特权安装与健康检查**
  - 显式 `--profile`/`--qgis-root`，QGIS4 路径与 QGIS3 分离；安装器只复制公开 ZIP 内容和执行本机 DSH CLI，不下载或上传用户数据。
- [ ] **Step 4: 运行真实端到端**
  - 在 QGIS 4.0.3/4.4.0 中启动服务，经 DSH MCP client 完成 initialize、tools/list、`load_tools` 和只读 `get_project_info`；桌面端可用时验证新模式选择。
- [ ] **Step 5: 提交**
  - `git commit -m "feat: add integrated QGIS and DSH installation"`

### Task 6: qgis-plugin-builder 公共技能与用户文档

**Files:**
- Create: `skills/qgis-plugin-builder/SKILL.md`, `skills/qgis-plugin-builder/references/**`
- Create: `docs/{installation.md,usage.md,architecture.md,security.md}`, `marketplace/index.json`, `assets/icon.svg`
- Test: `tests/test_skill_and_docs.py`

**Interfaces:**
- Produces: preset 可加载的 `qgis-plugin-builder` skill；公开安装、模式选择、权限、排障和插件开发指南。

- [ ] **Step 1: 写技能/文档失败测试**
  - frontmatter 合法；所有相对链接存在；无私有保护流程、内部路径、用户历史、密钥、VIP 算法和原仓库内部审计；中英文安装命令包含 `QGISMCP`。
- [ ] **Step 2: 运行测试确认失败**
- [ ] **Step 3: 迁移公开技能内容并编写文档**
  - 保留插件结构、QGIS 4.0–4.4、UI、Processing、测试、安装、打包与公开 API；技能内明确公开 API 边界，不复制商业保护内容。
- [ ] **Step 4: 运行技能加载和文档测试**
  - DSH 实际发现并加载技能；链接、图标和 marketplace schema 验证通过。
- [ ] **Step 5: 提交**
  - `git commit -m "docs: add public QGIS plugin builder skill and guides"`

### Task 7: 发布、审计与社区提交

**Files:**
- Create: `CHANGELOG.md`, `.github/workflows/ci.yml`, `.github/ISSUE_TEMPLATE/*.yml`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`
- Create: `releases/`（Git 忽略的产物，不提交二进制）
- Test: `tests/test_release.py`, `scripts/audit_release.py`

**Interfaces:**
- Produces: 版本化 DSH tarball、QGISMCP ZIP、SHA-256、发布审计、GitHub topics 和社区索引。

- [ ] **Step 1: 写发布失败测试**
  - ZIP 根唯一为 `QGISMCP/`，不含 tests/scripts/docs/superpowers、`.git`、缓存、二进制、私有路径；tarball 包含运行所需文件；工作区与 ZIP 工具 schema 一致。
- [ ] **Step 2: 完整验证与构建**
  - Python/Node 全部测试、双 QGIS 版本、DSH latest/alpha dump-config 和真实 MCP e2e 必须通过；再运行 pack。
- [ ] **Step 3: 扫描整个发布历史**
  - 对跟踪文件和 Git diff 执行秘密、私有模块、二进制及本机路径扫描；发现泄露则停止发布，不用忽略规则掩盖。
- [ ] **Step 4: 创建公开 GitHub 仓库并发布**
  - 使用可用认证方式创建 `DaoMingyuan/QGIS-kanyu-mcp-DeepSeek-harness`，push 新历史，添加 `dsh-plugin,qgis,deepseek-harness,mcp,gis` topics，创建 release 并上传审计后的产物。
- [ ] **Step 5: 提交插件社区**
  - 发布 marketplace/index.json；按验证后的社区渠道提交目录/讨论。验证公开 GitHub 安装与 release 资产下载，记录 URL 和 commit。
- [ ] **Step 6: 最终复核**
  - 对照目标逐项检查新模式、自动 QGISMCP、技能融合、公开边界、GitHub 与社区可见性；无真实证据不标记完成。
