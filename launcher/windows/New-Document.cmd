@echo off
setlocal DisableDelayedExpansion
if not exist "%~dp0engine\DesktopEditors.exe" (echo Missing engine & pause & exit /b 1)
pushd "%~dp0engine" || exit /b 1
start "" "%~dp0engine\DesktopEditors.exe" --keeplang:zh-CN --new:word
popd
