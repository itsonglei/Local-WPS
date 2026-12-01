# Local-WPS
本地优先的文档、表格工具。目标：Windows 7 SP1（x86/x64）、Windows 10/11、macOS Intel/Apple Silicon；目标机器无需安装开发环境。
## V0.1 免安装候选
基于 ONLYOFFICE Desktop Editors v10.0.0 官方原版内核，新开发双模块启动器。官方内核通过锁定的 SHA-256 获取。
- [候选包构建](https://github.com/itsonglei/Local-WPS/actions/workflows/portable.yml)
- [使用及准备说明](docs/PORTABLE.md)
- [锁定官方内核下载地址](engine/upstream.lock.json)
- [真实内核探针](https://github.com/itsonglei/Local-WPS/actions/runs/46611837051)：Windows Server 2025 上 x86/x64 进程启动通过。
- [四平台初次候选组装](https://github.com/itsonglei/Local-WPS/actions/runs/46612234986)：四平台通过目录组装与启动器构建；不代表 UI 验收。
## 重要限制
目前不是正式版或完整 WPS 替代品。公开产物为启动器，用户从官方直接获取引擎或在联网准备机一次性组装，之后可复制整个目录到离线目标机。尚未通过 Windows 7 纯净实机、断网文档编辑、原格式往返、签名公证及完整功能对标验收。上游重分发须审核对应源码与许可证。
工程约束见 AGENTS.md，验收见 specs/SPEC-001.md。
