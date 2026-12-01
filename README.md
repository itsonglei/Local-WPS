<div align="center">

# Local-WPS

**本地优先 · 离线办公 · 无需额外开发环境**

文档与表格，始终保存在自己的电脑上。

[![Version](https://img.shields.io/badge/version-v0.1.0--alpha.1-blue)](https://github.com/itsonglei/Local-WPS/releases)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS-334155)](#下载)
[![QA](https://img.shields.io/badge/QA-Windows%20round--trip%20passed-16a34a)](https://github.com/itsonglei/Local-WPS/actions/runs/46613308648)

[下载候选版](https://github.com/itsonglei/Local-WPS/releases) · [使用说明](docs/PORTABLE.md) · [开发路线](docs/ROADMAP.md) · [测试证据](docs/STATUS.md)

</div>

---

## 项目简介

Local-WPS 是一款面向个人本地办公的开源研发项目。以 WPS 文字、表格的本地能力为长期对标目标，复用 ONLYOFFICE Desktop Editors 的 Web 编辑界面与原生 Office 内核，提供独立的文档、表格入口。

| 文档 Writer | 表格 Spreadsheet |
| :--- | :--- |
| 新建文档、打开本地文件 | 新建工作簿、打开本地文件 |
| 复用真实文档编辑与排版能力 | 复用真实公式计算与编辑能力 |
| DOCX 基础编辑保存已验收 | XLSX 基础公式与保存已验收 |

> [!IMPORTANT]
> **当前为 v0.1.0-alpha.1 免安装候选版。** 不是 WPS 官方产品，也不是完整 WPS 替代品。Windows 7、10、11 及 macOS 实机完全离线、旧格式原格式保存、全量功能对标仍待验收。

## 下载

在 [GitHub Releases](https://github.com/itsonglei/Local-WPS/releases) 获取对应启动器。内核从官方发布页直接下载，版本固定为 v10.0.0。

| 系统 | 启动器（Release 文件名） | 官方内核 | 状态 |
| :--- | :--- | :--- | :--- |
| Windows 64 位 | `Local-WPS-win-x64.zip` | [ZIP](https://github.com/ONLYOFFICE/DesktopEditors/releases/download/v10.0.0/DesktopEditors_x64.zip) | 托管 Windows 编辑回归通过 |
| Windows 32 位 | `Local-WPS-win-x86.zip` | [ZIP](https://github.com/ONLYOFFICE/DesktopEditors/releases/download/v10.0.0/DesktopEditors_x86.zip) | 托管 Windows 编辑回归通过 |
| macOS Intel | `Local-WPS-mac-intel.zip` | [DMG](https://github.com/ONLYOFFICE/DesktopEditors/releases/download/v10.0.0/ONLYOFFICE-x86_64.dmg) | 准备脚本通过 |
| macOS Apple Silicon | `Local-WPS-mac-arm.zip` | [DMG](https://github.com/ONLYOFFICE/DesktopEditors/releases/download/v10.0.0/ONLYOFFICE-arm.dmg) | 初版组装通过；新版待验证 |

发布的 ZIP 仅含启动器及准备工具，不含上游二进制。Mac 两种架构使用相同脚本，由准备机架构选择内核。完整目录一次准备后，可复制到目标电脑；目标机无需安装 Python、Node.js、Docker 或数据库。

## 快速开始

### Windows

1. 下载并解压对应启动器 ZIP。
2. 下载官方内核 ZIP，将内容完整解压到启动器旁的 `engine/`，确保存在 `engine/DesktopEditors.exe`。也可在允许执行脚本的现代 Windows 准备机运行 `Prepare-Engine.ps1` 自动下载、校验和组装。
3. 双击 `Local-WPS.exe`，选择新建文档、新建表格或打开本地文件。

### macOS

1. 解压对应启动器 ZIP。
2. 挂载官方 DMG，将 `ONLYOFFICE.app` 复制到启动器旁的 `engine/`；也可在支持的现代 macOS 准备机运行 `Prepare-Engine.command`。
3. 运行 `Local-WPS.command`。遵守 macOS Gatekeeper 提示，本项目启动器尚未签名或公证。

详细说明：[PORTABLE.md](docs/PORTABLE.md)。验证值：[upstream.lock.json](engine/upstream.lock.json)。

## 架构

```mermaid
flowchart TD
    A[Local-WPS 启动器] --> B[文档入口]
    A --> C[表格入口]
    B --> D[ONLYOFFICE 原生内核]
    C --> D
    D --> E[本地文件系统]
```

无需远程服务、强制账号或额外数据库。原版内核仍可能提供其他模块与联网入口，完全断网及数据行为须专项验收。

## 验收进度

| 项目 | 进度 |
| :--- | :--- |
| Windows x86 / x64 原版内核启动 | ✅ [通过](https://github.com/itsonglei/Local-WPS/actions/runs/46611837051) |
| 四种架构初版候选目录组装 | ✅ [通过](https://github.com/itsonglei/Local-WPS/actions/runs/46612234986) |
| Windows DOCX / XLSX 实际界面编辑保存 | ✅ [通过](https://github.com/itsonglei/Local-WPS/actions/runs/46613308648) |
| Windows / macOS Intel 系统自带准备工具 | ✅ [通过](https://github.com/itsonglei/Local-WPS/actions/runs/46613308648) |
| macOS ARM 新版准备工具、真实 UI 编辑 | ⏳ 待验证 |
| Win7 / Win10 / Win11 实机完全断网 | ⏳ 待验证 |
| DOC / WPS / XLS / ET 原格式保存 | ⏳ 待验证 |
| 完整 WPS 本地功能与正式一体包 | ⏳ 待完成 |

上述 Windows 自动化运行于 Windows Server 2025 托管环境，不代表 Windows 7、10、11 实机已通过。

## 开发

```text
Local-WPS/
├── launcher/       # Windows 与 macOS 本地入口
├── engine/         # 上游版本与 SHA-256 锁定
├── tools/          # 内核获取、校验与组装
├── tests/          # OOXML 样本及真实编辑回归
├── specs/          # SDD 验收规格
├── docs/           # 使用指南、证据与路线
└── .github/        # 构建与发布流水线
```

开发者测试（非最终用户依赖）：

```bash
python -m unittest discover -s tests -p "test_*.py" -v
python tests/selftest.py
python tests/make_fixtures.py
python tests/check_roundtrip.py fixtures/writer.docx fixtures/spreadsheet.xlsx
```

## 上游与许可

编辑内核：[ONLYOFFICE Desktop Editors](https://github.com/ONLYOFFICE/DesktopEditors)。上游按其许可及第三方组件声明分发。本仓库目前不重新分发其二进制，正式一体包须完成对应源码、许可和品牌审核。本项目自身许可尚待明确，不应将公开仓库等同于已授予任意再分发权。

---

<div align="center">

**Local-WPS · 让本地办公回归本地**

[问题反馈](https://github.com/itsonglei/Local-WPS/issues) · [构建状态](https://github.com/itsonglei/Local-WPS/actions)

</div>
