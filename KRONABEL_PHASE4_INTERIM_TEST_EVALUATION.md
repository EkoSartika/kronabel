# KRONABEL v1.2.5 — PHASE 4
## EVALUASI SEMENTARA PENGUJIAN FISIK (INTERIM TEST EVALUATION)

**Versi Kandidat:** KRONABEL v1.2.5 (`dist\KRONABEL\KRONABEL.exe`, `release\KRONABEL_Setup_v1.2.5.exe` — *satu-satunya paket distribusi resmi*)  
**Dokumen Acuan:**
- [KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md)
- [KRONABEL_PHASE3_COMPREHENSIVE_FIX_REPORT.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHASE3_COMPREHENSIVE_FIX_REPORT.md)
- [KRONABEL_POST_FIX_VERIFICATION_v1.2.5.md](file:///D:/BelOtomatisSekolah/KRONABEL_POST_FIX_VERIFICATION_v1.2.5.md)

**Kepatuhan Aturan:** Source code, artefak v1.2.5, artefak v1.2.4, database pengguna, GitHub Release v1.2.4, dan website **tidak diubah**.

---

## 1. Ringkasan Hasil Pengujian Sementara

Berdasarkan pemeriksaan langsung terhadap formulir [KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md) serta direktori `docs/screenshots/`:
1. **Bukti Uji Otomatis / Simulasi (Phase 3): 163 / 163 `PASS` (`EXIT=0`)** — Seluruh logika perbaikan (`F-01` s/d `F-20` + cleanup teardown pytest), manifest `PerMonitorV2`, dan matriks simulasi UI (`audit_v1.2.5/`) sudah memiliki bukti terverifikasi.
2. **Bukti Uji Fisik oleh Project Owner pada Windows 10 & Windows 11 Nyata: 0 / 33 Item Wajib Terisi** *(3 item distribusi Portable `P-01`–`P-03` / `PT-09` berstatus **`CANCELLED — PRODUCT OWNER DECISION`** karena distribusi Portable v1.2.5 dihentikan dan installer `.exe` menjadi satu-satunya paket distribusi resmi)*. Seluruh kolom checklist pada `KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md` masih kosong (`[ ] PASS [ ] FAIL`) dan eksekusi installer GUI Inno Setup (`KRONABEL_Setup_v1.2.5.exe`) di dalam sandbox terhenti setelah membuat direktori sementara `%TEMP%\is-PGFUN.tmp`, sehingga uji instalasi baru, upgrade `v1.2.3 → v1.2.5`, dan uninstall **wajib** diselesaikan langsung pada host/VM Windows 10 & Windows 11.

| Kategori Uji | Jumlah Item Fisik | `PASS` (Fisik Terbukti) | `FAIL` | `BLOCKED` (Terhenti di Sandbox / Lingkungan) | `NOT TESTED` (Menunggu Project Owner) | Bukti Otomatis Pendukung (Non-Fisik) |
|---|---|---|---|---|---|---|
| **Upgrade `v1.2.3` → `v1.2.5` & Data (`U-01`–`U-09`)** | 9 | 0 | 0 | **4** (`U-02`–`U-05`: installer GUI terhenti di sandbox temp) | **5** (`U-01`, `U-06`–`U-09`) | Lock legacy & aturan `.iss` + migrasi DB sintetis `PASS` (`test_phase3_hardening_regression.py`) |
| **Instalasi Baru & Uninstall (`I-01`–`I-03`)** | 3 | 0 | 0 | **2** (`I-01`, `I-03`: GUI installer/uninstaller di host Windows) | **1** (`I-02`) | Build `ISCC.exe` + `VersionInfo` + `AppId` sama terverifikasi `PASS` |
| **Distribusi Portable (`PT-09` / `P-01`–`P-03`)** | 0 *(3 dibatalkan)* | — | — | — | — | **`CANCELLED — PRODUCT OWNER DECISION`** *(Installer `.exe` adalah satu-satunya distribusi resmi)* |
| **Audio Internal, Jack 3,5 mm, Cabut Jack, Busy Policy (`A-01`–`A-07`)** | 7 | 0 | 0 | 0 | **7** (`A-01`–`A-07`) | Volume startup, `reject`/`queue`/`interrupt`, konfirmasi manual, & guard WinMM `PASS` di `SimulatedClock`/headless |
| **Scheduler, Edit Jam Hari Sama, Stop, Backup/Restore, Login (`S-01`–`S-06`)** | 6 | 0 | 0 | 0 | **6** (`S-01`–`S-06`) | Grace 5s, edit jam hari sama, midnight refresh, kode `[BEL]`, `backgrounds/` backup/restore, rate-limit `PASS` otomatis |
| **Matriks Resolusi & Scaling Monitor Nyata (8 Skenario)** | 8 | 0 | 0 | 0 | **8** (`1920×1080` s/d `1280×720@150%` & Text Scale fisik) | Simulasi matriks Qt `offscreen` + screenshot `audit_v1.2.5/after_*.png` `PASS` |
| **TOTAL WAJIB** | **33** | **0** | **0** | **6** | **27** | **163/163 automated tests PASS (`EXIT=0`)** |

---

## 2. Tabel Evaluasi Seluruh Item Pengujian (33 Item Fisik Wajib + Pembatalan Portable)

> **Catatan Standar Evaluasi:** Tidak ada satu pun item uji fisik yang dinaikkan menjadi `PASS` hanya karena pengujian otomatis/simulasi Phase 3 lulus. Kolom **Status Uji Fisik** mencerminkan fakta aktual eksekusi fisik saat ini.

### A. Upgrade `v1.2.3` → `v1.2.5` & Integritas Migrasi Data
| ID | Item Pengujian | Status Uji Fisik | Bukti Fisik Tercatat | Bukti Otomatis / Alasan Hambatan |
|---|---|---|---|---|
| **U-01** | Biarkan `BelOtomatisSekolah.exe` v1.2.3 berjalan aktif di tray sebelum upgrade | `NOT TESTED` | Belum ada | Belum dijalankan oleh Project Owner |
| **U-02** | Wizard `Kronabel version 1.2.5` & 2 task default checked (*desktopicon*, *autostart*) | `BLOCKED` | Belum ada (`01_installer_tasks.png` belum ada) | Sandbox menghentikan peluncuran child GUI `.tmp` Inno Setup (`is-PGFUN.tmp`); juga belum diuji manual oleh Project Owner |
| **U-03** | `PrepareToInstall` otomatis menutup `BelOtomatisSekolah.exe` tanpa file lock error | `BLOCKED` | Belum ada | Sama seperti `U-02`; isi `[Code]` `CloseRunningKronabelProcesses` terverifikasi di `.iss` |
| **U-04** | Penghapusan `BelOtomatisSekolah.exe` & shortcut lama (`[InstallDelete]`) | `BLOCKED` | Belum ada | Sama seperti `U-02`; skrip `[InstallDelete]` terverifikasi di `.iss` |
| **U-05** | Entri tunggal `Kronabel version 1.2.5` di Windows *Installed Apps* (`AppId` sama) | `BLOCKED` | Belum ada (`02_installed_apps.png` belum ada) | Sama seperti `U-02`; `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` terverifikasi tetap sama |
| **U-06** | Migrasi `%APPDATA%\BelOtomatisSekolah` → `%APPDATA%\KRONABEL` (DB, `sounds/`, `backgrounds/`, `backups/`, anti-duplikasi) | `NOT TESTED` | Belum ada (`03_post_upgrade_data.png` belum ada) | Uji DB sintetis `F-02` `PASS` pada `test_phase3_hardening_regression.py`; migrasi pada data pengguna nyata di host belum dilakukan |
| **U-07** | Login password lama v1.2.3 & putar lagu kustom hasil migrasi (`stored_path` terbarui) | `NOT TESTED` | Belum ada | Uji sintetis penulisan ulang `stored_path` `PASS`; uji suara fisik di host belum dilakukan |
| **U-08** | Proteksi dual-instance antara shortcut KRONABEL & instance berjalan | `NOT TESTED` | Belum ada | Lock `QLocalServer` + legacy lock v1.2.3 `PASS` otomatis (`test_f01_...`) |
| **U-09** | Verifikasi Task Manager → Startup / autostart setelah reboot Windows | `NOT TESTED` | Belum ada | Belum diuji reboot nyata |

### B. Instalasi Baru, Uninstall, & Paket Portable (Windows 10 & Windows 11)
| ID | Item Pengujian | Status Uji Fisik | Bukti Fisik Tercatat | Bukti Otomatis / Alasan Hambatan |
|---|---|---|---|---|
| **I-01** | Clean install `KRONABEL_Setup_v1.2.5.exe` pada PC bersih Windows 10 & Windows 11 (`PrivilegesRequired=lowest`) | `BLOCKED` | Belum ada | Proses GUI installer tidak dapat diselesaikan dari dalam sandbox (`is-PGFUN.tmp`), wajib diuji langsung pada PC/VM Win 10 & Win 11 |
| **I-02** | Inisialisasi password awal & tampilan 19 kode bel (`✔ Tersedia`) di PC baru | `NOT TESTED` | Belum ada | Menunggu `I-01` |
| **I-03** | Uji `F-19`: uncheck autostart saat install → aktifkan dari Setting → Uninstall bersih registry `HKCU\...\Run\KRONABEL` & data `%APPDATA%` aman | `BLOCKED` | Belum ada | Memerlukan host Windows nyata & Windows Registry Uninstall; aturan `[Registry]` terverifikasi di `.iss` |
| **PT-09** (`P-01`–`P-03`) | Paket distribusi Portable ZIP v1.2.5 | **`CANCELLED — PRODUCT OWNER DECISION`** | Tidak diperlukan | Dihapus & dihentikan atas keputusan Project Owner; installer `.exe` (`KRONABEL_Setup_v1.2.5.exe`) menjadi satu-satunya distribusi resmi |

### C. Audio Internal, Eksternal Jack 3,5 mm, & Pencabutan Jack Saat Berjalan
| ID | Item Pengujian | Status Uji Fisik | Bukti Fisik Tercatat | Bukti Otomatis / Alasan Hambatan |
|---|---|---|---|---|
| **A-01** | Volume tersimpan (`30%`) langsung berlaku saat startup tanpa buka `Setting` (`F-03`) | `NOT TESTED` | Belum ada | `AudioPlayer.__init__` memuat `volume` (`35`) `PASS` di unit test |
| **A-02** | Output suara ke speaker internal (mode Otomatis) | `NOT TESTED` | Belum ada | Belum didengar langsung oleh penguji pada build v1.2.5 |
| **A-03** | Colok kabel jack 3,5 mm speaker eksternal setelah aplikasi dibuka (tanpa restart) | `NOT TESTED` | Belum ada | Perutean `QMediaDevices` & `audioOutputsChanged` tidak diubah dari v1.2.3/v1.2.4, tetapi **wajib verifikasi ulang** pada build v1.2.5 |
| **A-04** | Pemilihan manual perangkat audio di `Setting` → tetap terkunci ke perangkat terpilih | `NOT TESTED` | Belum ada | Unit test pemilihan manual & fallback `PASS` (`test_audio_device_management.py`) |
| **A-05** | **Cabut jack 3,5 mm di tengah pemutaran audio panjang (>15 detik) (`F-16`)** | `NOT TESTED` | Belum ada | Guard callback `setDevice` & stop `QMediaPlayer` sebelum WinMM `PASS` di simulasi; perilaku driver audio riil Windows (Realtek/USB/HDMI) hanya bisa dibuktikan secara fisik |
| **A-06** | Kebijakan sibuk `reject`, `queue`, dan `interrupt` (`F-04`) | `NOT TESTED` | Belum ada | Ketiga mode `PASS` di `test_f03_f04_...` |
| **A-07** | Dialog konfirmasi bel manual saat checkbox dicentang (`F-04`) | `NOT TESTED` | Belum ada | Simulasi `QMessageBox.question` Yes/No `PASS` di `test_f03_f04_...` |

### D. Scheduler, Perubahan Jam Hari Sama, Emergency Stop, & Backup/Restore
| ID | Item Pengujian | Status Uji Fisik | Bukti Fisik Tercatat | Bukti Otomatis / Alasan Hambatan |
|---|---|---|---|---|
| **S-01** | Status `ON`/`OFF` & label `Berikutnya` menampilkan kode `[BEL]` + hari target, bukan `[-]` (`F-12`) | `NOT TESTED` | Belum ada (`04_next_bell_code.png` belum ada) | Terverifikasi deterministik di `test_f11_f12_...` (sebelumnya masih `[-]` di `after_main_default.png` pra-Phase 3) |
| **S-02** | Bel otomatis berbunyi tepat waktu (toleransi 5s) + tombol **`Stop`** menghentikan & mengosongkan antrean (`F-07`) | `NOT TESTED` | Belum ada | Simulasi clock `PASS` (`163 passed`) |
| **S-03** | **Edit jam jadwal yang sudah berbunyi di hari yang sama ke jam lebih baru (`F-08`)** | `NOT TESTED` | Belum ada | `test_f07_f08_...` (`07:00` → edit `09:00`) `PASS` otomatis |
| **S-04** | **Backup & Restore mencakup `backgrounds/`, suara kustom, & skip audio hilang (`F-15`)** | `NOT TESTED` | Belum ada | Teruji penuh pada direktori terisolasi di `test_backup_restore.py` & `test_f10_f15_...` |
| **S-05** | Rate-limit login 5× salah password (`F-17`) & menu klik kanan tunggal tanpa `Minimize` (`F-14`) | `NOT TESTED` | Belum ada | `test_f16_f17_...` & `test_f11_f12_...` `PASS` otomatis |
| **S-06** | Pergantian hari tengah malam (`00:00`, `F-11`) & ketahanan pasca Sleep/Wake | `NOT TESTED` | Belum ada | Simulasi clock `23:59:58` → `00:00:02` `PASS`; uji Sleep/Wake & operasi nyata semalam belum dijalankan |

### E. Tampilan Berbagai Resolusi & Scaling (8 Skenario Fisik)
| Skenario | Status Uji Fisik | Bukti Fisik Tercatat | Bukti Simulasi Phase 2/3 |
|---|---|---|---|
| **1920×1080 @ 100%** | `NOT TESTED` | `05_1920x1080_100.png` belum ada | Lulus simulasi `test_ui_responsiveness_matrix.py` |
| **1920×1080 @ 125%** | `NOT TESTED` | `06_1920x1080_125.png` belum ada | Lulus simulasi `test_ui_responsiveness_matrix.py` |
| **1600×900 @ 100%** | `NOT TESTED` | `07_1600x900_100.png` belum ada | Lulus simulasi `test_ui_responsiveness_matrix.py` |
| **1366×768 @ 100%** | `NOT TESTED` | `08_1366x768_100.png` belum ada | Lulus simulasi `test_ui_responsiveness_matrix.py` |
| **1366×768 @ 125%** | `NOT TESTED` | `09_1366x768_125.png` belum ada | Lulus simulasi `test_ui_responsiveness_matrix.py` |
| **1280×720 @ 100%** | `NOT TESTED` | `10_1280x720_100.png` belum ada | Lulus simulasi `test_ui_responsiveness_matrix.py` |
| **1280×720 @ 150%** | `NOT TESTED` | `11_1280x720_150.png` belum ada | Lulus simulasi + screenshot `audit_v1.2.5/after_admin_1280x720_150_*.png` |
| **Text Scaling 125%–150%** | `NOT TESTED` | `12_text_scaling.png` belum ada | Lulus simulasi font `1.4×` pada `test_dialogs_adapt_under_windows_text_scaling` |

---

## 3. Temuan, Risiko Tersisa, & Bukti yang Dibutuhkan dari Project Owner

### Risiko Tersisa Sampai Uji Fisik Selesai
1. **Perilaku Eksekusi Nyata `KRONABEL_Setup_v1.2.5.exe` pada Host Windows (`U-02`–`U-05`, `I-01`, `I-03`)**: Karena Inno Setup GUI terhalang temp launcher di sandbox saat Phase 3, penghentian paksa proses v1.2.3 (`taskkill` di `PrepareToInstall`), penghapusan `BelOtomatisSekolah.exe`, serta pembersihan registry autostart pasca uninstall belum terbukti di lingkungan Windows nyata.
2. **Perilaku Driver Audio Fisik saat Pencabutan Jack di Tengah Pemutaran (`A-05`)**: Chipset audio Realtek / USB / HDMI tiap PC sekolah dapat bereaksi berbeda ketika perangkat output dicabut pada posisi `PLAYING`.
3. **Konsistensi Visual Setelah Perbaikan `F-12` (`S-01`) & Scaling Nyata**: Screenshot `audit_v1.2.5/` diambil pada v1.2.5 pra-Phase 3 (sebelum perbaikan `[-]`), sehingga screenshot baru setelah perbaikan Phase 3 pada layar sekolah nyata belum ada.
4. **Skenario Konflik 2 Database Terisi (`F-02`)**: Jika komputer uji memiliki data berbeda di `%APPDATA%\BelOtomatisSekolah` dan `%APPDATA%\KRONABEL`, aplikasi memilih DB terbaru dan mengarsipkan yang lain tanpa penggabungan — harus dicek pasca upgrade agar jadwal sekolah tidak tertukar.

### Bukti Nyata yang Masih Dibutuhkan dari Project Owner
1. **Formulir terisi (`PASS`/`FAIL`) & Pre/Post Snapshot** pada [KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md) (mencakup spesifikasi PC Win 10 & Win 11 serta perbandingan jumlah profil, jadwal, audio kustom, background, volume, dan riwayat).
2. **Minimal 12 Screenshot Bukti Fisik (`01_installer_tasks.png` s/d `12_text_scaling.png`)** khususnya:
   - Halaman task installer & daftar *Installed Apps* (`Kronabel version 1.2.5` tunggal),
   - Tampilan `Berikutnya: ... [BEL A]` di Panel Utama (membuktikan hilangnya `[-]`),
   - Tampilan pada layar `1366×768 @ 125%`, `1280×720 @ 150%`, dan *Text Scaling* `125%–150%`.
3. **Catatan Pengujian Audio Fisik**: Konfirmasi apakah speaker internal, jack 3,5 mm eksternal, volume startup (`30%`), dan pencabutan jack saat lagu panjang berbunyi berjalan aman tanpa crash/suara ganda.

---

## 4. Rekomendasi Urutan Pengujian Berikutnya

Agar aman bagi data sekolah, jalankan pengujian fisik secara berurutan berikut:
1. **Tahap 1 — Snapshot & Backup Data Sebelum Upgrade**: Catat tabel *Pre-Upgrade Snapshot* dan jalankan `Cadangkan Data (Backup)` pada PC uji ber-v1.2.3/v1.2.4 terlebih dahulu.
2. **Tahap 2 — Uji Upgrade In-Place `v1.2.3` → `v1.2.5` (`U-01`–`U-09`)**: Pastikan `BelOtomatisSekolah.exe` v1.2.3 sedang aktif saat menjalankan `KRONABEL_Setup_v1.2.5.exe`; cek proses tertutup otomatis, biner lama hilang, *Installed Apps* hanya 1 entri, dan data migrasi utuh 100%.
3. **Tahap 3 — Uji Audio & Pencabutan Jack (`A-01`–`A-07`)**: Verifikasi volume startup `30%`, colok/cabut jack 3,5 mm eksternal sebelum dan **saat audio berbunyi**, serta uji `reject`/`queue`/`interrupt`.
4. **Tahap 4 — Uji Scheduler, Edit Jam, Backup/Restore `backgrounds/`, & Login (`S-01`–`S-06`)**: Uji jadwal bunyi, `Stop`, edit jam di hari yang sama, backup + restore gambar latar, rate-limit login 5×, dan pergantian hari `00:00`.
5. **Tahap 5 — Uji Tampilan Fisik Windows 10 & Windows 11 (`1920×1080` s/d `1280×720 @ 150%` + Text Scaling)** serta **Clean Install / Uninstall (`I-01`–`I-03`)**. *(Distribusi Portable `PT-09` dibatalkan atas keputusan Project Owner).*

---

## 5. Keputusan Kelayakan Rilis Sementara

### **Keputusan:** **`READY FOR PHYSICAL TESTING`**

**Penjelasan:**
- Di tingkat kode, pengujian otomatis, serta build paket distribusi resmi (`KRONABEL_Setup_v1.2.5.exe`), KRONABEL v1.2.5 sudah memenuhi seluruh kriteria kesiapan (`163/163` tes lulus dengan `EXIT=0`, artefak terverifikasi).
- Namun karena **0 dari 33 item pengujian fisik wajib** di PC/VM Windows 10 & Windows 11 nyata telah dieksekusi oleh Project Owner (dan eksekusi installer GUI terblokir di dalam sandbox), status **TIDAK BOLEH** diubah menjadi `READY FOR RELEASE` sebelum bukti pengujian fisik lengkap diterima dan disetujui oleh Project Owner.
