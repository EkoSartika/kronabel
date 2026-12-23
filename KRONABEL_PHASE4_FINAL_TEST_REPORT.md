# KRONABEL v1.2.5 — PHASE 4 FINAL TEST REPORT (KONSOLIDASI AKHIR)
## FULL FUNCTIONAL TESTING, UNINSTALL FIX, & RELEASE READINESS AUDIT

**Tanggal Finalisasi Laporan:** 23 Desember 2026 (`22:35 WIB`)  
**Target Kandidat Rilis:** **KRONABEL v1.2.5** *(Keputusan Evaluasi: **`READY WITH ACCEPTED LIMITATIONS`** — **Belum Dipublikasikan**, menunggu persetujuan publikasi Project Owner)*  
**Status Kepatuhan Aturan Mutlak:** Terpenuhi 100% — `v1.2.4` (rilis GitHub & artefak lokal) tetap utuh, tidak ada ZIP Portable v1.2.5, tidak ada tag Git / GitHub Release v1.2.5, website belum diubah, dan data `%APPDATA%\KRONABEL` serta folder legacy tetap utuh aman.

---

## 1. Ringkasan Eksekutif

Laporan ini mengonsolidasikan seluruh hasil audit Phase 1–3, verifikasi isolasi Phase 4, perbaikan bug uninstall `PT-08`, serta status pengujian fisik `PT-01`–`PT-09` untuk kandidat **KRONABEL v1.2.5** (`KRONABEL_Setup_v1.2.5.exe` sebagai satu-satunya paket distribusi resmi).

