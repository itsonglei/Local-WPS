# SPEC-001：离线内核验收
状态：待实际内核验证。
1. 干净目标系统断网，无预装 Office，解压或安装后启动。
2. 打开 writer.docx，在正文追加“离线编辑已保存”，另存 writer-edited.docx；原正文、表格、粗体保留。
3. 打开 spreadsheet.xlsx，B2 从 10 改为 12，B3 保留 20，B4 保留 SUM(B2:B3)，缓存值 32，另存 spreadsheet-edited.xlsx。
4. 重开并用独立 WPS/Office 验证；截图检查版式。
5. 记录 OS、架构、内核版本、运行库、离线证据及结果。
自动检查仅覆盖小范围 OOXML 语义，不验证完整排版、旧格式、宏、真实离线或应用 UI。
