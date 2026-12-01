param([Parameter(Mandatory=$true)][string]$Root,[Parameter(Mandatory=$true)][string]$Fixtures)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class UI {
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int n);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);
}
'@
$evidence = Join-Path (Get-Location) "evidence"
New-Item -ItemType Directory -Path $evidence -Force | Out-Null
$engine = (Join-Path $Root 'engine') + '\'
function Get-EditorProcess {
    @(Get-Process -ErrorAction SilentlyContinue | Where-Object { try { $_.Path -and $_.Path.StartsWith($engine,[StringComparison]::OrdinalIgnoreCase) } catch { $false } })
}
function Capture([string]$name) {
    try {
        $bounds=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds
        $bitmap=New-Object System.Drawing.Bitmap($bounds.Width,$bounds.Height)
        $graphics=[System.Drawing.Graphics]::FromImage($bitmap)
        try { $graphics.CopyFromScreen($bounds.Location,[System.Drawing.Point]::Empty,$bounds.Size)
            $bitmap.Save((Join-Path $evidence ($name+'.png')),[System.Drawing.Imaging.ImageFormat]::Png)
        } finally { $graphics.Dispose(); $bitmap.Dispose() }
    } catch { Write-Warning "Screenshot unavailable: $_" }
}
function Wait-Window {
    for ($i=0;$i -lt 60;$i++) {
        $p=Get-EditorProcess | Where-Object {$_.MainWindowHandle -ne 0} | Select-Object -First 1
        if($p){return $p}
        Start-Sleep -Seconds 1
    }
    throw 'No interactive editor window'
}
function Focus-Editor($p) {
    [void][UI]::ShowWindow($p.MainWindowHandle,9)
    [void][UI]::SetForegroundWindow($p.MainWindowHandle)
    Start-Sleep -Milliseconds 500
    $front=[uint32]0
    [void][UI]::GetWindowThreadProcessId([UI]::GetForegroundWindow(),[ref]$front)
    if($front -ne $p.Id) {throw "Editor foreground focus could not be confirmed"}
}
function Keys([string]$s) {
    [System.Windows.Forms.SendKeys]::SendWait($s)
    Start-Sleep -Milliseconds 700
}
function Stop-Editor {
    Get-EditorProcess | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
}
function Open-Editor([string]$file) {
    $launcher=Join-Path $Root 'Local-WPS.exe'
    $p=Start-Process -FilePath $launcher -ArgumentList @('--open',('"'+$file+'"')) -Wait:$false -PassThru
    if(!$p.WaitForExit(15000)) { throw 'Launcher did not return in 15 s' }
    if($p.ExitCode -ne 0) {throw "Launcher exit code $($p.ExitCode)"}
    $editor=Wait-Window
    Start-Sleep -Seconds 12
    Focus-Editor $editor
    return $editor
}
try {
    if(!( [Environment]::UserInteractive )) {throw 'Runner is not interactive'}
    $writer=Join-Path $evidence 'writer-edited.docx'
    $sheet=Join-Path $evidence 'spreadsheet-edited.xlsx'
    Copy-Item (Join-Path $Fixtures 'writer.docx') $writer
    Copy-Item (Join-Path $Fixtures 'spreadsheet.xlsx') $sheet
    $p=Open-Editor $writer
    Capture 'writer-open'
    Keys '^{END}'
    Keys '{ENTER}'
    $marker = -join (0x79bb,0x7ebf,0x7f16,0x8f91,0x5df2,0x4fdd,0x5b58 | ForEach-Object {[char]$_})
    Set-Clipboard -Value $marker
    Keys '^v'
    Keys '^s'
    Start-Sleep -Seconds 6
    Capture 'writer-saved'
    Stop-Editor
    $p=Open-Editor $sheet
    Capture 'spreadsheet-open'
    Keys '^{HOME}'
    Keys '{RIGHT}{DOWN}'
    Keys '12{ENTER}'
    Keys '^s'
    Start-Sleep -Seconds 6
    Capture 'spreadsheet-saved'
} finally {
    Capture 'last-window'
    Stop-Editor
}
