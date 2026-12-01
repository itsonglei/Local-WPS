# Local-WPS 免安装候选版本（V0.1）
此版本复用官方原版 ONLYOFFICE Desktop Editors 10.0.0 的编辑器与 Web 界面；Local-WPS 新增本地双模块启动入口，不是已完成的 WPS 替代产品。
## Windows
获取 CI 中对应 x86/x64 的 launcher ZIP，并获取 upstream.lock.json 对应官方 ZIP。将官方 ZIP 完整解压到启动器旁 engine 文件夹，确保 engine/DesktopEditors.exe 存在。双击 Local-WPS.exe。备用 New-Document.cmd / New-Spreadsheet.cmd。
可由开发机使用 tools/assemble_portable.py 一步组装含真实内核的自包含目录（目标机不需要 Python）。
## macOS
分别下载对应官方 Intel / Apple Silicon DMG，挂载并将 ONLYOFFICE.app 复制到 launcher 旁 engine 文件夹；使用 Local-WPS.command。也可用组装工具自动复制。需遵守系统 Gatekeeper；本项目启动脚本尚未签名和公证。
## 限制
无需安装 Local-WPS；但上游运行库、旧系统补丁、原生组件、用户配置写入、断网、文件往返及 Win7 真机尚待验证。不是无痕便携模式。原版编辑器仍可能显示 PPT/PDF/联网入口；仅启动器限制文档表格。旧格式不得视为支持原格式写入。
上游原版保持不变。上游二进制由使用者直接从官方取得；公开 CI 不重新分发内核，待对应源码、授权、第三方声明审核后再发布一体包。
上游：https://github.com/ONLYOFFICE/DesktopEditors/releases/tag/v10.0.0