### A. Temuan yang Sudah Ditutup
- **Seluruh 20 temuan audit awal (`F-01`–`F-20`) + crash teardown pytest (`0xC0000409`)** telah ditutup (`0` temuan `CRITICAL` dan `0` temuan `HIGH` yang masih terbuka), dengan `163/163` tes otomatis lulus (`EXIT=0`) pada baseline Phase 3 dan `6/6` tes target (`5/5` pada [test_pt08_uninstall.py](file:///D:/BelOtomatisSekolah/tests/test_pt08_uninstall.py) + `test_f01`) lulus pasca pembaruan akhir [BelOtomatisSekolah.iss](file:///D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss).
- **Pengujian Fisik Utama (`PT-01`–`PT-06`)**:
  - Audio speaker internal (`PT-01`), audio jack 3,5 mm eksternal (`PT-02`), serta cabut-pasang jack saat audio berjalan (`PT-03`) berstatus **`PASS — OWNER CONFIRMED`** berdasarkan konfirmasi langsung Project Owner.
  - Tampilan Panel Utama (`PT-04`, PC Utama `125%` DPI) berstatus **`PASS — OWNER CONFIRMED`** dengan bukti screenshot [01_panel_utama_v1.2.5.png](file:///D:/BelOtomatisSekolah/physical_v1.2.5/01_panel_utama_v1.2.5.png).
  - Tampilan Panel Pengelola (`PT-05`) berstatus **`PASS — OWNER CONFIRMED`** *(dengan catatan dokumentasi: screenshot lengkap dan pengujian seluruh interaksi belum terdokumentasi)*.
  - Entri tunggal Windows Installed Apps (`PT-06`) berstatus **`PASS`** dari audit Registry Uninstall.
- **Temuan baru `PT-08` (Uninstall saat aplikasi aktif meninggalkan biner terkunci)** telah **ditutup dan terverifikasi `PASS` (`8/8` pemeriksaan fisik read-only)** pada [KRONABEL_PT08_FINAL_UNINSTALL_VERIFICATION.md](file:///D:/BelOtomatisSekolah/KRONABEL_PT08_FINAL_UNINSTALL_VERIFICATION.md) — proses `KRONABEL.exe` berhenti penuh, `C:\Users\Eko\AppData\Local\Programs\Kronabel` terhapus bersih, registry & shortcut bersih, serta data pengguna di `%APPDATA%\KRONABEL` utuh.
- **Distribusi Portable (`PT-09`)** dibatalkan atas keputusan Project Owner (`CANCELLED — PRODUCT OWNER DECISION`), sehingga seluruh matriks uji & rilis v1.2.5 berfokus pada Windows Setup Installer `.exe`.

### B. Pengujian yang Belum Dilakukan atau Diterima dengan Keterbatasan
1. **Diterima Secara Administratif (`ACCEPTED BY PROJECT OWNER`):**
   - **`PT-07` (Upgrade `v1.2.3 → v1.2.5` pada VM/PC terpisah):** Diterima secara administratif oleh Project Owner tanpa eksekusi uji fisik di VM terpisah (**bukan** hasil pengujian fisik); validasi migrasi mengandalkan uji otomatis `F-01`/`F-02` dan upgrade `v1.2.4 → v1.2.5` di PC utama.
2. **Keterbatasan Dokumentasi / Cakupan Pengujian yang Tercatat:**
   - **`PT-05` (Panel Pengelola):** Konfirmasi langsung Project Owner menyatakan lulus (`PASS — OWNER CONFIRMED`), tetapi screenshot lengkap ke `physical_v1.2.5\` dan pengujian seluruh interaksi di setiap tab belum terdokumentasi secara tertulis/visual.
   - **`PT-01`–`PT-03` (Audio Fisik):** Ditetapkan `PASS — OWNER CONFIRMED` berdasarkan konfirmasi langsung Project Owner (tanpa rekaman audio/file bukti tambahan di folder bukti fisik, melengkapi uji otomatis Stage 3.1/3.3).
   - **Layar resolusi kecil & OS Windows 10:** Kombinasi `1366×768@125%`, `1280×720@100%/150%`, *Windows Text Scaling* `125–150%`, dan PC Windows 10 baru tervalidasi melalui simulasi matriks Qt ([test_ui_responsiveness_matrix.py](file:///D:/BelOtomatisSekolah/tests/test_ui_responsiveness_matrix.py)), belum melalui perangkat monitor fisik terpisah.
   - **Full-suite `163` tes pasca edit `.iss`:** Tidak diulang seluruhnya sesuai batasan Phase 4; tidak ada file kode Python aplikasi (`src/` / `main.py`) yang diubah sejak `163/163` tes lulus, sementara seluruh tes target skrip installer & uninstall (`6/6`) lulus pasca build baru.

### C. Risiko Tersisa
1. **Risiko dokumentasi & variasi perangkat eksternal (`PT-05`, layar kecil Windows 10):** Tampilan pada monitor beresolusi rendah (`1366×768` / `1280×720`) di Windows 10 sekolah serta interaksi detail semua sub-tab `AdminWindow` belum terdokumentasi dalam bentuk tangkapan layar terpisah.
2. **Risiko edge-case upgrade langsung `v1.2.3 → v1.2.5` (`PT-07`):** Karena diterima administratif tanpa uji GUI VM terpisah, skenario migrasi dari `v1.2.3` bersandar pada regresi terisolasi `F-01`/`F-02` yang sudah `PASS`.
3. **Kondisi PC Utama Saat Ini:** Pasca uji uninstall `PT-08`, aplikasi KRONABEL pada komputer utama dalam keadaan **ter-uninstall bersih** (data `%APPDATA%\KRONABEL` tetap utuh dan siap dipakai kembali bila diinstal ulang).

### D. Rekomendasi Keputusan Rilis
- **Keputusan Rekomendasi:** **`READY WITH ACCEPTED LIMITATIONS`** *(karena **tidak ada temuan `CRITICAL` atau `HIGH` yang masih terbuka**, seluruh pengujian utama `PT-01`–`PT-06` & `PT-08` berstatus `PASS` / `PASS — OWNER CONFIRMED`, dan sisa keterbatasan terdokumentasi secara transparan tanpa menutup fakta).*
- **Status Publikasi Saat Ini:** **KRONABEL v1.2.5 belum dipublikasikan** (tidak ada pembuatan tag Git, GitHub Release, perubahan installer, maupun perubahan website). Publikasi rilis tetap menunggu instruksi eksplisit Project Owner.

---

## 2. Identitas Build & Kandidat Installer Resmi v1.2.5

| Artefak | Lokasi | Ukuran (Bytes) | Checksum SHA-256 | Verifikasi |
|---|---|---|---|---|
| **Kandidat Setup Installer v1.2.5** *(Satu-satunya paket distribusi resmi)* | [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) | `47.884.739` (`45,67 MB`) | `115776E7F45B9FB9DFF54117BD5DB622E07590CEFDD4C15AA806ECE8F4C58122` | `FileVersion=1.2.5.0`, `ProductVersion=1.2.5.0`, `ProductName=Kronabel`, `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` |
| **Executable Build Workspace v1.2.5** | [KRONABEL.exe](file:///D:/BelOtomatisSekolah/dist/KRONABEL/KRONABEL.exe) | `2.007.088` | `aa4121c09735e037152121d26fca7de03a5e740b6032bf70ebc1283e882b3757` | `FileVersion=1.2.5.0`, Manifest `PerMonitorV2` & `true/pm` aktif |
| **Distribusi Portable v1.2.5** | *(Dihapus dari `release\`)* | — | — | **`CANCELLED — PRODUCT OWNER DECISION`** (`PORTABLE_V125_EXISTS=False`) |
| **Baseline Rilis v1.2.4** | `release/KRONABEL_*_v1.2.4.*` | `47.852.146` / `83.677.286` | `d0357d...` / `82a82b...` | **Utuh, tidak diubah** |

---

## 3. Kondisi Database & Data Pengguna (`%APPDATA%\KRONABEL`)

Pemeriksaan *read-only* terakhir pada [KRONABEL_PT08_FINAL_UNINSTALL_VERIFICATION.md](file:///D:/BelOtomatisSekolah/KRONABEL_PT08_FINAL_UNINSTALL_VERIFICATION.md) (`22:32 WIB`) membuktikan seluruh data tetap utuh sebelum maupun sesudah siklus instalasi-uninstall `PT-08`:

| Parameter Data | Baseline Awal Phase 4 | Kondisi Akhir Terverifikasi (`22:32 WIB`) | Status |
|---|---|---|---|
| **SQLite `PRAGMA integrity_check`** | `ok` | `ok` | **`PASS`** |
| **Jumlah Profil (`profiles`)** | `1` (`Reguler`) | `1` (`Reguler`) | **Utuh (`0` hilang)** |
| **Jumlah Jadwal (`schedules`)** | `65` (Senin–Jumat @ 13) | `65` | **Utuh (`0` hilang)** |
| **Jumlah Audio (`audio_files` / `sounds\`)** | `19` / `20` file | `19` / `20` file | **Utuh (`0` hilang)** |
| **Jumlah Riwayat (`bell_logs`)** | `53` | `56` *(termasuk log uji terbaru)* | **Utuh & bertambah wajar** |
| **Background (`backgrounds\`)** | `2` file (`clock_custom.png`, `main_custom.png`) | `2` file (`clock_custom.png`, `main_custom.png`) | **Utuh (`0` perubahan)** |
| **SHA-256 `bel_sekolah.db` Aktif** | `aaad4bdd...baaf07` *(sebelum reset/uji)* | `9c1b6028446b7d710940feda71c855ec117ea4ee37ba6042e6b3747fe5fca8e3` | **Valid & Konsisten** |
| **Folder Legacy `BelOtomatisSekolah`** | Utuh (`73.728 bytes`) | Utuh (`F249DC55...F0`, `Ver 1.2.4.0` program intact) | **Utuh (`0` perubahan)** |

*(Cadangan resmi Pra-PT-08 tersimpan di [Backup_PrePT08_KRONABEL_20261223.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_pt08_backups/Backup_PrePT08_KRONABEL_20261223.zip), ukuran `9.777.104 bytes`, SHA-256 `5EBB21612CB9C4522FDB697CEBAB93DC35C9AF7D4118EBE9DD64083BFD10B7F1`, `testzip() == None`.)*

---

## 4. Matriks Hasil Pengujian Fisik & Keputusan (`PT-01` s/d `PT-09`)

| Kode | Skenario Pengujian | Status Resmi | Bukti & Dasar Status |
|---|---|---|---|
| **PT-01** | **Audio Speaker Internal** *(PC Utama)* | **`PASS — OWNER CONFIRMED`** | Dikonfirmasi langsung oleh Project Owner pada build v1.2.5, melengkapi verifikasi otomatis `AudioPlayer` Stage 3.1/3.3. |
| **PT-02** | **Audio Jack 3,5 mm Eksternal** *(PC Utama)* | **`PASS — OWNER CONFIRMED`** | Dikonfirmasi langsung oleh Project Owner pada build v1.2.5 (pemilihan perangkat & output jack 3,5 mm berfungsi). |
| **PT-03** | **Cabut-Pasang Jack Saat Audio Berjalan** *(PC Utama)* | **`PASS — OWNER CONFIRMED`** | Dikonfirmasi langsung oleh Project Owner pada build v1.2.5, melengkapi guard `F-16` (`test_f16_f17_...`). |
| **PT-04** | **Tampilan Panel Utama** *(PC Utama `125%` DPI)* | **`PASS — OWNER CONFIRMED`** | Dikonfirmasi Project Owner & dibuktikan file screenshot aktual [01_panel_utama_v1.2.5.png](file:///D:/BelOtomatisSekolah/physical_v1.2.5/01_panel_utama_v1.2.5.png) (`528.840 bytes`, `925×475 px` @ `125%` DPI): tulisan `KRONABEL` terpusat sejajar jam, `0` overlap kotak jam & baris tombol, background proporsional, label `Berikutnya (Kamis): 06:30 [BEL L]` akurat. *(Layar rendah `1366×768` / `1280×720` tervalidasi via simulasi Qt).* |
| **PT-05** | **Tampilan Panel Pengelola (`AdminWindow`)** | **`PASS — OWNER CONFIRMED`** | Dikonfirmasi langsung oleh Project Owner bahwa menu `Setting` / Panel Pengelola tampil baik. **Catatan:** screenshot lengkap ke folder bukti (`02_pengelola_pengaturan_v1.2.5.png`) dan pengujian seluruh interaksi tab belum terdokumentasi. |
| **PT-06** | **Windows Installed Apps** *(PC Utama)* | **`PASS`** | Terverifikasi melalui audit Registry Uninstall saat v1.2.5 terpasang: tepat 1 entri `Kronabel version 1.2.5` (`{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}_is1`), tanpa entri ganda `Bel Otomatis Sekolah`. |
| **PT-07** | **Upgrade `v1.2.3 → v1.2.5`** *(VM/PC Terpisah)* | **`ACCEPTED BY PROJECT OWNER`** | Diterima secara administratif oleh Project Owner tanpa eksekusi uji VM terpisah (**bukan** hasil pengujian fisik); dukungan upgrade bersandar pada tes otomatis `F-01`/`F-02` dan upgrade `v1.2.4 → v1.2.5` di PC utama. |
| **PT-08** | **Clean Install & Uninstall** | **`PASS`** | Terbukti **`8/8 PASS`** pada audit pasca uninstall ulang [KRONABEL_PT08_FINAL_UNINSTALL_VERIFICATION.md](file:///D:/BelOtomatisSekolah/KRONABEL_PT08_FINAL_UNINSTALL_VERIFICATION.md) + **`6/6` tes target `PASS`** pasca perbaikan installer. |
| **PT-09** | **Distribusi Portable ZIP** | **`CANCELLED — PRODUCT OWNER DECISION`** | Paket Portable v1.2.5 dihentikan & dihapus per [KRONABEL_PORTABLE_DISTRIBUTION_REMOVAL_REPORT.md](file:///D:/BelOtomatisSekolah/KRONABEL_PORTABLE_DISTRIBUTION_REMOVAL_REPORT.md). |

---

## 5. Detail Perbaikan Bug Uninstall (`PT-08`)

### A. Akar Masalah
Pada uji `PT-08` awal ([KRONABEL_PT08_POST_UNINSTALL_VERIFICATION.md](file:///D:/BelOtomatisSekolah/KRONABEL_PT08_POST_UNINSTALL_VERIFICATION.md)), `unins000.exe` gagal membersihkan folder instalasi (`2 FAIL` pada proses & folder `...\Programs\Kronabel`) karena:
1. Prosedur `CloseRunningKronabelProcesses()` hanya dipanggil di `PrepareToInstall()`, tidak dipanggil di `InitializeUninstall()` maupun `CurUninstallStepChanged(usUninstall)`.
2. `taskkill.exe /IM KRONABEL.exe /T` (tanpa `/F`) pada Windows tidak mengirim `WM_CLOSE` ke window `Qt.Tool` / tray (`WS_EX_TOOLWINDOW`), dan sebelumnya `/F` langsung dipanggil setelah jeda tetap `500 ms` tanpa memeriksa status proses maupun pelepasan lock berkas.
3. Tidak ada verifikasi sisa artefak pada `usPostUninstall` (termasuk pengecualian `unins000.exe` yang menghapus dirinya ~0,5 detik setelah keluar).

### B. Perubahan pada [BelOtomatisSekolah.iss](file:///D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss)
- Mempertahankan `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` dan perlindungan `%APPDATA%`.
- Menambahkan `IsProcessRunning()` dan `SendWmCloseToProcess()` (`EnumWindows` + `PostMessageW($0010)`) agar window `Qt.Tool` / tray menerima `WM_CLOSE` terlebih dahulu sebelum `taskkill /T`.
- Memperbarui `StopProcessGracefullyThenForce()` agar melakukan polling hingga 3 detik menunggu proses berhenti normal + jeda pelepasan lock `400 ms`, dan hanya menjalankan `/F /T` sebagai fallback bila proses tidak merespons.
- Mengaitkan penutupan proses ke `PrepareToInstall()`, `InitializeUninstall()` (abort jika proses tetap mengunci berkas), dan `CurUninstallStepChanged(usUninstall)`.
- Menambahkan `dirifempty` khusus `{app}` di `[UninstallDelete]` serta `HasRemainingInstallArtifacts()`, `CleanupLeftoverInstallDir()`, `MsgBox`, dan `RaiseException` pada `usPostUninstall` jika masih ada berkas instalasi tertinggal.

### C. Hasil Pengujian Otomatis & Uninstall Fisik (`PT-08`)
- **Pengujian Otomatis (`6 / 6 PASS`, `EXIT=0`):**
  1. `test_phase3_hardening_regression.py::test_f01_single_instance_detects_legacy_lock_and_installer_rules` — **`PASSED`**
  2. `test_pt08_uninstall.py::test_iss_script_implements_pt08_uninstall_requirements` — **`PASSED`**
  3. `test_pt08_uninstall.py::test_real_uninstall_when_app_already_closed` — **`PASSED`**
  4. `test_pt08_uninstall.py::test_real_uninstall_while_app_is_running[False]` (aplikasi tool/tray aktif ditutup normal `GRACEFUL_CLOSE` tanpa `/F`, direktori terhapus bersih) — **`PASSED` (`7.84s`)**
  5. `test_pt08_uninstall.py::test_real_uninstall_while_app_is_running[True]` (aplikasi menolak `WM_CLOSE`, fallback `/F` menutup & direktori bersih) — **`PASSED` (`7.76s`)**
  6. `test_pt08_uninstall.py::test_real_uninstall_fails_nonzero_when_external_lock_leaves_files_behind` (file `_internal\stub.dll` terkunci eksternal dicatat gagal di log tanpa `Done.`) — **`PASSED`**
- **Pengujian Uninstall Fisik Ulang (`8 / 8 PASS`):** Terbukti di [KRONABEL_PT08_FINAL_UNINSTALL_VERIFICATION.md](file:///D:/BelOtomatisSekolah/KRONABEL_PT08_FINAL_UNINSTALL_VERIFICATION.md) — `PROCESSES=NONE`, `KRONABEL_DIR_EXISTS=False`, `UNINSTALL_ENTRY=NONE`, `RUN=NONE`, `SHORTCUT_COUNT=0`, `%APPDATA%\KRONABEL` utuh (`1` profil, `65` jadwal, `19` audio, `56` log, `2` background), dan legacy `Bel Otomatis Sekolah` tidak berubah.

---

## 6. Rekap Temuan Phase 1–3 & Status Penutupan Akhir

| ID | Prioritas | Ringkasan Masalah | Status Penutupan Terkini | Bukti Terverifikasi |
|---|---|---|---|---|
| **F-01** | CRITICAL | Konflik upgrade biner & single-instance lock legacy | **CLOSED (Code + Install/Uninstall Verified)** | `test_f01_...` PASS, `PT-06` PASS, `PT-08` 8/8 PASS *(skenario upgrade v1.2.3 diterima administratif lewat `PT-07`)* |
| **F-02** | CRITICAL | Migrasi `%APPDATA%` melewati DB target kosong / konflik | **CLOSED (Automated Verified; `PT-07` Admin Accepted)** | `test_phase3_hardening_regression.py` (`migrated_over_blank_target`, 2 DB konflik, `backgrounds/`) PASS |
| **F-03** | HIGH | Volume tersimpan tidak dimuat saat startup | **CLOSED (`PASS — OWNER CONFIRMED` + Automated)** | `AudioPlayer.__init__` PASS (`volume == 35`) + `PT-01` (`PASS — OWNER CONFIRMED`) |
| **F-04** | HIGH | `playback_busy_policy` & konfirmasi manual belum terhubung | **CLOSED (Automated)** | `test_f03_f04_...` PASS (`reject`/`queue`/`interrupt` + dialog konfirmasi) |
| **F-05** | HIGH | Layout `AdminWindow` terpotong di resolusi kecil/scaling | **CLOSED (`PT-05 OWNER CONFIRMED` + Simulasi)** | `test_ui_responsiveness_matrix.py` PASS + `PT-05` (`PASS — OWNER CONFIRMED`; screenshot lengkap belum terdokumentasi) |
| **F-06** | HIGH | DPI Awareness & overlap elemen `MainWindow` | **CLOSED (Verified PC Utama + Simulasi)** | Manifest `PerMonitorV2` + `PT-04 PASS` (`01_panel_utama_v1.2.5.png`) |
| **F-07** | HIGH | Pencocokan scheduler detik eksak rawan terlewat | **CLOSED (Automated)** | `GRACE_WINDOW_SECONDS=5` + idempotensi `test_f07_f08_...` PASS |
| **F-08** | HIGH | Edit jam jadwal di hari sama terblokir log lama | **CLOSED (Automated)** | `is_schedule_executed_today(..., bell_time=...)` `test_f07_f08_...` PASS |
| **F-09** | MEDIUM | Responsivitas tab `Riwayat Bel`, `Settings`, `AudioCode` | **CLOSED (Simulation Verified)** | `test_admin_window_tabs_compact_and_maximized_modes` PASS |
| **F-10** | MEDIUM | Recovery DB korup gagal saat handle file masih terbuka | **CLOSED (Automated)** | `_handle_corrupt_database()` tutup koneksi + `.bak` terverifikasi `test_f10_f15_...` PASS |
| **F-11** | MEDIUM | Tabel jadwal tidak refresh saat pergantian hari `00:00` | **CLOSED (Automated)** | `_on_clock_tick()` midnight refresh `test_f11_f12_...` PASS |
| **F-12** | MEDIUM | Teks `Berikutnya` menampilkan `[-]` & highlight salah | **CLOSED (Verified Live + Automated)** | Terbukti `[BEL L]` di `01_panel_utama_v1.2.5.png` & `test_f11_f12_...` PASS |
| **F-13** | MEDIUM | Dialog terpotong pada Windows Text Scaling 125–150% | **CLOSED (Simulation Verified)** | `test_dialogs_adapt_under_windows_text_scaling` PASS |
| **F-14** | MEDIUM | `contextMenuEvent` ganda & `Minimize` pada `Qt.Tool` | **CLOSED (Verified)** | Tunggal `contextMenuEvent`, tanpa opsi `Minimize` (`test_f11_f12_...` PASS) |
| **F-15** | MEDIUM | Backup tanpa `backgrounds/` & gagal total bila 1 audio hilang | **CLOSED (Verified Real Data Copy)** | `Backup_PrePT08_KRONABEL_20261223.zip` & `Stage 3.4` (`backgrounds=2`, `allow_missing_audio`) PASS |
| **F-16** | MEDIUM | Risiko double-playback / error saat jack audio dicabut | **CLOSED (`PT-03 OWNER CONFIRMED` + Code/Sim)** | Guard `setDevice` + stop `QMediaPlayer` sebelum WinMM (`test_f16_f17_...` PASS) + `PT-03` (`PASS — OWNER CONFIRMED`) |
| **F-17** | LOW | Brute-force tanpa rate limiting login admin | **CLOSED (Automated)** | 5× gagal kunci 15s (`test_f16_f17_...` PASS) |
| **F-18** | LOW | Query SQLite berulang saat scheduler idle | **CLOSED (Automated)** | Cache `db.data_revision` (`0` query saat idle, `test_f11_f12_...` PASS) |
| **F-19** | LOW | Registry autostart tertinggal pasca uninstall | **CLOSED (Physical Verified)** | `PT-08` Poin #5 **`PASS`** (`RUN_HKCU=NONE` pasca uninstall fisik nyata) |
| **F-20** | LOW | Dead code (`audio_player.py:277`, `qt_compat.py`) | **CLOSED (Automated)** | Dibersihkan tanpa mengganggu modul kompatibilitas lama |
| **Pytest** | TEARDOWN | Crash exit `-1073740791 (0xC0000409)` di teardown | **CLOSED (Automated)** | Cleanup `conftest.py`: `163/163` (`EXIT=0`) & `0/15` crash |
| **PT-08** | HIGH *(Baru)* | Proses `KRONABEL.exe` & `_internal\` tersisa saat uninstall | **CLOSED (Physical + Automated Verified)** | Diperbaiki di `BelOtomatisSekolah.iss`, `6/6` otomatis PASS, **`8/8` uninstall fisik PASS** |

---

## 7. Keputusan Evaluasi, Status Publikasi, & Langkah Selanjutnya

- **Keputusan Rekomendasi Kelayakan Rilis:** **`READY WITH ACCEPTED LIMITATIONS`** *(Tidak ada temuan `CRITICAL` atau `HIGH` yang masih terbuka; seluruh uji fungsional utama `PT-01`–`PT-06` & `PT-08` lulus / terkonfirmasi, `PT-07` diterima secara administratif `ACCEPTED BY PROJECT OWNER`, dan `PT-09` dibatalkan atas keputusan Project Owner).*
- **Status Publikasi v1.2.5:** **BELUM DIPUBLIKASIKAN dan BELUM MENDAPAT PERSETUJUAN PUBLIKASI.** Tidak ada perubahan tag Git, GitHub Release (`v1.2.4` tetap rilis publik aktif), installer, maupun website `kronabel.vercel.app`.
- **Menunggu Persetujuan Project Owner:** Menunggu instruksi eksplisit Project Owner apabila menyetujui langkah publikasi GitHub Release v1.2.5 (dan pembaruan website berikutnya), atau ingin melakukan dokumentasi screenshot tambahan sebelum rilis.
