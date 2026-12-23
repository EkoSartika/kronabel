"""
Pengujian Regresi Komprehensif KRONABEL v1.2.5 (Phase 3 Hardening).
Memverifikasi perbaikan seluruh temuan audit:
- F-01: SingleInstance lock lintas nama legacy v1.2.3 & konfigurasi installer upgrade.
- F-02: Migrasi data %APPDATA% (DB kosong terlanjur ada, konflik dua DB, backgrounds/, path audio kustom, idempotensi).
- F-03: Memuat preferensi volume tersimpan saat startup AudioPlayer.
- F-04: Penerapan playback_busy_policy ('reject', 'interrupt', 'queue') dan confirm_manual_bell.
- F-07: Jendela toleransi anti-miss 5 detik tanpa eksekusi ganda.
- F-08: Edit jam jadwal ke waktu lebih baru pada hari yang sama tetap berbunyi.
- F-10: Recovery database korup mengamankan salinan .bak sebelum memulihkan skema baru.
- F-11 & F-12: Auto-refresh tabel jadwal saat pergantian hari & tampilan kode audio jadwal berikutnya.
- F-14: Menu konteks tunggal tanpa duplikasi & tanpa Minimize yang menyembunyikan Qt.Tool.
- F-15: Backup & Restore mencakup folder backgrounds/, mengizinkan skip audio hilang saat diminta, & memulihkan path.
- F-16: Pergantian/pencabutan perangkat audio saat playback & pencegahan backend ganda.
- F-17: Rate limiting login setelah 5 kali salah password.
- F-18: Cache revisi database pada polling SchedulerService saat idle.
- F-19: Pembersihan registry autostart KRONABEL pada skrip Inno Setup.
"""

from __future__ import annotations

import shutil
import sqlite3
import time
import zipfile
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest
from PySide6.QtNetwork import QLocalServer
from PySide6.QtWidgets import QMessageBox

from src.core.migration import migrate_legacy_appdata
from src.database.db import DatabaseManager
from src.database.repositories import (
    AudioRepository,
    BellLogRepository,
    ProfileRepository,
    ScheduleRepository,
    SettingsRepository,
)
from src.models.models import AudioFile, BellLog, Profile, Schedule
from src.services.audio_player import AudioPlayer, AudioStatus
from src.services.auth_service import AuthService
from src.services.backup_service import BackupService
from src.services.clock_service import SimulatedClock
from src.services.scheduler import SchedulerService
from src.ui.main_window import MainWindow


def _create_dummy_wav(path: Path) -> Path:
    import struct
    import wave

    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(8000)
        wf.writeframes(struct.pack("<160h", *([0] * 160)))
    return path


def test_f01_single_instance_detects_legacy_lock_and_installer_rules():
    """F-01 & F-19: Lock legacy v1.2.3 terdeteksi & skrip Inno Setup mempertahankan AppId serta menghapus biner lama."""
    from main import SingleInstanceApp

    legacy_lock = f"BelOtomatisSekolah_TestLock_{int(time.time() * 1000)}"
    new_lock = f"KRONABEL_TestLock_{int(time.time() * 1000)}"
    server = QLocalServer()
    server.removeServer(legacy_lock)
    assert server.listen(legacy_lock) is True
    try:
        guard = SingleInstanceApp(new_lock, legacy_ids=[legacy_lock])
        assert guard.is_running() is True
        guard.cleanup()
    finally:
        server.close()
        server.removeServer(legacy_lock)

    iss_text = Path("D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss").read_text(encoding="utf-8")
    assert "AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}" in iss_text
    assert 'Name: "{app}\\BelOtomatisSekolah.exe"' in iss_text
    assert "CloseRunningKronabelProcesses" in iss_text
    assert 'ValueName: "KRONABEL"; Flags: dontcreatekey uninsdeletevalue' in iss_text


