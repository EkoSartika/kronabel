"""
Manajer Database SQLite Bel Otomatis Sekolah
Menangani inisialisasi schema, koneksi, migrasi, transaksi, dan penanganan database rusak.
"""

from __future__ import annotations

import logging
import os
import shutil
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Generator, Optional

from src.core.config import get_assets_dir, get_audio_storage_dir, get_db_path

logger = logging.getLogger(__name__)

# Manifest pemetaan bawaan deterministik (sumber kebenaran tunggal untuk instalasi baru).
# Urutan kode tidak pernah bergantung pada os.listdir(), glob(), atau urutan filesystem.
DEFAULT_BEL_TEMPLATES: tuple[tuple[str, str, str], ...] = (
    ("BEL A", "Jam Pelajaran 1", "Jam Pelajaran 1.mp3"),
    ("BEL B", "Jam Pelajaran 2", "Jam Pelajaran 2.mp3"),
    ("BEL C", "Jam Pelajaran 3", "Jam Pelajaran 3.mp3"),
    ("BEL D", "Jam Pelajaran 4", "Jam Pelajaran 4.mp3"),
    ("BEL E", "Jam Pelajaran 5", "Jam Pelajaran 5.mp3"),
    ("BEL F", "Jam Pelajaran 6", "Jam Pelajaran 6.mp3"),
    ("BEL G", "Jam Pelajaran 7", "Jam Pelajaran 7.mp3"),
    ("BEL H", "Jam Pelajaran 8", "Jam Pelajaran 8.mp3"),
    ("BEL I", "Jam Pelajaran 9", "Jam Pelajaran 9.mp3"),
    ("BEL J", "Istirahat", "Istirahat.mp3"),
    ("BEL K", "Upacara Bendera", "Upacara Senin.mp3"),
    ("BEL L", "Sholat Dhuha", "Sholat Dhuha.mp3"),
    ("BEL M", "Sholat Dzuhur", "Sholat Dzuhur.mp3"),
    ("BEL N", "Baca Tulis Qur'an", ""),
)

DEFAULT_TES_TEMPLATES: tuple[tuple[str, str, str], ...] = (
    ("TES 1", "Akhir Pelajaran", "Akhir Pelajaran.mp3"),
    ("TES 2", "Akhir Pekan", "Akhir Pekan.mp3"),
    ("Tes 3", "Tes Audio 3", ""),
    ("Tes 4", "Tes Audio 4", ""),
    ("Tes 5", "Tes Audio 5", ""),
)

DEFAULT_AUDIO_TEMPLATES: tuple[tuple[str, str, str], ...] = (
    DEFAULT_BEL_TEMPLATES + DEFAULT_TES_TEMPLATES
)

# Pola seed lama (bug v1.2.2-v1.2.5) untuk deteksi aman database bawaan yang belum pernah disentuh.
LEGACY_BUGGY_AUDIO_TEMPLATES: tuple[tuple[str, str, str], ...] = (
    ("BEL A", "Upacara Senin", "Upacara Senin.mp3"),
    ("BEL B", "Jam Pelajaran 1", "Jam Pelajaran 1.mp3"),
    ("BEL C", "Jam Pelajaran 2", "Jam Pelajaran 2.mp3"),
    ("BEL D", "Jam Pelajaran 3", "Jam Pelajaran 3.mp3"),
    ("BEL E", "Jam Pelajaran 4", "Jam Pelajaran 4.mp3"),
    ("BEL F", "Jam Pelajaran 5", "Jam Pelajaran 5.mp3"),
    ("BEL G", "Jam Pelajaran 6", "Jam Pelajaran 6.mp3"),
    ("BEL H", "Jam Pelajaran 7", "Jam Pelajaran 7.mp3"),
    ("BEL I", "Jam Pelajaran 8", "Jam Pelajaran 8.mp3"),
    ("BEL J", "Jam Pelajaran 9", "Jam Pelajaran 9.mp3"),
    ("BEL K", "Istirahat", "Istirahat.mp3"),
    ("BEL L", "Sholat Dhuha", "Sholat Dhuha.mp3"),
    ("BEL M", "Sholat Dzuhur", "Sholat Dzuhur.mp3"),
    ("BEL N", "Akhir Pelajaran", "Akhir Pelajaran.mp3"),
    ("TES 1", "Akhir Pekan", "Akhir Pekan.mp3"),
    ("TES 2", "Tes Audio 2", "chime_default.wav"),
    ("TES 3", "Tes Audio 3", "chime_default.wav"),
    ("TES 4", "Tes Audio 4", "chime_default.wav"),
    ("TES 5", "Tes Audio 5", "chime_default.wav"),
)

