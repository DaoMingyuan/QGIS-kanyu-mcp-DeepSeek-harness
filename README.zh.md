# QGIS kanyu mcp DeepSeek harness

面向 DeepSeek Harness 的开源 QGIS 对话模式与 QGIS 4.x 配套插件。

[English](README.md) · [安装](docs/installation.md) · [使用](docs/usage.md) · [架构](docs/architecture.md) · [安全](docs/security.md)

## 组成

- **QGIS 堪舆** DeepSeek Harness 桌面端与 Web 对话模式。
- **QGISMCP** 本机 MCP 服务，安装 bundle 时自动注册，提供 230 个公开 QGIS 工具。
- **qgis-plugin-builder** 公共 QGIS 插件开发、测试与打包技能。

服务仅监听 `127.0.0.1:18765`，默认只读。使用 QGIS 工具前，需要启动 QGIS 并启用配套插件。

## 快速开始

1. 在 QGIS 中安装 `QGISMCP-0.1.0.zip` 并启用 `QGISMCP`。
2. 在 DeepSeek Harness Desktop 打开 **插件 → 添加插件**，输入本仓库地址或本地目录，安装并启用。
3. 新建会话，选择 **QGIS 堪舆**。
4. 通过 `mcp__QGISMCP__load_tools` 和 `get_project_info` 读取当前工程。

Web / CLI：

```bash
dsh plugin --profile web add github:DaoMingyuan/QGIS-kanyu-mcp-DeepSeek-harness
```

`desktop` profile 由 Electron 独占管理，不能使用 `dsh plugin --profile desktop add`；请通过 Desktop 插件管理器安装。

## 已验证环境

| 运行时 | 验证 |
|---|---|
| DeepSeek Harness Desktop 0.3.0-rc.5 | 真实插件安装、组件启用、QGIS 堪舆模式和真实 QGIS 工具结果 |
| DeepSeek Harness 0.3.0-rc.4 | 隔离 Web profile 安装与 `--dump-config` |
| DeepSeek Harness 0.4.0-alpha.1 | 隔离 Web profile 安装、认证启动和 QGISMCP 发现 |
| QGIS 4.0.3 | 插件生命周期、只读 65/完全控制 230 工具、HTTP 与公开 Processing |
| QGIS 4.4.0 | 同样集成测试及真实 Desktop 对话 |

测试入口见[架构文档](docs/architecture.md)。发布物包含 DSH tarball、QGISMCP ZIP 和 SHA-256 校验文件。

## 许可证

MIT，第三方声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
