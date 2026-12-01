# 2026-12-01 — V0.1
- PR #1 已合并；开发者 QA 三平台通过。
- Windows x86/x64 原版 ZIP 下载、哈希、解压、PE 架构和启动探针通过：[46611837051](https://github.com/itsonglei/Local-WPS/actions/runs/46611837051)。
- 四架构初版启动器和含真实内核的候选目录组装成功：[46612234986](https://github.com/itsonglei/Local-WPS/actions/runs/46612234986)。
- Windows x86/x64 实际界面编辑 DOCX/XLSX 并保存，独立检查通过：[46612705396](https://github.com/itsonglei/Local-WPS/actions/runs/46612705396)。证据：x64 artifact 15469147696，x86 artifact 15467843134。
- Windows 自带工具准备脚本运行成功；后置检查因缺少 upstream.json 失败，补充元数据后重新测试。macOS Intel 自带工具准备通过：[46613095229](https://github.com/itsonglei/Local-WPS/actions/runs/46613095229)。
- 尚未完成：Win7/10/11 实机断网、干净系统、依赖排查、macOS UI 编辑、旧格式保存、完整 WPS 功能、签名/公证、上游对应源码和重分发许可审核。公开产物仅启动器，原版内核直接从上游获得，不能称已验收的一体包。
