param([Parameter(Mandatory=$true)][string]$Executable)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class LauncherCapture {
 [StructLayout(LayoutKind.Sequential)] public struct RECT {public int Left,Top,Right,Bottom;}
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h,out RECT r);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h,IntPtr dc,uint flags);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
'@
[void][LauncherCapture]::SetProcessDPIAware()
$p=Start-Process -FilePath $Executable -PassThru
try {
 for($i=0;$i -lt 20;$i++) {
  $p.Refresh()
  if($p.MainWindowHandle -ne 0){break}
  Start-Sleep -Milliseconds 500
 }
 if($p.MainWindowHandle -eq 0){throw 'Launcher window missing'}
 [void][LauncherCapture]::SetForegroundWindow($p.MainWindowHandle)
 $r=New-Object LauncherCapture+RECT
 if(![LauncherCapture]::GetWindowRect($p.MainWindowHandle,[ref]$r)){throw 'Window rectangle missing'}
 $bitmap=New-Object Drawing.Bitmap(($r.Right-$r.Left),($r.Bottom-$r.Top))
 $g=[Drawing.Graphics]::FromImage($bitmap)
 try {
  $dc=$g.GetHdc()
  try { if(![LauncherCapture]::PrintWindow($p.MainWindowHandle,$dc,0)){throw 'PrintWindow failed'} } finally {$g.ReleaseHdc($dc)}
  New-Item -ItemType Directory evidence -Force | Out-Null
  $bitmap.Save((Join-Path (Resolve-Path evidence).Path 'launcher.png'),[Drawing.Imaging.ImageFormat]::Png)
 } finally {$g.Dispose();$bitmap.Dispose()}
}finally {if(!$p.HasExited){Stop-Process -Id $p.Id -Force}}
