## Local-WPS v0.1.0 Alpha 1

文档和表格双模块启动器，基于官方 ONLYOFFICE Desktop Editors v10.0.0。**预发行候选版，非完整 WPS 替代品。**

### 下载与使用

| 平台 | Release 资产 | 官方内核 |
| --- | --- | --- |
| Windows x64 | Local-WPS-win-x64.zip | [官方 ZIP](https://github.com/ONLYOFFICE/DesktopEditors/releases/download/v10.0.0/DesktopEditors_x64.zip) |
| Windows x86 | Local-WPS-win-x86.zip | [官方 ZIP](https://github.com/ONLYOFFICE/DesktopEditors/releases/download/v10.0.0/DesktopEditors_x86.zip) |
| macOS Intel | Local-WPS-mac-intel.zip | [官方 DMG](https://github.com/ONLYOFFICE/DesktopEditors/releases/download/v10.0.0/ONLYOFFICE-x86_64.dmg) |
| macOS ARM | Local-WPS-mac-arm.zip | [官方 DMG](https://github.com/ONLYOFFICE/DesktopEditors/releases/download/v10.0.0/ONLYOFFICE-arm.dmg) |

ZIP 只包含启动器和准备脚本；上游引擎须直接从官方获取。Windows 将官方 ZIP 解压至 engine/，macOS 将官方 ONLYOFFICE.app 复制至 engine/；或使用相应准备脚本。完整目录复制到目标电脑。参见 [使用说明](https://github.com/itsonglei/Local-WPS/blob/main/docs/PORTABLE.md)。

### 证据与限制

- Windows x86/x64 准备及真实 DOCX/XLSX 编辑回归、macOS Intel 准备均已通过：[CI](https://github.com/itsonglei/Local-WPS/actions/runs/46613308648)；对应源提交 b501b27590ad0bdde22b94519f732d34f3bdc51e。
- macOS ARM 初版组装通过；最新版脚本与 Intel 相同，按 uname 选引擎，ARM 新版尚待复测。
- 尚未验证 Windows 7/10/11 实机、完全断网、macOS UI 编辑、旧格式原格式保存或全量 WPS 功能。未签名、公证。
- SHA256SUMS.txt 用于核对发布启动器压缩包。官方内核校验见仓库 engine/upstream.lock.json。
- 暂不重新分发上游内核，等待对应源码及许可证审核。
