"""
Pengujian Regresi FIX-DEFAULT-BELL-SONG-ORDER:
Memastikan urutan & pemetaan kode lagu bel bawaan (BEL A..BEL N, TES 1..Tes 5)
selalu deterministik pada instalasi baru, tahan terhadap urutan filesystem acak,
idempoten, melindungi seluruh data pengguna lama, serta terintegrasi ke jadwal,
bel manual, dan tampilan tabel UI.
"""

from __future__ import annotations

import os
import random
import shutil
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest

from src.database.db import (
    DEFAULT_AUDIO_TEMPLATES,
    LEGACY_BUGGY_AUDIO_TEMPLATES,
    DatabaseManager,
)
from src.database.repositories import (
    AudioRepository,
    BellLogRepository,
    ProfileRepository,
    ScheduleRepository,
)
from src.models.models import AudioFile, BellLog, Profile, Schedule
from src.services.audio_player import AudioPlayer
from src.services.clock_service import SimulatedClock
from src.services.scheduler import SchedulerService
from src.ui.audio_code_page import AudioCodePage
from src.ui.main_window import MainWindow

EXPECTED_REQUIRED_CORE = {
    "BEL A": ("Jam Pelajaran 1", "Jam Pelajaran 1.mp3"),
    "BEL B": ("Jam Pelajaran 2", "Jam Pelajaran 2.mp3"),
    "BEL C": ("Jam Pelajaran 3", "Jam Pelajaran 3.mp3"),
    "BEL D": ("Jam Pelajaran 4", "Jam Pelajaran 4.mp3"),
    "BEL E": ("Jam Pelajaran 5", "Jam Pelajaran 5.mp3"),
    "BEL F": ("Jam Pelajaran 6", "Jam Pelajaran 6.mp3"),
    "BEL G": ("Jam Pelajaran 7", "Jam Pelajaran 7.mp3"),
    "BEL H": ("Jam Pelajaran 8", "Jam Pelajaran 8.mp3"),
    "BEL I": ("Jam Pelajaran 9", "Jam Pelajaran 9.mp3"),
    "BEL J": ("Istirahat", "Istirahat.mp3"),
    "BEL K": ("Upacara Bendera", "Upacara Senin.mp3"),
}


def _make_fake_assets(assets_dir: Path, file_creation_order: list[str] | None = None) -> None:
    sounds_dir = assets_dir / "sounds"
    sounds_dir.mkdir(parents=True, exist_ok=True)
    filenames = file_creation_order or [
        "Jam Pelajaran 1.mp3",
        "Jam Pelajaran 2.mp3",
        "Jam Pelajaran 3.mp3",
        "Jam Pelajaran 4.mp3",
        "Jam Pelajaran 5.mp3",
        "Jam Pelajaran 6.mp3",
        "Jam Pelajaran 7.mp3",
        "Jam Pelajaran 8.mp3",
        "Jam Pelajaran 9.mp3",
        "Istirahat.mp3",
        "Upacara Senin.mp3",
        "Sholat Dhuha.mp3",
        "Sholat Dzuhur.mp3",
        "Akhir Pelajaran.mp3",
        "Akhir Pekan.mp3",
        "Jam Pelajaran 1_BEL_A.mp3",
        "Jam Pelajaran 2_BEL_B.mp3",
        "AAA_Extra_NonDefault.mp3",
    ]
    for fn in filenames:
        (sounds_dir / fn).write_bytes(f"ID3_DUMMY_{fn}".encode("utf-8"))


def test_fresh_database_matches_canonical_manifest(tmp_path: Path):
    """1. Fresh DB: pastikan BEL A..BEL K..BEL N dan TES 1..Tes 5 sesuai manifest deterministik."""
    db_file = tmp_path / "fresh" / "bel_sekolah.db"
    db = DatabaseManager(db_path=db_file)
    db.initialize_database()
    db.seed_default_audio_templates_if_needed()

    repo = AudioRepository(db)
    audios = repo.get_all()
    assert len(audios) == len(DEFAULT_AUDIO_TEMPLATES) == 19

    # Verifikasi pemetaan inti BEL A - BEL K
    by_code = {a.code.upper(): a for a in audios}
    for code, (expected_name, expected_file) in EXPECTED_REQUIRED_CORE.items():
        assert code in by_code
        assert by_code[code].name == expected_name
        assert by_code[code].original_filename == expected_file
        assert Path(by_code[code].stored_path).exists()

    # Verifikasi urutan persis keseluruhan 19 item manifest
    actual_pairs = [(a.code, a.name) for a in audios]
    expected_pairs = [(code, name) for code, name, _ in DEFAULT_AUDIO_TEMPLATES]
    assert actual_pairs == expected_pairs