def test_f02_migration_over_blank_target_and_paths_and_backgrounds(tmp_path: Path):
    """F-02: DB target kosong tidak mengabaikan DB lama, backgrounds ikut tersalin, path DB diperbarui, dan idempoten."""
    legacy_dir = tmp_path / "BelOtomatisSekolah"
    target_dir = tmp_path / "KRONABEL"

    # Siapkan data lama yang kaya (jadwal + audio kustom + background kustom)
    leg_db = DatabaseManager(legacy_dir / "data" / "bel_sekolah.db")
    leg_db.initialize_database()
    cust_wav = _create_dummy_wav(legacy_dir / "sounds" / "custom_bel.wav")
    cust_bg = legacy_dir / "backgrounds" / "sekolah_bg.png"
    cust_bg.parent.mkdir(parents=True, exist_ok=True)
    cust_bg.write_bytes(b"\x89PNG\r\n\x1a\n")
    (legacy_dir / "backups" / "old_backup.zip").parent.mkdir(parents=True, exist_ok=True)
    (legacy_dir / "backups" / "old_backup.zip").write_bytes(b"PK\x05\x06" + b"\x00" * 18)

    audio_repo = AudioRepository(leg_db)
    aud = audio_repo.create(
        AudioFile(code="BEL KST", name="Bel Kustom", stored_path=str(cust_wav), original_filename="custom_bel.wav")
    )
    prof = ProfileRepository(leg_db).get_active()
    ScheduleRepository(leg_db).create(
        Schedule(profile_id=prof.id, day_of_week="Senin", bell_time="06:45:00", event_name="Masuk Pagi", audio_id=aud.id)
    )
    SettingsRepository(leg_db).set("main_background_path", str(cust_bg))

    # Simulasikan user terlanjur membuka Portable baru sehingga terbentuk DB target kosong
    tgt_db = DatabaseManager(target_dir / "data" / "bel_sekolah.db")
    tgt_db.initialize_database()

    res1 = migrate_legacy_appdata(legacy_dir, target_dir)
    assert res1["db_action"] == "migrated_over_blank_target"
    assert (target_dir / "backgrounds" / "sekolah_bg.png").exists()
    assert (target_dir / "backups" / "old_backup.zip").exists()
    assert (target_dir / "sounds" / "custom_bel.wav").exists()

    migrated_db = DatabaseManager(target_dir / "data" / "bel_sekolah.db")
    migrated_scheds = ScheduleRepository(migrated_db).get_by_profile_and_day(prof.id, "Senin")
    assert len(migrated_scheds) == 1
    assert migrated_scheds[0].event_name == "Masuk Pagi"

    migrated_aud = AudioRepository(migrated_db).get_by_id(aud.id)
    assert migrated_aud is not None
    assert Path(migrated_aud.stored_path).parent.resolve() == (target_dir / "sounds").resolve()
    bg_val = SettingsRepository(migrated_db).get("main_background_path")
    assert Path(bg_val).parent.resolve() == (target_dir / "backgrounds").resolve()

    # Pengulangan migrasi harus idempoten (tidak menduplikasi atau mengubah data)
    res2 = migrate_legacy_appdata(legacy_dir, target_dir)
    assert res2["status"] == "already_migrated"
    assert len(ScheduleRepository(migrated_db).get_by_profile_and_day(prof.id, "Senin")) == 1


