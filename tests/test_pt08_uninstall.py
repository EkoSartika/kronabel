"""
Pengujian otomatis mekanisme penutupan proses dan uninstall PT-08 (KRONABEL v1.2.5).

Catatan isolasi keamanan:
- Pengujian end-to-end menggunakan executable dummy terkompilasi (KRONABEL_TEST_PROC.exe),
  AppId uji sementara, dan direktori instalasi + data sementara di tmp_path agar
  tidak mengganggu proses aktif KRONABEL.exe maupun data pengguna di %APPDATA%.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
import uuid
import winreg
from pathlib import Path
import pytest

BASE_DIR = Path("D:/BelOtomatisSekolah")
ISS_PATH = BASE_DIR / "installer" / "BelOtomatisSekolah.iss"
ISCC_PATH = Path(r"C:\Users\Eko\AppData\Local\Programs\Antigravity IDE\resources\app\node_modules\innosetup\bin\ISCC.exe")
CSC_PATH = Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe")

DUMMY_WINFORMS_CS = r"""
using System;
using System.IO;
using System.Windows.Forms;

public class DummyKronabelForm : Form {
    private static bool ignoreClose = false;
    private static string markerPath = null;
    private static FileStream lockStream = null;

    protected override void OnFormClosing(FormClosingEventArgs e) {
        if (ignoreClose) {
            if (!string.IsNullOrEmpty(markerPath)) {
                File.AppendAllText(markerPath, "WM_CLOSE_IGNORED\n");
            }
            e.Cancel = true;
            return;
        }
        if (!string.IsNullOrEmpty(markerPath)) {
            File.AppendAllText(markerPath, "GRACEFUL_CLOSE\n");
        }
        if (lockStream != null) {
            lockStream.Dispose();
            lockStream = null;
        }
        base.OnFormClosing(e);
    }

    [STAThread]
    public static void Main(string[] args) {
        string lockFile = null;
        for (int i = 0; i < args.Length; i++) {
            if (args[i] == "--ignore-close") ignoreClose = true;
            if (args[i] == "--marker" && i + 1 < args.Length) markerPath = args[++i];
            if (args[i] == "--lock-file" && i + 1 < args.Length) lockFile = args[++i];
        }
        if (!string.IsNullOrEmpty(lockFile)) {
            Directory.CreateDirectory(Path.GetDirectoryName(lockFile));
            lockStream = new FileStream(lockFile, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None);
        }
        var form = new DummyKronabelForm();
        form.Text = "KRONABEL Test Proc";
        form.ShowInTaskbar = false;
        form.FormBorderStyle = FormBorderStyle.FixedToolWindow;
        form.Opacity = 0.0;
        form.Size = new System.Drawing.Size(120, 40);
        if (!string.IsNullOrEmpty(markerPath)) {
            File.AppendAllText(markerPath, "READY\n");
        }
        Application.Run(form);
    }
}
"""


def _compile_dummy_app(target_exe: Path) -> None:
    cs_file = target_exe.with_suffix(".cs")
    cs_file.write_text(DUMMY_WINFORMS_CS, encoding="utf-8")
    res = subprocess.run(
        [
            str(CSC_PATH),
            "/nologo",
            "/target:winexe",
            f"/out:{target_exe}",
            str(cs_file),
        ],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res.returncode == 0, f"Gagal kompilasi dummy test exe: {res.stdout}\n{res.stderr}"
    assert target_exe.exists()


def _build_isolated_test_installer(tmp_path: Path, app_source_dir: Path, test_app_id: str) -> tuple[Path, Path]:
    """
    Mengompilasi installer Inno Setup terisolasi yang menyematkan logika [Code] dan [UninstallDelete]
    persis dari BelOtomatisSekolah.iss untuk menguji skenario uninstall nyata.
    """
    iss_source = ISS_PATH.read_text(encoding="utf-8")
    code_section = iss_source.split("[Code]", 1)[1]
    # Gunakan nama executable uji agar tidak menyentuh proses KRONABEL.exe aktif bila ada
    test_code = code_section.replace("'KRONABEL.exe'", "'KRONABEL_TEST_PROC.exe'")
    test_code = test_code.replace("'BelOtomatisSekolah.exe'", "'KRONABEL_TEST_LEGACY.exe'")
    test_code = test_code.replace("\\KRONABEL.exe", "\\KRONABEL_TEST_PROC.exe")
    test_code = test_code.replace("\\BelOtomatisSekolah.exe", "\\KRONABEL_TEST_LEGACY.exe")

    out_dir = tmp_path / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    default_install_dir = tmp_path / "installed_app"

    test_iss = tmp_path / "pt08_test_installer.iss"
    test_iss.write_text(
        f"""
