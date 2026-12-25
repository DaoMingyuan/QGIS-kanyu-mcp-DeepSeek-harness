# 安全与公开边界 / Security and disclosure

## 本机服务

- QGISMCP 只绑定 `127.0.0.1`，拒绝其他 Host 和非 JSON POST。
- 默认只读。不要把端口映射到局域网或公网，也不要把本地服务作为远程共享接口。
- 修改端口时同步更新 DSH 配置。固定端口冲突会明确报错，`0` 仅用于自动分配。
- 服务健康历史只保留近期 RPC 方法名，不记录参数、文件正文或密钥。

## 用户数据与权限

- 使用独立测试 QGIS4 profile 和 DSH_HOME，避免把真实工程、账号配置或会话历史带进测试产物。
- 默认只读；写操作需要用户明确授权。任意代码、PyQGIS 和系统命令只应在“完全控制”下运行，并保留逐项审批。
- 文件、数据库 URI、PostGIS 连接和下载内容可能包含凭据。不要把它们写入 prompt、日志、测试夹具、会话导出或 Git。
- MCP 图片只在需要时内联，并受数量和字节上限约束。避免长期保留大段 base64。

## 公开仓库边界

本仓库不包含商业授权、许可证、加密或混淆实现，不包含商业算法清单、私有原生桥接、原生二进制、用户历史数据库或私有配置。

Processing 仅允许公开 QGIS provider：`3d/gdal/grass/model/native/pdal/project/qgis/script`。列表、帮助、运行、批处理和参数校验统一执行过滤，防止通过开源桥接调用其他商业算法。

`qgis-plugin-builder` 仅含公开开发、测试、安装与打包知识，不含原生保护和授权工作流。

## 供应链与发布

- DSH 安装不要求 `install`、`prepare` 或 `postinstall` 脚本。
- Git 安装会执行仓库中的插件代码。安装前检查源码、固定 release commit，并核对 SHA-256。
- GitHub Release 同时提供 DSH tarball、QGISMCP ZIP 和 `SHA256SUMS.txt`。
- 发布前执行完整测试、ZIP 结构检查、私有模块/密钥/本机路径扫描。发现敏感内容时停止发布。

安全问题请通过仓库 [Security Policy](../SECURITY.md) 报告的渠道反馈，不要附带真实工程、API Key 或用户数据。