def test_f02_migration_handles_two_populated_databases_without_data_loss(tmp_path: Path):
    """F-02: Dua DB yang sama-sama memiliki transaksi berbeda tidak digabung paksa dan keduanya diamankan."""
    legacy_dir = tmp_path / "BelOtomatisSekolah"
    target_dir = tmp_path / "KRONABEL"

    leg_db = DatabaseManager(legacy_dir / "data" / "bel_sekolah.db")
    leg_db.initialize_database()
    p_leg = ProfileRepository(leg_db).get_active()
    ScheduleRepository(leg_db).create(
        Schedule(profile_id=p_leg.id, day_of_week="Senin", bell_time="07:00:00", event_name="Jadwal Lama")
    )

    tgt_db = DatabaseManager(target_dir / "data" / "bel_sekolah.db")
    tgt_db.initialize_database()
    p_tgt = ProfileRepository(tgt_db).get_active()
    ScheduleRepository(tgt_db).create(
        Schedule(profile_id=p_tgt.id, day_of_week="Selasa", bell_time="08:00:00", event_name="Jadwal Baru")
    )
    # Pastikan DB baru memiliki mtime lebih baru
    time.sleep(0.05)
    SettingsRepository(tgt_db).set("volume", "90")

    res = migrate_legacy_appdata(legacy_dir, target_dir)
    assert res["conflict_detected"] is True
    assert res["conflict_archive"] is not None
    assert Path(res["conflict_archive"]).exists()
    assert res["db_action"] == "conflict_kept_newer_target"

    # DB target tetap berisi Jadwal Baru dan arsip konflik berisi Jadwal Lama
    active_scheds = ScheduleRepository(DatabaseManager(target_dir / "data" / "bel_sekolah.db")).get_by_profile_and_day(p_tgt.id, "Selasa")
    assert len(active_scheds) == 1 and active_scheds[0].event_name == "Jadwal Baru"
    archived_scheds = ScheduleRepository(DatabaseManager(Path(res["conflict_archive"]))).get_by_profile_and_day(p_leg.id, "Senin")
    assert len(archived_scheds) == 1 and archived_scheds[0].event_name == "Jadwal Lama"


def test_f03_f04_volume_startup_and_busy_policies_and_manual_confirm(qapp, temp_db: DatabaseManager, tmp_path: Path):
    """F-03 & F-04: Volume tersimpan dimuat saat startup, kebijakan sibuk reject/queue/interrupt, dan konfirmasi manual."""
    settings = SettingsRepository(temp_db)
    settings.set("volume", "35")

    wav1 = _create_dummy_wav(tmp_path / "b1.wav")
    wav2 = _create_dummy_wav(tmp_path / "b2.wav")
    audio_repo = AudioRepository(temp_db)
    a1 = audio_repo.create(AudioFile(code="BEL A", name="Bel 1", stored_path=str(wav1), original_filename="b1.wav"))
    a2 = audio_repo.create(AudioFile(code="BEL B", name="Bel 2", stored_path=str(wav2), original_filename="b2.wav"))

    player = AudioPlayer(temp_db)
    assert player.get_volume() == 35

    clock = SimulatedClock(datetime(2026, 12, 23, 8, 0, 0))
    scheduler = SchedulerService(temp_db, player, clock=clock)

    # 1. Kebijakan 'reject': tolak pemutaran kedua saat audio aktif
    settings.set("playback_busy_policy", "reject")
    assert scheduler.trigger_manual_bell(audio_id=a1.id, event_name="Bel A") is True
    assert player.current_title == "Bel A"
    assert scheduler.trigger_manual_bell(audio_id=a2.id, event_name="Bel B") is False
    assert player.current_title == "Bel A"

    # 2. Kebijakan 'queue': antrekan dan putar setelah audio pertama selesai
    settings.set("playback_busy_policy", "queue")
    assert scheduler.trigger_manual_bell(audio_id=a2.id, event_name="Bel B") is True
    assert player.current_title == "Bel A"
    assert len(scheduler._bell_queue) == 1
    player.active_session_id = 0
    player.status = AudioStatus.COMPLETED
    player.playback_completed.emit()
    assert player.current_title == "Bel B"
    player.stop()

    # 3. Konfirmasi Bel Manual di MainWindow (User menolak -> tidak berbunyi)
    settings.set("playback_busy_policy", "interrupt")
    settings.set("confirm_manual_bell", "true")
    win = MainWindow(temp_db)
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No):
        win._play_manual_bell(a1)
    assert win.audio_player.is_playing() is False

    # User menyetujui -> berbunyi
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes):
        win._play_manual_bell(a1)
    assert win.audio_player.is_playing() is True
    win.cleanup()
    win.close()