def test_randomized_filesystem_order_produces_identical_mapping(tmp_path: Path, monkeypatch):
    """2. Randomized file order: berbagai urutan file di folder & os.listdir/glob acak harus identik."""
    base_files = [
        "AAA_Extra_NonDefault.mp3",
        "Upacara Senin.mp3",
        "Istirahat.mp3",
        "Akhir Pekan.mp3",
        "Akhir Pelajaran.mp3",
        "Sholat Dzuhur.mp3",
        "Sholat Dhuha.mp3",
        "Jam Pelajaran 1_BEL_A.mp3",
        "Jam Pelajaran 2_BEL_B.mp3",
        "Jam Pelajaran 9.mp3",
        "Jam Pelajaran 8.mp3",
        "Jam Pelajaran 7.mp3",
        "Jam Pelajaran 6.mp3",
        "Jam Pelajaran 5.mp3",
        "Jam Pelajaran 4.mp3",
        "Jam Pelajaran 3.mp3",
        "Jam Pelajaran 2.mp3",
        "Jam Pelajaran 1.mp3",
    ]

    results = []
    rng = random.Random(20261226)
    real_listdir = os.listdir

    for trial in range(4):
        trial_dir = tmp_path / f"trial_{trial}"
        appdata_dir = trial_dir / "appdata"
        assets_dir = trial_dir / "assets"
        shuffled = list(base_files)
        rng.shuffle(shuffled)
        _make_fake_assets(assets_dir, shuffled)

        def fake_listdir(path="."):
            entries = list(real_listdir(path))
            rng.shuffle(entries)
            return entries

        monkeypatch.setenv("BEL_APP_DATA_DIR", str(appdata_dir))
        monkeypatch.setattr("src.database.db.get_assets_dir", lambda d=assets_dir: d)
        monkeypatch.setattr(os, "listdir", fake_listdir)
        monkeypatch.setattr(
            Path,
            "iterdir",
            lambda self: iter(sorted(os.listdir(self), reverse=(trial % 2 == 0))),
        )

        db = DatabaseManager(db_path=appdata_dir / "data" / "bel_sekolah.db")
        db.initialize_database()
        db.seed_default_audio_templates_if_needed()

        audios = AudioRepository(db).get_all()
        mapping = [(a.code, a.name, a.original_filename) for a in audios]
        results.append(mapping)

    for mapping in results[1:]:
        assert mapping == results[0]

    by_code = {code.upper(): (name, fname) for code, name, fname in results[0]}
    for code, expected in EXPECTED_REQUIRED_CORE.items():
        assert by_code[code] == expected


def test_repeated_initialization_is_idempotent_no_duplicates(tmp_path: Path):
    """3. Repeated initialization: inisialisasi berulang tidak boleh menduplikasi lagu atau kode."""
    db = DatabaseManager(db_path=tmp_path / "repeat" / "bel_sekolah.db")
    for _ in range(3):
        db.initialize_database()
        db.seed_default_audio_templates_if_needed()

    audios = AudioRepository(db).get_all()
    assert len(audios) == 19
    assert len({a.code.upper() for a in audios}) == 19
    assert [(a.code, a.name) for a in audios] == [(c, n) for c, n, _ in DEFAULT_AUDIO_TEMPLATES]


