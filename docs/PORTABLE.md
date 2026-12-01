# Local-WPS 免安装候选版
Local-WPS 双模块启动器复用未修改的 ONLYOFFICE Desktop Editors 10.0.0，不是已完成的 WPS 替代品。
## 准备（一次）
获取对应 launcher ZIP，解压。
Windows：下载官方 x86/x64 ZIP，将全部内容解压到启动器旁的 engine/，确保 engine/DesktopEditors.exe 存在。也可在允许执行脚本的 Windows 10/11 准备机运行 Prepare-Engine.ps1（可传入本地 -Archive），自动校验、组装。
macOS：下载对应官方 Intel/Apple Silicon DMG，挂载并复制 ONLYOFFICE.app 至 engine/。或运行 Prepare-Engine.command 自动校验组装（按准备机架构选择）。遵守 Gatekeeper；本项目未签名或公证。
开发机器可使用 tools/assemble_portable.py 生成同样自包含目录。
## 使用
整个目录复制至离线电脑或 U 盘。Windows 双击 Local-WPS.exe；Mac 双击 Local-WPS.command。无需 Python/Node/Docker 等开发环境。启动器含文档、表格和打开本地文件。原版内核可能仍显示 PPT/PDF/联网入口。软件配置仍可能写入系统用户目录，不是无痕便携版。
## 发行与验收
公开 CI 只分发启动器，官方内核由使用者直接取得，待对应源码与授权审核后再发布一体包。Win7 真机、纯净系统、离线真实编辑、旧格式保真及完整功能对标须另外验收。
上游：https://github.com/ONLYOFFICE/DesktopEditors/releases/tag/v10.0.0
