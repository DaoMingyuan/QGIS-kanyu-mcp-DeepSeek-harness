# 安装与升级 / Installation and upgrade

## 兼容范围

- DeepSeek Harness Desktop `0.3.0-rc.5`（本机实测）与 npm `0.3.0-rc.4`、`0.4.0-alpha.1`（隔离 profile 实测）。
- QGIS `4.0.3`（最低验证版本）和 `4.4.0`（当前基线），Qt6。
- DSH 运行时要求 Node `^24.22.3` 或 `>=26.13.1`。QGIS 插件不需要单独安装 Python 依赖。

## 1. 安装 QGISMCP 服务插件

### 使用 ZIP

1. 下载 `QGISMCP-0.1.0.zip`。
2. 在 QGIS 中打开 **插件 → 管理并安装插件 → 从 ZIP 安装**，选择该文件。
3. 启用 `QGISMCP`，打开 **插件 → QGISMCP → QGISMCP 设置…**。
4. 保持默认地址 `127.0.0.1:18765` 和“只读”权限，确认服务已启动。

健康检查：浏览器或命令行访问 `http://127.0.0.1:18765/health`，应返回 `"service": "QGISMCP"`。默认只读模式显示 65 个工具；只有用户明确改为“完全控制”时才显示全部 230 个工具。

### 使用源码安装器

```bash
python scripts/install-qgis-plugin.py --qgis-root "C:\Program Files\QGIS 4.4.0" --profile default
```

安装器复制 `qgis_plugin/QGISMCP/` 到当前用户的 QGIS4 profile。重复执行是幂等的。可用 `--qgis4-home` 指定独立的 QGIS4 设置目录，避免影响现有 profile。不会安装到 QGIS3 路径。

## 2. 安装 DeepSeek Harness 插件

### Desktop（推荐）

1. 打开 DeepSeek Harness Desktop **插件 → 添加插件**。
2. 输入 `https://github.com/DaoMingyuan/QGIS-kanyu-mcp-DeepSeek-harness` 或本地仓库目录。
3. 点击 **安装 → 立即启用**。详情页应显示 **Agent 预设定义** 和 **MCP 客户端** 两个组件。
4. 新建会话，在模式菜单选择 **QGIS 堪舆**。

安装过程自动完成两项注册：

- `qgis-kanyu` Agent preset；
- `QGISMCP` Streamable HTTP 服务，地址 `http://127.0.0.1:18765/mcp`。

`desktop` profile 由 Electron 独占管理，因此 `dsh plugin --profile desktop add ...` 不受支持。请在 Desktop 界面完成安装。模式未出现时，先重新启用插件；如果 roster 报告 `broken`，查看缺失组件并升级或降级到上述兼容版本。

### Web / CLI

```bash
dsh plugin --profile web add github:DaoMingyuan/QGIS-kanyu-mcp-DeepSeek-harness
dsh --profile web --dump-config
```

没有全局 `dsh` 时，可在仓库目录运行：

```bash
node scripts/install.mjs --profile web
```

该命令使用本机检测到的 DSH 或 npm，不执行安装时构建脚本，也不上传工作区文件。

## 3. 启动对话

先启动 QGIS 并启用 QGISMCP，再进入 DSH 的 **QGIS 堪舆** 模式。示例：

```text
请先用 mcp__QGISMCP__load_tools 加载 get_project_info，然后读取当前工程。不要修改任何内容。
```

按任务加载所需工具，避免一次把 230 个 schema 放入上下文。写操作需要同时在 QGISMCP 设置中提高权限，并通过 DSH 的审批。

## 修改端口与升级

- 在 QGISMCP 设置中修改端口并保存，然后同步修改 DSH profile patch 中 `mcp-qgis-kanyu` 的 `url`。`0` 表示由 QGIS 自动分配端口，使用时需同步实际端口。
- 升级前卸载旧 bundle，再安装新版，并重新启用 QGISMCP。检查 README 的版本兼容说明和发布审计。
- QGIS 未启动时 DSH 仍可启动。客户端会按退避策略重连；连续失败达到预算后，启动 QGISMCP 并重新加载 profile 或重启 DSH。