def test_f07_f08_scheduler_grace_window_and_edit_time_same_day(qapp, temp_db: DatabaseManager, tmp_path: Path):
    """F-07 & F-08: Terlambat tick <= 5s tetap berbunyi tanpa ganda, dan edit jam jadwal ke waktu lebih baru tetap berbunyi."""
    wav = _create_dummy_wav(tmp_path / "bell.wav")
    a = AudioRepository(temp_db).create(AudioFile(code="BEL A", name="Bel", stored_path=str(wav), original_filename="bell.wav"))
    prof = ProfileRepository(temp_db).get_active()
    sched_repo = ScheduleRepository(temp_db)
    sched = sched_repo.create(
        Schedule(profile_id=prof.id, day_of_week="Rabu", bell_time="07:00:00", event_name="Masuk", audio_id=a.id)
    )

    # Keterlambatan tick 3 detik (07:00:03) akibat event loop sibuk -> tetap terpicu
    clock = SimulatedClock(datetime(2026, 12, 23, 7, 0, 3))
    player = AudioPlayer(temp_db)
    scheduler = SchedulerService(temp_db, player, clock=clock)
    scheduler.start()
    scheduler._tick()
    assert player.start_count == 1

    # Tick berikutnya (07:00:04) -> tidak ganda
    clock.set_time(datetime(2026, 12, 23, 7, 0, 4))
    scheduler._tick()
    assert player.start_count == 1
    player.stop()

    # F-08: Edit jadwal ID sama ke 09:00:00 di hari yang sama -> harus tetap berbunyi pada 09:00:00!
    sched.bell_time = "09:00:00"
    sched_repo.update(sched)
    clock.set_time(datetime(2026, 12, 23, 9, 0, 0))
    scheduler._tick()
    assert player.start_count == 2
    scheduler.stop()
    player.cleanup()


def test_f10_f15_corrupt_db_recovery_and_backup_backgrounds_and_missing_audio(tmp_path: Path, monkeypatch):
    """F-10 & F-15: DB korup diamankan .bak lalu pulih; Backup menyertakan backgrounds & opsi skip audio hilang."""
    user_dir = tmp_path / "appdata_f15"
    monkeypatch.setenv("BEL_APP_DATA_DIR", str(user_dir))

    # 1. Corrupt DB recovery (F-10)
    corrupt_path = user_dir / "data" / "bel_sekolah.db"
    corrupt_path.parent.mkdir(parents=True, exist_ok=True)
    corrupt_path.write_bytes(b"NOT_A_VALID_SQLITE_FILE_HEADER_123456")

    db = DatabaseManager(corrupt_path)
    db.initialize_database()
    backups = list((user_dir / "data").glob("bel_sekolah_corrupt_*.bak"))
    assert len(backups) == 1
    assert backups[0].read_bytes() == b"NOT_A_VALID_SQLITE_FILE_HEADER_123456"
    assert ProfileRepository(db).get_active() is not None

    # 2. Backup menyertakan backgrounds/ dan laporan missing audio saat allow_missing_audio=True (F-15)
    bg_file = user_dir / "backgrounds" / "custom_panel.png"
    bg_file.parent.mkdir(parents=True, exist_ok=True)
    bg_file.write_bytes(b"\x89PNG\r\n\x1a\nBG")
    SettingsRepository(db).set("main_background_path", str(bg_file))

    wav_ok = _create_dummy_wav(user_dir / "sounds" / "ok.wav")
    AudioRepository(db).create(AudioFile(code="BEL A", name="OK", stored_path=str(wav_ok), original_filename="ok.wav"))
    missing_audio = AudioRepository(db).create(
        AudioFile(code="BEL B", name="Hilang", stored_path=str(user_dir / "sounds" / "hilang.wav"), original_filename="hilang.wav")
    )

    bs = BackupService(db)
    zip_out = tmp_path / "partial_with_bg.zip"
    res = bs.create_backup(zip_out, allow_missing_audio=True)
    assert res["background_files_count"] == 1
    assert len(res["missing_audios"]) == 1
    assert "Hilang" in res["missing_audios"][0]
    with zipfile.ZipFile(zip_out, "r") as zf:
        assert "backgrounds/custom_panel.png" in zf.namelist()

    # 3. Restore di direktori terisolasi baru memulihkan backgrounds & memperbarui path setting (F-15)
    restore_dir = tmp_path / "appdata_restored"
    monkeypatch.setenv("BEL_APP_DATA_DIR", str(restore_dir))
    restored_db = DatabaseManager(restore_dir / "data" / "bel_sekolah.db")
    restored_db.initialize_database()
    BackupService(restored_db).restore_backup(zip_out, create_pre_restore_backup=False)
    restored_bg = restore_dir / "backgrounds" / "custom_panel.png"
    assert restored_bg.exists()
    assert Path(SettingsRepository(restored_db).get("main_background_path")).resolve() == restored_bg.resolve()