def test_existing_customized_and_populated_db_preserved(tmp_path: Path):
    """4. Existing DB: jadwal, profil, riwayat, lagu kustom, kustomisasi kode, & penghapusan pengguna utuh."""
    appdata = tmp_path / "existing_appdata"
    db = DatabaseManager(db_path=appdata / "data" / "bel_sekolah.db")
    db.initialize_database()

    audio_repo = AudioRepository(db)
    profile_repo = ProfileRepository(db)
    schedule_repo = ScheduleRepository(db)
    log_repo = BellLogRepository(db)

    sounds_dir = appdata / "sounds"
    sounds_dir.mkdir(parents=True, exist_ok=True)
    custom_wav = sounds_dir / "upacara_kustom.wav"
    custom_wav.write_bytes(b"RIFF_CUSTOM_1")
    extra_wav = sounds_dir / "marhaban.wav"
    extra_wav.write_bytes(b"RIFF_CUSTOM_2")

    # Simulasi DB lama milik pengguna yang sudah dikustomisasi (termasuk pemetaan BEL A = Upacara Kustom + hapus Tes 5)
    a1 = audio_repo.create(
        AudioFile(code="BEL A", name="Bel Kustom Pagi", stored_path=str(custom_wav), original_filename="upacara_kustom.wav")
    )
    a2 = audio_repo.create(
        AudioFile(code="APL", name="Lagu Apel Khusus", stored_path=str(extra_wav), original_filename="marhaban.wav")
    )
    extra_profile = profile_repo.create(Profile(name="Ekstrakurikuler", description="Profil Kustom", is_active=False))
    sched = schedule_repo.create(
        Schedule(
            profile_id=extra_profile.id,
            day_of_week="Senin",
            bell_time="07:15:00",
            event_name="Apel Pagi Kustom",
            audio_id=a1.id,
            is_enabled=True,
        )
    )
    log_repo.add_log(
        BellLog(
            schedule_id=sched.id,
            scheduled_at="2026-12-20T07:15:00",
            executed_at="2026-12-20T07:15:01",
            event_name="Apel Pagi Kustom",
            execution_mode="OTOMATIS",
            status="completed",
            message="Sukses",
        )
    )

    # Jalankan ulang startup app (initialize + seed)
    db.initialize_database()
    db.seed_default_audio_templates_if_needed()

    audios_after = audio_repo.get_all()
    assert len(audios_after) == 2
    by_id = {a.id: a for a in audios_after}
    assert by_id[a1.id].code == "BEL A"
    assert by_id[a1.id].name == "Bel Kustom Pagi"
    assert by_id[a2.id].code == "APL"
    assert by_id[a2.id].name == "Lagu Apel Khusus"

    profiles_after = {p.name for p in profile_repo.get_all()}
    assert {"Reguler", "Ramadan", "Ujian", "Ekstrakurikuler"}.issubset(profiles_after)

    scheds_after = schedule_repo.get_by_profile(extra_profile.id)
    assert len(scheds_after) == 1
    assert scheds_after[0].audio_id == a1.id
    assert scheds_after[0].audio_code == "BEL A"
    assert scheds_after[0].audio_name == "Bel Kustom Pagi"

    logs_after = log_repo.get_logs()
    assert len(logs_after) == 1
    assert logs_after[0].event_name == "Apel Pagi Kustom"


