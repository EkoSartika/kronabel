# KRONABEL v1.2.5 — PHASE 3
## COMPREHENSIVE BUG FIX & DATA SAFETY HARDENING REPORT

**Versi Target:** KRONABEL v1.2.5 (Kandidat Rilis Hardening — **Belum Dipublikasikan**)  
**Commit Git Awal:** `1e132e5d22c9b53115bfbfa44f906c18124acf49` (`v1.2.4`)  
**Cadangan Pra-Phase 3:**
- Source Code Backup: [source_backup_v1.2.5_pre_phase3.zip](file:///D:/BelOtomatisSekolah/backups_source/source_backup_v1.2.5_pre_phase3.zip) (`182.879 bytes`)
- Artefak Kandidat Pra-Phase 3 (Dipertahankan): `backups_source/candidate_v1.2.5_pre_phase3/` (`KRONABEL.exe`, `KRONABEL_Setup_v1.2.5.exe`, `KRONABEL_Portable_v1.2.5.zip`, `RELEASE_INFO_v1.2.5.txt`)  
**Status Rilis & Kebijakan:** `v1.2.4` tetap utuh, GitHub Release dan website KRONABEL tidak diubah, data `%APPDATA%` pengguna tidak disentuh, dan seluruh uji migrasi memakai database sintetis terisolasi.

---

## 1. Ringkasan Eksekutif

Seluruh **16 temuan terbuka** dari Phase 1 & Phase 2 (`F-01` s/d `F-04`, `F-07` s/d `F-08`, `F-10` s/d `F-12`, `F-14` s/d `F-20`) serta **crash teardown pytest `-1073740791 (0xC0000409)`** telah diselesaikan secara menyeluruh tanpa merusak perbaikan UI/DPI v1.2.5 (`F-05`, `F-06`, `F-09`, `F-13`) maupun perilaku speaker eksternal jack 3,5 mm.

Hasil validasi akhir pasca-rebuild v1.2.5:
- **163 / 163 pengujian otomatis lulus (`163 passed in 30.52s`)** dengan **`EXIT CODE = 0`** pada seluruh eksekusi penuh berturut-turut (3 kali eksekusi full suite `EXIT=0`, serta `0/15` crash pada modul pemicu sebelumnya [test_profile_and_transparency.py](file:///D:/BelOtomatisSekolah/tests/test_profile_and_transparency.py)).
- Paket distribusi v1.2.5 (`KRONABEL.exe`, `KRONABEL_Setup_v1.2.5.exe`, dan `KRONABEL_Portable_v1.2.5.zip`) berhasil dibangun ulang dengan manifest DPI `PerMonitorV2`, `VersionInfo` `1.2.5.0`, dan `AppId` tetap `{{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}`.

---

## 2. Daftar Perubahan File (Gabungan UI/DPI v1.2.5 + Hardening Phase 3)

### File Baru
- [src/core/migration.py](file:///D:/BelOtomatisSekolah/src/core/migration.py) — Mesin migrasi data aman, anti-konflik dua DB, penyalinan `backgrounds/`, dan penulisan ulang `stored_path`.
- [src/ui/responsive_helper.py](file:///D:/BelOtomatisSekolah/src/ui/responsive_helper.py) — Utilitas fit-to-screen, clamp layar, elide teks, dan `ScaledBgFrame`.
- [kronabel.manifest](file:///D:/BelOtomatisSekolah/kronabel.manifest) — Manifest Windows dengan `<dpiAwareness>PerMonitorV2, PerMonitor</dpiAwareness>`.
- [tests/test_ui_responsiveness_matrix.py](file:///D:/BelOtomatisSekolah/tests/test_ui_responsiveness_matrix.py) — Matriks pengujian responsivitas 8 resolusi/scaling.
- [tests/test_phase3_hardening_regression.py](file:///D:/BelOtomatisSekolah/tests/test_phase3_hardening_regression.py) — 8 pengujian regresi deterministik untuk seluruh temuan Phase 3.

### File Dimodifikasi / Dihapus pada Phase 3
| File | Perubahan Inti | Temuan Terkait |
|---|---|---|
| [src/core/config.py](file:///D:/BelOtomatisSekolah/src/core/config.py) | Integrasi `migrate_legacy_appdata()` dari `src/core/migration.py` | `F-02` |
| [main.py](file:///D:/BelOtomatisSekolah/main.py) | `SingleInstanceApp` mendeteksi lock legacy `BelOtomatisSekolah_SingleInstanceLock`; `setup_logging()` dipanggil aman saat runtime | `F-01` |
| [installer/BelOtomatisSekolah.iss](file:///D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss) | Penghentian proses lama/baru di `[Code] PrepareToInstall`, pembersihan `BelOtomatisSekolah.exe` & shortcut lama di `[InstallDelete]`, pembersihan registry `KRONABEL` di `[Registry]`, tetap memakai `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` | `F-01`, `F-19` |
| [src/services/audio_player.py](file:///D:/BelOtomatisSekolah/src/services/audio_player.py) | Memuat volume tersimpan saat startup, proteksi callback saat `setDevice`, hentikan `QMediaPlayer` sebelum WinMM fallback, hapus dead code L277 | `F-03`, `F-16`, `F-20` |
| [src/services/auth_service.py](file:///D:/BelOtomatisSekolah/src/services/auth_service.py) & [src/ui/auth_dialogs.py](file:///D:/BelOtomatisSekolah/src/ui/auth_dialogs.py) | Rate limiting (`MAX_FAILED_ATTEMPTS=5`, `LOCKOUT_SECONDS=15`) dan pesan lockout | `F-17` |
| [src/database/db.py](file:///D:/BelOtomatisSekolah/src/database/db.py) | Recovery DB korup menutup koneksi sebelum memverifikasi `.bak` & menghapus file korup; penghitung `data_revision` pada mutasi | `F-10`, `F-18` |
| [src/database/repositories.py](file:///D:/BelOtomatisSekolah/src/database/repositories.py) | Parameter opsional `bell_time` pada `is_schedule_executed_today()` | `F-08` |
| [src/services/scheduler.py](file:///D:/BelOtomatisSekolah/src/services/scheduler.py) | `GRACE_WINDOW_SECONDS=5`, `playback_busy_policy` (`reject`/`interrupt`/`queue`), `_executed_time_cache` + `_executed_cache`, `last_next_schedule`, cache revisi jadwal saat idle | `F-04`, `F-07`, `F-08`, `F-12`, `F-18` |
| [src/services/backup_service.py](file:///D:/BelOtomatisSekolah/src/services/backup_service.py) | Menyertakan folder `backgrounds/`, `allow_missing_audio=True` (laporan audio hilang per item), `zip.testzip()`, pemulihan path `backgrounds/` & `sounds/` | `F-15` |
| [src/ui/settings_page.py](file:///D:/BelOtomatisSekolah/src/ui/settings_page.py) | Sinkronisasi default `playback_busy_policy` & `confirm_manual_bell` serta dialog persetujuan backup parsial saat ada audio hilang | `F-04`, `F-15` |
| [src/ui/main_window.py](file:///D:/BelOtomatisSekolah/src/ui/main_window.py) | Konfirmasi bel manual, `clear_queue()` pada Stop, banner penolakan `reject`, auto-refresh pergantian hari tengah malam, kode jadwal esok hari pada `Berikutnya`, dan penghapusan `contextMenuEvent` ganda/`Minimize` `Qt.Tool` | `F-04`, `F-11`, `F-12`, `F-14` |
| [tests/conftest.py](file:///D:/BelOtomatisSekolah/tests/conftest.py) | Fixture cleanup widget per-tes (`qt_widget_cleanup`) dan shutdown `qapp` terurut di akhir sesi | Teardown `0xC0000409` |
| `src/core/qt_compat.py` *(Dihapus)* | Penghapusan stub yang tidak terpakai sama sekali | `F-20` |

*(Serta modifikasi UI/DPI v1.2.5 sebelumnya pada `admin_window.py`, `audio_code_page.py`, `background_page.py`, `batch_schedule_page.py`, `history_page.py`, `profile_page.py`, `BelOtomatisSekolah.spec`, `build_release.py`, `file_version_info.txt`, `src/__init__.py`, `tests/test_installed_executable.py`, `tests/test_table_visibility.py` tetap utuh dan lulus uji.)*

---

## 3. Bukti Perbaikan Seluruh Temuan (`F-01` s/d `F-20` + Pytest Teardown)

| ID | Kategori | Status Baru | Bukti Kode & Pengujian Regresi |
|---|---|---|---|
| **F-01** | CRITICAL | **FIXED (Kode & Lock Teruji; Installer GUI Menunggu Uji Fisik Host)** | `main.py` mengecek lock legacy `BelOtomatisSekolah_SingleInstanceLock`; `.iss` memuat `[InstallDelete]` & `PrepareToInstall`. Terbukti lewat `test_f01_single_instance_detects_legacy_lock_and_installer_rules` (PASS). *Catatan: eksekusi GUI `.exe` installer terisolasi terhenti di tahap temp launcher sandbox sehingga pengujian instalasi upgrade nyata wajib diuji di host Windows.* |
| **F-02** | CRITICAL | **FIXED AND VERIFIED** | `migration.py` memigrasikan DB lama walau DB target kosong sudah dibuat, mengarsipkan konflik dua DB terisi tanpa penggabungan paksa, menyalin `sounds/`, `backups/`, `backgrounds/`, serta memperbarui `stored_path` DB secara idempoten (`test_f02_migration_over_blank_target_and_paths_and_backgrounds` & `test_f02_migration_handles_two_populated_databases_without_data_loss` PASS). |
| **F-03** | HIGH | **FIXED AND VERIFIED** | `audio_player.py` memuat `volume` tersimpan (default `80`) pada `__init__` tanpa mengganggu jack 3,5 mm (`test_f03_f04_...` memverifikasi startup `volume == 35`). |
| **F-04** | HIGH | **FIXED AND VERIFIED** | `scheduler.py` (`reject`/`queue`/`interrupt`), `main_window.py` (`confirm_manual_bell` + `clear_queue`), dan `settings_page.py` terhubung end-to-end (`test_f03_f04_...` PASS). |
| **F-05** | HIGH | **FIXED AND VERIFIED** | `AdminWindow` adaptif & `test_ui_responsiveness_matrix.py` (8 skenario PASS). |
| **F-06** | HIGH | **FIXED AND VERIFIED** | Manifest `PerMonitorV2` tertanam (`Has PerMonitorV2: True`) & `MainWindow` bebas overlap 5 px. |
| **F-07** | HIGH | **FIXED AND VERIFIED** | `SchedulerService` menggunakan `GRACE_WINDOW_SECONDS = 5` dengan idempotensi penuh (`test_f07_f08_...` memverifikasi tick terlambat `07:00:03` tetap berbunyi & tick `07:00:04` tidak ganda). |
| **F-08** | HIGH | **FIXED AND VERIFIED** | `is_schedule_executed_today(..., bell_time=...)` & `_executed_time_cache` mengizinkan jadwal ID sama yang diedit ke jam baru (`07:00` → `09:00`) tetap berbunyi tanpa duplikasi (`test_f07_f08_...` PASS). |
| **F-09** | MEDIUM | **FIXED AND VERIFIED** | `HistoryPage`, `SettingsPage`, dan `AudioCodePage` responsif & kontras (`test_admin_window_tabs_compact_and_maximized_modes` PASS). |
| **F-10** | MEDIUM | **FIXED AND VERIFIED** | `_handle_corrupt_database()` menutup handle SQLite korup (terverifikasi mengatasi `WinError 32`), menyalin `.bak` terverifikasi ukuran, lalu menghapus file rusak sehingga DB pulih otomatis (`test_f10_f15_...` PASS). |
| **F-11** | MEDIUM | **FIXED AND VERIFIED** | `MainWindow._on_clock_tick()` mendeteksi pergantian hari `_last_ui_day` dan memuat ulang tabel jadwal otomatis (`test_f11_f12_...` PASS pada simulasi `23:59:58` → `00:00:02`). |
| **F-12** | MEDIUM | **FIXED AND VERIFIED** | `MainWindow._on_next_bell_updated` membaca `scheduler.last_next_schedule` sehingga menampilkan `[BEL A]` + hari target dan tidak menyorot baris keliru (`test_f11_f12_...` PASS). |
| **F-13** | MEDIUM | **FIXED AND VERIFIED** | Dialog modal memakai `setMinimumSize` adaptif (`test_dialogs_adapt_under_windows_text_scaling` PASS). |
| **F-14** | MEDIUM | **FIXED AND VERIFIED** | `MainWindow` kini memiliki tepat 1 `contextMenuEvent` (`def contextMenuEvent(` count = 1) dengan `"Buka Pengaturan"`, `"Sembunyikan ke Tray"`, dan `"Tutup Aplikasi"` tanpa `Minimize` `Qt.Tool` (`test_f11_f12_...` PASS). |
| **F-15** | MEDIUM | **FIXED AND VERIFIED** | `BackupService` mengarsipkan `backgrounds/`, mengecek CRC `testzip()`, mengizinkan skip audio hilang per file (`allow_missing_audio=True` + laporan daftar hilang), serta memulihkan path background (`test_f10_f15_...` + seluruh `test_backup_restore.py` PASS). |
| **F-16** | MEDIUM | **FIXED (Kode & Simulasi Teruji; Cabut Jack Fisik Driver Sekolah Menunggu Uji Fisik)** | `AudioPlayer.refresh_audio_device()` menjaga callback selama `setDevice` dan `_start_winmm_playback()` menghentikan `QMediaPlayer` sebelum memulai WinMM (`test_f16_f17_...` PASS). |
| **F-17** | LOW | **FIXED AND VERIFIED** | `AuthService` mengunci percobaan login selama 15 detik setelah 5 kali password salah berturut-turut, terhubung ke `LoginDialog` (`test_f16_f17_...` PASS). |
| **F-18** | LOW | **FIXED AND VERIFIED** | `SchedulerService` memakai cache revisi `db.data_revision` sehingga saat idle membuka **0** koneksi SQLite berulang (`test_f11_f12_...` PASS). |
| **F-19** | LOW | **FIXED (Skrip Installer Terverifikasi; Uninstall Fisik Menunggu Uji Host)** | `[Registry]` di `BelOtomatisSekolah.iss` menambahkan `dontcreatekey uninsdeletevalue` untuk `KRONABEL` terlepas dari `Tasks: autostart` (`test_f01_...` PASS). |
| **F-20** | LOW | **FIXED (Dead Code Aktif Dibersihkan; Modul Legacy Kompatibilitas Dipertahankan)** | Dead code `audio_player.py:277` & `src/core/qt_compat.py` dihapus. `dashboard.py`, `schedule_page.py`, `audio_page.py`, serta utilitas aset `clean_clock.py`/`crop_assets.py` tetap dipertahankan demi kompatibilitas tes lama tanpa mengganggu runtime. |
| **Pytest Exit** | TEARDOWN | **FIXED AND VERIFIED** | Cleanup `qt_widget_cleanup` & `qapp.quit()` pada `tests/conftest.py` menurunkan crash teardown `0xC0000409` dari **3/15** (`test_profile_and_transparency.py`) dan intermittent full-suite menjadi **0/15** serta **`EXIT=0`** pada 3 kali eksekusi penuh berturut-turut. |

---

## 4. Hasil Pengujian Sebelum vs Sesudah

| Metrik Pengujian | Kondisi Pra-Phase 3 (Post-Fix Audit v1.2.5) | Kondisi Sesudah Phase 3 (Final Build v1.2.5) |
|---|---|---|
| **Jumlah Tes Total (`pytest tests`)** | `155 passed` | **`163 passed` (`0 failed`, `0 skipped`)** |
| **Exit Code Full Suite** | Intermittent `-1073740791 (0xC0000409)` pada Run 1 | **`EXIT=0` pada Run 1 (`32.17s`), Run 2 (`32.68s`), dan Run Pasca-Build (`30.52s`)** |
| **`tests/test_profile_and_transparency.py` (15×)** | `3/15` crash (`SIGABRT` / `-1073740791`) | **`0/15` crash (`15/15 EXIT=0`)** |
| **`tests/test_phase3_hardening_regression.py`** | Belum ada | **`8/8 passed` (`EXIT=0`)** |
| **`tests/test_executable_launch.py` & `test_installed_executable.py`** | `5 passed` (`dist` & `Portable ZIP` pra-Phase 3) | **`5/5 passed` (`11.31s`, `EXIT=0`)** |

---

## 5. Status Artefak Build v1.2.5 & Keutuhan v1.2.4

Seluruh artefak dibangun ulang oleh `build_release.py` (`BUILD_EXIT=0`, PyInstaller `6.22.3`, Inno Setup `6.4.1`, Python `3.11.9`, PySide6 `6.12.0`):

| Artefak | Lokasi | Ukuran (Bytes) | Checksum SHA-256 | Verifikasi |
|---|---|---|---|---|
| **Executable v1.2.5** | [KRONABEL.exe](file:///D:/BelOtomatisSekolah/dist/KRONABEL/KRONABEL.exe) | `2.007.088` | `aa4121c09735e037152121d26fca7de03a5e740b6032bf70ebc1283e882b3757` | `FileVersion=1.2.5.0`, `ProductName=Kronabel`, Manifest `PerMonitorV2` & `true/pm` aktif, lulus launch headless |
| **Setup Installer v1.2.5** | [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) | `47.882.680` | `d4ae12cb08fecca413a72e80af73a369cba487579bc1c05823f02c8937bcc7cc` | `FileVersion=1.2.5.0`, `ProductName=Kronabel`, `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` |
| **Portable ZIP v1.2.5** | [KRONABEL_Portable_v1.2.5.zip](file:///D:/BelOtomatisSekolah/release/KRONABEL_Portable_v1.2.5.zip) | `83.709.385` | `dd82c33494e288ebaf3ab50cf264c119d3a0f6a560f5f9fc481caf15515e6979` | Lulus ekstraksi & peluncuran pada `test_extracted_portable_zip_launch` |
| **Setup & Portable v1.2.4** | `release/KRONABEL_*_v1.2.4.*` | `47.852.146` / `83.677.286` | `d0357d...` / `82a82b...` | **100% Utuh tidak diubah** |

---

## 6. Risiko Regresi & Pengujian Fisik yang Belum Dilakukan

### Risiko Regresi Tersisa (Rendah–Sedang)
1. **Eksekusi Installer GUI di Lingkungan Host Nyata (`F-01`, `F-19`)**: Dalam lingkungan sandbox saat pengujian otomatis, proses silent installer `KRONABEL_Setup_v1.2.5.exe` terhenti sesudah membuat folder temp `%TEMP%\is-PGFUN.tmp` sehingga isi `test_isolated_install` belum tergantikan oleh installer. Perilaku `PrepareToInstall` (`taskkill BelOtomatisSekolah.exe`), penghapusan biner lama via `[InstallDelete]`, dan penghapusan registry uninstall tetap **harus diverifikasi langsung di host/VM Windows**.
2. **Konflik 2 Database Terisi (`F-02`)**: Ketika `%APPDATA%\BelOtomatisSekolah` dan `%APPDATA%\KRONABEL` sama-sama memiliki data aktif, sistem sengaja memilih DB yang aktivitasnya lebih baru dan mengarsipkan DB lainnya (`bel_sekolah_legacy_conflict_*.db` / `bel_sekolah_target_conflict_*.db`) tanpa penggabungan otomatis — jika sekolah sempat mengisi jadwal baru di kedua versi terpisah, operator harus memilih salah satu atau mengekspor manual.

### Daftar Uji Fisik yang Wajib Dilakukan Sebelum Publikasi Rilis
1. **Upgrade & Uninstall Langsung di Windows 10 & Windows 11**:
   - Jalankan `KRONABEL_Setup_v1.2.5.exe` di atas instalasi `v1.2.3` (saat `BelOtomatisSekolah.exe` masih aktif di tray) dan `v1.2.4` pada komputer/VM uji -> pastikan hanya 1 entri `Kronabel version 1.2.5` di *Installed Apps*, `BelOtomatisSekolah.exe` hilang, tidak ada proses ganda, dan data `%APPDATA%` aman.
2. **Uji Fisik Speaker Internal & Jack 3,5 mm**:
   - Verifikasi suara keluar pada speaker internal dan eksternal jack 3,5 mm, uji tombol **Tes Suara**, serta uji **cabut/pasang kabel jack saat audio berdurasi panjang sedang berbunyi** (`PLAYING`) dan verifikasi volume tersimpan setelah restart aplikasi.
3. **Uji Tampilan Fisik Berbagai Layar Sekolah**:
   - Uji langsung pada monitor fisik `1366×768` (`125%`), `1280×720` (`100%` dan `150%`), serta *Windows Text Scaling* `125%–150%`.
4. **Uji Operasi 24 Jam & Sleep/Wake**:
   - Pastikan pergantian hari pukul `00:00` me-refresh tabel jadwal dan bel pagi tetap tepat waktu setelah komputer bangun dari sleep.

---

## 7. Keputusan Akhir

### **`READY FOR PHYSICAL TESTING`**

**Alasan:**
- Seluruh **16 temuan terbuka** pada kode sumber telah diperbaiki beserta tes regresi deterministiknya, dan seluruh **163 pengujian otomatis lulus (`0 failed`, `EXIT=0`)** termasuk eliminasi crash teardown pytest `-1073740791 (0xC0000409)`.
- Seluruh artefak executable, installer, dan portable v1.2.5 telah dibangun ulang dan lolos pemeriksaan integritas, checksum SHA-256, manifest `PerMonitorV2`, serta keutuhan paket v1.2.4.
- Karena eksekusi GUI installer terhenti di batas sandbox dan validasi speaker fisik/monitor sekolah tidak dapat disimulasikan penuh secara headless, paket siap memasuki tahap **uji fisik di PC Windows 10/11 target** sebelum persetujuan publikasi rilis.
