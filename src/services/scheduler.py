"""
Mesin Penjadwal Bel Otomatis (Scheduler Service).
Mengevaluasi jadwal harian, mencegah eksekusi ganda (idempotensi),
menghitung hitung mundur ke bel berikutnya, serta mengoordinasikan pemutaran
dan interupsi antara bel otomatis dan bel manual.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Set, Tuple

from PySide6.QtCore import QObject, QTimer, Signal

from src.core.config import DAYS_OF_WEEK
from src.database.db import DatabaseManager
from src.database.repositories import BellLogRepository, ProfileRepository, ScheduleRepository, SettingsRepository
from src.models.models import BellLog, Profile, Schedule
from src.services.audio_player import AudioPlayer, AudioStatus
from src.services.clock_service import IClock, SystemClock

logger = logging.getLogger(__name__)


class SchedulerService(QObject):
    """Layanan Penjadwalan Otomatis Bel Sekolah."""

    GRACE_WINDOW_SECONDS = 5

    # Sinyal perubahan status scheduler (True = Aktif, False = Berhenti)
    status_changed = Signal(bool)
    # Sinyal info bel berikutnya: (event_name, bell_time, seconds_remaining)
    next_bell_updated = Signal(object, object, object)
    # Sinyal saat bel dipicu: (event_name, schedule_id, mode)
    bell_triggered = Signal(str, object, str)
    # Sinyal saat jadwal otomatis dilewati (misal karena ada audio manual yang aktif):
    # (event_name, bell_time, message)
    schedule_missed = Signal(str, str, str)

    def __init__(
        self,
        db: DatabaseManager,
        audio_player: AudioPlayer,
        clock: Optional[IClock] = None,
        parent: Optional[QObject] = None,
    ):
        super().__init__(parent)
        self.db = db
        self.audio_player = audio_player
        self.clock: IClock = clock if clock else SystemClock()

        self.profile_repo = ProfileRepository(db)
        self.schedule_repo = ScheduleRepository(db)
        self.log_repo = BellLogRepository(db)
        self.settings_repo = SettingsRepository(db)

        self.is_active: bool = False
        self._current_log_id: Optional[int] = None
        self._last_checked_day: str = self.clock.today_str()
        self.last_next_schedule: Optional[Schedule] = None

        # Antrean pemutaran untuk kebijakan sibuk 'queue'
        self._bell_queue: list[dict] = []

        # Cache memori untuk pencegahan eksekusi berulang:
        # _executed_time_cache memakai (date_str, schedule_id, bell_time) untuk mengizinkan edit jam di hari yang sama (F-08),
        # sedangkan _executed_cache menjaga kompatibilitas inspeksi (date_str, schedule_id).
        self._executed_cache: Set[Tuple[str, int]] = set()
        self._executed_time_cache: Set[Tuple[str, int, str]] = set()

        # Cache ringan profil & jadwal agar polling idle tidak membuka koneksi SQLite terus-menerus (F-18)
        self._cached_revision: int = -1
        self._cached_profile: Optional[Profile] = None
        self._cached_schedules_by_day: dict[str, list[Schedule]] = {}

        # Timer periodik evaluasi (1000 ms)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

        # Hubungkan sinyal dari audio player untuk sinkronisasi riwayat & antrean
        self.audio_player.playback_completed.connect(self._on_playback_completed)
        self.audio_player.playback_failed.connect(self._on_playback_failed)
        if hasattr(self.audio_player, "playback_interrupted"):
            self.audio_player.playback_interrupted.connect(self._on_playback_interrupted)

    def invalidate_cache(self) -> None:
        """Mengosongkan cache jadwal agar pemuatan ulang DB langsung dilakukan pada tick berikutnya."""
        self._cached_revision = -1
        self._cached_schedules_by_day.clear()

    def clear_queue(self) -> None:
        """Mengosongkan antrean bel yang tertunda (misal saat tombol Emergency Stop ditekan)."""
        self._bell_queue.clear()

    def get_busy_policy(self) -> str:
        """Mengembalikan kebijakan pemutaran saat audio sibuk ('interrupt', 'reject', atau 'queue')."""
        try:
            policy = (self.settings_repo.get("playback_busy_policy", "interrupt") or "interrupt").strip().lower()
        except Exception:
            policy = "interrupt"
        return policy if policy in ("reject", "interrupt", "queue") else "interrupt"

    def _ensure_schedule_cache(self) -> Optional[Profile]:
        """Memastikan cache profil aktif & jadwal sinkron dengan revisi database terbaru."""
        current_rev = getattr(self.db, "data_revision", -1)
        if current_rev == -1 or self._cached_revision != current_rev:
            self._cached_profile = self.profile_repo.get_active()
            self._cached_schedules_by_day.clear()
            self._cached_revision = current_rev
        return self._cached_profile

    def _get_day_schedules_cached(self, profile_id: int, day_name: str) -> list[Schedule]:
        if day_name not in self._cached_schedules_by_day:
            self._cached_schedules_by_day[day_name] = self.schedule_repo.get_by_profile_and_day(profile_id, day_name)
        return self._cached_schedules_by_day[day_name]

    def start(self) -> None:
        """Mengaktifkan mesin penjadwal otomatis."""
        if not self.is_active:
            self.is_active = True
            self._timer.start(1000)
            logger.info("Scheduler Otomatis diaktifkan.")
            self.status_changed.emit(True)
            self._update_next_bell()

    def stop(self) -> None:
        """Menghentikan mesin penjadwal otomatis."""
        if self.is_active:
            self.is_active = False
            self._timer.stop()
            self.last_next_schedule = None
            logger.info("Scheduler Otomatis dihentikan.")
            self.status_changed.emit(False)
            self.next_bell_updated.emit(None, None, None)

    def set_clock(self, clock: IClock) -> None:
        """Mengganti penyedia clock (berguna untuk pengujian unit simulasi waktu)."""
        self.clock = clock

    def _play_by_id(
        self,
        audio_id: int,
        fallback_title: str,
        *,
        interrupt: bool = True,
        mode: str = "OTOMATIS",
    ) -> bool:
        try:
            return self.audio_player.play_audio_id(
                audio_id,
                fallback_title=fallback_title,
                interrupt=interrupt,
                mode=mode,
            )
        except TypeError:
            # Kompatibilitas dengan MockAudioPlayer pengujian yang hanya menerima 2 argumen
            self.audio_player.current_mode = mode
            return self.audio_player.play_audio_id(audio_id, fallback_title=fallback_title)

    def _play_by_path(
        self,
        file_path: str | Path,
        title: str,
        *,
        interrupt: bool = True,
        mode: str = "OTOMATIS",
        audio_id: Optional[int] = None,
    ) -> bool:
        try:
            return self.audio_player.play_file(
                file_path,
                title=title,
                interrupt=interrupt,
                mode=mode,
                audio_id=audio_id,
            )
        except TypeError:
            self.audio_player.current_mode = mode
            return self.audio_player.play_file(file_path, title=title)

    def _tick(self) -> None:
        """Pemeriksaan rutin setiap detik."""
        # 1. Bersihkan cache sesi jika terjadi pergantian hari (midnight rollover)
        today = self.clock.today_str()
        if today != self._last_checked_day:
            self._last_checked_day = today
            self._executed_cache.clear()
            self._executed_time_cache.clear()

        # 2. Evaluasi jadwal yang jatuh tempo jika scheduler aktif
        if self.is_active:
            self._evaluate_current_schedules()
            self._update_next_bell()

    def _evaluate_current_schedules(self) -> None:
        """Memeriksa jadwal yang jatuh tempo dengan jendela toleransi anti-miss 5 detik dan pengamanan idempotensi."""
        if not self.clock.is_school_day():
            return

        active_profile = self._ensure_schedule_cache()
        if not active_profile:
            return

        now = self.clock.now()
        current_day = self.clock.day_name()
        today_date = self.clock.today_str()

        schedules = self._get_day_schedules_cached(active_profile.id, current_day)
        for s in schedules:
            if not s.is_enabled or not s.bell_time:
                continue

            try:
                target_time = datetime.strptime(s.bell_time, "%H:%M:%S").time()
            except ValueError:
                continue

            sched_dt = datetime.combine(now.date(), target_time)
            elapsed = (now - sched_dt).total_seconds()

            # Tangkap jadwal tepat waktu maupun keterlambatan kecil event loop (0..GRACE_WINDOW_SECONDS)
            if 0 <= elapsed <= self.GRACE_WINDOW_SECONDS:
                self._trigger_schedule(s, today_date)

    def _trigger_schedule(self, schedule: Schedule, today_date: str) -> None:
        """Mengeksekusi jadwal dengan pengamanan idempotensi (termasuk jam) dan kebijakan konflik deterministik."""
        time_key = (today_date, schedule.id, schedule.bell_time)
        legacy_key = (today_date, schedule.id)

        # 1. Cek cache memori sesi ini (menyertakan bell_time agar edit jam baru tetap berbunyi)
        if time_key in self._executed_time_cache:
            logger.debug("Jadwal ID %d (%s) sudah dieksekusi hari ini (memori cache).", schedule.id, schedule.bell_time)
            return

        # 2. Cek database persisten (menyertakan bell_time agar edit jam baru hari ini tidak terblokir)
        if self.log_repo.is_schedule_executed_today(schedule.id, today_date, bell_time=schedule.bell_time):
            logger.info("Jadwal ID %d (%s) sudah dieksekusi hari ini (database log).", schedule.id, schedule.bell_time)
            self._executed_time_cache.add(time_key)
            self._executed_cache.add(legacy_key)
            return

        # Catat klaim eksekusi segera ke cache agar tidak dieksekusi ulang
        self._executed_time_cache.add(time_key)
        self._executed_cache.add(legacy_key)
        now_iso = self.clock.now().isoformat()

        # 3. Kebijakan Konflik Deterministik:
        # Jika bel manual sedang aktif berbunyi ketika waktu jadwal otomatis tiba,
        # jangan memotong bel manual secara diam-diam; catat konflik secara eksplisit dan pancarkan notifikasi.
        is_manual_playing = (
            self.audio_player.status in (AudioStatus.PLAYING, AudioStatus.LOADING)
            and getattr(self.audio_player, "current_mode", "") in ("MANUAL", "PREVIEW")
        )
        if is_manual_playing:
            formatted_time = schedule.bell_time[:5] if schedule.bell_time else ""
            active_manual_title = self.audio_player.current_title or "Bel Manual"
            conflict_msg = (
                f"Jadwal bel '{schedule.event_name}' pukul {formatted_time} dilewati karena "
                f"audio manual '{active_manual_title}' masih berlangsung."
            )
            logger.warning("Jadwal terlewat: %s", conflict_msg)
            conflict_log = BellLog(
                id=None,
                schedule_id=schedule.id,
                scheduled_at=f"{today_date}T{schedule.bell_time}",
                executed_at=now_iso,
                event_name=schedule.event_name,
                execution_mode="OTOMATIS",
                status="missed",
                message=conflict_msg,
            )
            self.log_repo.add_log(conflict_log)
            try:
                self.schedule_missed.emit(schedule.event_name, schedule.bell_time, conflict_msg)
            except Exception as e:
                logger.warning("Gagal memancarkan sinyal schedule_missed: %s", e)
            return

        # Jika ada bel otomatis sebelumnya yang masih berjalan, terapkan playback_busy_policy
        if self.audio_player.status in (AudioStatus.PLAYING, AudioStatus.LOADING):
            policy = self.get_busy_policy()
            if policy == "reject":
                msg = f"Jadwal '{schedule.event_name}' ditolak oleh kebijakan sibuk 'reject'."
                logger.warning(msg)
                self.log_repo.add_log(
                    BellLog(
                        id=None,
                        schedule_id=schedule.id,
                        scheduled_at=f"{today_date}T{schedule.bell_time}",
                        executed_at=now_iso,
                        event_name=schedule.event_name,
                        execution_mode="OTOMATIS",
                        status="missed",
                        message=msg,
                    )
                )
                return
            elif policy == "queue":
                if len(self._bell_queue) < 10:
                    self._bell_queue.append({
                        "audio_id": schedule.audio_id,
                        "event_name": schedule.event_name,
                        "audio_path": schedule.audio_path,
                        "mode": "OTOMATIS",
                        "schedule_id": schedule.id,
                        "scheduled_at": f"{today_date}T{schedule.bell_time}",
                    })
                    logger.info("Jadwal otomatis '%s' dimasukkan ke antrean sibuk.", schedule.event_name)
                return
            else:
                self.audio_player.stop(reason=f"Diinterupsi oleh jadwal otomatis baru: {schedule.event_name}")

        # 4. Buat catatan riwayat dengan status awal 'playing'
        log = BellLog(
            id=None,
            schedule_id=schedule.id,
            scheduled_at=f"{today_date}T{schedule.bell_time}",
            executed_at=now_iso,
            event_name=schedule.event_name,
            execution_mode="OTOMATIS",
            status="playing",
            message=f"Memulai pemutaran bel otomatis: {schedule.event_name}",
        )
        self._current_log_id = self.log_repo.add_log(log)
        self.bell_triggered.emit(schedule.event_name, schedule.id, "OTOMATIS")

        # 5. Putar audio melalui AudioPlayer
        success = False
        if schedule.audio_id:
            success = self._play_by_id(
                schedule.audio_id,
                fallback_title=schedule.event_name,
                interrupt=True,
                mode="OTOMATIS",
            )
        elif schedule.audio_path:
            success = self._play_by_path(
                schedule.audio_path,
                title=schedule.event_name,
                interrupt=True,
                mode="OTOMATIS",
            )
        else:
            # Jadwal belum memilih file audio khusus
            available_audios = self.audio_player.audio_repo.get_all()
            if available_audios:
                fallback_audio = available_audios[0]
                logger.warning(
                    "Jadwal '%s' (ID %d) belum memiliki audio khusus. Memutar audio bawaan pustaka: '%s'.",
                    schedule.event_name,
                    schedule.id,
                    fallback_audio.name,
                )
                success = self._play_by_path(
                    fallback_audio.stored_path,
                    title=schedule.event_name,
                    interrupt=True,
                    mode="OTOMATIS",
                    audio_id=fallback_audio.id,
                )
                if success and self._current_log_id:
                    self.log_repo.update_status(
                        self._current_log_id,
                        "playing",
                        f"Memutar audio bawaan pustaka ({fallback_audio.name}) karena jadwal belum memiliki audio khusus.",
                    )
            else:
                err_msg = (
                    f"Gagal membunyikan bel '{schedule.event_name}': "
                    "Audio belum dipilih pada jadwal dan pustaka audio kosong."
                )
                logger.error(err_msg)
                if self._current_log_id:
                    self.log_repo.update_status(self._current_log_id, "failed", err_msg)
                    self._current_log_id = None
                self.audio_player._set_status(AudioStatus.FAILED, err_msg)
                self.audio_player.playback_failed.emit(err_msg)
                return

        if not success:
            err_msg = f"Gagal memutar audio bel '{schedule.event_name}' (perangkat sibuk atau file audio rusak/tidak ditemukan)."
            logger.error(err_msg)
            if self._current_log_id:
                self.log_repo.update_status(self._current_log_id, "failed", err_msg)
                self._current_log_id = None
            self.audio_player._set_status(AudioStatus.FAILED, err_msg)
            self.audio_player.playback_failed.emit(err_msg)

    def trigger_manual_bell(
        self,
        audio_id: Optional[int] = None,
        event_name: str = "Bel Manual",
        audio_path: Optional[str | Path] = None,
    ) -> bool:
        """
        Membunyikan bel secara manual atas permintaan operator sesuai playback_busy_policy:
        - 'interrupt' (default): menghentikan audio aktif & langsung memutar bel manual.
        - 'reject': menolak bel baru jika pemutar sedang sibuk agar tidak memotong audio aktif.
        - 'queue': mengantrekan bel manual untuk diputar segera setelah audio aktif selesai.
        """
        if self.audio_player.status in (AudioStatus.PLAYING, AudioStatus.LOADING):
            policy = self.get_busy_policy()
            if policy == "reject":
                logger.warning(
                    "Pemutaran manual '%s' ditolak (kebijakan sibuk='reject', audio '%s' masih aktif).",
                    event_name,
                    self.audio_player.current_title,
                )
                self.log_repo.add_log(
                    BellLog(
                        id=None,
                        schedule_id=None,
                        scheduled_at=None,
                        executed_at=self.clock.now().isoformat(),
                        event_name=event_name,
                        execution_mode="MANUAL",
                        status="missed",
                        message=f"Ditolak oleh kebijakan sibuk 'reject' karena '{self.audio_player.current_title}' masih berjalan.",
                    )
                )
                return False
            elif policy == "queue":
                if len(self._bell_queue) < 10:
                    self._bell_queue.append({
                        "audio_id": audio_id,
                        "event_name": event_name,
                        "audio_path": audio_path,
                        "mode": "MANUAL",
                        "schedule_id": None,
                        "scheduled_at": None,
                    })
                    logger.info("Bel manual '%s' ditambahkan ke antrean (posisi %d).", event_name, len(self._bell_queue))
                return True
            else:
                self.audio_player.stop(reason=f"Diinterupsi oleh {event_name}")

        return self._execute_bell_playback(
            audio_id=audio_id,
            event_name=event_name,
            audio_path=audio_path,
            mode="MANUAL",
            schedule_id=None,
            scheduled_at=None,
        )

    def _execute_bell_playback(
        self,
        *,
        audio_id: Optional[int],
        event_name: str,
        audio_path: Optional[str | Path],
        mode: str,
        schedule_id: Optional[int],
        scheduled_at: Optional[str],
    ) -> bool:
        """Menjalankan pemutaran bel langsung dan mencatat riwayat eksekusi."""
        now_iso = self.clock.now().isoformat()
        log = BellLog(
            id=None,
            schedule_id=schedule_id,
            scheduled_at=scheduled_at,
            executed_at=now_iso,
            event_name=event_name,
            execution_mode=mode,
            status="playing",
            message=(
                f"Dibunyikan secara manual oleh operator: {event_name}"
                if mode == "MANUAL"
                else f"Memulai pemutaran bel otomatis: {event_name}"
            ),
        )
        log_id = self.log_repo.add_log(log)
        self._current_log_id = log_id
        self.bell_triggered.emit(event_name, schedule_id, mode)

        success = False
        if audio_path:
            success = self._play_by_path(
                audio_path,
                title=event_name,
                interrupt=True,
                mode=mode,
                audio_id=audio_id,
            )
        elif audio_id:
            success = self._play_by_id(
                audio_id,
                fallback_title=event_name,
                interrupt=True,
                mode=mode,
            )
        else:
            available_audios = self.audio_player.audio_repo.get_all()
            if available_audios:
                first_audio = available_audios[0]
                success = self._play_by_path(
                    first_audio.stored_path,
                    title=event_name,
                    interrupt=True,
                    mode=mode,
                    audio_id=first_audio.id,
                )
            else:
                err_msg = "Pustaka audio kosong. Harap impor file audio terlebih dahulu."
                self.log_repo.update_status(log_id, "failed", err_msg)
                self._current_log_id = None
                self.audio_player._set_status(AudioStatus.FAILED, err_msg)
                self.audio_player.playback_failed.emit(err_msg)
                return False

        if not success:
            self.log_repo.update_status(log_id, "failed", "Audio tidak dapat diputar.")
            if self._current_log_id == log_id:
                self._current_log_id = None
            return False

        return True

    def _process_next_queued_bell(self) -> None:
        """Memutar bel berikutnya dalam antrean jika audio pemutar telah selesai."""
        if not self._bell_queue:
            return
        if self.audio_player.status in (AudioStatus.PLAYING, AudioStatus.LOADING):
            return
        next_item = self._bell_queue.pop(0)
        self._execute_bell_playback(
            audio_id=next_item["audio_id"],
            event_name=next_item["event_name"],
            audio_path=next_item["audio_path"],
            mode=next_item["mode"],
            schedule_id=next_item["schedule_id"],
            scheduled_at=next_item["scheduled_at"],
        )

    def get_next_bell(self) -> Tuple[Optional[Schedule], Optional[int]]:
        """
        Mencari jadwal bel aktif berikutnya berdasarkan profil aktif dan waktu aktual saat ini.
        Mengembalikan: (Schedule berikutnya, detik tersisa menuju bel).
        """
        active_profile = self._ensure_schedule_cache()
        if not active_profile:
            return None, None

        now = self.clock.now()
        current_time_str = now.strftime("%H:%M:%S")
        current_day = self.clock.day_name()

        # 1. Periksa jadwal yang tersisa hari ini
        if current_day in DAYS_OF_WEEK:
            today_schedules = self._get_day_schedules_cached(active_profile.id, current_day)
            for s in today_schedules:
                if s.is_enabled and s.bell_time > current_time_str:
                    target_time = datetime.strptime(s.bell_time, "%H:%M:%S").time()
                    target_dt = datetime.combine(now.date(), target_time)
                    seconds_left = max(0, int((target_dt - now).total_seconds()))
                    return s, seconds_left

        # 2. Jika jadwal hari ini sudah habis, cari hari operasional terdekat berikutnya
        day_names_list = list(DAYS_OF_WEEK)
        for offset in range(1, 8):
            next_date = now.date() + timedelta(days=offset)
            english_next_day = next_date.strftime("%A")
            from src.services.clock_service import DAY_NAMES_MAP
            next_day_name = DAY_NAMES_MAP.get(english_next_day, english_next_day)

            if next_day_name in day_names_list:
                schedules = self._get_day_schedules_cached(active_profile.id, next_day_name)
                active_schedules = [s for s in schedules if s.is_enabled]
                if active_schedules:
                    earliest_s = active_schedules[0]
                    target_time = datetime.strptime(earliest_s.bell_time, "%H:%M:%S").time()
                    target_dt = datetime.combine(next_date, target_time)
                    seconds_left = max(0, int((target_dt - now).total_seconds()))
                    return earliest_s, seconds_left

        return None, None

    def _update_next_bell(self) -> None:
        """Memancarkan sinyal jadwal berikutnya dan hitung mundurnya."""
        next_s, seconds = self.get_next_bell()
        self.last_next_schedule = next_s
        if next_s:
            self.next_bell_updated.emit(next_s.event_name, next_s.bell_time, seconds)
        else:
            self.next_bell_updated.emit(None, None, None)

    def _on_playback_completed(self) -> None:
        if self._current_log_id:
            self.log_repo.update_status(self._current_log_id, "completed", "Pemutaran bel selesai.")
            self._current_log_id = None
        self._process_next_queued_bell()

    def _on_playback_failed(self, error_message: str) -> None:
        if self._current_log_id:
            self.log_repo.update_status(self._current_log_id, "failed", f"Gagal: {error_message}")
            self._current_log_id = None
        self._process_next_queued_bell()

    def _on_playback_interrupted(self, reason: str) -> None:
        if self._current_log_id:
            self.log_repo.update_status(
                self._current_log_id,
                "interrupted",
                f"Pemutaran dihentikan/diinterupsi: {reason}",
            )
            self._current_log_id = None
