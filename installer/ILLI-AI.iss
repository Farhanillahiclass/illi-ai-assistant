#define AppName "ILLI AI"
#define AppVersion "1.2.6"
#define AppPublisher "Muhammad Farhan"

#ifdef InstallerTest
#define DesktopShortcutName TestDesktopDir + "\ILLI AI"
#define StartMenuShortcutName TestStartMenuDir + "\ILLI AI"
#define ApplicationId "{{8FBB04D6-6E68-49BD-A052-D91AE312E0D9}"
#else
#define DesktopShortcutName "{userdesktop}\ILLI AI"
#define ApplicationId "{{DAF20661-6E1A-485D-A250-217340A62FA1}"
#endif

[Setup]
AppId={#ApplicationId}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL=https://github.com/Farhanillahiclass/illi-ai-assistant
AppSupportURL=https://github.com/Farhanillahiclass/illi-ai-assistant/issues
AppUpdatesURL=https://pypi.org/project/illi-ai-professional/1.2.6/
DefaultDirName={localappdata}\Programs\ILLI AI
DefaultGroupName=ILLI AI
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
MinVersion=10.0
WizardStyle=modern
LicenseFile=..\LICENSE
SetupIconFile=..\src\illi_ai\resources\illi.ico
UninstallDisplayIcon={app}\illi-ai.exe
OutputDir=..\dist\installer
OutputBaseFilename=ILLI-AI-Setup-1.2.6
VersionInfoVersion=1.2.6.0
VersionInfoProductName=ILLI AI
VersionInfoProductVersion=1.2.6
VersionInfoDescription=ILLI AI Windows Setup
Compression=lzma2/ultra64
SolidCompression=yes
Uninstallable=yes
CloseApplications=no
RestartIfNeededByRun=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a Desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\build\windows-installer\pyinstaller-dist\illi-ai\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
#ifdef InstallerTest
Name: {#StartMenuShortcutName}; Filename: "{app}\illi-ai.exe"; WorkingDir: "{app}"; IconFilename: "{app}\illi-ai.exe"
#else
Name: "{group}\ILLI AI"; Filename: "{app}\illi-ai.exe"; WorkingDir: "{app}"; IconFilename: "{app}\illi-ai.exe"
#endif
#ifdef InstallerTest
Name: {#DesktopShortcutName}; Filename: "{app}\illi-ai.exe"; WorkingDir: "{app}"; IconFilename: "{app}\illi-ai.exe"; Tasks: desktopicon
#else
Name: "{userdesktop}\ILLI AI"; Filename: "{app}\illi-ai.exe"; WorkingDir: "{app}"; IconFilename: "{app}\illi-ai.exe"; Tasks: desktopicon
#endif

[Run]
Filename: "{app}\illi-ai.exe"; Description: "Launch ILLI AI"; WorkingDir: "{app}"; Flags: postinstall nowait skipifsilent
