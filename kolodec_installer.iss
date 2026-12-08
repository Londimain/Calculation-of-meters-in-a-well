; Скрипт установщика для программы "Расчёт счётчиков в колодце"

#define MyAppName "Расчёт счётчиков"
#define MyAppVersion "1.0.1"
#define MyAppPublisher "Ваша компания"
#define MyAppExeName "kolodec.exe"
#define MyAppURL ""

[Setup]
AppId={{B2C3D4E5-F6A7-8901-2345-6789ABCDEF02}
AppName={#MyAppName}
VersionInfoVersion={#MyAppVersion}.0
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
CloseApplications=force
RestartApplications=no

DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes

OutputDir=installer_output
OutputBaseFilename=Kolodec_Setup_v{#MyAppVersion}
SetupIconFile=ico\kolodec.ico
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern

PrivilegesRequired=admin

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

; --- ВЫДАЕМ ПРАВА НА ЗАПИСЬ В ПАПКУ ПРОГРАММЫ ---
[Dirs]
Name: "{app}"; Permissions: users-modify

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

; Закомментировали секцию [Run], чтобы программа не запускалась автоматически после установки
; [Run]
; Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent