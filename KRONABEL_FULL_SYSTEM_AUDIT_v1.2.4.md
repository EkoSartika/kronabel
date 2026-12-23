# KRONABEL FULL SYSTEM AUDIT — PHASE 1
## Comprehensive Bug Discovery & Risk Assessment
**Target Audit:** KRONABEL v1.2.4 (Git Tag `v1.2.4` / Commit `1e132e5`)  
**Lokasi Proyek:** `D:\BelOtomatisSekolah`  
**Lingkungan Target:** Windows 10 64-bit, Windows 11 64-bit, Python 3.11.9, PySide6 6.12.0 (Qt 6.12.0), Qt Multimedia, SQLite, PyInstaller 6.22.3, Inno Setup  
**Mode Pelaksanaan:** READ-ONLY Audit (Tidak mengubah kode, database pengguna, installer, maupun GitHub Release v1.2.4)

> **Catatan Konteks Repository:** Analisis kode v1.2.4 pada laporan ini diverifikasi langsung terhadap snapshot resmi Git Tag `v1.2.4` (`1e132e5`) serta artefak distribusi `release\KRONABEL_Setup_v1.2.4.exe` dan `release\KRONABEL_Portable_v1.2.4.zip` secara READ-ONLY. Di working tree lokal juga terdapat modifikasi draf v1.2.5 belum dikomit dari sesi sebelumnya, yang tidak dicampur ke dalam kesimpulan kondisi v1.2.4.

---

## 1. Executive Summary

Audit menyeluruh (Phase 1) terhadap **KRONABEL v1.2.4** menemukan bahwa subsistem inti penjadwalan otomatis, idempotensi log harian, autentikasi lokal (`PBKDF2-HMAC-SHA256`), SQLite Backup/Restore dengan proteksi Zip Slip, serta perutean perangkat output audio (`QMediaDevices` / speaker eksternal jack 3,5 mm) memiliki fondasi teknis yang kuat. Namun, ditemukan **20 temuan risiko/bug** di berbagai lapisan (**2 CRITICAL, 6 HIGH, 8 MEDIUM, 4 LOW**) yang berpotensi menyebabkan masalah serius saat aplikasi dipasang atau digunakan di komputer sekolah lain pada produksi.

Temuan paling mendesak meliputi:
1. **Prefensi volume tersimpan (`app_settings.volume`) tidak dimuat saat startup** (`AudioPlayer.__init__` mengunci `80%` hingga pengguna login ke menu Pengaturan).
2. **Dua pengaturan UI pada halaman Pengaturan (`playback_busy_policy` dan `confirm_manual_bell`) tidak pernah dibaca/diterapkan** oleh `SchedulerService` maupun `MainWindow`.
3. **Konflik upgrade lintas nama executable (`BelOtomatisSekolah.exe` v1.2.3 → `KRONABEL.exe` v1.2.4)**: Jika v1.2.3 sedang berjalan saat upgrade, installer Inno Setup tidak menutup proses lama dan kedua versi menggunakan nama lock `QLocalServer` berbeda, memungkinkan **2 instance berjalan bersamaan dan membunyikan bel ganda**.
4. **Celah migrasi folder data lama (`%APPDATA%\BelOtomatisSekolah` → `%APPDATA%\KRONABEL`)**: Tidak memindahkan folder `backgrounds/`, tidak memperbarui `stored_path` audio kustom non-template di DB, dan mengabaikan database lama bila database target sudah terlanjur terbentuk.
5. **Kerusakan tata letak & DPI pada komputer Windows lain**: Tidak ada manifest `PerMonitorV2`, `MainWindow` bertumpuk 5 px antara kotak jam dan baris tombol kontrol pada ukuran bawaan, gambar latar QSS `background-image` tidak diskalakan, `AdminWindow` meluap keluar layar pada resolusi `1366×768 @ 125%`, `1280×720 @ 100%/150%`, dan `1920×1080 @ 175%`, serta halaman `HistoryPage` dan `SettingsPage` bertumpuk/terpotong di lebar sempit.

---

## 2. Inventarisasi Proyek (Snapshot v1.2.4)

### 2.1 Struktur Folder & File Utama
- **Root (`D:\BelOtomatisSekolah`)**: `main.py`, `BelOtomatisSekolah.spec`, `build_release.py`, `file_version_info.txt`, `requirements.txt`, `README.md`, `.gitignore`, `clean_clock.py` *(utilitas lama)*, `crop_assets.py` *(utilitas lama)*.
- **Inti (`src/core/`)**: `config.py`, `autostart.py`, `win7_compat.py`, `qt_compat.py` *(tidak terpakai runtime)*.
- **Database & Model (`src/database/`, `src/models/`)**: `db.py`, `repositories.py`, `models.py`.
- **Layanan (`src/services/`)**: `audio_player.py`, `scheduler.py`, `auth_service.py`, `backup_service.py`, `clock_service.py`.
- **Antarmuka (`src/ui/`)**:
  - Aktif: `main_window.py`, `admin_window.py`, `batch_schedule_page.py`, `audio_code_page.py`, `profile_page.py`, `history_page.py`, `background_page.py`, `settings_page.py`, `auth_dialogs.py`, `dialog_helper.py`.
  - Legacy / Kompatibilitas Tes Lama: `dashboard.py`, `schedule_page.py`, `audio_page.py`.
- **Installer (`installer/`)**: `BelOtomatisSekolah.iss`, `README.txt`.
- **Aset (`assets/`)**: 13 file PNG, 1 ICO (`app_icon.ico`), serta folder `assets/sounds/` (16 file `.mp3`, 3 file `.wav`, `README.txt`).
- **Pengujian (`tests/`)**: 27 file uji unit & integrasi (`conftest.py` + 26 modul `test_*.py`).
- **Rilis (`release/`)**: `KRONABEL_Setup_v1.2.4.exe` (47.852.146 bytes, SHA-256 `d0357d41e21ba1d8b862bce1e539962d051274ecde6b5535fd5e436021f163ab`), `KRONABEL_Portable_v1.2.4.zip` (83.677.286 bytes, SHA-256 `82a82b4c6dbd282d382319e973de5c9bd0461a6d8ab7c4aba1eaea7fba6b7761`), serta arsip rilis v1.2.0–v1.2.3.

### 2.2 Entry Point, Dependency, Qt, PyInstaller, Inno Setup
- **Entry Point**: `main.py` (`SingleInstanceApp` via `QLocalServer` + `MainWindow` + `QSystemTrayIcon`).
- **Dependency (`requirements.txt`)**: `PySide6>=6.6.0` (terpasang `6.12.0`), `pytest>=8.0.0`, `pyinstaller>=6.0.0` (terpasang `6.22.3`).
- **Konfigurasi Qt**: `Qt.FramelessWindowHint | Qt.Tool` pada `MainWindow`, `WA_TranslucentBackground` kondisional DWM, `setQuitOnLastWindowClosed(False)`.
- **PyInstaller (`BelOtomatisSekolah.spec`)**: Mode `onedir`, `name='KRONABEL'`, `console=False`, menyertakan `assets/` dan `file_version_info.txt`, mengecualikan modul berat & `PySide2`/`shiboken2`. **Belum menyertakan manifest `PerMonitorV2` DPI awareness.**
- **Inno Setup (`installer/BelOtomatisSekolah.iss`)**: `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}`, `AppName=Kronabel`, `AppVerName=Kronabel version 1.2.4`, `PrivilegesRequired=lowest`, kedua task (`desktopicon`, `autostart`) aktif default.

### 2.3 File Tidak Digunakan / Dead Code / Duplikasi
1. `clean_clock.py` dan `crop_assets.py` di root: skrip pengolahan aset satu kali.
2. `src/core/qt_compat.py`: tidak pernah diimpor oleh aplikasi maupun test.
3. `src/ui/dashboard.py`, `src/ui/schedule_page.py`, `src/ui/audio_page.py`: komponen UI generasi sebelum redesain yang tidak lagi ditampilkan di `MainWindow`/`AdminWindow`, hanya dipakai oleh properti kompatibilitas & test lama.
4. `src/ui/main_window.py` baris 1060 vs baris 1357: `contextMenuEvent` didefinisikan dua kali (definisi pertama tertimpa total).
5. `src/services/audio_player.py` baris 277: `self.player.errorOccurred.connect(self._on_error_occurred)` tidak pernah tercapai (*unreachable*) setelah blok `try/except return`.

---

## 3. Arsitektur Aplikasi

```
main.py (SingleInstanceApp, QApplication, OS Shutdown Hooks)
  └── MainWindow (Panel Ringkas Frameless + Tray Icon + Clock Timer 500ms)
        ├── SchedulerService (Timer 1000ms + Cache Idempotensi + Countdown)
        │     ├── IClock / SystemClock
        │     ├── ProfileRepository / ScheduleRepository / BellLogRepository
        │     └── AudioPlayer (Single Active Audio Controller + Session Token)
        │           ├── QMediaPlayer + QAudioOutput + QMediaDevices
        │           └── WinMMPlayer (winmm.dll fallback Win7/8 & errorOccurred)
        ├── AuthService (PBKDF2-HMAC-SHA256) ──> LoginDialog / SetupPasswordDialog
        └── AdminWindow (Jendela Pengelola Tabbed)
              ├── BatchSchedulePage (Jadwal Senin–Sabtu & Salin Hari)
              ├── AudioCodePage (Pustaka Lagu Berkode)
              ├── ProfilePage (Reguler/Ramadan/Ujian)
              ├── HistoryPage (Log & Paginasi)
              ├── BackgroundPage (Kustomisasi Gambar & Transparansi)
              └── SettingsPage (Audio Output, Volume, Autostart, BackupService)
```

---

## 4. Matriks Status Audit Lintas Area

| Area | Status | Bukti | Catatan |
|---|---|---|---|
| **Scheduler & Jadwal Senin–Sabtu** | FINDING | `scheduler.py:165, 198, 250`, `main_window.py:851` | Pencocokan detik eksak `==` rawan terlewat jika UI freeze (>1s saat backup ZIP); jadwal yang diubah jamnya hari yang sama diblokir idempotensi; tombol ON/OFF & tray OK |
| **Audio Internal/Eksternal & Session Token** | FINDING | `audio_player.py:115, 250, 277, 456, 703` | Perutean jack 3,5 mm & session token berjalan baik; namun volume tersimpan tidak dimuat saat startup; dead code L277; potensi fallback `play_file` saat device dicabut saat playback |
| **Pengaturan UI & Bel Manual** | FINDING | `settings_page.py:385, 391`, `main_window.py:869` | `playback_busy_policy` dan `confirm_manual_bell` tidak pernah dibaca; `MainWindow` mendefinisikan `contextMenuEvent` ganda |
| **Tampilan & Kompatibilitas Windows (DPI/Scaling)** | FINDING | Inspeksi kode `v1.2.4` + tangkapan layar terukur (`audit_before/`) | Overlap 5 px di `MainWindow`; tanpa manifest `PerMonitorV2`; `AdminWindow` melebihi layar `1366×768@125%` dan `1280×720@150%`; tab Riwayat & Pengaturan bertumpuk/terpotong |
| **Database & Preservasi/Migrasi Data** | FINDING | `config.py:55-68`, `db.py:98-123, 286`, `backup_service.py:106` | Folder `backgrounds/` tidak ikut dimigrasi; DB lama diabaikan jika DB target sudah ada; path DB kustom audio tetap menunjuk folder lama; `_handle_corrupt_database` gagal buka ulang file korup |
| **Keamanan & Autentikasi** | FINDING | `auth_service.py:29-65`, `repositories.py`, `backup_service.py:41` | PBKDF2-HMAC-SHA256 100k iterasi + Zip Slip guard + query SQL berparameter kuat; namun belum ada rate-limit login / pemulihan password lupa |
| **Installer, Portable & Upgrade** | FINDING | `BelOtomatisSekolah.iss:1-69`, `release/KRONABEL_*_v1.2.4.*` | `AppId` terjaga baik; namun `BelOtomatisSekolah.exe` v1.2.3 tidak otomatis ditutup saat upgrade ke `KRONABEL.exe` v1.2.4 sehingga 2 versi bisa berjalan bersamaan |
| **Stabilitas, Sleep/Wake, Fisik Multi-OS** | PARTIAL / NOT TESTED | Analisis statis `main.py`, `scheduler.py`, `settings_page.py` | Penanganan `WM_ENDSESSION` & `aboutToQuit` baik; backup ZIP sinkron memblokir event loop; **perilaku fisik di PC Windows 10 nyata & semua resolusi fisik belum diuji langsung (NOT TESTED)** |

---

## 5. Hasil Audit Fungsional (Ringkasan Area 1–24)

- **Berfungsi Baik (Terverifikasi Kode & Test Suite)**: Inisialisasi/aktivasi multi-profil dalam satu transaksi (`ProfileRepository.set_active`), pencegahan duplikasi jam pada hari yang sama, penghitungan *countdown* lintas hari hingga hari operasional berikutnya, *Single Active Audio Controller* dengan `active_session_id`, interupsi manual deterministik, dan deteksi konflik manual vs jadwal otomatis (`status='missed'`).
- **Kelemahan Fungsional Teridentifikasi**:
  1. Volume aplikasi selalu kembali ke 80% saat restart sebelum `SettingsPage` dibuka.
  2. Opsi *Kebijakan Ketika Suara Lain Sedang Diputar* (`reject`/`queue`) dan *Konfirmasi Bel Manual* di `SettingsPage` hanya tersimpan di database tanpa efek perilaku.
  3. Pencocokan jadwal `s.bell_time == current_time_str` berbasis timer 1000 ms rentan melompati jadwal saat event loop UI tertahan >1 detik (misalnya saat kompresi backup ZIP sinkron atau modal `QFileDialog` tertentu).
  4. Mengedit jam bel milik jadwal yang sudah berbunyi lebih awal di hari yang sama tidak akan berbunyi pada jam barunya karena `is_schedule_executed_today()` hanya memeriksa `schedule_id` + tanggal, mengabaikan jam (`scheduled_at` time).
  5. Setelah lewat tengah malam tanpa pembunyian bel atau restart, tabel kanan `MainWindow` tidak otomatis diperbarui ke jadwal hari baru sampai ada event bel atau refresh manual.
  6. `MainWindow._on_next_bell_updated` mencari kode audio hanya di `current_day_schedules` (hari ini), sehingga saat hitung mundur menuju jadwal esok hari, kode lagu sering tampil sebagai `[-]` atau kode hari ini yang kebetulan jamnya sama.

---

## 6. Hasil Audit Tampilan & Kompatibilitas Windows (Target Matriks)

Analisis geometris langsung dan uji render terhadap kode **v1.2.4** (`audit_before/main_default.png` & `audit_baseline.py` pada lingkungan Windows 11 1920×1200 @ 125% serta simulasi batas layar logis):

| Resolusi Target | Scaling | Area Kerja Logis | `MainWindow` (v1.2.4: 740×380, sizeHint 742×393) | `AdminWindow` (v1.2.4: 1024×680, min 920×580) |
|---|---|---|---|---|
| 1920×1080 | 100% | 1920×1032 | Muat di layar, **tetapi tombol kontrol menimpa kotak jam 5 px & ornamen jam terpotong** | Muat di layar |
| 1920×1080 | 125% | 1536×825 | Muat, **tetapi overlap internal 5 px + tanpa manifest PerMonitorV2** | Muat |
| 1600×900 | 100% | 1600×852 | Muat, **overlap internal 5 px + ornamen terpotong** | Muat |
| 1366×768 | 100% | 1366×720 | Muat, **overlap internal 5 px** | Muat tipis (sisa ~40 px vertikal) |
| 1366×768 | 125% | 1092×576 | Muat, **overlap internal + risiko scroll bel manual** | **GAGAL MUAT: min 580 > 576, 680 meluap 104 px** |
| 1280×720 | 100% | 1280×672 | Muat, **overlap internal** | **GAGAL MUAT: tinggi 680 > 672 (terpotong bawah)** |
| 1280×720 | 150% | 853×448 | Muat sangat rapat; rawan clipping jika Text Scale > 100% | **GAGAL TOTAL: lebar 920 > 853 & tinggi 580 > 448** |

*Catatan kejujuran pengujian*: Kondisi fisik langsung pada Windows 10 serta tiap monitor fisik beresolusi 1366×768 / 1280×720 belum dijalankan pada mesin terpisah (**NOT TESTED secara fisik**); temuan di atas dibuktikan melalui metrik geometris aktual Qt `availableGeometry()` dan tangkapan layar terukur pada ukuran jendela terkait.

---

## 7. Hasil Audit Audio

- Implementasi **Single Active Audio Controller** + **session token** (`active_session_id`, `_suppress_callbacks`) sudah efektif mencegah *race condition* callback lama dan suara ganda pada `QMediaPlayer`.
- `QMediaDevices.audioOutputsChanged` langsung memperbarui `QAudioOutput.setDevice()` saat kabel jack 3,5 mm dipasang/dicabut (kecuali bila `QAudioOutput` belum berpindah stream aktif saat sedang *playing* di beberapa driver audio Windows).
- Risiko teridentifikasi:
  1. Volume tersimpan tidak dibaca pada inisialisasi `AudioPlayer`.
  2. Dead code `errorOccurred.connect` di baris 277.
  3. Bila pengguna memutar audio di mode `QT_QPA_PLATFORM=offscreen`, `AudioPlayer.play_file` menyimulasikan status `PLAYING` tanpa timer penyelesaian sehingga `playback_completed` tidak otomatis terpanggil di mode headless.
  4. Jika perangkat audio dilepas di tengah pemutaran aktif, perilaku berkelanjutan antara `QAudioOutput.setDevice()` vs `errorOccurred` -> `WinMMPlayer` sangat bergantung pada driver audio Windows masing-masing PC (belum terverifikasi di semua driver laptop sekolah).

---

## 8. Hasil Audit Database & Preservasi Data

- Skema SQLite (`profiles`, `audio_files`, `schedules`, `bell_logs`, `app_settings`) menggunakan *Primary Key*, *Foreign Key* (`ON DELETE CASCADE` / `SET NULL`), constraint `UNIQUE`, dan indeks (`idx_schedules_day_time`, `idx_bell_logs_executed_at`, `idx_audio_files_code`).
- `PRAGMA foreign_keys = ON` dan `PRAGMA journal_mode = WAL` aktif di setiap koneksi.
- Masalah kritis pada **Migrasi `%APPDATA%\BelOtomatisSekolah` → `%APPDATA%\KRONABEL`** (`v1.2.4:src/core/config.py:55-68`) dan **Backup/Recovery**:
  1. Folder `backgrounds/` tidak ikut disalin saat migrasi awal.
  2. Jalur file (`audio_files.stored_path`) milik lagu kustom pengguna tetap menunjuk folder lama `%APPDATA%\BelOtomatisSekolah\sounds\...`.
  3. Jika user menjalankan Portable v1.2.4 lebih dahulu (membentuk `%APPDATA%\KRONABEL\data\bel_sekolah.db` kosong), data lama yang jauh lebih baru di `%APPDATA%\BelOtomatisSekolah` tidak akan pernah dimigrasi.
  4. `DatabaseManager._handle_corrupt_database()` hanya menyalin (`.bak`) tanpa menyingkirkan file korup sebelum memanggil `sqlite3.connect` ulang, sehingga pemulihan database korup gagal.
  5. `BackupService.create_backup()` tidak menyertakan gambar kustom di `backgrounds/`, dan menolak seluruh backup secara total apabila 1 file audio tidak ditemukan di disk.

---

## 9. Hasil Audit Keamanan

- **SQL Injection**: Aman — seluruh query memakai placeholder `?` (`sqlite3` parameterized queries).
- **Backup Path Traversal (Zip Slip)**: Aman — `_safe_extract()` memverifikasi `relative_to(resolved_target)` sebelum mengekstrak ZIP.
- **Password Storage**: Aman — `PBKDF2-HMAC-SHA256` dengan `100.000` iterasi, random 16-byte hex salt, dan `hmac.compare_digest`.
- **Kelemahan Keamanan / Akses**:
  1. Tidak ada batas percobaan (*rate limiting* / jeda) pada `LoginDialog` terhadap tebakan brute-force lokal, serta panjang minimum password hanya 4 karakter.
  2. Tidak ada mekanisme *recovery* password resmi selain memodifikasi tabel SQLite secara manual; sebaliknya siapa saja dengan akses Windows lokal dapat menyunting `bel_sekolah.db` tanpa enkripsi SQLite.
  3. Hak akses folder `%APPDATA%\KRONABEL` bergantung pada profil Windows standar pengguna (aman untuk single-operator PC, namun dapat diakses bersama bila beberapa guru memakai akun Windows yang sama).

---

## 10. Hasil Audit Installer, Portable, & Stabilitas

- `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` terjaga, mencegah entri ganda di *Windows Installed Apps*.
- Masalah upgrade v1.2.3 → v1.2.4:
  1. `BelOtomatisSekolah.exe` yang sedang aktif saat instalasi tidak terdeteksi oleh Inno Setup Restart Manager dan menggunakan nama mutex/socket single-instance lama (`BelOtomatisSekolah_SingleInstanceLock`), sehingga **versi v1.2.3 dan v1.2.4 bisa berjalan bersamaan dan membunyikan bel dua kali**.
  2. File biner lama `BelOtomatisSekolah.exe` tetap tertinggal di folder instalasi lama setelah upgrade.
  3. Jika `autostart` diaktifkan secara manual lewat menu Pengaturan (bukan lewat checkbox installer), uninstaller tidak menghapus entri registry autostart tersebut karena flag `uninsdeletevalue` terikat `Tasks: autostart`.
- Stabilitas jangka panjang:
  - Kompresi ZIP pada `BackupService.create_backup()` dan restore berjalan sinkron di main GUI thread, berisiko membekukan UI dan menahan tick scheduler selama beberapa detik bila file audio berukuran besar.
  - `SchedulerService._tick()` membuka minimal 3 koneksi SQLite baru per detik (~10.800 siklus koneksi + WAL check per jam).

---

## 11. Daftar Seluruh Temuan (Detailed Findings)

### [F-01] Konflik Dual-Instance & Sisa Biner Lama Saat Upgrade v1.2.3 → v1.2.4
- **Kategori**: **CRITICAL**
- **Lokasi**: `installer/BelOtomatisSekolah.iss:42-55`, `main.py:214`
- **Bukti Teknis**: `main.py:214` memakai `lock_name = f"{APP_NAME}_SingleInstanceLock"` (berubah dari `BelOtomatisSekolah_SingleInstanceLock` menjadi `KRONABEL_SingleInstanceLock`). Installer v1.2.4 menginstal `KRONABEL.exe` di samping `BelOtomatisSekolah.exe` tanpa `[InstallDelete]` atau penghentian proses lama (`AppMutex`/taskkill).
- **Penyebab**: Perubahan nama executable & lock ID tanpa koordinasi penghentian proses lama di skrip Inno Setup.
- **Dampak**: Jika v1.2.3 sedang berjalan di tray saat pengguna mengupgrade ke v1.2.4, kedua proses dapat aktif bersamaan dan membunyikan bel dua kali di sekolah, serta file lama `BelOtomatisSekolah.exe` tetap tersisa di folder program.
- **Skenario Reproduksi**: Jalankan `BelOtomatisSekolah.exe` v1.2.3 -> instal `KRONABEL_Setup_v1.2.4.exe` -> jalankan KRONABEL di akhir wizard.
- **Rekomendasi**: Cek juga legacy lock name di `SingleInstanceApp` atau hentikan proses `BelOtomatisSekolah.exe` via `[InstallDelete]` / `BeforeInstall` Inno Setup, serta hapus `BelOtomatisSekolah.exe` lama saat upgrade.
- **Risiko Perbaikan**: Rendah (aman jika pengecekan nama proses terbatas pada executable lama).
- **Kepastian**: **CONFIRMED**

### [F-02] Celah Migrasi Folder Data Lama (`backgrounds/`, DB Target Terlanjur Ada, & Path Audio Kustom)
- **Kategori**: **CRITICAL**
- **Lokasi**: `v1.2.4:src/core/config.py:55-68`, `src/database/db.py:286`
- **Bukti Teknis**: `get_user_data_dir()` hanya menyalin `["data", "sounds", "backups"]` bila `db_target` belum ada. Folder `backgrounds/` tidak disalin, `audio_files.stored_path` lagu kustom non-template tetap berisi path absolut lama `%APPDATA%\BelOtomatisSekolah\sounds\...`, dan bila DB kosong di `%APPDATA%\KRONABEL` sudah terbentuk lebih dulu (mis. uji Portable), DB lama terabaikan.
- **Penyebab**: Logika migrasi satu kali hanya mengecek keberadaan file `bel_sekolah.db` tanpa migrasi path DB internal maupun direktori `backgrounds/`.
- **Dampak**: Latar kustom pengguna hilang saat folder lama dihapus; pengguna yang sempat membuka v1.2.4 sebelum memindahkan data kehilangan jadwal lamanya; path DB audio kustom tidak terbarui ke folder baru.
- **Skenario Reproduksi**: Buka Portable v1.2.4 sekali pada PC dengan data v1.2.3, lalu cek apakah jadwal v1.2.3 termuat.
- **Rekomendasi**: Tambahkan `backgrounds` ke daftar migrasi, perbaiki `stored_path` untuk seluruh record `audio_files` dan `app_settings` (`*_background_path`) saat migrasi, serta deteksi DB kosong/bawaan vs DB lama yang memiliki jadwal.
- **Risiko Perbaikan**: Sedang (harus hati-hati agar tidak menimpa data v1.2.4 yang memang sengaja sudah diisi baru).
- **Kepastian**: **CONFIRMED**

### [F-03] Preferensi Volume Tersimpan Tidak Pernah Dimuat Saat Aplikasi Dimulai
- **Kategori**: **HIGH**
- **Lokasi**: `src/services/audio_player.py:115`, `main.py:240`, `src/ui/settings_page.py:374-382`
- **Bukti Teknis**: `AudioPlayer.__init__` memanggil `self.set_volume(80)` secara hardcoded (L115). Pencarian di seluruh `src/` membuktikan `"volume"` hanya dibaca di `SettingsPage.load_settings()` (L374), yang hanya dieksekusi setelah admin login dan `AdminWindow` dibuat.
- **Penyebab**: `AudioPlayer` memuat `audio_output_*` di `_load_device_settings()`, tetapi lupa memuat kunci `"volume"`.
- **Dampak**: Sekolah yang mengecilkan/membesarkan volume (misal 25% atau 100%) akan selalu mendengar bel pada volume 80% setiap kali komputer dihidupkan ulang sampai ada yang login ke menu Setting.
- **Skenario Reproduksi**: Ubah volume di Setting ke 20% -> tutup KRONABEL -> buka kembali KRONABEL -> tekan tombol bel manual.
- **Rekomendasi**: Baca `settings_repo.get("volume", "80")` di `AudioPlayer.__init__`.
- **Risiko Perbaikan**: Sangat rendah.
- **Kepastian**: **CONFIRMED**

### [F-04] Pengaturan `playback_busy_policy` dan `confirm_manual_bell` Hanya Hiasan UI (Tidak Berfungsi)
- **Kategori**: **HIGH**
- **Lokasi**: `src/ui/settings_page.py:184-198, 385-393, 583-591`, `src/services/scheduler.py:309`, `v1.2.4:src/ui/main_window.py:787`
- **Bukti Teknis**: Hasil pencarian kode menunjukkan `playback_busy_policy` (`reject`/`interrupt`/`queue`) dan `confirm_manual_bell` tidak pernah dibaca oleh `SchedulerService`, `AudioPlayer`, maupun `MainWindow`. `MainWindow._play_manual_bell` memanggil `trigger_manual_bell()` langsung tanpa dialog konfirmasi dan selalu menginterupsi audio aktif.
- **Penyebab**: Fitur UI disimpan ke `app_settings` tetapi belum dihubungkan ke logika pemutaran & UI panel utama.
- **Dampak**: Operator sekolah menyangka mode `"Tolak"` / `"Antrekan"` dan dialog konfirmasi bel manual aktif, padahal tidak pernah bekerja.
- **Skenario Reproduksi**: Centang konfirmasi bel manual atau pilih kebijakan `"reject"`, lalu tekan tombol bel manual di panel utama.
- **Rekomendasi**: Implementasikan konfirmasi opsional di `_play_manual_bell` saat `confirm_manual_bell == "true"` dan hubungkan kebijakan sibuk, atau sesuaikan opsi UI dengan kontrak perilaku resmi.
- **Risiko Perbaikan**: Sedang (perlu menjaga aturan prioritas interupsi manual v1.2.1 agar tidak melanggar uji regresi yang sudah ada).
- **Kepastian**: **CONFIRMED**

### [F-05] `AdminWindow` Meluap Keluar Batas Layar pada Laptop 1366×768@125% dan 1280×720@100%/150%
- **Kategori**: **HIGH**
- **Lokasi**: `v1.2.4:src/ui/admin_window.py:61-62, 146, 211`
- **Bukti Teknis**: `self.resize(1024, 680)` dan `self.setMinimumSize(920, 580)` tanpa tombol Minimize/Maximize. Pada `1366×768 @ 125%` area kerja logis hanya `1092×576`, dan pada `1280×720 @ 150%` hanya `853×448`.
- **Penyebab**: Ukuran minimum dan awal window dikodekan keras melebihi ukuran layar logis laptop standar ber-scaling.
- **Dampak**: Bagian bawah/kanan jendela Pengelola (pagination Riwayat, tombol Restore Backup, tombol Simpan) terpotong keluar layar dan tidak bisa di-maximize/diperkecil.
- **Skenario Reproduksi**: Buka Area Pengelola pada laptop `1366×768` dengan Display Scaling Windows `125%` atau `1280×720` scaling `150%`.
- **Rekomendasi**: Hitung ukuran minimum & awal dari `screen.availableGeometry()`, tambah tombol Maximize/Minimize, serta buat sidebar scrollable.
- **Risiko Perbaikan**: Rendah.
- **Kepastian**: **CONFIRMED**

### [F-06] `MainWindow` Tumpang Tindih 5 px antara Kotak Jam & Baris Kontrol serta Tanpa DPI Manifest `PerMonitorV2`
- **Kategori**: **HIGH**
- **Lokasi**: `v1.2.4:src/ui/main_window.py:84-85, 206, 243, 355`, `v1.2.4:BelOtomatisSekolah.spec:71-89`, `v1.2.4:src/core/win7_compat.py:58`
- **Bukti Teknis**: Pada pengukuran runtime `v1.2.4`: `MainWindow` berukuran `740×380` sedangkan `sizeHint` `742×393`; `clock_box` berakhir di `y=172` sementara `btn_on` mulai di `y=167` (tumpang tindih 5 px). `KRONABEL.exe` tidak memuat tag `<dpiAwareness>`/`<dpiAware>` di manifest. QSS `background-image` pada `clock_bg_clean.png` (`534×126`) terpotong di kiri-kanan pada panel `390 px`.
- **Penyebab**: Gabungan `setFixedHeight` berlapis melebihi `resize(740, 380)`, tidak adanya manifest DPI awareness, dan penggunaan QSS `background-image` statis.
- **Dampak**: Baris tombol ON/OFF/Setting menimpa bingkai emas kotak jam; ornamen sudut kotak jam hilang; tombol bel manual kanan (`BEL G`/`BEL N`) terpotong scrollbar di font berbeda/scaling Windows.
- **Skenario Reproduksi**: Jalankan `KRONABEL.exe` v1.2.4 di Windows dengan Display Scaling 100%/125%/150% atau Text Scaling >100%.
- **Rekomendasi**: Kurangi/atur fleksibel tinggi tetap & margin agar `sizeHint <= 350 px`, tambahkan manifest `PerMonitorV2`, dan gunakan rendering gambar `QPainter` skalabel.
- **Risiko Perbaikan**: Rendah (tetap jaga `width <= 750`, `height <= 400` untuk panel ringkas).
- **Kepastian**: **CONFIRMED**

### [F-07] Pencocokan Jadwal Detik Eksak (`==`) Rawan Melewatkan Bel Saat Event Loop Tertahan >1 Detik
- **Kategori**: **HIGH**
- **Lokasi**: `src/services/scheduler.py:67, 165`, `src/ui/settings_page.py:630-725`
- **Bukti Teknis**: `SchedulerService._tick()` berjalan via `QTimer(1000)` dan memeriksa `if s.bell_time == current_time_str` (presisi detik tunggal). Sementara `BackupService.create_backup()` & `restore_backup()` berjalan sinkron di GUI thread.
- **Penyebab**: Tidak ada jendela toleransi (*grace window*, mis. beberapa detik lewat) maupun pemrosesan backup di worker thread.
- **Dampak**: Jika komputer mengalami freeze sesaat, wake dari sleep ringan, atau operator sedang membuat backup ZIP tepat ketika detik `:00` tiba, bel terlewat permanen tanpa suara dan tanpa log `"missed"`.
- **Skenario Reproduksi**: Buat jadwal pada detik `:00`, jalankan kompresi file besar sinkron pada `:59`–`:01`.
- **Rekomendasi**: Jalankan backup/restore di thread latar (`QThread`) dan pertimbangkan toleransi jendela waktu kecil yang aman dari eksekusi ganda berkat idempotensi DB.
- **Risiko Perbaikan**: Sedang (harus mencegah bel terlambat berbunyi berjam-jam kemudian jika aplikasi baru dibuka siang hari — batas toleransi harus sempit, misal 3–5 detik).
- **Kepastian**: **LIKELY**

### [F-08] Jadwal yang Diedit ke Jam Lebih Baru di Hari yang Sama Terblokir Idempotensi DB
- **Kategori**: **HIGH**
- **Lokasi**: `src/database/repositories.py:690-706`, `src/services/scheduler.py:173-180`, `src/ui/batch_schedule_page.py:570`
- **Bukti Teknis**: `is_schedule_executed_today(schedule_id, date_str)` memeriksa `WHERE schedule_id = ? AND scheduled_at LIKE '{date_str}%'` tanpa membandingkan jam `bell_time` yang dijadwalkan! Dan `_executed_cache` hanya menyimpan `(today_date, schedule.id)`.
- **Penyebab**: Kunci idempotensi memakai `(date, schedule_id)` bukan `(date, schedule_id, bell_time)`.
- **Dampak**: Jika jadwal pukul `07:00` sudah berbunyi lalu operator mengubah jam baris jadwal yang sama menjadi `09:00` untuk bel mendadak hari itu, bel pukul `09:00` tidak akan berbunyi.
- **Skenario Reproduksi**: Jadwal ID 5 berbunyi 07:00 -> ubah jam jadwal ID 5 menjadi 09:00 -> tunggu 09:00.
- **Rekomendasi**: Sertakan `bell_time` dalam pengecekan `is_schedule_executed_today` dan `_executed_cache` (atau bersihkan cache saat jadwal disimpan).
- **Risiko Perbaikan**: Rendah.
- **Kepastian**: **CONFIRMED**

### [F-09] `HistoryPage` dan `SettingsPage` Bertumpuk / Terpotong pada Lebar Jendela Pengelola Sempit
- **Kategori**: **MEDIUM**
- **Lokasi**: `v1.2.4:src/ui/history_page.py:290-335`, `v1.2.4:src/ui/settings_page.py:106-130`, `v1.2.4:src/ui/audio_code_page.py:412`
- **Bukti Teknis**: Di `admin_small_3_history.png` (lebar `840 px`), tombol `Terapkan` menimpa dropdown `Semua Status`; di `admin_small_5_settings.png`, nama perangkat audio mendorong tombol `Tes Suara` terpotong hingga `"Te"`; di `AudioCodePage` L412 warna teks `✔ Tersedia` tidak diatur eksplisit.
- **Penyebab**: `QComboBox` memakai `AdjustToContentsOnFirstShow` tanpa batas konten minimum, serta baris filter `HistoryPage` terlalu padat untuk `< 900 px`.
- **Dampak**: Operator pada layar resolusi rendah/scaling 150% tidak dapat menekan tombol `Tes Suara` maupun memakai filter `HistoryPage` dengan rapi.
- **Rekomendasi**: Gunakan `AdjustToMinimumContentsLengthWithIcon`, buat baris filter adaptif, dan atur warna foreground eksplisit.
- **Risiko Perbaikan**: Rendah.
- **Kepastian**: **CONFIRMED**

### [F-10] `DatabaseManager._handle_corrupt_database()` Gagal Memulihkan DB Korup
- **Kategori**: **MEDIUM**
- **Lokasi**: `src/database/db.py:111-130`
- **Bukti Teknis**: Saat `sqlite3.connect` / `execute` melempar `DatabaseError`, `_handle_corrupt_database()` hanya menjalankan `shutil.copy2(self.db_path, backup_path)` lalu `get_connection()` membuka lagi `self.db_path` yang **masih rusak** di baris 113–122!
- **Penyebab**: File korup disalin, tidak digeser/dihapus (`unlink`/`replace`) terlebih dahulu agar SQLite dapat membuat file DB baru yang bersih.
- **Dampak**: Bila file SQLite benar-benar rusak di PC sekolah, aplikasi tetap gagal start berulang kali sampai file dihapus manual.
- **Rekomendasi**: Pindahkan (`shutil.move`) file korup ke `.bak` (termasuk `-wal` dan `-shm`), lalu panggil `initialize_database()` pada file baru.
- **Risiko Perbaikan**: Sedang (pastikan `DatabaseError` bukan sekadar lock sementara sebelum memindahkan file).
- **Kepastian**: **CONFIRMED**

### [F-11] Pergantian Hari Tengah Malam Tidak Otomatis Memperbarui Daftar Jadwal di `MainWindow`
- **Kategori**: **MEDIUM**
- **Lokasi**: `v1.2.4:src/ui/main_window.py:841-880`
- **Bukti Teknis**: `_on_clock_tick()` memperbarui teks jam dan tanggal, tetapi tidak pernah memeriksa pergantian tanggal untuk memanggil `_load_today_schedules()`. Pembaruan tabel hanya dipanggil saat startup, bel berbunyi, atau logout admin.
- **Penyebab**: Tidak ada pelacakan `_last_ui_day` pada `_on_clock_tick()`.
- **Dampak**: Komputer sekolah yang menyala 24 jam akan tetap menampilkan judul dan tabel jadwal hari kemarin (`Jadwal Hari Selasa` pada hari Rabu pagi) hingga bel pertama berbunyi.
- **Rekomendasi**: Simpan `self._last_ui_day` di `MainWindow` dan panggil `_load_today_schedules()` saat hari berubah.
- **Risiko Perbaikan**: Sangat rendah.
- **Kepastian**: **CONFIRMED**

### [F-12] Label `Berikutnya` Menampilkan `[-]` atau Kode Keliru Saat Countdown Menuju Hari Berikutnya
- **Kategori**: **MEDIUM**
- **Lokasi**: `v1.2.4:src/ui/main_window.py:881-900`, `src/services/scheduler.py:390-425`
- **Bukti Teknis**: Ketika seluruh jadwal hari ini selesai, `SchedulerService.get_next_bell()` mengembalikan jadwal hari operasional berikutnya, tetapi `MainWindow._on_next_bell_updated` hanya mencocokkan `bell_time[:5]` ke `self.current_day_schedules` (hari ini!) dan tetap memanggil `_highlight_schedule_row(bell_time[:5])` pada tabel hari ini (termasuk baris yang `is_enabled=False`).
- **Penyebab**: Sinyal `next_bell_updated` tidak mengirim kode audio maupun penanda apakah jadwal tersebut untuk hari ini atau hari berikutnya.
- **Dampak**: Pengunjung melihat `Berikutnya: 06:30 [-] (154:05:28)` (contoh nyata pada `main_default.png`) padahal `[BEL A]` sudah terpasang.
- **Rekomendasi**: Sertakan informasi kode audio & status hari ini/besok pada sinyal atau lookup dari jadwal target yang sebenarnya.
- **Risiko Perbaikan**: Rendah.
- **Kepastian**: **CONFIRMED**

### [F-13] Semua Dialog Modal Menggunakan `setFixedSize` Kaku
- **Kategori**: **MEDIUM**
- **Lokasi**: `v1.2.4:src/ui/auth_dialogs.py:31, 224`, `audio_code_page.py:58`, `profile_page.py:42`, `batch_schedule_page.py:45`
- **Bukti Teknis**: Kelima kelas `QDialog` memakai `setFixedSize(...)` tanpa kelonggaran ekspansi vertikal.
- **Penyebab**: Ukuran dikunci permanen berdasarkan font 9 pt standar.
- **Dampak**: Pada komputer dengan *Windows Text Scaling* tinggi (125%–150%), label deskripsi memakan lebih banyak baris dan tombol `Masuk` / `Simpan` berpotensi terpotong.
- **Rekomendasi**: Gunakan `setMinimumSize` + `resize` agar bisa melebar/memanjang mengikuti `sizeHint()`.
- **Risiko Perbaikan**: Rendah.
- **Kepastian**: **CONFIRMED**

### [F-14] `contextMenuEvent` Duplikat & Aksi `"Minimize"` Menyembunyikan Jendela Tanpa Taskbar
- **Kategori**: **MEDIUM**
- **Lokasi**: `v1.2.4:src/ui/main_window.py:78, 1060-1098, 1357-1395`
- **Bukti Teknis**: Metode `contextMenuEvent` didefinisikan dua kali di class `MainWindow`. Definisi ke-2 (L1357) menimpa definisi ke-1 (L1060 `"Sembunyikan ke Tray"`). Definisi ke-2 memanggil `self.showMinimized()` pada jendela bertipe `Qt.WindowType.Tool` (yang tidak memiliki tombol di Taskbar Windows).
- **Penyebab**: Duplikasi metode saat refaktor panel utama.
- **Dampak**: Klik `"Minimize"` menghilangkan jendela dari layar tanpa muncul di taskbar; opsi `"Sembunyikan ke Tray"` yang benar tidak pernah muncul.
- **Rekomendasi**: Hapus definisi duplikat dan gabungkan menu klik kanan menjadi `"Buka Pengaturan"`, `"Sembunyikan ke Tray"` (`self.hide()`), dan `"Tutup Aplikasi"`.
- **Risiko Perbaikan**: Sangat rendah.
- **Kepastian**: **CONFIRMED**