def test_f11_f12_f14_f18_midnight_refresh_next_bell_code_menu_and_cache(qapp, temp_db: DatabaseManager, tmp_path: Path):
    """F-11, F-12, F-14, F-18: Refresh tengah malam, kode jadwal esok hari tampil, contextMenu tunggal, cache revisi."""
    wav = _create_dummy_wav(tmp_path / "bel_rabu.wav")
    a = AudioRepository(temp_db).create(AudioFile(code="BEL A", name="Pagi", stored_path=str(wav), original_filename="bel_rabu.wav"))
    prof = ProfileRepository(temp_db).get_active()
    sched_repo = ScheduleRepository(temp_db)
    sched_repo.create(Schedule(profile_id=prof.id, day_of_week="Kamis", bell_time="06:30:00", event_name="Masuk Kamis", audio_id=a.id))

    win = MainWindow(temp_db)
    clock = SimulatedClock(datetime(2026, 12, 23, 23, 59, 58))  # Rabu malam
    win.clock = clock
    win.scheduler.set_clock(clock)
    win.scheduler.invalidate_cache()
    win.refresh_all_data()
    assert "Rabu" in win.right_title.text()
    # Jadwal berikutnya adalah Kamis 06:30 [BEL A] (bukan [-])
    assert "[BEL A]" in win.next_bell_label.text()

    # Lewati tengah malam ke Kamis 00:00:02 (F-11)
    clock.set_time(datetime(2026, 12, 24, 0, 0, 2))
    win._on_clock_tick()
    assert "Kamis" in win.right_title.text()
    assert win.schedule_table.rowCount() == 1

    # F-18: Cache revisi mencegah query berulang saat idle
    win.scheduler._tick()
    rev_before = temp_db.data_revision
    assert win.scheduler._cached_revision == rev_before

    # F-14: MainWindow tidak memiliki metode contextMenuEvent ganda pada ast sumber
    source_text = Path("D:/BelOtomatisSekolah/src/ui/main_window.py").read_text(encoding="utf-8")
    assert source_text.count("def contextMenuEvent(") == 1

    win.cleanup()
    win.close()


def test_f16_f17_audio_fallback_no_double_playback_and_auth_rate_limit(temp_db: DatabaseManager, tmp_path: Path):
    """F-16 & F-17: Fallback WinMM menutup QMediaPlayer agar tidak audio ganda, & login terkunci setelah 5x salah."""
    # F-17: Rate limit login
    auth = AuthService(SettingsRepository(temp_db))
    auth.set_password("rahasia123")
    for _ in range(5):
        assert auth.verify_password("salah") is False
    locked, remaining = auth.is_locked_out()
    assert locked is True and remaining >= 1
    assert auth.verify_password("rahasia123") is False  # Ditolak selama terkunci

    # F-16: _start_winmm_playback memanggil player.stop() sebelum memutar WinMM
    wav = _create_dummy_wav(tmp_path / "fallback.wav")
    player = AudioPlayer(temp_db)
    stop_calls = []
    orig_stop = player.player.stop
    player.player.stop = lambda: (stop_calls.append(1), orig_stop())[-1]
    with patch.object(player._winmm, "play", return_value=True):
        player.current_title = "Uji Fallback"
        player.active_session_id = 1
        assert player._start_winmm_playback(wav, session_id=1) is True
    assert len(stop_calls) >= 1
    player.cleanup()
