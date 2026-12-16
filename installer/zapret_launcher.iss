#define AppName "ZapretLauncher"
#define AppVersion "17.6.2"
#define ShortcutIcon "Zapret-" + AppVersion + ".ico"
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
VersionInfoVersion={#AppVersion}.0
VersionInfoDescription=ZapretLauncher by Aikio
SetupIconFile=..\icon.ico
UninstallDisplayIcon={app}\{#ShortcutIcon}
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
ChangesAssociations=yes
WizardStyle=modern dark includetitlebar
WizardSizePercent=110
DisableWelcomePage=no
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
ShowLanguageDialog=no
DefaultGroupName={#AppName}
[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
russian.Close=Закрыть
english.Close=Close
russian.Closing=Ожидание закрытия ZapretLauncher
english.Closing=Waiting for ZapretLauncher to close
russian.Locked=Файл Zapret.exe занят. Закройте ZapretLauncher через меню в трее и повторите установку. Если окно уже закрыто, перезагрузите Windows перед повторной попыткой.
english.Locked=Zapret.exe is in use. Exit ZapretLauncher from the system tray and retry. If it has already closed, restart Windows before trying again.
russian.Install=Установить
english.Install=Install
russian.Start=Открыть лаунчер
english.Start=Open launcher
russian.Info=Ярлык появится на рабочем столе
english.Info=A desktop shortcut will be created
russian.Done=Ярлык создан на рабочем столе
english.Done=Desktop shortcut created
russian.Wait=Установка
english.Wait=Installing
russian.Ready=Всё готово
english.Ready=All set
russian.Hint=Закройте предыдущую версию в трее.
english.Hint=Close the previous version in the tray.
russian.Hint2=При обновлении настройки сохранятся.
english.Hint2=Your settings are kept when updating.
russian.Finish=Запустите ZapretLauncher прямо сейчас
english.Finish=Open ZapretLauncher now or use the
russian.Finish2=или откройте его позже через ярлык.
english.Finish2=desktop shortcut whenever you like.
russian.Runtime=Для запуска нужен Microsoft Edge WebView2 Runtime. Установите его с сайта Microsoft и повторите установку.
english.Runtime=Please install Microsoft Edge WebView2 Runtime from Microsoft, then run setup again.

[Files]
Source: "..\icon.ico"; DestDir: "{app}"; DestName: "{#ShortcutIcon}"; Flags: ignoreversion
Source: "alpine.bmp"; Flags: dontcopy
Source: "{#Payload}"; DestDir: "{app}"; Flags: ignoreversion
#ifndef Sandbox
[Dirs]
Name: "{commonappdata}\ZapretLauncher"; Permissions: admins-full users-readexec
[InstallDelete]
Type: files; Name: "{app}\Zapret-17.6.ico"
Type: files; Name: "{app}\ZapretWeb.exe"
Type: files; Name: "{app}\ZapretWeb.exe.old"
Type: files; Name: "{app}\Zapret.exe.old"
Type: files; Name: "{app}\Zapret.exe.new"
#endif
[Icons]
#ifdef Sandbox
#define DesktopRoot "{app}\Desktop"
#define MenuRoot "{app}\Menu"
#else
#define DesktopRoot "{commondesktop}"
#define MenuRoot "{group}"
#endif
Name: "{#MenuRoot}\{#AppName}"; Filename: "{app}\Zapret.exe"; WorkingDir: "{app}"; IconFilename: "{app}\{#ShortcutIcon}"; IconIndex: 0
Name: "{#DesktopRoot}\{#AppName}"; Filename: "{app}\Zapret.exe"; WorkingDir: "{app}"; IconFilename: "{app}\{#ShortcutIcon}"; IconIndex: 0
#ifndef Sandbox
[Run]
Filename: "{app}\Zapret.exe"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent runascurrentuser
Filename: "{app}\Zapret.exe"; Flags: nowait skipifnotsilent runascurrentuser; Check: Relaunch
#endif

[Code]
var
  WaitPage: TOutputProgressWizardPage;
  Scene: TPanel;
  Art, Action, Meter: TBitmapImage;
  Title, Line1, Line2, Footer, Dismiss: TLabel;

function BitBlt(Dest, X, Y, W, H, Src, SX, SY, Operation: Integer): Boolean;
  external 'BitBlt@gdi32.dll stdcall';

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

function LauncherReleased: Boolean;
var
  Stream: TFileStream;
  Path: String;
begin
  Path := ExpandConstant('{app}\Zapret.exe');
  Result := True;
  if not FileExists(Path) then Exit;
  try
    Stream := TFileStream.Create(Path, fmOpenReadWrite or fmShareDenyNone);
    Stream.Free;
  except
    Result := False;
  end;
end;

// Only old one-file releases can leave a bootloader after the UI has exited.
function LegacyStub: Integer;
var
  Locator, Services, Matches, Proc, Children: Variant;
  Pid, Threads: Integer;
  Path, Digest: String;
begin
  Result := 0;
  try
    if CheckForMutexes('ZapretLauncherSingleInstanceMutex') then Exit;
    Path := ExpandConstant('{app}\Zapret.exe');
    Digest := Uppercase(GetSHA256OfFile(Path));
    if (Digest <> '96260937E247EF0241E0BCF82ED95C4EFCD116C159640B1717337827EDC66C89') and
       (Digest <> 'CF274E5203837E53EF000C02ED9BBE04463F4A249ED479E1829B47CCA37D0AE6') then Exit;
    Locator := CreateOleObject('WbemScripting.SWbemLocator');
    Services := Locator.ConnectServer('.', 'root\CIMV2');
    Matches := Services.ExecQuery('SELECT * FROM Win32_Process WHERE Name="Zapret.exe"');
    if Matches.Count <> 1 then Exit;
    Proc := Matches.ItemIndex(0);
    if CompareText(Proc.ExecutablePath, Path) <> 0 then Exit;
    Pid := Proc.ProcessId;
    Threads := Proc.ThreadCount;
    if (Pid <= 0) or (Threads > 4) then Exit;
    Children := Services.ExecQuery('SELECT ProcessId FROM Win32_Process WHERE ParentProcessId=' + IntToStr(Pid));
    if Children.Count <> 0 then Exit;
    Result := Pid;
  except
    Log('Could not verify old launcher: ' + GetExceptionMessage);
  end;
end;

function OpenProcess(Access: Cardinal; Inherit: Boolean; Pid: Integer): THandle;
  external 'OpenProcess@kernel32.dll stdcall';
function TerminateProcess(Process: THandle; Code: Cardinal): Boolean;
  external 'TerminateProcess@kernel32.dll stdcall';
function CloseHandle(Handle: THandle): Boolean;
  external 'CloseHandle@kernel32.dll stdcall';

procedure ReleaseLegacyStub(Pid: Integer);
var
  Handle: THandle;
begin
  if Pid = 0 then Exit;
  Handle := OpenProcess(1, False, Pid);
  if Handle = 0 then Exit;
  try
    if (LegacyStub = Pid) and not CheckForMutexes('ZapretLauncherSingleInstanceMutex') then
      if TerminateProcess(Handle, 0) then Log('Closed verified legacy bootloader');
  finally
    CloseHandle(Handle);
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  I, Candidate: Integer;
begin
  Candidate := 0;
  Result := '';
  if not (HasRuntime(HKLM32) or HasRuntime(HKCU32)) then begin
    Result := CustomMessage('Runtime') + #13#10 + 'https://developer.microsoft.com/microsoft-edge/webview2/';
    Exit;
  end;
  if not Relaunch or LauncherReleased then Exit;
  Log('Waiting for the previous launcher to release Zapret.exe');
  Scene.Visible := False;
  WaitPage.Show;
  try
    for I := 1 to 150 do begin
      WaitPage.SetProgress(I, 150);
      Sleep(100);
      if I = 40 then Candidate := LegacyStub;
      if I = 65 then ReleaseLegacyStub(Candidate);
      if LauncherReleased then begin
        Log('Launcher released Zapret.exe');
        Exit;
      end;
    end;
    Result := CustomMessage('Locked');
    Log(Result);
  finally
    WaitPage.Hide;
  end;
end;

function Picture(X, Y, W, H: Integer): TBitmapImage;
begin
  Result := TBitmapImage.Create(Scene);
  Result.Parent := Scene;
  Result.SetBounds(ScaleX(X), ScaleY(Y), ScaleX(W), ScaleY(H));
  Result.Stretch := True;
end;

function TextAt(X, Y, Size: Integer; Ink: TColor; Value: String): TLabel;
begin
  Result := TLabel.Create(Scene);
  Result.Parent := Scene;
  Result.Left := ScaleX(X);
  Result.Top := ScaleY(Y);
  Result.Font.Name := 'Segoe UI';
  if Size >= 20 then Result.Font.Name := 'Segoe UI Semibold';
  Result.Font.Size := Size;
  Result.Font.Color := Ink;
  Result.Caption := Value;
end;

procedure Advance(Sender: TObject);
begin
  if not WizardForm.NextButton.Enabled then Exit;
  if (Sender = Dismiss) and (WizardForm.RunList.Items.Count > 0) then
    WizardForm.RunList.Checked[0] := False;
  SendMessage(WizardForm.NextButton.Handle, $00F5, 0, 0);
end;

procedure PaintButton(Value: String);
begin
  with Action.Bitmap do begin
    Width := 500;
    Height := 108;
    with Canvas do begin
      Brush.Style := bsSolid;
      BitBlt(Handle,0,0,500,108,Art.Bitmap.Canvas.Handle,96,514,$00CC0020);
      Pen.Width := 1;
      Pen.Color := $DBF69C;
      Brush.Color := $CEEB70;
      RoundRect(0,0,500,108,52,52);
      Brush.Style := bsClear;
      Font.Name := 'Segoe UI Semibold';
      Font.Height := -34;
      Font.Color := $26200B;
      TextOut(42,(108-TextHeight(Value)) div 2,Value);
      Pen.Color := Font.Color;
      Pen.Width := 4;
      MoveTo(408,54); LineTo(452,54);
      MoveTo(435,37); LineTo(452,54); LineTo(435,71);
    end;
  end;
  Action.Refresh;
end;

procedure InitializeWizard;
begin
  WaitPage := CreateOutputProgressPage(CustomMessage('Closing'), 'ZapretLauncher {#AppVersion}');
  WizardForm.ClientWidth := ScaleX(720);
  WizardForm.ClientHeight := ScaleY(416);
  Scene := TPanel.Create(WizardForm);
  Scene.Parent := WizardForm;
  Scene.BevelOuter := bvNone;
  Scene.SetBounds(0,0,WizardForm.ClientWidth,WizardForm.ClientHeight);
  ExtractTemporaryFile('alpine.bmp');
  Art := Picture(0,0,720,416);
  Art.Bitmap.LoadFromFile(ExpandConstant('{tmp}\alpine.bmp'));
  TextAt(72,51,10,$D8F474,'v{#AppVersion}');
  TextAt(146,51,10,$C6B7A4,'by Aikio');
  Title := TextAt(45,99,30,$FFF8F4,'ZapretLauncher');
  Line1 := TextAt(48,170,11,$E9DED0,'');
  Line2 := TextAt(48,195,11,$E9DED0,'');
  Footer := TextAt(76,373,10,$E9DED0,CustomMessage('Info'));
  Action := Picture(48,257,250,54);
  Action.Cursor := crHand;
  Action.OnClick := @Advance;
  Dismiss := TextAt(318,274,11,$FFF8F4,CustomMessage('Close'));
  Dismiss.Cursor := crHand;
  Dismiss.OnClick := @Advance;
  Meter := Picture(48,270,270,6);
  Meter.Bitmap.Width := 540;
  Meter.Bitmap.Height := 12;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  Scene.Visible := (CurPageID = wpWelcome) or (CurPageID = wpInstalling) or (CurPageID = wpFinished);
  if not Scene.Visible then Exit;
  Scene.BringToFront;
  Dismiss.Visible := CurPageID = wpFinished;
  Meter.Visible := CurPageID = wpInstalling;
  Action.Visible := not Meter.Visible;
  if CurPageID = wpWelcome then begin
    Line1.Caption := CustomMessage('Hint');
    Line2.Caption := CustomMessage('Hint2');
    WizardForm.NextButton.Caption := CustomMessage('Install');
    PaintButton(CustomMessage('Install'));
  end else if CurPageID = wpInstalling then begin
    Title.Caption := CustomMessage('Wait');
    Line1.Caption := 'ZapretLauncher  {#AppVersion}';
    Line2.Caption := '';
  end else begin
    Title.Caption := CustomMessage('Ready');
    Line1.Caption := CustomMessage('Finish');
    Line2.Caption := CustomMessage('Finish2');
    Footer.Caption := CustomMessage('Done');
    WizardForm.NextButton.Caption := CustomMessage('Start');
    PaintButton(CustomMessage('Start'));
  end;
end;

procedure CurInstallProgressChanged(CurProgress, MaxProgress: Integer);
var
  Percent: Integer;
begin
  if MaxProgress <= 0 then Exit;
  Percent := Round(100.0 * CurProgress / MaxProgress);
  Line2.Caption := IntToStr(Percent) + '%';
  with Meter.Bitmap.Canvas do begin
    Brush.Color := $493526; Pen.Color := Brush.Color;
    Rectangle(0,0,540,12);
    Brush.Color := $CEEB70; Pen.Color := Brush.Color;
    Rectangle(0,0,540 * Percent div 100,12);
  end;
  Meter.Refresh;
end;