### [F-15] Backup Tidak Menyertakan `backgrounds/` dan Gagal Total Jika 1 File Audio Hilang
- **Kategori**: **MEDIUM**
- **Lokasi**: `src/services/backup_service.py:100-130, 290-320`
- **Bukti Teknis**: `BackupService` hanya mengarsipkan `bel_sekolah.db` dan `sounds/`. Gambar latar belakang kustom yang tersimpan di `backgrounds/` tidak ikut ter-backup. Selain itu, jika 1 file audio hilang di disk, baris 127 membatalkan seluruh pembuatan backup dengan `FileNotFoundError`.
- **Penyebab**: Desain backup awal dibuat sebelum fitur `BackgroundPage` ditambahkan dan belum mendukung opsi lanjut/peringatan untuk audio hilang.
- **Dampak**: Setelah restore di PC baru, gambar kustom jam/panel hilang dan seluruh proses backup terblokir jika 1 MP3 terhapus manual oleh pengguna.
- **Rekomendasi**: Arsipkan juga folder `backgrounds/` + pulihkan path di `app_settings`, serta beri konfirmasi peringatan jika ada file audio tidak ditemukan.
- **Risiko Perbaikan**: Rendah (jaga kompatibilitas `BACKUP_SCHEMA_VERSION`).
- **Kepastian**: **CONFIRMED**

### [F-16] Potensi Putusnya Playback Saat Perangkat Audio Dicabut di Tengah Pemutaran
- **Kategori**: **MEDIUM**
- **Lokasi**: `src/services/audio_player.py:138-142, 260-273, 690-719`
- **Bukti Teknis**: Saat perangkat berubah (`audioOutputsChanged`), `refresh_audio_device()` memanggil `self.audio_output.setDevice(target_device)` bahkan ketika `self.is_playing()` bernilai `True`. Pada beberapa backend audio Windows Media Foundation Qt 6, mengganti device saat stream aktif dapat memicu `StoppedState` lebih awal (`_on_playback_state_changed` menandai `COMPLETED`!) atau `errorOccurred` -> mencoba `WinMMPlayer`.
- **Penyebab**: Belum dibedakan penanganan `setDevice` saat `IDLE` vs saat `PLAYING`, dan pada mode WinMM belum ditangani fallback suara bila kabel dicabut.
- **Dampak**: Suara bel yang sedang berbunyi ketika kabel jack tersenggol/tercabut dan dipasang kembali bisa berhenti di tengah lagu namun tercatat `Berhasil (completed)`.
- **Skenario Reproduksi**: Putar lagu panjang (>15 detik) -> cabut/pasang jack 3,5 mm saat detik ke-3 pada driver audio tertentu.
- **Rekomendasi**: Catat log khusus bila perpindahan perangkat terjadi saat aktif dan verifikasi pada beberapa chipset audio Windows (Realtek, Conexant, USB Audio).
- **Risiko Perbaikan**: Sedang (hati-hati agar tidak merusak fungsionalitas jack 3,5 mm yang sudah teruji fisik di v1.2.3).
- **Kepastian**: **POTENTIAL**

### [F-17] Tidak Ada Pembatasan Percobaan Login (`Brute-Force`) dan Tanpa Reset Password Lokal
- **Kategori**: **LOW**
- **Lokasi**: `src/services/auth_service.py:39-57`, `src/ui/auth_dialogs.py:175-192`
- **Bukti Teknis**: `LoginDialog._on_login()` mengizinkan percobaan password tanpa henti (`verify_password`), panjang minimal 4 karakter, dan tidak ada mekanisme pemulihan bila operator sekolah lupa password selain mengedit database SQLite.
- **Penyebab**: Mekanisme autentikasi lokal dibuat sederhana untuk akses cepat operator sekolah.
- **Dampak**: Risiko minor tebakan password oleh siswa jika komputer operator tidak dikunci Windows-nya, serta kerepotan jika operator baru tidak tahu password lama.
- **Rekomendasi**: Tambahkan jeda ringan (misal 3–5 detik setelah 5 kali gagal berturut-turut) dan panduan resmi reset password di dokumentasi.
- **Risiko Perbaikan**: Sangat rendah.
- **Kepastian**: **CONFIRMED**

### [F-18] Polling `SchedulerService` Membuka ±3 Koneksi SQLite + PRAGMA Setiap Detik
- **Kategori**: **LOW**
- **Lokasi**: `src/services/scheduler.py:137-166, 390-425`, `src/database/db.py:98-110`
- **Bukti Teknis**: Setiap 1000 ms, `_evaluate_current_schedules()` dan `_update_next_bell()` membuka koneksi SQLite baru (memanggil `get_connection()` + `PRAGMA foreign_keys`, `journal_mode=WAL`, `synchronous=NORMAL`) minimal 3–4 kali per detik.
- **Penyebab**: Tidak ada caching jadwal harian di memori yang di-invalidate saat jadwal/profil berubah.
- **Dampak**: Penggunaan I/O disk berkala (~10.800–14.400 pembukaan file/jam) saat aplikasi berjalan seharian, meskipun pada SSD beban CPU tetap relatif ringan.
- **Rekomendasi**: Cache jadwal profil aktif dan hanya query DB ulang bila `data_updated` / pergantian hari / startup.
- **Risiko Perbaikan**: Sedang (pastikan invalidasi cache selalu tepat saat restore/edit jadwal).
- **Kepastian**: **CONFIRMED**

### [F-19] Entri Autostart yang Diaktifkan Dari Pengaturan Tidak Otomatis Terhapus Saat Uninstall Jika Task Installer Sebelumnya Unchecked
- **Kategori**: **LOW**
- **Lokasi**: `v1.2.4:installer/BelOtomatisSekolah.iss:48`
- **Bukti Teknis**: Baris `[Registry]` `ValueName: "KRONABEL"` memiliki `Flags: uninsdeletevalue; Tasks: autostart`. Di Inno Setup, nilai registry ber-`Tasks` hanya dihapus saat uninstall jika task tersebut terpilih waktu instalasi.
- **Penyebab**: Keterikatan flag `uninsdeletevalue` pada `Tasks: autostart`.
- **Dampak**: Jika pengguna uncheck autostart saat install lalu mengaktifkannya dari Pengaturan aplikasi, setelah uninstall entri registry `HKCU\Run\KRONABEL` tertinggal (memicu entri yatim nonaktif di Startup Windows).
- **Rekomendasi**: Gunakan `[Registry]` tambahan dengan `Flags: dontcreatekey uninsdeletevalue` tanpa `Tasks:` untuk memastikan pembersihan saat uninstall.
- **Risiko Perbaikan**: Sangat rendah.
- **Kepastian**: **CONFIRMED**

### [F-20] Dead Code, File Legacy UI, dan Redundansi Sinyal
- **Kategori**: **LOW**
- **Lokasi**: `src/services/audio_player.py:277`, `src/core/qt_compat.py`, `clean_clock.py`, `crop_assets.py`, `src/ui/dashboard.py`, `src/ui/schedule_page.py`, `src/ui/audio_page.py`
- **Bukti Teknis**: Baris 277 `audio_player.py` tidak pernah dieksekusi; `qt_compat.py`, `clean_clock.py`, `crop_assets.py` tidak dipakai runtime; `dashboard.py`/`schedule_page.py`/`audio_page.py` hanya tersisa untuk test lawas (sementara `test_ui_responsive.py` menguji halaman legacy tersebut, bukan `BatchSchedulePage`/`AudioCodePage`!).
- **Penyebab**: Evolusi cepat antarmuka dari v1.0 ke v1.2.x.
- **Dampak**: Membingungkan pemeliharaan kode serta menyebabkan cakupan uji `test_ui_responsive.py` di v1.2.4 tidak mencerminkan UI aktual yang dilihat pengguna.
- **Rekomendasi**: Bersihkan dead code di fase perbaikan dan arahkan uji responsivitas ke `MainWindow`, `AdminWindow`, `BatchSchedulePage`, `AudioCodePage`, `HistoryPage`, dan `SettingsPage`.
- **Risiko Perbaikan**: Rendah.
- **Kepastian**: **CONFIRMED**

