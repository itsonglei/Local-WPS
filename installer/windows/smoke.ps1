param([Parameter(Mandatory=$true)][ValidateSet('x86','x64')][string]$Arch)
$ErrorActionPreference='Stop'
$setup=(Resolve-Path "dist/Local-WPS-Setup-$Arch.exe").Path
$dest=Join-Path $env:RUNNER_TEMP "Local-WPS-install-$Arch"
$desktop=[Environment]::GetFolderPath('Desktop')
$link=Join-Path $desktop 'Local-WPS.lnk'
$report=@{arch=$Arch;setupBytes=(Get-Item $setup).Length;sha256=(Get-FileHash $setup).Hash;installed=$false;shortcut=$false;roundtrip=$false;uninstalled=$false;offlineVerified=$false}
New-Item -ItemType Directory evidence -Force | Out-Null
try {
 $p=Start-Process $setup -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/DIR="'+$dest+'"')) -Wait -PassThru
 if($p.ExitCode){throw "Install exit $($p.ExitCode)"}
 foreach($file in @('Local-WPS.exe','engine/DesktopEditors.exe','app.ico','unins000.exe')){
  if(!(Test-Path (Join-Path $dest $file))){throw "Missing $file"}
 }
 $report.installed=$true
 if(!(Test-Path $link)){throw 'Desktop shortcut missing'}
 $s=(New-Object -ComObject WScript.Shell).CreateShortcut($link)
 if($s.TargetPath -ne (Join-Path $dest 'Local-WPS.exe')){throw 'Wrong shortcut target'}
 if($s.IconLocation -notlike "$(Join-Path $dest 'app.ico')*"){throw 'Wrong icon'}
 $report.shortcut=$true
 & ./tests/capture_launcher.ps1 -Executable (Join-Path $dest 'Local-WPS.exe')
 python tests/make_fixtures.py
 if($LASTEXITCODE){throw 'Fixture failure'}
 & ./tests/editor_roundtrip.ps1 -Root $dest -Fixtures (Resolve-Path fixtures).Path
 python tests/check_roundtrip.py evidence/writer-edited.docx evidence/spreadsheet-edited.xlsx --edited
 if($LASTEXITCODE){throw 'Round-trip failure'}
 $report.roundtrip=$true
}finally{
 $uninstall=Join-Path $dest 'unins000.exe'
 if(Test-Path $uninstall){
  $p=Start-Process $uninstall -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART') -Wait -PassThru
  $report.uninstalled=($p.ExitCode -eq 0 -and !(Test-Path $link) -and !(Test-Path (Join-Path $dest 'Local-WPS.exe')))
 }
 $report|ConvertTo-Json|Set-Content evidence/installer.json
 if(!$report.uninstalled){throw 'Uninstall verification failed'}
}
