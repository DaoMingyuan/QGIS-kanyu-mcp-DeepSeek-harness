# 公共 QGIS 插件发布指南

## 发布前检查

1. 更新 `metadata.txt` 的版本、兼容版本、作者、仓库和问题跟踪地址。
2. 确认 `classFactory(iface)`、插件入口、`initGui()` / `unload()` 和公开文档完整。
3. 在最低支持版本与当前 QGIS 版本运行真实运行时测试，记录 `Qgis.QGIS_VERSION` 和退出码。
4. 对新增行为先写失败测试，再验证实现。执行 `compileall`、单元测试、真实 Processing、插件加载/卸载/重载和安装后验证。
5. 扫描凭据、用户文件、私有配置、私有原生实现、二进制和本机私有路径。

## 构建安装 ZIP

安装 ZIP 的唯一根目录是插件文件夹，必须包含 `metadata.txt` 和 `__init__.py`。仅加入运行需要的 Python、公开文档、静态资源和经批准的依赖。

排除：

- `tests/`、`scripts/`、`docs/superpowers/`、`.git/`、`__pycache__/`、`.pyc`、日志、会话数据库和私有配置；
- 原生源码、构建目录、绑定源码、CMake 文件、中间产物和调试符号；
- 任何未经审核的二进制、原生运行库或许可证材料。

## 本仓库的命令

```bash
python -m unittest discover -s tests -p 'test_*.py'
npm test
python scripts/audit_release.py
node scripts/package-release.mjs
```

`package-release.mjs` 同时生成 DSH tarball、QGIS ZIP 和 `SHA256SUMS.txt`。`audit_release.py` 检查当前源码、未跟踪文件、Git 历史和两个发布包的内容。

## 安装验收

- 在隔离 QGIS4 profile 安装 ZIP，检查插件加载、服务启动、工具结果和卸载。
- 验证 ZIP 中的工具文件与发布工作区逐字节一致。
- 验证 SHA-256 与发布物实际字节一致。
- 在目标 DSH 版本执行 profile 安装和 `--dump-config`，确认 Agent preset 与 QGISMCP 行出现且没有 `broken`。
- 保存实际 QGIS/DSH 版本、测试结果和已知限制到 `CHANGELOG.md` 与发布说明。
