"""
Pengujian Regresi Responsivitas UI, Resolusi, DPI Scaling, Text Scaling, dan Aset KRONABEL.
Memverifikasi konsistensi antarmuka pada berbagai kondisi komputer sekolah Windows 10 & 11.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QPushButton

from src.core.config import get_assets_dir
from src.database.db import DatabaseManager
from src.database.repositories import AudioRepository, ProfileRepository, ScheduleRepository
from src.models.models import AudioFile, Profile, Schedule
from src.services.auth_service import AuthService
from src.ui.admin_window import AdminWindow
from src.ui.audio_code_page import AudioEditDialog
from src.ui.auth_dialogs import LoginDialog, SetupPasswordDialog
from src.ui.batch_schedule_page import BatchCopyDayDialog
from src.ui.main_window import MainWindow
from src.ui.profile_page import ProfileDialog
from src.ui.responsive_helper import fit_window_to_screen


RESOLUTION_SCALING_MATRIX = [
    ("1920x1080_100", 1920, 1080, 1.00),
    ("1920x1080_125", 1920, 1080, 1.25),
    ("1600x900_100", 1600, 900, 1.00),
    ("1366x768_100", 1366, 768, 1.00),
    ("1366x768_125", 1366, 768, 1.25),
    ("1280x720_100", 1280, 720, 1.00),
    ("1280x720_150", 1280, 720, 1.50),
    ("1920x1080_175", 1920, 1080, 1.75),
]


@pytest.fixture
def qapp_inst(qapp):
    return qapp


@pytest.fixture
def populated_db(tmp_path: Path, monkeypatch) -> DatabaseManager:
    monkeypatch.setenv("BEL_APP_DATA_DIR", str(tmp_path / "appdata"))
    db_file = tmp_path / "resp_matrix.db"
    db = DatabaseManager(str(db_file))
    db.initialize_database()
    db.seed_default_audio_templates_if_needed()

    prof_repo = ProfileRepository(db)
    long_prof = prof_repo.create(Profile(name="Ujian Semester Genap 2026", description="Profil khusus ujian", is_active=False))
    prof_repo.set_active(long_prof.id)

    audio_repo = AudioRepository(db)
    audios = audio_repo.get_all()
    first_audio_id = audios[0].id if audios else None

    sched_repo = ScheduleRepository(db)
    for d in ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"):
        sched_repo.create(Schedule(profile_id=long_prof.id, day_of_week=d, bell_time="07:00:00", event_name="Masuk Pagi", audio_id=first_audio_id, is_enabled=True))
    return db


@pytest.mark.parametrize("label,phys_w,phys_h,scale", RESOLUTION_SCALING_MATRIX)
def test_windows_fit_within_available_screen_matrix(qapp_inst, populated_db: DatabaseManager, label, phys_w, phys_h, scale):
    """Memastikan MainWindow dan AdminWindow selalu muat dalam area layar kerja pada semua kombinasi resolusi & scaling."""
    avail_w = int(phys_w / scale)
    avail_h = int((phys_h - 48) / scale)
    mock_rect = QRect(0, 0, avail_w, avail_h)

    with patch("src.ui.responsive_helper.get_screen_available_geometry", return_value=mock_rect):
        win = MainWindow(populated_db)
        assert win.width() <= avail_w, f"[{label}] MainWindow width {win.width()} > avail {avail_w}"
        assert win.height() <= avail_h, f"[{label}] MainWindow height {win.height()} > avail {avail_h}"

        adm = AdminWindow(populated_db, win.audio_player, win.auth)
        assert adm.width() <= avail_w, f"[{label}] AdminWindow width {adm.width()} > avail {avail_w}"
        assert adm.height() <= avail_h, f"[{label}] AdminWindow height {adm.height()} > avail {avail_h}"
        assert adm.minimumWidth() <= avail_w
        assert adm.minimumHeight() <= avail_h

        adm.close()
        adm.deleteLater()
        win.cleanup()
        win.close()
        win.deleteLater()
        qapp_inst.processEvents()


def test_main_window_logo_centered_and_zero_component_overlap(qapp_inst, populated_db: DatabaseManager):
    """Memverifikasi tulisan KRONABEL sejajar pusat jam digital, tanpa tabrakan dengan badge profil maupun control bar."""
    win = MainWindow(populated_db)
    for w, h in [(700, 350), (740, 380), (960, 500)]:
        win.resize(w, h)
        win.show()
        qapp_inst.processEvents()

        # 1. KRONABEL sejajar pusat horizontal dengan kotak jam digital
        title_cx = win.app_title.x() + win.app_title.width() / 2.0
        clock_cx = win.clock_box.x() + win.clock_box.width() / 2.0
        assert abs(title_cx - clock_cx) <= 2.5, f"Di {w}x{h}: title_cx={title_cx} vs clock_cx={clock_cx}"

        # 2. Tidak bertabrakan dengan badge profil meski nama profil panjang
        assert not win.app_title.geometry().intersects(win.profile_badge.geometry()), (
            f"Di {w}x{h}: KRONABEL bertabrakan dengan profile_badge"
        )

        # 3. Kotak jam tidak bertabrakan dengan baris kontrol ON/OFF/AKTIF/Stop/Setting
        clock_bottom = win.clock_box.geometry().bottom()
        for btn in (win.btn_on, win.btn_off, win.status_label, win.btn_stop_audio, win.btn_setting):
            assert btn.isVisible()
            assert btn.geometry().top() > clock_bottom, (
                f"Di {w}x{h}: kontrol {btn.text()} bertabrakan dengan kotak jam ({btn.geometry().top()} <= {clock_bottom})"
            )

        # 4. ScrollArea bel manual tersedia dan semua tombol dapat diakses tanpa overlap
        btns = win.manual_container.findChildren(QPushButton)
        assert len(btns) >= 19
        for i in range(len(btns)):
            for j in range(i + 1, len(btns)):
                assert not btns[i].geometry().intersects(btns[j].geometry()), (
                    f"Tombol manual {btns[i].text()} dan {btns[j].text()} tumpang tindih"
                )

    win.cleanup()
    win.close()
    win.deleteLater()
    qapp_inst.processEvents()


def test_admin_window_tabs_compact_and_maximized_modes(qapp_inst, populated_db: DatabaseManager):
    """Menguji AdminWindow pada ukuran tersempit (1280x720@150% = 801x421) serta mode Normal/Maximized."""
    win = MainWindow(populated_db)
    win._open_admin_window()
    adm = win.admin_window
    adm.show()

    # 1. Mode sempit (simulasi 1280x720 @ 150%)
    adm.resize(801, 421)
    qapp_inst.processEvents()

    for idx in range(6):
        adm._on_nav_clicked(idx)
        qapp_inst.processEvents()

    # Periksa HistoryPage tidak tumpang tindih
    adm._on_nav_clicked(3)
    qapp_inst.processEvents()
    hp = adm.history_page
    assert not hp.cmb_status.geometry().intersects(hp.btn_apply.geometry())
    assert not hp.btn_apply.geometry().intersects(hp.btn_reset.geometry())
    assert not hp.date_end.geometry().intersects(hp.txt_search.geometry())

    # Periksa SettingsPage tombol Tes Suara & Segarkan tidak terpotong ke luar parent
    adm._on_nav_clicked(5)
    qapp_inst.processEvents()
    sp = adm.settings_page
    assert sp.btn_test_audio.geometry().right() <= sp.btn_test_audio.parentWidget().width()

    # 2. Mode Maximize & Restore
    adm._toggle_maximize_restore()
    qapp_inst.processEvents()
    assert adm.isMaximized()
    adm._toggle_maximize_restore()
    qapp_inst.processEvents()
    assert not adm.isMaximized()

    win.cleanup()
    win.close()
    win.deleteLater()
    qapp_inst.processEvents()


def test_dialogs_adapt_under_windows_text_scaling(qapp_inst, populated_db: DatabaseManager):
    """Memastikan dialog tidak memotong tombol saat font sistem diperbesar (simulasi Text Scaling 140%)."""
    orig_font = qapp_inst.font()
    try:
        scaled_font = QFont(orig_font)
        scaled_font.setPointSizeF(orig_font.pointSizeF() * 1.4 if orig_font.pointSizeF() > 0 else 12.6)
        qapp_inst.setFont(scaled_font)

        from src.database.repositories import SettingsRepository
        auth = AuthService(SettingsRepository(populated_db))
        for dlg in (
            LoginDialog(auth),
            SetupPasswordDialog(auth, is_initial=True),
            ProfileDialog(),
            AudioEditDialog(),
            BatchCopyDayDialog("Senin"),
        ):
            dlg.show()
            qapp_inst.processEvents()
            assert dlg.height() >= dlg.sizeHint().height() - 2
            dlg.close()
            dlg.deleteLater()
        qapp_inst.processEvents()
    finally:
        qapp_inst.setFont(orig_font)
        qapp_inst.processEvents()


def test_manifest_dpi_awareness_and_required_assets():
    """Memastikan manifest DPI PerMonitorV2 dan seluruh aset gambar/suara bawaan tersedia."""
    base_dir = Path("D:/BelOtomatisSekolah")
    manifest_file = base_dir / "kronabel.manifest"
    assert manifest_file.exists()
    manifest_text = manifest_file.read_text(encoding="utf-8")
    assert "PerMonitorV2" in manifest_text
    assert "<dpiAware" in manifest_text

    assets_dir = get_assets_dir()
    for required_asset in (
        "app_icon.ico",
        "app_icon.png",
        "clock_bg_clean.png",
        "admin_sidebar_pendopo.png",
        "sounds/chime_default.wav",
    ):
        assert (assets_dir / required_asset).exists(), f"Aset penting hilang: {required_asset}"
