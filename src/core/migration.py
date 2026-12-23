"""
Utilitas Migrasi Data Aman (%APPDATA%\\BelOtomatisSekolah -> %APPDATA%\\KRONABEL).
Menangani migrasi folder data pengguna secara idempoten, aman terhadap WAL SQLite,
mencegah penimpaan database yang lebih baru, menyalin sounds/backups/backgrounds,
mendeteksi konflik dua database tanpa penggabungan paksa, serta memperbarui path
berkas audio & gambar latar kustom ke direktori baru.
"""

from __future__ import annotations

import hashlib
import json
import logging
import shutil
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

logger = logging.getLogger(__name__)

MIGRATION_VERSION = 2
MARKER_FILENAME = ".legacy_migration_done.json"


def _copy_db_safely_to_temp(db_path: Path, tmp_dir: Path) -> Path:
    """Menyalin file DB (beserta -wal/-shm jika ada) ke folder sementara agar DB sumber tidak pernah tersentuh."""
    tmp_db = tmp_dir / db_path.name
    shutil.copy2(db_path, tmp_db)
    for suffix in ("-wal", "-shm"):
        sidecar = db_path.with_name(db_path.name + suffix)
        if sidecar.exists():
            shutil.copy2(sidecar, tmp_db.with_name(tmp_db.name + suffix))
    return tmp_db


def _inspect_db_state(db_path: Path) -> Dict[str, Any]:
    """Menginspeksi isi dan aktivitas terakhir database secara non-destruktif."""
    summary: Dict[str, Any] = {
        "exists": db_path.exists(),
        "valid": False,
        "schedules_count": 0,
        "logs_count": 0,
        "profiles_count": 0,
        "custom_audio_count": 0,
        "has_password": False,
        "has_custom_bg": False,
        "is_effectively_blank": True,
        "latest_ts": 0.0,
        "sha256": "",
    }
    if not db_path.exists() or not db_path.is_file():
        return summary

    summary["latest_ts"] = float(db_path.stat().st_mtime)

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_db = _copy_db_safely_to_temp(db_path, Path(tmp_dir))
        try:
            conn = sqlite3.connect(str(tmp_db))
            conn.row_factory = sqlite3.Row
            try:
                cur = conn.cursor()
                # Checkpoint WAL pada salinan sementara agar seluruh transaksi terbaca
                try:
                    cur.execute("PRAGMA wal_checkpoint(TRUNCATE);")
                except sqlite3.DatabaseError:
                    pass

                cur.execute("PRAGMA integrity_check;")
                if cur.fetchone()[0] != "ok":
                    return summary
                summary["valid"] = True

                tables = {
                    r[0]
                    for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
                }
                if "schedules" in tables:
                    summary["schedules_count"] = int(cur.execute("SELECT COUNT(*) FROM schedules").fetchone()[0])
                if "bell_logs" in tables:
                    summary["logs_count"] = int(cur.execute("SELECT COUNT(*) FROM bell_logs").fetchone()[0])
                if "profiles" in tables:
                    summary["profiles_count"] = int(cur.execute("SELECT COUNT(*) FROM profiles").fetchone()[0])
                if "audio_files" in tables:
                    total_audio = int(cur.execute("SELECT COUNT(*) FROM audio_files").fetchone()[0])
                    # Seeding bawaan adalah 19 template; >19 menandakan ada lagu tambahan pengguna
                    summary["custom_audio_count"] = max(0, total_audio - 19)
                if "app_settings" in tables:
                    pw = cur.execute(
                        "SELECT value FROM app_settings WHERE key='admin_password_hash'"
                    ).fetchone()
                    summary["has_password"] = bool(pw and str(pw[0]).strip())
                    bg_rows = cur.execute(
                        "SELECT key, value FROM app_settings WHERE key IN ('clock_background_path', 'main_background_path', 'panel_transparency')"
                    ).fetchall()
                    for r in bg_rows:
                        val = str(r["value"]).strip()
                        if r["key"] == "panel_transparency":
                            if val not in ("", "0"):
                                summary["has_custom_bg"] = True
                        elif val:
                            summary["has_custom_bg"] = True

                # Bandingkan aktivitas logis terakhir bila tersedia
                latest_iso = ""
                if "bell_logs" in tables:
                    row = cur.execute("SELECT MAX(executed_at) FROM bell_logs").fetchone()
                    if row and row[0]:
                        latest_iso = max(latest_iso, str(row[0]))
                if "profiles" in tables:
                    row = cur.execute("SELECT MAX(updated_at) FROM profiles").fetchone()
                    if row and row[0]:
                        latest_iso = max(latest_iso, str(row[0]))
                if latest_iso:
                    try:
                        summary["latest_ts"] = max(
                            summary["latest_ts"],
                            datetime.fromisoformat(latest_iso).timestamp(),
                        )
                    except Exception:
                        pass

                summary["is_effectively_blank"] = (
                    summary["schedules_count"] == 0
                    and summary["logs_count"] == 0
                    and summary["profiles_count"] <= 3
                    and not summary["has_password"]
                    and not summary["has_custom_bg"]
                    and summary["custom_audio_count"] == 0
                )
            finally:
                conn.close()

            sha = hashlib.sha256()
            with open(tmp_db, "rb") as f:
                while chunk := f.read(65536):
                    sha.update(chunk)
            summary["sha256"] = sha.hexdigest()
        except Exception as e:
            logger.warning("Gagal menginspeksi database %s: %s", db_path, e)

    return summary