---

## 12. Ringkasan Temuan Berdasarkan Prioritas

| Prioritas | Jumlah | Daftar ID Temuan |
|---|---|---|
| **CRITICAL** | 2 | `[F-01]` Dual-instance/sisa EXE saat upgrade v1.2.3→v1.2.4, `[F-02]` Celah migrasi `%APPDATA%` (`backgrounds/`, DB terlanjur ada, `stored_path` audio kustom) |
| **HIGH** | 6 | `[F-03]` Volume tersimpan tak dimuat saat startup, `[F-04]` `playback_busy_policy` & `confirm_manual_bell` non-fungsional, `[F-05]` `AdminWindow` meluap di layar kecil/scaling, `[F-06]` `MainWindow` overlap 5 px & tanpa DPI manifest `PerMonitorV2`, `[F-07]` Risiko schedule skip saat freeze/backup sinkron, `[F-08]` Idempotensi memblokir jadwal yang diubah jamnya |
| **MEDIUM** | 8 | `[F-09]` Overflow `HistoryPage`/`SettingsPage`/warna `AudioCodePage`, `[F-10]` Recovery DB korup gagal, `[F-11]` Tabel `MainWindow` tak refresh saat lewat tengah malam, `[F-12]` Kode `[-]` di label Berikutnya, `[F-13]` Dialog `setFixedSize`, `[F-14]` `contextMenuEvent` ganda & Minimize hilang dari taskbar, `[F-15]` Backup tak ikutkan `backgrounds/` & rapuh 1 file hilang, `[F-16]` Risiko cabut jack di tengah playback |
| **LOW** | 4 | `[F-17]` Tanpa brute-force delay/reset password, `[F-18]` 3 koneksi SQLite/detik saat idle, `[F-19]` Sisa registry autostart pasca uninstall, `[F-20]` Dead code & test UI legacy |

---

## 13. Area yang Belum Dapat Diverifikasi (Hambatan Jujur)

1. **Pengujian fisik di berbagai komputer sekolah Windows 10 dan Windows 11 nyata** dengan monitor fisik `1366×768 @ 125%`, `1280×720 @ 100%/150%`, dan *Windows Text Scaling* `125%–175%` — **NOT TESTED** (hanya diverifikasi melalui metrik logis Qt & analisis layout statis pada tahap ini).
2. **Perilaku driver audio fisik Realtek / USB Audio / HDMI saat jack dicabut di tengah pemutaran (`PLAYING`)** maupun saat Windows masuk/bangun dari mode *Sleep/Hibernate* — **NOT TESTED** secara fisik di v1.2.4.
3. **Proses uninstall & upgrade v1.2.3 → v1.2.4 secara interaktif di GUI Windows Installer** saat `BelOtomatisSekolah.exe` v1.2.3 aktif di tray — **NOT TESTED** (ditemukan melalui analisis statis `.iss` dan `main.py`).
4. **Ketahanan aplikasi berjalan terus-menerus selama 24–72 jam nonstop** (profil memori & siklus sleep/wake OS) — **NOT TESTED**.

---

## 14. Rekomendasi Urutan Perbaikan (Untuk Phase 2)

1. **Tahap 1 — Integritas Data, Upgrade, & Penghentian Proses Lama (CRITICAL)**:
   Perbaiki `[F-01]` (deteksi/tutup proses v1.2.3 & hapus biner lama di Inno Setup), `[F-02]` (lengkapi migrasi `backgrounds/`, perbaikan `stored_path` kustom, & cek DB non-kosong), dan `[F-10]` (pemindahan file korup sebelum reconnect).
2. **Tahap 2 — Fungsionalitas Inti Audio, Volume, & Scheduler (HIGH)**:
   Perbaiki `[F-03]` (muat volume di startup), `[F-04]` (aktifkan dialog konfirmasi & sinkronkan kebijakan sibuk), `[F-07]` (jalankan backup/restore di background worker + grace window kecil), dan `[F-08]` (sertakan `bell_time` pada idempotensi & bersihkan cache saat simpan jadwal).
3. **Tahap 3 — Responsivitas UI, DPI Awareness, & Kompatibilitas Windows (HIGH/MEDIUM)**:
   Terapkan manifest `PerMonitorV2`, perbaikan overlap `MainWindow` + penskalaan gambar/font `[F-06]`, ukuran adaptif & tombol Maximize/Minimize `AdminWindow` `[F-05]`, perbaikan `HistoryPage`/`SettingsPage`/`AudioCodePage` `[F-09]`, dialog fleksibel `[F-13]`, refresh tengah malam `[F-11]`, perbaikan `Berikutnya` `[F-12]`, dan penyatuan `contextMenuEvent` `[F-14]`.
4. **Tahap 4 — Hardening Keamanan, Backup, & Pembersihan (MEDIUM/LOW)**:
   Sempurnakan backup `backgrounds/` `[F-15]`, uji cabut jack saat playback `[F-16]`, rate-limit login `[F-17]`, caching query scheduler `[F-18]`, pembersihan autostart uninstall `[F-19]`, serta pembersihan dead code `[F-20]`.

---

## 15. Keputusan Akhir Audit

### **Keputusan:** **PROCEED WITH RESTRICTIONS**

**Alasan Berbasis Bukti:**
- **Tidak layak disebut siap rilis tanpa perbaikan lanjutan** karena adanya temuan CRITICAL/HIGH yang langsung berdampak di komputer sekolah nyata: volume tidak tersimpan saat restart (`[F-03]`), dua fitur Pengaturan tidak berfungsi (`[F-04]`), risiko dual-instance saat upgrade dari v1.2.3 (`[F-01]`), celah migrasi data/background kustom (`[F-02]`), serta overflow/overlap tampilan pada laptop `1366×768 @ 125%` dan `1280×720` (`[F-05]`, `[F-06]`, `[F-09]`).
- **Aman untuk melanjutkan ke Fase Perbaikan (`SAFE TO PROCEED TO FIX PHASE` secara terbatas / `PROCEED WITH RESTRICTIONS`)** karena struktur inti database SQLite, token sesi audio `Single Active Audio Controller`, PBKDF2 auth, dan skema `AppId` sudah solid sehingga seluruh temuan dapat diperbaiki secara terarah tanpa merombak arsitektur utama — **dengan syarat ketat**: jangan mengubah fitur audio jack 3,5 mm yang sudah teruji fisik tanpa uji ulang nyata, jangan mengganti `AppId` Inno Setup, serta lakukan pengujian fisik pada laptop Windows 10/11 resolusi rendah sebelum merilis versi perbaikan.
