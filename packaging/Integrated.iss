#define AppName "Integrated"
#ifndef AppVersion
#define AppVersion "0.1.0"
#endif

[Setup]
AppId={{B1E4F7F1-31A6-4EA3-8F4A-18CDA04AE17E}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Integrated
SetupIconFile=..\assets\integrated_logo.ico
DefaultDirName={localappdata}\Programs\Integrated
DefaultGroupName=Integrated
OutputDir=output
OutputBaseFilename=Integrated-Setup-{#AppVersion}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
Compression=lzma
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\Integrated.exe

[Files]
Source: "..\dist\Integrated\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Integrated"; Filename: "{app}\Integrated.exe"
Name: "{autodesktop}\Integrated"; Filename: "{app}\Integrated.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el escritorio"; GroupDescription: "Accesos directos:"

[Run]
Filename: "{app}\Integrated.exe"; Description: "Abrir Integrated"; Flags: postinstall nowait skipifsilent