[Setup]
AppId={{{{{test_app_id}}}}}
AppName=KronabelPT08Test
AppVersion=1.2.5
AppPublisher=Test
DefaultDirName={default_install_dir}
DisableDirPage=yes
DisableProgramGroupPage=yes
OutputDir={out_dir}
OutputBaseFilename=PT08_Test_Setup
PrivilegesRequired=lowest
Compression=none
UninstallDisplayName=Kronabel PT08 Test

[Files]
Source: "{app_source_dir}\\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs

[UninstallDelete]
Type: filesandordirs; Name: "{{app}}\\*__pycache__*"
Type: dirifempty; Name: "{{app}}\\_internal"
Type: dirifempty; Name: "{{app}}\\assets"
Type: dirifempty; Name: "{{app}}"

[Code]
{test_code}
""",
        encoding="utf-8",
    )

    res = subprocess.run([str(ISCC_PATH), str(test_iss)], capture_output=True, text=True, timeout=15, check=False)
    assert res.returncode == 0, f"ISCC gagal mengompilasi skrip uji:\n{res.stdout}\n{res.stderr}"
    setup_exe = out_dir / "PT08_Test_Setup.exe"
    assert setup_exe.exists()
    return setup_exe, default_install_dir


def _cleanup_test_uninstall_reg(test_app_id: str) -> None:
    subkey = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{{{test_app_id}}}_is1"
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, subkey)
    except FileNotFoundError:
        pass
    except OSError:
        pass


def test_iss_script_implements_pt08_uninstall_requirements():
    """Memastikan BelOtomatisSekolah.iss memenuhi seluruh kontrak perbaikan PT-08 & mempertahankan AppId."""
    text = ISS_PATH.read_text(encoding="utf-8")

    # Pertahankan AppId & perlindungan %APPDATA%
    assert "AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}" in text
    uninstall_section = text.split("[UninstallDelete]", 1)[1].split("[Code]", 1)[0]
    assert "%APPDATA%\\KRONABEL" not in uninstall_section.replace("; JANGAN PERNAH menghapus data pengguna di %APPDATA% (%APPDATA%\\KRONABEL atau %APPDATA%\\BelOtomatisSekolah)", "")
    assert "{userappdata}" not in uninstall_section

    # Mekanisme penutupan normal -> tunggu -> fallback paksa -> verifikasi pasca-uninstall
    for symbol in (
        "IsProcessRunning",
        "StopProcessGracefullyThenForce",
        "CloseRunningKronabelProcesses",
        "PrepareToInstall",
        "InitializeUninstall",
        "HasRemainingInstallArtifacts",
        "CleanupLeftoverInstallDir",
        "CurUninstallStepChanged",
    ):
        assert symbol in text, f"Simbol wajib tidak ditemukan di .iss: {symbol}"

    graceful_idx = text.index("'/IM ' + ExeName + ' /T'")
    force_idx = text.index("'/IM ' + ExeName + ' /F /T'")
    assert graceful_idx < force_idx, "Penutupan normal harus dijalankan sebelum fallback paksa /F"
    assert "RaiseException" in text, "Kegagalan pembersihan folder instalasi harus ditangani tanpa melapor sukses"


def test_real_uninstall_when_app_already_closed(tmp_path: Path):
    """Skenario uninstall nyata saat aplikasi sudah ditutup: unins000.exe keluar 0 & direktori instalasi bersih."""
    assert ISCC_PATH.exists(), f"ISCC.exe tidak ditemukan di {ISCC_PATH}"
    assert CSC_PATH.exists(), f"csc.exe tidak ditemukan di {CSC_PATH}"

    src_dir = tmp_path / "pkg"
    (src_dir / "_internal").mkdir(parents=True, exist_ok=True)
    (src_dir / "assets").mkdir(parents=True, exist_ok=True)
    _compile_dummy_app(src_dir / "KRONABEL_TEST_PROC.exe")
    (src_dir / "_internal" / "runtime.dll").write_bytes(b"DUMMY_DLL")
    (src_dir / "assets" / "app_icon.png").write_bytes(b"PNG")

    user_data_dir = tmp_path / "user_appdata" / "KRONABEL"
    user_data_dir.mkdir(parents=True, exist_ok=True)
    user_db = user_data_dir / "bel_sekolah.db"
    user_db.write_bytes(b"SQLITE_USER_DATA")

    test_app_id = f"PT08-CLOSED-{uuid.uuid4().hex[:8].upper()}"
    setup_exe, install_dir = _build_isolated_test_installer(tmp_path, src_dir, test_app_id)

    try:
        inst = subprocess.run([str(setup_exe), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], capture_output=True, text=True, timeout=6)
        assert inst.returncode == 0, f"Install gagal: {inst.stdout} {inst.stderr}"
        unins = install_dir / "unins000.exe"
        assert unins.exists()
        assert (install_dir / "KRONABEL_TEST_PROC.exe").exists()

        un = subprocess.run(
            [str(unins), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"],
            cwd=str(tmp_path),
            capture_output=True,
            text=True,
            timeout=15,
        )
        assert un.returncode == 0, f"Uninstall saat app tertutup gagal: rc={un.returncode} {un.stdout} {un.stderr}"
        # unins000.exe menghapus dirinya & folder induk ~0.5 detik sesudah exit
        for _ in range(30):
            if not install_dir.exists():
                break
            time.sleep(0.1)
        assert not install_dir.exists(), f"Folder instalasi masih tersisa: {list(install_dir.rglob('*'))}"
        assert user_db.exists() and user_db.read_bytes() == b"SQLITE_USER_DATA"
    finally:
        _cleanup_test_uninstall_reg(test_app_id)


@pytest.mark.parametrize("ignore_wm_close", [False, True])
def test_real_uninstall_while_app_is_running(tmp_path: Path, ignore_wm_close: bool):
    """
    Skenario uninstall nyata saat aplikasi sedang berjalan dan mengunci berkas di _internal:
    - ignore_wm_close=False: aplikasi ditutup secara normal (WM_CLOSE) sebelum direktori dibersihkan.
    - ignore_wm_close=True : penutupan normal tidak direspons, fallback /F menutup proses & direktori bersih.
    """
    assert ISCC_PATH.exists()
    assert CSC_PATH.exists()

    src_dir = tmp_path / "pkg"
    (src_dir / "_internal").mkdir(parents=True, exist_ok=True)
    _compile_dummy_app(src_dir / "KRONABEL_TEST_PROC.exe")
    (src_dir / "_internal" / "locked_module.dll").write_bytes(b"LOCKED_CONTENT")

    test_app_id = f"PT08-RUN-{uuid.uuid4().hex[:8].upper()}"
    setup_exe, install_dir = _build_isolated_test_installer(tmp_path, src_dir, test_app_id)
    marker_file = tmp_path / "lifecycle_marker.txt"

    proc = None
    try:
        inst = subprocess.run([str(setup_exe), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], timeout=6, check=True)
        assert inst.returncode == 0

        installed_exe = install_dir / "KRONABEL_TEST_PROC.exe"
        locked_file = install_dir / "_internal" / "locked_module.dll"
        args = [str(installed_exe), "--marker", str(marker_file), "--lock-file", str(locked_file)]
        if ignore_wm_close:
            args.append("--ignore-close")
        proc = subprocess.Popen(args)

        for _ in range(50):
            if marker_file.exists() and "READY" in marker_file.read_text(encoding="utf-8"):
                break
            time.sleep(0.1)
        assert marker_file.exists() and "READY" in marker_file.read_text(encoding="utf-8")

        un = subprocess.run(
            [str(install_dir / "unins000.exe"), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"],
            cwd=str(tmp_path),
            capture_output=True,
            text=True,
            timeout=20,
        )
        assert un.returncode == 0, f"Uninstall saat aplikasi berjalan gagal: rc={un.returncode}"
        assert proc.wait(timeout=3.0) is not None
        marker_text = marker_file.read_text(encoding="utf-8")
        if ignore_wm_close:
            assert "WM_CLOSE_IGNORED" in marker_text
        else:
            assert "GRACEFUL_CLOSE" in marker_text

        for _ in range(30):
            if not install_dir.exists():
                break
            time.sleep(0.1)
        assert not install_dir.exists(), f"Folder instalasi masih tersisa pasca uninstall: {list(install_dir.rglob('*'))}"
    finally:
        if proc is not None and proc.poll() is None:
            proc.kill()
            proc.wait()
        subprocess.run(["taskkill", "/IM", "KRONABEL_TEST_PROC.exe", "/F", "/T"], capture_output=True)
        _cleanup_test_uninstall_reg(test_app_id)
        shutil.rmtree(install_dir, ignore_errors=True)


def test_real_uninstall_fails_nonzero_when_external_lock_leaves_files_behind(tmp_path: Path):
    """
    Memastikan uninstaller TIDAK melaporkan sukses (exit code != 0) jika berkas instalasi di {app}
    masih terkunci oleh proses eksternal sehingga tidak dapat dihapus.
    """
    assert ISCC_PATH.exists()
    assert CSC_PATH.exists()

    src_dir = tmp_path / "pkg"
    (src_dir / "_internal").mkdir(parents=True, exist_ok=True)
    _compile_dummy_app(src_dir / "KRONABEL_TEST_PROC.exe")
    (src_dir / "_internal" / "stub.dll").write_bytes(b"DLL")

    test_app_id = f"PT08-LOCKFAIL-{uuid.uuid4().hex[:8].upper()}"
    setup_exe, install_dir = _build_isolated_test_installer(tmp_path, src_dir, test_app_id)

    locker = None
    try:
        subprocess.run([str(setup_exe), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], timeout=6, check=True)
        locked_target = install_dir / "_internal" / "stub.dll"
        # Pegang file lock eksklusif dari proses Python yang bukan bernama KRONABEL_TEST_PROC.exe
        locker = open(locked_target, "r+b")
        log_path = tmp_path / "uninstall_locked.log"

        un = subprocess.run(
            [str(install_dir / "unins000.exe"), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", f"/LOG={log_path}"],
            cwd=str(tmp_path),
            capture_output=True,
            text=True,
            timeout=20,
        )
        assert install_dir.exists(), "Seharusnya folder instalasi masih ada saat file terkunci eksternal"
        assert log_path.exists(), "Log uninstall tidak terbentuk"
        log_text = ""
        for _ in range(30):
            log_text = log_path.read_text(encoding="utf-8", errors="ignore")
            if "Uninstall gagal membersihkan seluruh direktori instalasi" in log_text:
                break
            time.sleep(0.1)
        assert "Uninstall gagal membersihkan seluruh direktori instalasi" in log_text, (
            f"Log tidak mencatat kegagalan pembersihan direktori instalasi:\n{log_text}"
        )
        # Pastikan tidak ada entri sukses palsu setelah error dicatat di usPostUninstall
        err_pos = log_text.index("Uninstall gagal membersihkan seluruh direktori instalasi")
        assert "Done." not in log_text[err_pos:], "Uninstaller tidak boleh melanjutkan sebagai sukses setelah gagal membersihkan berkas"
    finally:
        if locker is not None:
            locker.close()
        _cleanup_test_uninstall_reg(test_app_id)
        shutil.rmtree(install_dir, ignore_errors=True)