SCHEMA_SQL = """
-- Aktifkan Foreign Keys
PRAGMA foreign_keys = ON;

-- Tabel Profil Jam Pelajaran
CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Tabel File Audio Bel
CREATE TABLE IF NOT EXISTS audio_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE,
    name TEXT NOT NULL,
    stored_path TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    duration_seconds REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL
);

-- Tabel Jadwal Bel
CREATE TABLE IF NOT EXISTS schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    day_of_week TEXT NOT NULL,
    bell_time TEXT NOT NULL,
    event_name TEXT NOT NULL,
    audio_id INTEGER,
    is_enabled INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (audio_id) REFERENCES audio_files(id) ON DELETE SET NULL,
    CONSTRAINT uq_schedule_time UNIQUE (profile_id, day_of_week, bell_time)
);

-- Indeks untuk pencarian cepat jadwal aktif per hari dan waktu
CREATE INDEX IF NOT EXISTS idx_schedules_day_time ON schedules(profile_id, day_of_week, bell_time);

-- Tabel Riwayat Pembunyian Bel
CREATE TABLE IF NOT EXISTS bell_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    schedule_id INTEGER,
    scheduled_at TEXT,
    executed_at TEXT NOT NULL,
    event_name TEXT NOT NULL,
    execution_mode TEXT NOT NULL, -- 'OTOMATIS' atau 'MANUAL'
    status TEXT NOT NULL,         -- 'requested', 'playing', 'completed', 'failed', 'missed', 'interrupted'
    message TEXT,
    FOREIGN KEY (schedule_id) REFERENCES schedules(id) ON DELETE SET NULL
);

-- Indeks untuk riwayat
CREATE INDEX IF NOT EXISTS idx_bell_logs_executed_at ON bell_logs(executed_at);
CREATE INDEX IF NOT EXISTS idx_bell_logs_schedule ON bell_logs(schedule_id, scheduled_at);

-- Tabel Pengaturan Aplikasi
CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


class DatabaseManager:
    """Manajer koneksi SQLite yang thread-safe dengan isolasi transaksi."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path) if db_path else get_db_path()
        self.data_revision: int = 0

    def bump_revision(self) -> None:
        self.data_revision += 1

    def get_connection(self) -> sqlite3.Connection:
        """Membuka koneksi ke database SQLite dengan konfigurasi optimal."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn: Optional[sqlite3.Connection] = None
        try:
            conn = sqlite3.connect(
                str(self.db_path),
                timeout=20.0,
                check_same_thread=False
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            # Validasi cepat header & skema agar file korup langsung terdeteksi
            conn.execute("SELECT name FROM sqlite_master LIMIT 1;")
            return conn
        except sqlite3.DatabaseError as e:
            logger.error("Gagal membuka database %s: %s", self.db_path, e)
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass
            self._handle_corrupt_database(e)
            # Coba kembali pada file database bersih setelah salinan korup diamankan
            conn = sqlite3.connect(
                str(self.db_path),
                timeout=20.0,
                check_same_thread=False
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            conn.executescript(SCHEMA_SQL)
            self._seed_default_profiles_if_empty(conn)
            conn.commit()
            return conn

    def _handle_corrupt_database(self, error: Exception) -> None:
        """Menyelamatkan database rusak ke berkas .bak terverifikasi sebelum memulihkan DB baru."""
        if self.db_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = self.db_path.with_name(f"{self.db_path.stem}_corrupt_{timestamp}.bak")
            logger.warning("Mengamankan database rusak ke: %s", backup_path)
            shutil.copy2(self.db_path, backup_path)
            if not backup_path.exists() or backup_path.stat().st_size != self.db_path.stat().st_size:
                raise IOError(f"Gagal memverifikasi backup database korup di {backup_path}")
            for suffix in ("-wal", "-shm"):
                sidecar = self.db_path.with_name(self.db_path.name + suffix)
                if sidecar.exists():
                    shutil.copy2(sidecar, backup_path.with_name(backup_path.name + suffix))
                    sidecar.unlink()
            self.db_path.unlink()

    @contextmanager
    def session(self) -> Generator[sqlite3.Connection, None, None]:
        """Context manager untuk transaksi database."""
        conn = self.get_connection()
        try:
            yield conn
            changes = conn.total_changes
            conn.commit()
            if changes > 0:
                self.bump_revision()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_database(self) -> None:
        """Membuat tabel dan indeks jika belum ada, serta mengisi default awal."""
        with self.session() as conn:
            conn.executescript(SCHEMA_SQL)
            self._run_migrations_if_needed(conn)
            self._seed_default_profiles_if_empty(conn)

    def _run_migrations_if_needed(self, conn: sqlite3.Connection) -> None:
        """Migrasi skema database yang aman dan idempotensial."""
        cursor = conn.cursor()
        # Periksa kolom 'code' di audio_files
        cursor.execute("PRAGMA table_info(audio_files)")
        columns = [row["name"] for row in cursor.fetchall()]
        if "code" not in columns:
            logger.info("Migrasi skema: Menambahkan kolom 'code' ke tabel audio_files")
            cursor.execute("ALTER TABLE audio_files ADD COLUMN code TEXT")

        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_audio_files_code ON audio_files(code)")

        # Konversi kode lagu yang berformat numerik 'BEL 1', 'BEL 2', ... ke alfabet 'BEL A', 'BEL B', ...
        cursor.execute("SELECT id, code FROM audio_files ORDER BY id ASC")
        rows = cursor.fetchall()
        for idx, row in enumerate(rows):
            current_code = row["code"]
            num = idx
            letters = ""
            while num >= 0:
                letters = chr(65 + (num % 26)) + letters
                num = (num // 26) - 1
            target_code = f"BEL {letters}"

            # Jika kode kosong atau berformat 'BEL <angka>'
            if not current_code or (current_code.startswith("BEL ") and current_code[4:].isdigit()):
                # Periksa apakah target_code sudah dipakai baris lain
                existing = cursor.execute("SELECT id FROM audio_files WHERE UPPER(code) = ? AND id != ?", (target_code.upper(), row["id"])).fetchone()
                if not existing:
                    cursor.execute("UPDATE audio_files SET code = ? WHERE id = ?", (target_code, row["id"]))

    def seed_default_audio_templates_if_needed(self) -> None:
        """Menyiapkan template audio bawaan BEL A - BEL N serta Tes 1 - Tes 5 jika belum ada."""
        with self.session() as conn:
            self._seed_default_audio_templates(conn)

    def _ensure_default_chime_file(self) -> Path:
        """Menghasilkan berkas audio chime bawaan jika belum ada di folder penyimpanan audio."""
        import math
        import struct
        import wave

        storage_dir = get_audio_storage_dir()
        storage_dir.mkdir(parents=True, exist_ok=True)
        chime_file = storage_dir / "chime_default.wav"
        if not chime_file.exists():
            sample_rate = 22050
            duration = 1.2
            num_samples = int(sample_rate * duration)
            with wave.open(str(chime_file), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                frames = bytearray()
                for i in range(num_samples):
                    t = i / sample_rate
                    if t < 0.5:
                        freq = 523.25
                        decay = math.exp(-t * 4.0)
                    else:
                        freq = 659.25
                        decay = math.exp(-(t - 0.5) * 3.5)
                    sample = int(32767.0 * 0.7 * decay * math.sin(2.0 * math.pi * freq * t))
                    sample = max(-32768, min(32767, sample))
                    frames.extend(struct.pack("<h", sample))
                wf.writeframes(frames)
        return chime_file

    def _resolve_template_audio_file(
        self,
        mp3_filename: str,
        bundled_sounds_dir: Path,
        storage_dir: Path,
        chime_path: Path,
    ) -> Path:
        """Menentukan berkas audio template berdasarkan nama file eksplisit tanpa enumerasi direktori."""
        if not mp3_filename:
            return chime_path
        src_mp3 = bundled_sounds_dir / mp3_filename
        dst_mp3 = storage_dir / mp3_filename
        if src_mp3.exists() and not dst_mp3.exists():
            try:
                shutil.copy2(src_mp3, dst_mp3)
            except Exception as e:
                logger.warning("Gagal menyalin MP3 bawaan %s: %s", mp3_filename, e)
        if dst_mp3.exists():
            return dst_mp3
        return chime_path

    def _is_untouched_legacy_seed_db(
        self,
        conn: sqlite3.Connection,
        existing_rows: list[sqlite3.Row],
    ) -> bool:
        """
        Memastikan secara ketat bahwa database berasal murni dari seed bawaan lama
        yang belum pernah memiliki jadwal, riwayat bel, lagu kustom, atau perubahan nama/kode.
        """
        if len(existing_rows) != len(LEGACY_BUGGY_AUDIO_TEMPLATES):
            return False

        cursor = conn.cursor()
        schedules_count = int(cursor.execute("SELECT COUNT(*) FROM schedules").fetchone()[0])
        logs_count = int(cursor.execute("SELECT COUNT(*) FROM bell_logs").fetchone()[0])
        if schedules_count > 0 or logs_count > 0:
            return False

        legacy_by_code = {
            code.upper(): (name, fname)
            for code, name, fname in LEGACY_BUGGY_AUDIO_TEMPLATES
        }
        seen_codes: set[str] = set()
        for row in existing_rows:
            code_u = str(row["code"] or "").strip().upper()
            if code_u not in legacy_by_code or code_u in seen_codes:
                return False
            seen_codes.add(code_u)
            expected_name, expected_fname = legacy_by_code[code_u]
            if str(row["name"] or "").strip() != expected_name:
                return False
            actual_fname = Path(str(row["original_filename"] or row["stored_path"] or "")).name
            if actual_fname not in (expected_fname, "chime_default.wav"):
                return False

        return len(seen_codes) == len(LEGACY_BUGGY_AUDIO_TEMPLATES)

    def _heal_missing_audio_paths(
        self,
        conn: sqlite3.Connection,
        existing_rows: list[sqlite3.Row],
        bundled_sounds_dir: Path,
        storage_dir: Path,
        chime_path: Path,
    ) -> None:
        """Memperbaiki path berkas audio yang hilang di disk tanpa mengubah kode atau nama lagu pengguna."""
        template_files_by_code = {
            code.upper(): mp3_filename
            for code, _name, mp3_filename in DEFAULT_AUDIO_TEMPLATES
        }
        cursor = conn.cursor()
        for row in existing_rows:
            raw_stored = str(row["stored_path"] or "")
            old_stored = Path(raw_stored) if raw_stored else None
            if old_stored and old_stored.exists():
                continue

            candidate_in_storage = storage_dir / old_stored.name if old_stored and old_stored.name else None
            if candidate_in_storage and candidate_in_storage.exists():
                resolved_file = candidate_in_storage
            else:
                orig_name = Path(str(row["original_filename"] or "")).name
                if orig_name and (bundled_sounds_dir / orig_name).exists():
                    resolved_file = self._resolve_template_audio_file(
                        orig_name, bundled_sounds_dir, storage_dir, chime_path
                    )
                else:
                    code_u = str(row["code"] or "").strip().upper()
                    tpl_fname = template_files_by_code.get(code_u, "")
                    resolved_file = self._resolve_template_audio_file(
                        tpl_fname, bundled_sounds_dir, storage_dir, chime_path
                    )

            cursor.execute(
                "UPDATE audio_files SET stored_path = ?, original_filename = ? WHERE id = ?",
                (str(resolved_file), resolved_file.name, row["id"]),
            )

    def _seed_default_audio_templates(self, conn: sqlite3.Connection) -> None:
        """
        Menyiapkan template audio bawaan BEL A - BEL N serta TES 1 - Tes 5 secara deterministik.
        - Instalasi baru (audio_files kosong): menyisipkan manifest kanonis tanpa bergantung pada os.listdir().
        - Instalasi lama murni bawaan tanpa jadwal/riwayat/kustomisasi: dinormalisasi secara aman in-place.
        - Instalasi dengan data pengguna/kustomisasi: seluruh kode, nama, jadwal, profil, dan riwayat dipertahankan utuh.
        """
        cursor = conn.cursor()
        chime_path = self._ensure_default_chime_file()
        storage_dir = get_audio_storage_dir()
        storage_dir.mkdir(parents=True, exist_ok=True)
        bundled_sounds_dir = get_assets_dir() / "sounds"
        now = datetime.now().isoformat()

        existing_rows = cursor.execute(
            "SELECT id, code, name, stored_path, original_filename FROM audio_files ORDER BY id ASC"
        ).fetchall()

        if len(existing_rows) == 0:
            for code, name, mp3_filename in DEFAULT_AUDIO_TEMPLATES:
                target_file = self._resolve_template_audio_file(
                    mp3_filename, bundled_sounds_dir, storage_dir, chime_path
                )
                cursor.execute(
                    """
                    INSERT INTO audio_files (code, name, stored_path, original_filename, duration_seconds, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (code, name, str(target_file), target_file.name, 1.2, now),
                )
            cursor.execute(
                "INSERT OR REPLACE INTO app_settings (key, value) VALUES ('default_audio_seeded', '1')"
            )
            return

        if self._is_untouched_legacy_seed_db(conn, existing_rows):
            logger.info("Normalisasi aman template audio bawaan lama yang belum dikustomisasi.")
            id_by_code = {str(row["code"] or "").strip().upper(): row["id"] for row in existing_rows}
            for legacy_entry, (code, name, mp3_filename) in zip(LEGACY_BUGGY_AUDIO_TEMPLATES, DEFAULT_AUDIO_TEMPLATES):
                legacy_code_u = legacy_entry[0].strip().upper()
                row_id = id_by_code[legacy_code_u]
                target_file = self._resolve_template_audio_file(
                    mp3_filename, bundled_sounds_dir, storage_dir, chime_path
                )
                cursor.execute(
                    """
                    UPDATE audio_files
                    SET code = ?, name = ?, stored_path = ?, original_filename = ?
                    WHERE id = ?
                    """,
                    (code, name, str(target_file), target_file.name, row_id),
                )
            cursor.execute(
                "INSERT OR REPLACE INTO app_settings (key, value) VALUES ('default_audio_seeded', '1')"
            )
            return

        # Database sudah memiliki data/kustomisasi pengguna: pertahankan seluruh pemetaan & perbaiki path yang hilang saja.
        self._heal_missing_audio_paths(conn, existing_rows, bundled_sounds_dir, storage_dir, chime_path)

    def _seed_default_profiles_if_empty(self, conn: sqlite3.Connection) -> None:
        """Inisialisasi profil dasar tanpa mengisi jadwal palsu."""
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS total FROM profiles")
        count = cursor.fetchone()["total"]
        if count == 0:
            now = datetime.now().isoformat()
            default_profiles = [
                ("Reguler", "Profil jadwal kegiatan belajar mengajar harian reguler", 1, now, now),
                ("Ramadan", "Profil jadwal khusus bulan suci Ramadan", 0, now, now),
                ("Ujian", "Profil jadwal khusus periode ujian sekolah / asesmen", 0, now, now),
            ]
            cursor.executemany(
                """
                INSERT INTO profiles (name, description, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                default_profiles
            )
            # Default pengaturan
            cursor.execute(
                """
                INSERT OR IGNORE INTO app_settings (key, value)
                VALUES ('auto_scheduler_enabled', '1'),
                       ('volume', '80')
                """
            )
