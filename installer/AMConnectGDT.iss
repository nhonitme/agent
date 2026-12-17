#define AppExe "..\dist\win7-win11-x64\AMConnectGDT.exe"
#define AppVersion GetStringFileInfo(AppExe, "ProductVersion")
[Setup]
AppId=AMConnectGDT
AppName=AMConnectGDT
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\AMConnectGDT
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
MinVersion=6.1sp1
SetupIconFile=..\assets\AMConnectGDT.ico
UninstallDisplayIcon={app}\AMConnectGDT.exe
OutputDir=..\dist\setup
OutputBaseFilename=AMConnectGDT-{#AppVersion}-Setup-x64
Compression=lzma2
SolidCompression=yes

[Files]
Source: "{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\config.env.example"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{userprograms}\AMConnectGDT"; Filename: "{app}\AMConnectGDT.exe"