def _backup_sqlite_safely(src_db: Path, dst_db: Path) -> None:
    """Menyalin database SQLite ke dst_db menggunakan WAL checkpoint pada salinan staging aman."""
    dst_db.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_src = _copy_db_safely_to_temp(src_db, Path(tmp_dir))
        tmp_clean = Path(tmp_dir) / "clean_export.db"
        src_conn = sqlite3.connect(str(tmp_src))
        try:
            dst_conn = sqlite3.connect(str(tmp_clean))
            try:
                src_conn.backup(dst_conn)
            finally:
                dst_conn.close()
        finally:
            src_conn.close()

        # Hapus sidecar lama di tujuan sebelum menimpa target agar tidak terjadi ketidaksesuaian WAL
        for suffix in ("-wal", "-shm"):
            sidecar = dst_db.with_name(dst_db.name + suffix)
            if sidecar.exists():
                sidecar.unlink()
        shutil.copy2(tmp_clean, dst_db)


def _merge_directory_non_destructive(src_dir: Path, dst_dir: Path) -> int:
    """Menyalin berkas dari src_dir ke dst_dir tanpa menimpa berkas yang sudah ada di dst_dir."""
    if not src_dir.exists() or not src_dir.is_dir():
        return 0
    dst_dir.mkdir(parents=True, exist_ok=True)
    copied = 0
    for item in src_dir.rglob("*"):
        if item.is_file():
            rel = item.relative_to(src_dir)
            dest_file = dst_dir / rel
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            if not dest_file.exists():
                shutil.copy2(item, dest_file)
                copied += 1
    return copied


def _rewrite_legacy_paths_in_db(db_path: Path, legacy_dir: Path, target_dir: Path) -> int:
    """Memperbarui path audio kustom dan latar belakang kustom yang masih menunjuk folder lama."""
    if not db_path.exists():
        return 0

    legacy_norm = str(legacy_dir).replace("\\", "/").rstrip("/").lower()
    updated = 0
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()
        tables = {r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}

        if "audio_files" in tables:
            sounds_dir = target_dir / "sounds"
            for row in cur.execute("SELECT id, stored_path FROM audio_files").fetchall():
                raw_path = str(row["stored_path"] or "")
                raw_norm = raw_path.replace("\\", "/").lower()
                if "belotomatissekolah" in raw_norm or raw_norm.startswith(legacy_norm):
                    candidate = sounds_dir / Path(raw_path).name
                    if candidate.exists() and str(candidate) != raw_path:
                        cur.execute(
                            "UPDATE audio_files SET stored_path = ? WHERE id = ?",
                            (str(candidate), row["id"]),
                        )
                        updated += 1

        if "app_settings" in tables:
            bg_dir = target_dir / "backgrounds"
            for key in ("clock_background_path", "main_background_path"):
                row = cur.execute("SELECT value FROM app_settings WHERE key = ?", (key,)).fetchone()
                if row and row["value"]:
                    raw_path = str(row["value"])
                    raw_norm = raw_path.replace("\\", "/").lower()
                    if "belotomatissekolah" in raw_norm or raw_norm.startswith(legacy_norm):
                        candidate = bg_dir / Path(raw_path).name
                        if candidate.exists() and str(candidate) != raw_path:
                            cur.execute(
                                "UPDATE app_settings SET value = ? WHERE key = ?",
                                (str(candidate), key),
                            )
                            updated += 1
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return updated


