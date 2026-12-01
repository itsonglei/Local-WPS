# 内核基线
v10.0.0 官方发布资产已记录名称、地址、SHA-256、大小。Windows x86/x64 提供 ZIP，但不代表已证明免安装或 Win7 兼容。macOS 提供 Intel/ARM DMG。
开发端运行 python tools/fetch_engine.py DesktopEditors_x64.zip，获得校验后的原版二进制（非 Local-WPS 产品）。下载仅发生在开发/准备阶段，最终用户不需要 Python 或联网。
上游源码构建说明：https://github.com/ONLYOFFICE/build_tools 。当前官方自动构建说明针对 Linux，Windows/macOS 构建不能据此假定可用。完整组件源码版本尚未固定。
如 Win7 无法启动，评估较旧上游发行版，单独记录安全风险，不取消验证门槛。
