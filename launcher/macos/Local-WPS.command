#!/bin/bash
# No package manager or additional runtime on target macOS.
set -eu
ROOT="$(cd "$(dirname "$0")" && pwd)"
ENGINE="$ROOT/engine/ONLYOFFICE.app/Contents/MacOS/ONLYOFFICE"
if [ ! -x "$ENGINE" ]; then
  /usr/bin/osascript -e 'display alert "未找到 ONLYOFFICE 内核" message "请将官方 ONLYOFFICE.app 复制到 engine 文件夹。"'
  exit 1
fi
choice=$(/usr/bin/osascript -e 'choose from list {"新建文档", "新建表格", "打开本地文件"} with title "Local-WPS" with prompt "本地办公"') || exit 0
case "$choice" in
  "新建文档") arg="--new:word";;
  "新建表格") arg="--new:cell";;
  "打开本地文件")
    file=$(/usr/bin/osascript -e 'POSIX path of (choose file with prompt "选择文档或表格")') || exit 0
    case "$(/usr/bin/printf '%s' "${file##*.}" | /usr/bin/tr '[:upper:]' '[:lower:]')" in
      docx|doc|wps|rtf|txt|odt|xlsx|xls|et|csv|ods) arg="--edit=$file";;
      *) /usr/bin/osascript -e 'display alert "请选择文档或表格"'; exit 1;;
    esac;;
  *) exit 0;;
esac
cd "$(dirname "$ENGINE")"
nohup "$ENGINE" "$arg" >/dev/null 2>&1 </dev/null &
