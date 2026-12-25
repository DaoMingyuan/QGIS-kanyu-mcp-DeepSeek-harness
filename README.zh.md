# QGIS kanyu mcp DeepSeek harness

面向 DeepSeek Harness 的开源 QGIS 对话模式与 QGIS 4.x 配套插件。

[English](README.md)

## 组成

- **QGIS 堪舆** DeepSeek Harness 桌面端与 Web 对话模式。
- **QGISMCP** 本机 MCP 服务，提供 230 个公开 QGIS 工具。
- **qgis-plugin-builder** 公共 QGIS 插件开发、测试与打包技能。

服务仅监听 `127.0.0.1:18765`，默认只读。使用 QGIS 工具前，需要启动 QGIS 并启用配套插件。

## 验证范围

实现正在针对 QGIS 4.0.3、4.4.0，以及 DeepSeek Harness npm latest 与 alpha 版本进行验证。安装和发布说明随验证后的首个版本提供。

## 许可证

MIT，第三方声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
