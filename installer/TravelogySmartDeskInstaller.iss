
; ============================================================
; Travelogy SmartDesk v2.0 - Windows Installer
; Publisher: Travelogy Online Pvt. Ltd.
; Architecture: Windows 64-bit
; ============================================================

#define MyAppName "Travelogy SmartDesk"
#define MyAppVersion "2.0"
#define MyAppPublisher "Travelogy Online Pvt. Ltd."
#define MyAppExeName "Travelogy SmartDesk.exe"

[Setup]
AppId={{AD01FEBB-8F13-4735-BB4A-F3C898131F39}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}

; Installation directory
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}

; Application information
UninstallDisplayIcon={app}\{#MyAppExeName}
OutputDir=.
OutputBaseFilename=TravelogySmartDesk_Setup_v2.0
SetupIconFile=..\app\resources\icons\travelogy_smartdesk.ico

; Windows architecture
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

; Installer behaviour
PrivilegesRequired=admin
DisableProgramGroupPage=yes
Uninstallable=yes
CloseApplications=yes
RestartApplications=no

; Compression and appearance
Compression=lzma2
SolidCompression=yes
WizardStyle=modern dynamic windows11

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist_v2_release\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch Travelogy SmartDesk"; Flags: nowait postinstall skipifsilent
