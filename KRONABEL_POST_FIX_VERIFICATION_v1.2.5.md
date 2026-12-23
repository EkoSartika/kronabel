# KRONABEL v1.2.5 — PHASE 2
## POST-FIX VERIFICATION & REGRESSION AUDIT

**Target Audit:** Kandidat Rilis KRONABEL v1.2.5 (Working Tree + Build `dist\KRONABEL\` & `release\KRONABEL_*_v1.2.5.*`)  
**Baseline Perbandingan:** Git Tag `v1.2.4` (`1e132e5`) & [KRONABEL_FULL_SYSTEM_AUDIT_v1.2.4.md](file:///D:/BelOtomatisSekolah/KRONABEL_FULL_SYSTEM_AUDIT_v1.2.4.md)  
**Status Freeze Release:** Dipatuhi — v1.2.5 **tidak dipublikasikan**, GitHub Release v1.2.4 dan website **tidak diubah**, seluruh artefak kandidat v1.2.5 dan screenshot dipertahankan.

---

## 1. Ringkasan Eksekutif

Verifikasi pasca-perbaikan dan audit regresi terhadap kandidat **KRONABEL v1.2.5** menunjukkan bahwa paket perubahan v1.2.5 yang sudah dibangun berfokus secara spesifik pada **perbaikan responsivitas UI, kesadaran DPI (`PerMonitorV2`), dan kompatibilitas ukuran layar Windows**. Seluruh **155 kasus uji otomatis (28 modul di `tests/`) lulus seluruh asersi logikanya (`155 passed`)** tanpa regresi fungsional pada scheduler, audio controller, otentikasi, maupun backup/restore.

Namun demikian, terdapat tiga kenyataan penting yang terbukti secara faktual:
1. Dari **20 temuan audit Phase 1 (`F-01`–`F-20`)**, hanya **4 temuan UI/DPI (`F-05`, `F-06`, `F-09`, `F-13`)** yang berstatus **FIXED AND VERIFIED**; sementara **16 temuan lainnya masih `STILL OPEN`** (termasuk **2 CRITICAL**: `F-01` konflik dual-instance upgrade v1.2.3→v1.2.5 dan `F-02` celah migrasi `%APPDATA%`, serta **4 HIGH**: `F-03`, `F-04`, `F-07`, `F-08`), karena kandidat build v1.2.5 disusun sebelum hasil audit penuh Phase 1 diterapkan.
2. **Investigasi crash pytest `-1073740791 (0xC0000409)` berhasil mereproduksi dan membuktikan akar penyebabnya (`BLOCKED` hingga cleanup fixture/test diterapkan)**: crash terjadi *setelah* seluruh tes berstatus `PASSED`, dipicu oleh **urutan teardown `QWidget`/`QObject` vs `~QApplication()` PySide6/Shiboken saat `Py_FinalizeEx()`**, **bukan** disebabkan oleh `QtMultimedia`, COM audio, maupun paralelisme.
3. **Direktori `D:\BelOtomatisSekolah\test_isolated_install\` masih berisi biner lama v1.2.2 (`BelOtomatisSekolah.exe`, 1.965.768 bytes, `10/29/2026`)**, sehingga instalasi interaktif `KRONABEL_Setup_v1.2.5.exe` dan skenario upgrade v1.2.3 → v1.2.5 belum pernah dijalankan pada direktori uji terisolasi tersebut.

---

## 2. Audit Seluruh Perubahan Kode (`git diff` & Berkas Baru)

Hasil `git status` dan `git diff --stat` terhadap commit `1e132e5` (`v1.2.4`):

| Kategori | File | Ringkasan Perubahan Aktual | Evaluasi Risiko / Regresi |
|---|---|---|---|
| **Versi & Build** | `src/__init__.py`, `src/core/config.py`, `build_release.py`, `file_version_info.txt`, `installer/BelOtomatisSekolah.iss`, `release/RELEASE_INFO.txt`, `release/RELEASE_INFO_v1.2.5.txt` | Bump versi `1.2.4` → `1.2.5`; pembungkusan `try/except OSError` pada sinkronisasi suara & migrasi `%APPDATA%`; `BelOtomatisSekolah.iss` mempertahankan `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` | Aman; namun migrasi `config.py` masih melewatkan `backgrounds/` & `stored_path` (`F-02`), dan `.iss` belum menghentikan proses lama `BelOtomatisSekolah.exe` (`F-01`) |
| **DPI & Manifest** | `kronabel.manifest` *(baru)*, `BelOtomatisSekolah.spec`, `src/core/win7_compat.py` | Penambahan manifest `<dpiAwareness>PerMonitorV2, PerMonitor</dpiAwareness>`, `PassThrough` rounding Qt 6, dan `SetProcessDpiAwarenessContext(-4)` di Windows 10/11 | Aman dan tertanam di `KRONABEL.exe`; fallback Win 7/8 tetap terjaga |
| **Responsivitas UI** | `src/ui/responsive_helper.py` *(baru)*, `src/ui/main_window.py`, `src/ui/admin_window.py`, `src/ui/history_page.py`, `src/ui/settings_page.py`, `src/ui/background_page.py`, `src/ui/audio_code_page.py`, `src/ui/profile_page.py`, `src/ui/batch_schedule_page.py`, `src/ui/auth_dialogs.py` | Penghapusan overlap 5 px `MainWindow`, `ScaledBgFrame` berbasis `QPainter` + DPR, `fit_window_to_screen` adaptif di `AdminWindow`, tombol Maximize/Minimize, filter adaptif `HistoryPage`, `AdjustToMinimumContentsLengthWithIcon` di `SettingsPage`, dialog minimum-size adaptif | Berfungsi bersih tanpa memutus tombol/logika; namun `contextMenuEvent` ganda di `MainWindow` (`L1121` & `L1444`) dan `Berikutnya: 06:30 [-]` (`F-12`) masih ada |
| **Pengujian** | `tests/conftest.py`, `tests/test_installed_executable.py`, `tests/test_table_visibility.py`, `tests/test_ui_responsiveness_matrix.py` *(baru)* | Isolasi `BEL_APP_DATA_DIR` autouse di `conftest.py`, penyesuaian filter tanggal pada data uji `2026-10-28` di `test_table_visibility.py`, penambahan target v1.2.5 di `test_installed_executable.py`, dan matriks uji 8 resolusi/scaling baru | Sah & tidak menghapus assertion fungsional; `conftest.py` masih belum menutup `qapp` dengan bersih saat teardown |
| **Tidak Berubah** | `main.py`, `src/database/*`, `src/services/*` (`scheduler.py`, `audio_player.py`, `auth_service.py`, `backup_service.py`, `clock_service.py`), `src/core/autostart.py` | **0 baris berubah** | Tidak ada regresi pada logika inti audio eksternal jack 3,5 mm, scheduler, auth PBKDF2, maupun SQLite schema/backup |

---

## 3. Verifikasi 20 Temuan Awal (`F-01` s/d `F-20`)

| ID | Ringkasan Temuan | Kategori | Status v1.2.5 | Bukti Teknis & Catatan Verifikasi |
|---|---|---|---|---|
| **F-01** | Konflik dual-instance & sisa `BelOtomatisSekolah.exe` saat upgrade v1.2.3 → v1.2.5 | **CRITICAL** | **STILL OPEN** | `main.py` (`{APP_NAME}_SingleInstanceLock`) tidak berubah; `installer/BelOtomatisSekolah.iss` (69 baris) belum memiliki `[InstallDelete]` atau penghentian proses lama `BelOtomatisSekolah.exe`. |
| **F-02** | Celah migrasi `%APPDATA%\BelOtomatisSekolah` → `KRONABEL` (`backgrounds/`, DB target terlanjur ada, `stored_path` audio kustom) | **CRITICAL** | **STILL OPEN** | `src/core/config.py:55-67` hanya menyalin `["data", "sounds", "backups"]` jika `not db_target.exists()`; `src/database/db.py` tidak diubah sehingga `stored_path` DB lagu kustom tetap mengarah ke folder lama. |
| **F-03** | Preferensi `volume` tersimpan tidak pernah dimuat saat startup (`80%` hardcoded) | **HIGH** | **STILL OPEN** | `src/services/audio_player.py` tidak berubah sama sekali pada kandidat v1.2.5 (`self.set_volume(80)` di L115 masih hardcoded). |
| **F-04** | `playback_busy_policy` dan `confirm_manual_bell` di Pengaturan hanya tersimpan di DB (tidak berfungsi) | **HIGH** | **STILL OPEN** | Pencarian `Select-String` di `src/` membuktikan kedua kunci hanya dibaca/ditulis di `settings_page.py:385,391,586,591`, tidak pernah dipakai di `scheduler.py` atau `main_window.py`. |
| **F-05** | `AdminWindow` meluap keluar layar pada `1366×768@125%` dan `1280×720@100%/150%` | **HIGH** | **FIXED AND VERIFIED** | `admin_window.py:68` memakai `fit_window_to_screen(..., min_w=760, min_h=400)` + tombol Minimize/Maximize + `QScrollArea` sidebar; terverifikasi oleh `test_ui_responsiveness_matrix.py` (8 skenario PASS) & screenshot `after_admin_1280x720_150_*.png`. |
| **F-06** | `MainWindow` overlap 5 px kotak jam vs baris kontrol & tanpa manifest DPI `PerMonitorV2` | **HIGH** | **FIXED AND VERIFIED** | `pefile` mengonfirmasi `<dpiAwareness>PerMonitorV2, PerMonitor</dpiAwareness>` tertanam di `KRONABEL.exe`; `main_window.py` memakai `ScaledBgFrame`; `test_main_window_logo_centered_and_zero_component_overlap` & screenshot `after_main_default.png` menunjukkan jarak bersih tanpa overlap. |
| **F-07** | Pencocokan jadwal detik eksak `==` & backup ZIP sinkron berisiko melewatkan bel | **HIGH** | **STILL OPEN** | `src/services/scheduler.py` dan mekanisme sinkron `BackupService` di `settings_page.py` belum diubah. |
| **F-08** | `is_schedule_executed_today()` mengabaikan `bell_time`, memblokir jadwal yang diedit ke jam lebih baru hari yang sama | **HIGH** | **STILL OPEN** | `src/database/repositories.py` dan `src/services/scheduler.py` belum diubah. |
| **F-09** | `HistoryPage` filter overlap, `SettingsPage` memotong tombol `Tes Suara`, kontras `AudioCodePage` | **MEDIUM** | **FIXED AND VERIFIED** | `history_page.py:645-656` menyusun ulang tombol aksi secara dinamis `<660 px`; `settings_page.py:111-113` memakai `AdjustToMinimumContentsLengthWithIcon`; `audio_code_page.py:417` memakai `#15803d`/`#dc2626`; lulus `test_admin_window_tabs_compact_and_maximized_modes` & screenshot `after_admin_1280x720_150_3_history.png` / `5_settings.png`. |
| **F-10** | `_handle_corrupt_database()` menyalin ke `.bak` tanpa menyingkirkan file korup sebelum reconnect | **MEDIUM** | **STILL OPEN** | `src/database/db.py` belum diubah. |
| **F-11** | Tabel jadwal `MainWindow` tidak otomatis refresh saat pergantian hari lewat tengah malam | **MEDIUM** | **STILL OPEN** | `main_window.py:940-948` (`_on_clock_tick`) belum melacak pergantian hari UI. |
| **F-12** | Label `Berikutnya` menampilkan `[-]` saat menghitung mundur menuju jadwal hari berikutnya | **MEDIUM** | **STILL OPEN** | Terbukti secara visual pada screenshot v1.2.5 (`after_main_default.png`): terbaca **`Berikutnya: 06:30 [-] (154:01:38)`**, dan `main_window.py:958-963` masih hanya mencari di `self.current_day_schedules`. |
| **F-13** | Semua dialog modal memakai `setFixedSize` kaku (rawan terpotong pada Text Scaling) | **MEDIUM** | **FIXED AND VERIFIED** | `auth_dialogs.py:31,225`, `audio_code_page.py:58`, `profile_page.py:42`, dan `batch_schedule_page.py:45` diganti `setMinimumSize` + `resize`; lulus `test_dialogs_adapt_under_windows_text_scaling` pada simulasi font `1.4×`. |
| **F-14** | `MainWindow.contextMenuEvent` terdefinisi ganda & `Minimize` menyembunyikan window `Qt.Tool` dari taskbar | **MEDIUM** | **STILL OPEN** | Terverifikasi di `src/ui/main_window.py:1121` dan `src/ui/main_window.py:1444` masih memiliki definisi ganda identik dengan baseline. |
| **F-15** | Backup tidak menyertakan `backgrounds/` & gagal total bila 1 file audio hilang | **MEDIUM** | **STILL OPEN** | `src/services/backup_service.py` belum diubah. |
| **F-16** | Potensi putusnya playback saat kabel jack dicabut di tengah pemutaran aktif (`PLAYING`) | **MEDIUM** | **STILL OPEN** | `src/services/audio_player.py` belum diubah; perilaku pada variasi driver fisik sekolah masih perlu verifikasi lapangan. |
| **F-17** | Tidak ada pembatasan percobaan login (`Brute-Force`) dan pemulihan password lupa | **LOW** | **STILL OPEN** | `auth_service.py` & `auth_dialogs.py` belum memiliki delay brute-force / reset. |
| **F-18** | Polling `SchedulerService` membuka ~3 koneksi SQLite + PRAGMA per detik saat idle | **LOW** | **STILL OPEN** | `scheduler.py` belum diubah. |
| **F-19** | Entri autostart yang diaktifkan dari Pengaturan berpotensi tertinggal saat uninstall jika task installer unchecked | **LOW** | **STILL OPEN** | `installer/BelOtomatisSekolah.iss:48` masih mengikat `uninsdeletevalue` pada `Tasks: autostart`. |
| **F-20** | Dead code (`audio_player.py:277`, `qt_compat.py`, skrip root) & ketergantungan UI legacy pada test lama | **LOW** | **STILL OPEN** *(Parsial)* | Cakupan tes membaik dengan `test_ui_responsiveness_matrix.py`, namun `audio_player.py:277`, `qt_compat.py`, `dashboard.py`, `schedule_page.py`, `audio_page.py` masih tersisa. |

---

## 4. Hasil Audit Regresi Otomatis (`pytest tests/`)

Seluruh pengujian dijalankan menggunakan `C:\Users\Eko\AppData\Local\Programs\Python\Python311\python.exe` (Python 3.11.9, PySide6 6.12.0, pytest 9.2.0) dengan direktori data terisolasi `tmp_path` (`isolated_app_data`):

| Kelompok Uji | Jumlah Test | Hasil Asersi | Catatan Exit Code Proses |
|---|---|---|---|
| **Full Suite Run 1 (`pytest tests -q`)** | **155** | **155 PASSED** (29.61s) | **`EXIT=-1073740791 (0xC0000409)`** setelah ringkasan `155 passed` *(lihat Bagian 5)* |
| **Full Suite Run 2 (`pytest tests -q`)** | **155** | **155 PASSED** (30.47s) | `EXIT=0` |
| **Full Suite Run 3 (`pytest tests -q`)** | **155** | **155 PASSED** (33.46s) | `EXIT=0` |
| **Audio & Eksternal Mock (`test_audio_device_management`, `test_audio_interruption_priority`, `test_audio_player`)** | 31 | **ALL PASSED** | `EXIT=0` pada tiap modul & 0/15 crash pada uji ulang `test_audio_device_management.py` |
| **Scheduler, Profil, Jadwal, History, Backup/Restore, Settings, Auth** | 82 | **ALL PASSED** | `EXIT=0` di tiap modul; seluruh alur logika bisnis tidak mengalami regresi |
| **UI & Matriks Responsivitas (`test_ui_responsiveness_matrix`, `test_table_visibility`, `test_ui_buttons_and_audio`, `test_ui_pages`, `test_ui_responsive`, `test_ui_launch`, `test_ui_dashboard`, `test_background_page`, `test_autostart_and_shutdown`)** | 34 | **ALL PASSED** | `EXIT=0` di modul masing-masing |
| **Profil & Transparansi (`tests/test_profile_and_transparency.py`)** | 5 | **ALL PASSED** | **`EXIT=-1073740791`** pada eksekusi grup terisolasi & **`3/15` SIGABRT (`EXIT=3`)** dengan `-X faulthandler` |
| **Rilis Binary & Portable (`test_executable_launch`, `test_installed_executable`)** | 5 | **5 PASSED** | `EXIT=0` — **Catatan penting**: `test_installed_executable_launch` menguji `test_isolated_install\BelOtomatisSekolah.exe` versi lama (v1.2.2, `10/29/2026`), **bukan** instalasi baru `KRONABEL_Setup_v1.2.5.exe` |

---

## 5. Investigasi Crash Pytest: `-1073740791 (0xC0000409)`

### 5.1 Bukti Isolasi & Eliminasi Penyebab
Melalui pengujian berulang per modul, pemecahan per fungsi tes, `-X faulthandler`, serta skrip ablasi terisolasi tanpa menyentuh file repo:
1. **Bukan kesalahan logika tes atau aplikasi saat berjalan**: Dalam setiap kejadian (`Run 1 Full Suite`, `task-2707`, maupun `-X faulthandler` di `task-2724`), seluruh test sudah mencetak `PASSED` / `100%` *sebelum* proses mati. Output `-X faulthandler` menampilkan `Fatal Python error: Aborted` dengan `<no Python frame>` — membuktikan crash terjadi pada fase **`Py_FinalizeEx()` / C++ static & Shiboken teardown**.
2. **Modul pemicu terisolasi**: Dari 28 file uji, `tests/test_profile_and_transparency.py` berulang kali memicu crash teardown (`EXIT=-1073740791` pada run isolasi; `3/15` crash dengan faulthandler). Pemecahan sub-grup membuktikan:
   - Hanya mengeksekusi Tes 4–5 (`MainWindow` *tanpa* `window.cleanup()`): `0/15` crash.
   - Hanya mengeksekusi Tes 1–3 (`test_profile_dialog_active_status`, `test_profile_page_switch_status`, `test_background_page_transparency_card` — **tanpa instansiasi `MainWindow` maupun `AudioPlayer`**): **`7/15` crash (`EXIT=-1073740791`)**!
   - Isolasi per test (10×): `test_profile_dialog_active_status` (`0/10`), `test_profile_page_switch_status` (`0/10`), **`test_background_page_transparency_card`** (`1/10`, `EXIT=-1073741819` / `0xC0000005`).
3. **Bukan `QtMultimedia` / COM Audio / Thread / Paralelisme**:
   - Pengujian `test_audio_device_management.py` (`QMediaPlayer`, `QAudioOutput`, `QMediaDevices`): **`0/15` crash**.
   - Skrip reproduksi `NoQtMultimedia` (`repro_teardown_nomm.py`, **tidak mengimpor `MainWindow` ataupun `PySide6.QtMultimedia` sama sekali**, dijalankan sekuensial dengan `QApplication` + `ProfileDialog` + `ProfilePage` + `BackgroundPage` menggunakan `QT_QPA_PLATFORM=offscreen`): **`4/20` crash (`1× -1073741819` / `0xC0000005` dan `3× -1073740791` / `0xC0000409`)**!

### 5.2 Akar Penyebab & Status di Phase 2
- **Penyebab Pasti (CONFIRMED)**: **`QObject` / `QWidget` Lifecycle vs PySide6 `QApplication` Teardown Order (`Fixture pytest` + `Offscreen Qt6`)**.
  - Fixture `qapp` pada `tests/conftest.py:44-53` hanya menjalankan `yield app; app.processEvents()` tanpa `app.quit()` maupun pengumpulan objek Qt sebelum interpreter keluar, dan beberapa test (termasuk `test_profile_and_transparency.py`) meninggalkan widget level atas (`BackgroundPage` berisi `QPixmap`/`QSlider`/`QLabel`, `ProfileDialog`, `ProfilePage`, `MainWindow`) hidup hingga fase pembersihan modul Python (`Py_FinalizeEx()`).
  - Pada kondisi tersebut, destructor C++ `QWidget` / `QOffscreenBackingStore` / Shiboken terpanggil bersilangan dengan teardown internal `QApplication` / Qt static globals, menghasilkan `0xC0000005` atau `__fastfail` (`0xC0000409` / `-1073740791`).
  - **Bukti Pengendalian**: Ketika widget ditutup eksplisit (`close()` + `deleteLater()`) diikuti `app.processEvents()`, `gc.collect()`, dan `app.quit()` sebelum interpreter keluar (`repro_teardown_clean.py`), tingkat crash turun dari **4/20 (20%) menjadi 0/20 (0%)**.
- **Status Bagian 5**: **BLOCKED (pada kondisi freeze kode kandidat v1.2.5 saat ini)** — Karena kode/test kandidat v1.2.5 dibekukan untuk audit (dan masih memiliki 16 temuan open yang memerlukan Phase perbaikan), perbaikan pada `tests/conftest.py` dan cleanup test harus dimasukkan ke tahap perbaikan berikutnya agar seluruh eksekusi pytest dijamin berakhir dengan `EXIT=0`.

---

## 6. Verifikasi Build & Checksum v1.2.5 vs v1.2.4

| Artefak | Lokasi | Ukuran (Bytes) | SHA-256 (Terverifikasi Langsung) | Metadata / Manifest / AppId |
|---|---|---|---|---|
| **Executable v1.2.5** | `D:\BelOtomatisSekolah\dist\KRONABEL\KRONABEL.exe` | `1.988.605` | `f734fb794e1ccc1cc51f0807cdecc0030586b4eb53722f4ed93bc3abe479f0ac` | `FileVersion=1.2.5.0`, `ProductName=Kronabel`, Manifest RT_MANIFEST memuat `PerMonitorV2, PerMonitor` & `true/pm` |
| **Setup Installer v1.2.5** | `D:\BelOtomatisSekolah\release\KRONABEL_Setup_v1.2.5.exe` | `47.863.188` | `f466becd829531accfd7b3835a78d356a9eb4d72ea8b166f005b94e6862c7f0f` | `FileVersion=1.2.5.0`, `ProductName=Kronabel`, `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` (tetap sama) |
| **Portable ZIP v1.2.5** | `D:\BelOtomatisSekolah\release\KRONABEL_Portable_v1.2.5.zip` | `83.690.225` | `d8986d7184faffeaed9463e63d9c76096d6f58d29853e928d6dd718640fc53c5` | 295 entri ZIP; berisi `KRONABEL/KRONABEL.exe` + `_internal/python311.dll`; lulus ekstraksi & launch headless |
| **Setup Installer v1.2.4** | `D:\BelOtomatisSekolah\release\KRONABEL_Setup_v1.2.4.exe` | `47.852.146` | `d0357d41e21ba1d8b862bce1e539962d051274ecde6b5535fd5e436021f163ab` | **Utuh (tidak berubah)** |
| **Portable ZIP v1.2.4** | `D:\BelOtomatisSekolah\release\KRONABEL_Portable_v1.2.4.zip` | `83.677.286` | `82a82b4c6dbd282d382319e973de5c9bd0461a6d8ab7c4aba1eaea7fba6b7761` | **Utuh (tidak berubah)** |

---

## 7. Daftar Pengujian Fisik yang Belum Dilakukan (Wajib untuk PC Sekolah)

Seluruh hasil UI v1.2.5 dan audio eksternal di tahap ini merupakan uji kode/simulasi terisolasi (`QT_QPA_PLATFORM=offscreen` + screenshot Windows 11 dev machine), **bukan** bukti pengujian fisik pada komputer target sekolah:
1. **Tampilan Fisik Multi-OS & Monitor Nyata**:
   - Windows 10 (64-bit) & Windows 11 pada resolusi fisik `1366×768` (Display Scaling `100%` dan `125%`), `1280×720` (`100%` dan `150%`), `1600×900`, `1920×1080` (`100%`, `125%`, `175%`), serta *Windows Text Scaling* `125%–150%`.
   - Verifikasi tidak ada komponen terpotong saat berpindah monitor ber-DPI berbeda (*per-monitor scaling change*).
2. **Audio Eksternal Fisik Jack 3,5 mm**:
   - Konfirmasi ulang speaker internal & eksternal jack 3,5 mm di Windows 10 & Windows 11 pada binary baru.
   - Uji cabut dan pasang kembali kabel jack 3,5 mm **di tengah pemutaran lagu bel berdurasi panjang** pada driver chipset Realtek / USB Audio sekolah.
3. **Alur Upgrade & Installer Nyata**:
   - Instal `KRONABEL_Setup_v1.2.5.exe` pada PC yang sudah terpasang v1.2.3/v1.2.4 (termasuk kondisi aplikasi versi lama masih aktif di tray) menggunakan salinan data sekolah uji — cek Windows Installed Apps (`Kronabel version 1.2.5`), jadwal, audio kustom, background kustom, dan startup Windows.
4. **Ketahanan 24 Jam & Siklus Sleep/Wake**:
   - Verifikasi pergantian hari lewat pukul `00:00`, stabilitas penggunaan memori/CPU, serta ketepatan bunyi bel pagi setelah komputer sekolah dinyalakan / bangun dari mode *Sleep*.

---

## 8. Risiko Tersisa & Rekomendasi Kelayakan Rilis

### Risiko Tersisa Terpenting
1. **Pengaturan suara & bel mengejutkan operator sekolah**: Volume tersimpan selalu kembali ke **80%** saat aplikasi dimulai (`F-03`), dan opsi konfirmasi bel manual / kebijakan sibuk tidak berefek (`F-04`).
2. **Konflik upgrade dari v1.2.3**: Berpotensi menjalankan 2 proses (`BelOtomatisSekolah.exe` + `KRONABEL.exe`) bersamaan yang membunyikan bel ganda (`F-01`), serta kehilangan gambar latar kustom / path lagu kustom / DB lama saat migrasi (`F-02`).
3. **Risiko terlewat/terblokirnya bel otomatis**: Jadwal yang diedit jamnya pada hari yang sama tidak berbunyi (`F-08`), timer pencocokan detik tunggal rentan tertahan saat backup sinkron (`F-07`), dan label `Berikutnya` tampil `06:30 [-]` setelah jam pelajaran terakhir selesai (`F-12`).
4. **Stabilitas CI / Pytest**: Suite otomatis berpotensi keluar dengan `-1073740791 (0xC0000409)` saat teardown Qt di Python exit hingga fixture `qapp` dan cleanup test diperbaiki.

### **Keputusan Akhir Phase 2**

### **2. NEEDS FURTHER FIXES**

**Alasan:**
- Perubahan responsivitas UI pada kandidat v1.2.5 berhasil mengatasi masalah tata letak dan DPI (`F-05`, `F-06`, `F-09`, `F-13`) tanpa merusak fungsi audio maupun scheduler (`155/155` test assertions lulus).
- Namun kandidat v1.2.5 **belum layak didistribusikan maupun diuji lapangan sebagai kandidat final** karena **2 temuan CRITICAL (`F-01`, `F-02`)**, **4 temuan HIGH (`F-03`, `F-04`, `F-07`, `F-08`)**, **6 temuan MEDIUM (`F-10`–`F-12`, `F-14`–`F-16`)**, serta crash teardown pytest **`-1073740791 (0xC0000409)`** masih terbuka dan perlu diselesaikan terlebih dahulu dalam fase perbaikan terpadu sebelum rilis final & uji fisik di PC sekolah.
