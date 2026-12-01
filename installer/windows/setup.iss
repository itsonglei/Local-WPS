#ifndef Stage
  #error Stage must be an absolute directory containing launcher and engine
#endif
#ifndef Arch
  #error Arch must be x86 or x64
#endif
[Setup]
AppId=Local-WPS-{#Arch}
AppName=Local-WPS
AppVersion=0.1.0-alpha.2
DefaultDirName={localappdata}\Programs\Local-WPS-{#Arch}
DefaultGroupName=Local-WPS
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
MinVersion=6.1sp1
#if Arch == "x64"
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
#endif
OutputDir=..\..\dist
OutputBaseFilename=Local-WPS-Setup-{#Arch}
SetupIconFile={#Stage}\app.ico
UninstallDisplayIcon={app}\Local-WPS.exe
Compression=lzma2/normal
SolidCompression=yes
DiskSpanning=no
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"
[Files]
Source: "{#Stage}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "Prepare-Engine.ps1"
[Icons]
Name: "{userdesktop}\Local-WPS"; Filename: "{app}\Local-WPS.exe"; WorkingDir: "{app}"; IconFilename: "{app}\app.ico"
Name: "{userprograms}\Local-WPS"; Filename: "{app}\Local-WPS.exe"; WorkingDir: "{app}"; IconFilename: "{app}\app.ico"
[Run]
Filename: "{app}\Local-WPS.exe"; Description: "启动 Local-WPS"; Flags: nowait postinstall skipifsilent