def migrate_legacy_appdata(legacy_dir: Path, target_dir: Path) -> Dict[str, Any]:
    """
    Memigrasikan data lama dari legacy_dir (%APPDATA%\\BelOtomatisSekolah)
    ke target_dir (%APPDATA%\\KRONABEL) secara idempoten dan aman terhadap konflik.
    """
    result: Dict[str, Any] = {
        "status": "no_legacy",
        "db_action": "none",
        "conflict_detected": False,
        "conflict_archive": None,
        "files_copied": 0,
        "paths_rewritten": 0,
    }
    if not legacy_dir.exists():
        return result
    try:
        if legacy_dir.resolve() == target_dir.resolve():
            return result
    except OSError:
        return result

    target_dir.mkdir(parents=True, exist_ok=True)
    marker_file = target_dir / MARKER_FILENAME
    if marker_file.exists():
        try:
            marker_data = json.loads(marker_file.read_text(encoding="utf-8"))
            if (
                int(marker_data.get("migration_version", 0)) >= MIGRATION_VERSION
                and marker_data.get("legacy_dir") == str(legacy_dir)
            ):
                result["status"] = "already_migrated"
                return result
        except Exception:
            pass

    legacy_db = legacy_dir / "data" / "bel_sekolah.db"
    target_db = target_dir / "data" / "bel_sekolah.db"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # 1. Salin berkas non-DB secara non-destruktif (termasuk backgrounds, sounds, backups)
    total_copied = 0
    for sub in ("sounds", "backups", "backgrounds"):
        total_copied += _merge_directory_non_destructive(legacy_dir / sub, target_dir / sub)
    result["files_copied"] = total_copied

    # 2. Tangani migrasi / konflik database secara aman
    if legacy_db.exists():
        leg_info = _inspect_db_state(legacy_db)
        tgt_info = _inspect_db_state(target_db)

        if not target_db.exists():
            if leg_info["valid"]:
                _backup_sqlite_safely(legacy_db, target_db)
                result["db_action"] = "copied_new"
            else:
                (target_dir / "data").mkdir(parents=True, exist_ok=True)
                shutil.copy2(legacy_db, target_db)
                result["db_action"] = "copied_raw_new"
        else:
            if leg_info["sha256"] and leg_info["sha256"] == tgt_info["sha256"]:
                result["db_action"] = "identical_kept_target"
            elif tgt_info["is_effectively_blank"] and leg_info["valid"] and not leg_info["is_effectively_blank"]:
                # Target hanyalah DB kosong hasil inisialisasi awal -> backup target kosong & pakai DB lama
                pre_bak = target_dir / "data" / f"bel_sekolah_pre_migration_{timestamp}.bak"
                _backup_sqlite_safely(target_db, pre_bak)
                _backup_sqlite_safely(legacy_db, target_db)
                result["db_action"] = "migrated_over_blank_target"
            elif leg_info["is_effectively_blank"] and tgt_info["valid"]:
                result["db_action"] = "kept_populated_target"
            elif leg_info["valid"] and tgt_info["valid"]:
                # Kedua database memiliki isi pengguna yang berbeda -> jangan gabungkan paksa!
                result["conflict_detected"] = True
                if leg_info["latest_ts"] > tgt_info["latest_ts"]:
                    # Legacy lebih baru: amankan target saat ini sebelum mengaktifkan legacy
                    conflict_bak = target_dir / "data" / f"bel_sekolah_target_conflict_{timestamp}.db"
                    _backup_sqlite_safely(target_db, conflict_bak)
                    _backup_sqlite_safely(legacy_db, target_db)
                    result["db_action"] = "conflict_activated_newer_legacy"
                    result["conflict_archive"] = str(conflict_bak)
                else:
                    # Target lebih baru atau sama: pertahankan target & amankan legacy snapshot
                    conflict_bak = target_dir / "data" / f"bel_sekolah_legacy_conflict_{timestamp}.db"
                    _backup_sqlite_safely(legacy_db, conflict_bak)
                    result["db_action"] = "conflict_kept_newer_target"
                    result["conflict_archive"] = str(conflict_bak)
            else:
                # Salah satu DB rusak; pertahankan yang valid atau amankan salinan
                if not tgt_info["valid"] and leg_info["valid"]:
                    pre_bak = target_dir / "data" / f"bel_sekolah_corrupt_target_{timestamp}.bak"
                    shutil.copy2(target_db, pre_bak)
                    _backup_sqlite_safely(legacy_db, target_db)
                    result["db_action"] = "replaced_corrupt_target_with_valid_legacy"
                else:
                    result["db_action"] = "kept_target_unmigrated_invalid_legacy"

    # 3. Perbarui path absolut lama di database aktif bila file sudah disalin ke folder baru
    if target_db.exists():
        result["paths_rewritten"] = _rewrite_legacy_paths_in_db(target_db, legacy_dir, target_dir)

    result["status"] = "migrated"
    marker_payload = {
        "migration_version": MIGRATION_VERSION,
        "migrated_at": datetime.now().isoformat(),
        "legacy_dir": str(legacy_dir),
        "target_dir": str(target_dir),
        "result": result,
    }
    try:
        marker_file.write_text(json.dumps(marker_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError as e:
        logger.warning("Gagal menulis penanda migrasi %s: %s", marker_file, e)

    return result
