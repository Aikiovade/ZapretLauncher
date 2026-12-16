#define AppName "ZapretLauncher"
#define AppVersion "17.6"
#ifndef Payload
  #define Payload "..\dist\Zapret.exe"
#endif
[Setup]
AppId={{A1B6A0F4-8C2E-4E9B-9B3B-1F5C7D2A9E10}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Aikiovade
AppPublisherURL=https://github.com/Aikiovade/ZapretLauncher
AppSupportURL=https://github.com/Aikiovade/ZapretLauncher/issues
VersionInfoVersion={#AppVersion}.0.0
VersionInfoDescription=ZapretLauncher by Aikio
SetupIconFile=..\icon.ico
UninstallDisplayIcon={app}\Zapret.exe
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
#ifdef Sandbox
PrivilegesRequired=lowest
DefaultDirName={localappdata}\ZapretSetupTest
UsePreviousAppDir=no
UsePreviousTasks=no
CreateUninstallRegKey=no
Uninstallable=no
CloseApplications=no
OutputBaseFilename=SandboxSetup
#else
PrivilegesRequired=admin
DefaultDirName={autopf}\{#AppName}
OutputBaseFilename=ZapretLauncher-{#AppVersion}-setup
CloseApplications=yes
#endif
OutputDir=..\dist
Compression=lzma2/fast
SolidCompression=yes
RestartApplications=no
WizardStyle=modern dark includetitlebar
WizardSizePercent=118
WizardImageFile=alpine.bmp
WizardImageStretch=yes
DisableWelcomePage=no
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
ShowLanguageDialog=no
DefaultGroupName={#AppName}
[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
russian.ClickNext=
english.ClickNext=
russian.WelcomeLabel1=ZapretLauncher  {#AppVersion}
english.WelcomeLabel1=ZapretLauncher  {#AppVersion}
russian.WelcomeLabel2=Выберите стратегию вручную или доверьте выбор лаунчеру. После проверки он включит лучший профиль.%n%nПеред установкой закройте предыдущую версию в трее. Ваши настройки сохранятся.
english.WelcomeLabel2=Pick a strategy or let the launcher test the profiles and start the best one automatically.%n%nClose the previous version in the system tray before installing. Your settings will be kept.
russian.FinishedHeadingLabel=Готово к запуску
english.FinishedHeadingLabel=Ready to launch
russian.FinishedLabel=ZapretLauncher {#AppVersion} установлен.%n%nДля быстрого включения и остановки используйте Ctrl + Shift + Z.
english.FinishedLabel=ZapretLauncher {#AppVersion} is installed.%n%nPress Ctrl + Shift + Z to toggle the connection.
russian.InstallingLabel=Копируем файлы ZapretLauncher {#AppVersion}…
english.InstallingLabel=Copying ZapretLauncher {#AppVersion} files…
russian.FinishedLabelNoIcons=ZapretLauncher {#AppVersion} установлен.
english.FinishedLabelNoIcons=ZapretLauncher {#AppVersion} is installed.
[CustomMessages]
russian.Desktop=Создать ярлык на рабочем столе
english.Desktop=Create a desktop shortcut
russian.Runtime=Для запуска нужен Microsoft Edge WebView2 Runtime. Установите его с сайта Microsoft и повторите установку.
english.Runtime=Please install Microsoft Edge WebView2 Runtime from Microsoft, then run setup again.

[Files]
Source: "{#Payload}"; DestDir: "{app}"; Flags: ignoreversion
#ifndef Sandbox
[Dirs]
Name: "{commonappdata}\ZapretLauncher"; Permissions: admins-full users-readexec
[InstallDelete]
Type: files; Name: "{app}\ZapretWeb.exe"
Type: files; Name: "{app}\ZapretWeb.exe.old"
Type: files; Name: "{app}\Zapret.exe.old"
Type: files; Name: "{app}\Zapret.exe.new"
[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\Zapret.exe"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\Zapret.exe"; Check: WantDesktop
[Run]
Filename: "{app}\Zapret.exe"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent runascurrentuser
Filename: "{app}\Zapret.exe"; Flags: nowait skipifnotsilent runascurrentuser; Check: Relaunch
#endif

[Code]
var
  Desktop: TNewCheckBox;

function WantDesktop: Boolean;
begin
  Result := Desktop.Checked;
end;

function Relaunch: Boolean;
begin
  Result := ExpandConstant('{param:RELAUNCH|0}') = '1';
end;

function HasRuntime(Root: Integer): Boolean;
var
  Ver: String;
begin
  Result := RegQueryStringValue(Root, 'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Ver) and (Ver <> '') and (Ver <> '0.0.0.0');
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if not (HasRuntime(HKLM32) or HasRuntime(HKCU32)) then
    Result := CustomMessage('Runtime') + #13#10 + 'https://developer.microsoft.com/microsoft-edge/webview2/';
end;

procedure InitializeWizard;
begin
  with WizardForm do begin
    WelcomeLabel1.Font.Name := 'Segoe UI Semibold';
    WelcomeLabel1.Font.Size := 20;
    WelcomeLabel1.Font.Color := $DCE87A;
    FinishedHeadingLabel.Font.Assign(WelcomeLabel1.Font);
    WelcomeLabel2.Font.Size := 11;
    FinishedLabel.Font.Size := 11;
    WelcomeLabel2.Height := WelcomePage.ClientHeight - WelcomeLabel2.Top - ScaleY(68);
    Desktop := TNewCheckBox.Create(WizardForm);
    Desktop.Parent := WelcomePage;
    Desktop.Left := WelcomeLabel2.Left;
    Desktop.Top := WelcomePage.ClientHeight - ScaleY(52);
    Desktop.Width := WelcomeLabel2.Width;
    Desktop.Height := ScaleY(29);
    Desktop.Caption := CustomMessage('Desktop');
    Desktop.Checked := not WizardSilent or FileExists(ExpandConstant('{autodesktop}\ZapretLauncher.lnk'));
  end;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpWelcome then WizardForm.NextButton.Caption := SetupMessage(msgButtonInstall);
end;
