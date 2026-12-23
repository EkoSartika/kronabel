; Inno Setup 6 Script untuk Kronabel
; Menghasilkan installer mandiri untuk Windows 10 & Windows 11 (64-bit)
; Menggunakan Python 3.11 + PySide6 (Qt 6)

#define MyAppName "Kronabel"
#define MyAppVersion "1.2.5"
#define MyAppPublisher "Pengembang Kronabel"
#define MyAppExeName "KRONABEL.exe"
#define MyAppSourceDir "..\dist\KRONABEL"

[Setup]
; Informasi dasar aplikasi (AppId dipertahankan untuk kompatibilitas upgrade in-place)
AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} version {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppComments=Aplikasi Bel Otomatis Sekolah
UninstallDisplayName={#MyAppName} version {#MyAppVersion}
VersionInfoDescription=Kronabel — Aplikasi Bel Otomatis Sekolah Setup
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}.0
VersionInfoVersion={#MyAppVersion}.0
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=..\release
OutputBaseFilename=KRONABEL_Setup_v{#MyAppVersion}
SetupIconFile=..\assets\app_icon.ico
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
MinVersion=10.0
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog commandline
DisableDirPage=no
DisableProgramGroupPage=no
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
; Kedua pilihan default dicentang (checked) saat instalasi, pengguna tetap bebas uncheck jika diinginkan
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "autostart"; Description: "Jalankan KRONABEL saat komputer Windows dinyalakan"; GroupDescription: "Pengaturan Startup Windows:"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "KRONABEL"; ValueData: """{app}\{#MyAppExeName}"""; Flags: uninsdeletevalue; Tasks: autostart
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "KRONABEL"; Flags: dontcreatekey uninsdeletevalue
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "BelOtomatisSekolah"; Flags: dontcreatekey uninsdeletevalue

[InstallDelete]
; Bersihkan executable & shortcut nama lama saat upgrade dari v1.2.0 - v1.2.3 (F-01)
Type: files; Name: "{app}\BelOtomatisSekolah.exe"
Type: files; Name: "{group}\Bel Otomatis Sekolah.lnk"
Type: files; Name: "{autodesktop}\Bel Otomatis Sekolah.lnk"

[Files]
; Berkas aplikasi dari folder dist PyInstaller
Source: "{#MyAppSourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; Catatan: Database pengguna (%APPDATA%\KRONABEL dan %APPDATA%\BelOtomatisSekolah) TIDAK disertakan di sini agar tidak pernah tertimpa saat update.

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\assets\app_icon.ico"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\assets\app_icon.ico"; Tasks: desktopicon

[Run]
Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Filename: "{app}\{#MyAppExeName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; HANYA menghapus berkas & folder kosong sisa instalasi di dalam {app}
; JANGAN PERNAH menghapus data pengguna di %APPDATA% (%APPDATA%\KRONABEL atau %APPDATA%\BelOtomatisSekolah)
Type: filesandordirs; Name: "{app}\*__pycache__*"
Type: dirifempty; Name: "{app}\_internal"
Type: dirifempty; Name: "{app}\assets"
Type: dirifempty; Name: "{app}"

[Code]
function IsProcessRunning(const ExeName: String): Boolean;
var
  ResultCode: Integer;
begin
  Result := False;
  if Exec(
    ExpandConstant('{cmd}'),
    '/C tasklist /NH /FI "IMAGENAME eq ' + ExeName + '" 2>NUL | find /I "' + ExeName + '" >NUL',
    '',
    SW_HIDE,
    ewWaitUntilTerminated,
    ResultCode
  ) then
    Result := (ResultCode = 0);
end;

function GetExeBaseName(const ExeName: String): String;
var
  DotPos: Integer;
begin
  Result := ExeName;
  DotPos := Pos('.exe', Lowercase(Result));
  if DotPos > 1 then
    Result := Copy(Result, 1, DotPos - 1);
end;

procedure SendWmCloseToProcess(const ExeName: String);
var
  BaseName: String;
  PsCmd: String;
  ResultCode: Integer;
begin
  BaseName := GetExeBaseName(ExeName);
  { Kirim WM_CLOSE (0x0010) ke seluruh top-level window milik proses termasuk Qt.Tool / tray window }
  PsCmd :=
    '-NoProfile -NonInteractive -WindowStyle Hidden -Command "' +
    'Add-Type -TypeDefinition ''using System; using System.Runtime.InteropServices; ' +
    'public static class W32 { public delegate bool EWP(IntPtr h, IntPtr l); ' +
    '[DllImport(\"user32.dll\")] public static extern bool EnumWindows(EWP cb, IntPtr l); ' +
    '[DllImport(\"user32.dll\")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p); ' +
    '[DllImport(\"user32.dll\")] public static extern bool PostMessageW(IntPtr h, uint m, IntPtr w, IntPtr l); }''; ' +
    '$pids = @(Get-Process -Name ''' + BaseName + ''' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id); ' +
    'if ($pids.Count -gt 0) { ' +
    '[W32]::EnumWindows({ param($h,$l) $wp=0; [W32]::GetWindowThreadProcessId($h,[ref]$wp)|Out-Null; ' +
    'if ($pids -contains [int]$wp) { [W32]::PostMessageW($h,0x0010,[IntPtr]::Zero,[IntPtr]::Zero)|Out-Null }; return $true }, [IntPtr]::Zero) | Out-Null }"';
  Exec('powershell.exe', PsCmd, '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
end;

function StopProcessGracefullyThenForce(const ExeName: String): Boolean;
var
  ResultCode: Integer;
  Attempt: Integer;
begin
  if not IsProcessRunning(ExeName) then
  begin
    Result := True;
    Exit;
  end;

  { 1. Minta aplikasi menutup secara normal terlebih dahulu (WM_CLOSE via taskkill & EnumWindows) }
  Log('Mengirim permintaan penutupan normal ke proses: ' + ExeName);
  SendWmCloseToProcess(ExeName);
  if IsProcessRunning(ExeName) then
    Exec('taskkill.exe', '/IM ' + ExeName + ' /T', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);

  { 2. Tunggu hingga proses benar-benar berhenti dan kunci file dilepaskan }
  for Attempt := 1 to 12 do
  begin
    Sleep(250);
    if not IsProcessRunning(ExeName) then
    begin
      Sleep(400);
      Log('Proses berhenti secara normal: ' + ExeName);
      Result := True;
      Exit;
    end;
  end;

  { 3. Fallback penghentian paksa hanya jika proses tidak merespons penutupan normal }
  if IsProcessRunning(ExeName) then
  begin
    Log('Proses tidak merespons penutupan normal; menjalankan fallback paksa /F: ' + ExeName);
    Exec('taskkill.exe', '/IM ' + ExeName + ' /F /T', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
    for Attempt := 1 to 12 do
    begin
      Sleep(250);
      if not IsProcessRunning(ExeName) then
      begin
        Sleep(400);
        Log('Proses berhenti setelah fallback /F: ' + ExeName);
        Result := True;
        Exit;
      end;
    end;
  end;

  Result := not IsProcessRunning(ExeName);
end;

function CloseRunningKronabelProcesses(): Boolean;
var
  LegacyStopped: Boolean;
  CurrentStopped: Boolean;
begin
  LegacyStopped := StopProcessGracefullyThenForce('BelOtomatisSekolah.exe');
  CurrentStopped := StopProcessGracefullyThenForce('KRONABEL.exe');
  Result := LegacyStopped and CurrentStopped;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  if not CloseRunningKronabelProcesses() then
  begin
    Result := 'Aplikasi KRONABEL masih berjalan dan mengunci berkas instalasi. Tutup aplikasi secara manual lalu jalankan installer kembali.';
    Exit;
  end;
  Result := '';
end;

function InitializeUninstall(): Boolean;
begin
  Result := True;
  if not CloseRunningKronabelProcesses() then
  begin
    if not UninstallSilent then
      MsgBox(
        'Proses KRONABEL masih berjalan dan tidak dapat ditutup otomatis sehingga berkas instalasi masih terkunci.' + #13#10 +
        'Silakan tutup KRONABEL terlebih dahulu lalu jalankan Uninstall kembali.',
        mbError,
        MB_OK
      );
    Result := False;
  end;
end;

function HasRemainingInstallArtifacts(const AppDir: String): Boolean;
var
  FindRec: TFindRec;
  LowerName: String;
begin
  Result := False;
  if FileExists(AppDir + '\KRONABEL.exe') or
     FileExists(AppDir + '\BelOtomatisSekolah.exe') or
     DirExists(AppDir + '\_internal') or
     DirExists(AppDir + '\assets') then
  begin
    Result := True;
    Exit;
  end;

  { Periksa sisa berkas/subdirektori lain di folder instalasi; abaikan unins000.exe yang menghapus dirinya sesaat setelah exit }
  if DirExists(AppDir) and FindFirst(AppDir + '\*', FindRec) then
  begin
    try
      repeat
        LowerName := Lowercase(FindRec.Name);
        if (LowerName <> '.') and (LowerName <> '..') and (LowerName <> 'unins000.exe') then
        begin
          Result := True;
          Break;
        end;
      until not FindNext(FindRec);
    finally
      FindClose(FindRec);
    end;
  end;
end;

procedure CleanupLeftoverInstallDir(const AppDir: String);
begin
  if DirExists(AppDir + '\_internal') then
    DelTree(AppDir + '\_internal', True, True, True);
  if DirExists(AppDir + '\assets') then
    DelTree(AppDir + '\assets', True, True, True);
  if FileExists(AppDir + '\KRONABEL.exe') then
    DeleteFile(AppDir + '\KRONABEL.exe');
  if FileExists(AppDir + '\BelOtomatisSekolah.exe') then
    DeleteFile(AppDir + '\BelOtomatisSekolah.exe');
  if DirExists(AppDir) then
    RemoveDir(AppDir);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  AppDir: String;
  ErrorMsg: String;
begin
  if CurUninstallStep = usUninstall then
  begin
    { Pastikan proses tidak berjalan atau baru dibuka ulang sebelum penghapusan file dimulai }
    if not CloseRunningKronabelProcesses() then
    begin
      ErrorMsg := 'Proses KRONABEL masih aktif dan mengunci berkas instalasi di "' + ExpandConstant('{app}') + '".';
      Log('ERROR: ' + ErrorMsg);
      if not UninstallSilent then
        MsgBox(ErrorMsg, mbError, MB_OK);
      RaiseException(ErrorMsg);
    end;
  end
  else if CurUninstallStep = usPostUninstall then
  begin
    AppDir := ExpandConstant('{app}');
    Sleep(200);
    if HasRemainingInstallArtifacts(AppDir) then
    begin
      CloseRunningKronabelProcesses();
      Sleep(300);
      CleanupLeftoverInstallDir(AppDir);
      Sleep(200);
    end;

    if HasRemainingInstallArtifacts(AppDir) then
    begin
      ErrorMsg :=
        'Uninstall gagal membersihkan seluruh direktori instalasi karena masih terdapat berkas yang tertinggal atau terkunci di:' + #13#10 +
        AppDir;
      Log('ERROR: ' + ErrorMsg);
      if not UninstallSilent then
        MsgBox(ErrorMsg, mbError, MB_OK);
      RaiseException(ErrorMsg);
    end;
  end;
end;