def test_legacy_untouched_seed_normalized_only_when_verified(tmp_path: Path):
    """Normalisasi aman berlaku HANYA jika 100% seed bawaan lama tanpa jadwal/riwayat/kustomisasi."""
    # A. Kasus murni seed bawaan lama -> dinormalisasi aman ke manifest baru
    db_clean_legacy = DatabaseManager(db_path=tmp_path / "legacy_clean" / "bel_sekolah.db")
    db_clean_legacy.initialize_database()
    chime = db_clean_legacy._ensure_default_chime_file()
    now = datetime.now().isoformat()
    with db_clean_legacy.session() as conn:
        for code, name, fname in LEGACY_BUGGY_AUDIO_TEMPLATES:
            conn.execute(
                """
                INSERT INTO audio_files (code, name, stored_path, original_filename, duration_seconds, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (code, name, str(chime), fname, 1.2, now),
            )

    db_clean_legacy.seed_default_audio_templates_if_needed()
    normalized = AudioRepository(db_clean_legacy).get_all()
    assert [(a.code, a.name) for a in normalized] == [(c, n) for c, n, _ in DEFAULT_AUDIO_TEMPLATES]

    # B. Kasus DB lama pernah dipakai untuk 1 jadwal -> JANGAN normalisasi (pertahankan apa adanya)
    appdata_used = tmp_path / "legacy_used"
    assets_used = tmp_path / "assets_used"
    _make_fake_assets(assets_used)
    db_used_legacy = DatabaseManager(db_path=appdata_used / "data" / "bel_sekolah.db")
    with patch("src.database.db.get_audio_storage_dir", return_value=appdata_used / "sounds"):
        with patch("src.database.db.get_assets_dir", return_value=assets_used):
            db_used_legacy.initialize_database()
            sounds_u = appdata_used / "sounds"
            sounds_u.mkdir(parents=True, exist_ok=True)
            with db_used_legacy.session() as conn:
                for code, name, fname in LEGACY_BUGGY_AUDIO_TEMPLATES:
                    f = sounds_u / fname
                    f.write_bytes(b"LEGACY_WAV")
                    conn.execute(
                        """
                        INSERT INTO audio_files (code, name, stored_path, original_filename, duration_seconds, created_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (code, name, str(f), fname, 1.2, now),
                    )
            bel_a_old = AudioRepository(db_used_legacy).get_by_code("BEL A")
            reg = ProfileRepository(db_used_legacy).get_active()
            ScheduleRepository(db_used_legacy).create(
                Schedule(
                    profile_id=reg.id,
                    day_of_week="Senin",
                    bell_time="07:00:00",
                    event_name="Jadwal Lama",
                    audio_id=bel_a_old.id,
                )
            )
            db_used_legacy.seed_default_audio_templates_if_needed()

    preserved_bel_a = AudioRepository(db_used_legacy).get_by_code("BEL A")
    assert preserved_bel_a is not None
    assert preserved_bel_a.name == "Upacara Senin"


def test_schedule_integration_points_to_correct_song_by_code(tmp_path: Path):
    """5. Schedule integration: jadwal dengan BEL A, BEL J, BEL K memutar lagu yang tepat."""
    db = DatabaseManager(db_path=tmp_path / "sched_int" / "bel_sekolah.db")
    db.initialize_database()
    db.seed_default_audio_templates_if_needed()

    audio_repo = AudioRepository(db)
    prof = ProfileRepository(db).get_active()
    sched_repo = ScheduleRepository(db)

    bel_a = audio_repo.get_by_code("BEL A")
    bel_j = audio_repo.get_by_code("BEL J")
    bel_k = audio_repo.get_by_code("BEL K")
    assert bel_a and bel_a.name == "Jam Pelajaran 1"
    assert bel_j and bel_j.name == "Istirahat"
    assert bel_k and bel_k.name == "Upacara Bendera"

    sched_repo.create(Schedule(profile_id=prof.id, day_of_week="Senin", bell_time="06:30:00", event_name="Upacara", audio_id=bel_k.id))
    sched_repo.create(Schedule(profile_id=prof.id, day_of_week="Senin", bell_time="07:00:00", event_name="Pelajaran 1", audio_id=bel_a.id))
    sched_repo.create(Schedule(profile_id=prof.id, day_of_week="Senin", bell_time="09:40:00", event_name="Istirahat", audio_id=bel_j.id))

    player = AudioPlayer(db)
    played: list[tuple[str, str]] = []
    player.play_file = lambda path, title="", interrupt=True, mode="OTOMATIS", audio_id=None: (
        played.append((title, Path(path).name)) or True
    )

    clock = SimulatedClock(datetime(2026, 12, 21, 6, 30, 0))  # Senin
    scheduler = SchedulerService(db, player, clock=clock)
    scheduler._evaluate_current_schedules()

    clock.set_time(datetime(2026, 12, 21, 7, 0, 0))
    scheduler._evaluate_current_schedules()

    clock.set_time(datetime(2026, 12, 21, 9, 40, 0))
    scheduler._evaluate_current_schedules()

    assert played == [
        ("Upacara", "Upacara Senin.mp3"),
        ("Pelajaran 1", "Jam Pelajaran 1.mp3"),
        ("Istirahat", "Istirahat.mp3"),
    ]


def test_manual_bell_and_ui_table_match_canonical_order(qapp, tmp_path: Path):
    """6 & 8. Manual bell & UI table: tombol manual dan tabel AudioCodePage sesuai susunan pengembang."""
    db = DatabaseManager(db_path=tmp_path / "ui_test" / "bel_sekolah.db")
    db.initialize_database()
    db.seed_default_audio_templates_if_needed()

    player = AudioPlayer(db)
    page = AudioCodePage(db, player)

    assert page.table.rowCount() == 19
    table_rows = [
        (page.table.item(r, 0).text(), page.table.item(r, 1).text())
        for r in range(page.table.rowCount())
    ]
    assert table_rows == [(c, n) for c, n, _ in DEFAULT_AUDIO_TEMPLATES]

    win = MainWindow(db)
    triggered: list[tuple[int, str, str]] = []
    win.scheduler.trigger_manual_bell = lambda audio_id, event_name, audio_path: (
        triggered.append((audio_id, event_name, Path(audio_path).name)) or True
    )

    # Kumpulkan tombol manual dari grid
    manual_buttons = []
    for idx in range(win.manual_layout.count()):
        w = win.manual_layout.itemAt(idx).widget()
        if w is not None:
            manual_buttons.append(w)

    btn_by_code = {b.text(): b for b in manual_buttons}
    assert list(btn_by_code.keys())[:11] == [f"BEL {chr(65 + i)}" for i in range(11)]
    assert btn_by_code["BEL A"].toolTip() == "BEL A: Jam Pelajaran 1"
    assert btn_by_code["BEL J"].toolTip() == "BEL J: Istirahat"
    assert btn_by_code["BEL K"].toolTip() == "BEL K: Upacara Bendera"

    btn_by_code["BEL A"].click()
    btn_by_code["BEL J"].click()
    btn_by_code["BEL K"].click()

    assert [ev for _id, ev, _fn in triggered] == [
        "Manual [BEL A] Jam Pelajaran 1",
        "Manual [BEL J] Istirahat",
        "Manual [BEL K] Upacara Bendera",
    ]
    assert [fn for _id, _ev, fn in triggered] == [
        "Jam Pelajaran 1.mp3",
        "Istirahat.mp3",
        "Upacara Senin.mp3",
    ]
