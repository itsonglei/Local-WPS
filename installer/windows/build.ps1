param([Parameter(Mandatory=$true)][ValidateSet('x86','x64')][string]$Arch)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Set-Location $root
python tools/make_icon.py
if($LASTEXITCODE){throw 'Icon generation failed'}
$vswhere="$env:ProgramFiles\Microsoft Visual Studio\Installer\vswhere.exe"
$vswhere=Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vs=& $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if(!$vs){throw 'MSVC missing'}
New-Item -ItemType Directory installer-stage -ErrorAction Stop | Out-Null
$batch=@"
@echo off
call "$vs\Common7\Tools\VsDevCmd.bat" -arch=$Arch -host_arch=x64
if errorlevel 1 exit /b 1
rc /nologo /fo installer-stage\icon.res launcher\windows\app.rc
if errorlevel 1 exit /b 1
cl /nologo /std:c++17 /utf-8 /O2 /MT /EHsc launcher\windows\main.cpp installer-stage\icon.res /Fe:installer-stage\Local-WPS.exe /link user32.lib gdi32.lib comdlg32.lib shell32.lib /SUBSYSTEM:WINDOWS,6.01
"@
Set-Content build-installer.cmd $batch -Encoding ascii
cmd.exe /c build-installer.cmd
if($LASTEXITCODE){throw 'Launcher compile failed'}
Remove-Item installer-stage/icon.res
Copy-Item launcher/windows/app.ico installer-stage/
Copy-Item docs/PORTABLE.md installer-stage/README.md
Copy-Item engine/upstream.lock.json installer-stage/
Copy-Item launcher/windows/Prepare-Engine.ps1 installer-stage/
python tools/fetch_engine.py "DesktopEditors_$Arch.zip"
if($LASTEXITCODE){throw 'Vendor fetch failed'}
& ./installer-stage/Prepare-Engine.ps1 -Archive (Resolve-Path "vendor/DesktopEditors_$Arch.zip").Path
# Install only the compiler on the build host, not the target system.
$compiler=Join-Path $env:RUNNER_TEMP 'innosetup-6.7.4.exe'
Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/jrsoftware/issrc/releases/download/is-6_7_4/innosetup-6.7.4.exe' -OutFile $compiler
if((Get-FileHash $compiler -Algorithm SHA256).Hash -ne 'a549929319f9120716677c685535ca4671e4b937b5fdc87e2585f32d8eb30e8c'){throw 'Compiler checksum mismatch'}
$inno=Join-Path $env:RUNNER_TEMP 'inno'
$p=Start-Process $compiler -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/DIR="'+$inno+'"')) -Wait -PassThru
if($p.ExitCode){throw 'Compiler install failed'}
& "$inno\ISCC.exe" "/DStage=$root\installer-stage" "/DArch=$Arch" installer/windows/setup.iss
if($LASTEXITCODE){throw 'Installer compile failed'}
