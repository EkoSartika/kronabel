# KRONABEL v1.2.5 — PHASE 4 (TAHAP 2)
## LAPORAN KESELAMATAN PRA-UPGRADE TERKENDALI (PRE-UPGRADE SAFETY REPORT)

**Tanggal Audit:** 23 Desember 2026  
**Mode Pelaksanaan:** READ-ONLY Audit Pra-Upgrade (Tidak menjalankan installer, tidak memodifikasi source code, artefak, maupun `%APPDATA%`)  
**Target Skenario Komputer Utama:** Upgrade **v1.2.4 → v1.2.5** melalui GUI oleh Project Owner setelah laporan ini disetujui.  
**Target Skenario v1.2.3 → v1.2.5:** Disiapkan khusus untuk lingkungan Windows / VM uji terisolasi (v1.2.3 **dilarang** dipasang di komputer utama saat ini).

---

## 1. Identitas Instalasi & Kondisi Komputer Utama Saat Ini

| Komponen | Lokasi / Nilai Terverifikasi | Status & Temuan |
|---|---|---|
| **Instalasi #1 (`Kronabel` v1.2.4.0)** | `C:\Users\Eko\AppData\Local\Programs\Kronabel\` | Berisi `KRONABEL.exe` (`1.975.155 bytes`, `11/2/2026 16:32:04`, `FileVersion=1.2.4.0`, `ProductName=Kronabel`) + `_internal\`. **Tidak ada `unins000.exe` / `assets\`.** |
| **Instalasi #2 (`Bel Otomatis Sekolah` v1.2.4.0)** | `C:\Users\Eko\AppData\Local\Programs\Bel Otomatis Sekolah\` | Berisi `KRONABEL.exe` (`1.975.155 bytes`, `11/2/2026 16:32:04`, `FileVersion=1.2.4.0`, `ProductName=Kronabel`) + `_internal\`. **Tidak ada `unins000.exe` / `assets\`.** |
| **Registry `Uninstall` (HKCU / HKLM / WOW6432Node)** | Tidak ditemukan entri `Kronabel` maupun `Bel Otomatis Sekolah` | Artinya di komputer utama saat ini tidak ada instalasi aktif yang terdaftar untuk `unins000.exe` / *Installed Apps*; kedua folder di atas merupakan sisa direktori v1.2.4 tanpa uninstaller. |
| **Registry Startup (`HKCU\...\Run`)** | `KRONABEL`: kosong \| `BelOtomatisSekolah`: kosong | Tidak ada autostart aktif saat ini. |
| **Proses Berjalan** | Tidak ada `KRONABEL.exe` maupun `BelOtomatisSekolah.exe` aktif | Aman untuk persiapan instalasi/upgrade. |
| **Target Instalasi Pengujian (Komputer Utama)** | **`C:\Users\Eko\AppData\Local\Programs\Kronabel`** | Sesuai `DefaultDirName={autopf}\Kronabel` dengan `PrivilegesRequired=lowest` pada installer v1.2.5. |

---

## 2. Verifikasi Checksum SHA-256 Installer & Backup Terverifikasi

Seluruh checksum dihitung ulang langsung dari disk dan cocok 100% dengan artefak kandidat Phase 3 & backup Tahap 1:

| Berkas | Lokasi | Ukuran (Bytes) | Checksum SHA-256 | Status |
|---|---|---|---|---|
| **Installer v1.2.5 (Kandidat Target)** | [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) | `47.882.680` | `d4ae12cb08fecca413a72e80af73a369cba487579bc1c05823f02c8937bcc7cc` | Cocok dengan artefak final Phase 3 |
| **Installer v1.2.4 (Baseline Sebelumnya)** | [KRONABEL_Setup_v1.2.4.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.4.exe) | `47.852.146` | `d0357d41e21ba1d8b862bce1e539962d051274ecde6b5535fd5e436021f163ab` | Utuh, tidak diubah |
| **Installer v1.2.3 (Untuk Lingkungan Uji Terpisah)** | [BelOtomatisSekolah_Setup_v1.2.3.exe](file:///D:/BelOtomatisSekolah/release/BelOtomatisSekolah_Setup_v1.2.3.exe) | `47.850.894` | `5e66fa7ed82894a7a0bcb6f0ca5d0531d2bb9d5fddd337fdbc01cd1f4bf86603` | Utuh; **tidak** dijalankan di komputer utama |
| **Backup Data Aktif (`%APPDATA%\KRONABEL`)** | [Backup_PrePhase4_KRONABEL.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_phase4_appdata_backups/Backup_PrePhase4_KRONABEL.zip) | `9.776.977` | `ac81df2cd90f0f198a1037de35ec416dc8b3814e4ab1445d1e21210d2039ee8b` | Terverifikasi `valid: true` (1 profil, 65 jadwal, 53 log, 19 audio, 2 background) |
| **Backup Data Legacy (`%APPDATA%\BelOtomatisSekolah`)** | [Backup_PrePhase4_BelOtomatisSekolah.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_phase4_appdata_backups/Backup_PrePhase4_BelOtomatisSekolah.zip) | `9.776.942` | `2959b173075b87d3f7cfb1b1512282ff0c4f2e6778645257ba4ff0da2550f596` | Terverifikasi `valid: true` (1 profil, 65 jadwal, 52 log, 19 audio, 2 background) |

---

## 3. Analisis `AppId` Inno Setup & Mekanisme Upgrade Installer

Berdasarkan pemeriksaan [installer/BelOtomatisSekolah.iss](file:///D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss):
- **`AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}`** tetap dipertahankan identik dari v1.2.2 → v1.2.3 → v1.2.4 → v1.2.5.
- **`AppName=Kronabel`**, **`AppVerName=Kronabel version 1.2.5`**, **`UninstallDisplayName=Kronabel version 1.2.5`**, `PrivilegesRequired=lowest`, `DefaultDirName={autopf}\Kronabel` (`%LOCALAPPDATA%\Programs\Kronabel`), `DefaultGroupName=Kronabel`.
- **Proteksi Proses & Pembersihan Biner Lama**:
  - `[Code] PrepareToInstall` menjalankan `CloseRunningKronabelProcesses()` (`taskkill` bertahap ke `BelOtomatisSekolah.exe` dan `KRONABEL.exe`) sebelum menimpa file instalasi.
  - `[InstallDelete]` menghapus `{app}\BelOtomatisSekolah.exe` serta shortcut lama `{group}\Bel Otomatis Sekolah.lnk` dan `{autodesktop}\Bel Otomatis Sekolah.lnk`.
  - `[Files]` hanya menyalin `{app}\*` dan secara eksplisit **tidak** menyertakan folder `%APPDATA%`.
  - `[UninstallDelete]` hanya menghapus `{app}\*__pycache__*` dan **tidak menyentuh `%APPDATA%\KRONABEL` maupun `%APPDATA%\BelOtomatisSekolah`**.

---

## 4. Analisis Risiko Dua Instalasi & Target `AppId` Sama

1. **Mengapa ada 2 folder v1.2.4 di komputer utama?**
   - Folder `Local\Programs\Bel Otomatis Sekolah` dan `Local\Programs\Kronabel` keduanya memiliki `KRONABEL.exe v1.2.4.0` (`11/2/2026 16:32:04`) tanpa `unins000.exe` dan tanpa entri registry `Uninstall`. Ini menandakan sisa folder uji v1.2.4 dari pengujian sebelumnya (mungkin pasca-uninstall sebagian atau penyalinan folder uji), bukan dua entri *Installed Apps* aktif.
2. **Dampak saat `KRONABEL_Setup_v1.2.5.exe` dijalankan di komputer utama**:
   - Karena registry `Uninstall\{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}_is1` kosong, installer v1.2.5 akan memasang ke **`%LOCALAPPDATA%\Programs\Kronabel`** (menimpa biner v1.2.4 di folder target itu dengan v1.2.5 lengkap beserta `assets/` dan `unins000.exe`) serta mendaftarkan **1 entri tunggal `Kronabel version 1.2.5`** di *Installed Apps*.
   - Folder `%LOCALAPPDATA%\Programs\Bel Otomatis Sekolah` tidak akan otomatis tersentuh jika instalasi diarahkan ke default `...\Kronabel`, sehingga berisiko menjadi folder sisa pasif apabila diabaikan. **Penanganan aman**: pastikan semua shortcut Desktop/Start Menu hanya menunjuk ke `...\Kronabel\KRONABEL.exe`, dan jangan jalankan biner sisa dari `...\Bel Otomatis Sekolah`.
3. **Skenario PC Sekolah dengan `AppId` Aktif dari v1.2.3**:
   - Jika komputer sekolah masih memiliki entri `Uninstall\{C47F892A-...}_is1` dari v1.2.3 (`Bel Otomatis Sekolah`), Inno Setup membaca `PreviousAppDir` dan meng-upgrade di folder yang sama, menghapus `BelOtomatisSekolah.exe`, serta memperbarui nama di *Installed Apps* menjadi satu entri **`Kronabel version 1.2.5`**.

---

## 5. Analisis Risiko Migrasi Dua Direktori Data (`%APPDATA%`)

Pada komputer utama terdapat kondisi nyata **konflik dua database terisi**:
- **`%APPDATA%\KRONABEL`**: Database aktif memiliki **53 baris log** (aktivitas terakhir **`2026-11-09T06:20:11`**), 1 profil (`Reguler`), 65 jadwal, 19 audio, volume `80%`, `transparency=85%`, **belum memiliki folder `backgrounds\`**, dan `clock_background_path`/`main_background_path` menunjuk ke folder lama.
- **`%APPDATA%\BelOtomatisSekolah`**: Database lama memiliki **52 baris log** (aktivitas terakhir **`2026-11-02T15:55:00`**), 1 profil, 65 jadwal, 19 audio, serta memiliki **`backgrounds\clock_custom.png` (`88.306 bytes`) & `main_custom.png` (`336.754 bytes`)**.

### Simulasi Statis Alur Eksekusi `src/core/migration.py` (Saat KRONABEL v1.2.5 Pertama Kali Dibuka)
1. **`backgrounds/` disalin aman**: File `clock_custom.png` dan `main_custom.png` dari `%APPDATA%\BelOtomatisSekolah\backgrounds\` disalin secara non-destruktif ke `%APPDATA%\KRONABEL\backgrounds\`. File di folder lama **tidak dihapus**.
2. **Penanganan konflik dua database (tanpa penggabungan paksa)**:
   - Karena `latest_ts` di `%APPDATA%\KRONABEL` (`2026-11-09`) lebih baru daripada `%APPDATA%\BelOtomatisSekolah` (`2026-11-02`), migrasi memilih jalur **`conflict_kept_newer_target`**:
   - Database `%APPDATA%\KRONABEL\data\bel_sekolah.db` (**53 log**) tetap dipertahankan sebagai DB aktif.
   - Salinan keamanan dari DB lama (`52 log`) disimpan di `%APPDATA%\KRONABEL\data\bel_sekolah_legacy_conflict_<timestamp>.db`.
   - Tidak ada data yang digabung paksa dan tidak ada DB lebih baru yang tertimpa.
3. **Pembaruan path latar belakang**: `clock_background_path` & `main_background_path` di DB aktif otomatis diperbarui dari `%APPDATA%\BelOtomatisSekolah\backgrounds\...` ke `%APPDATA%\KRONABEL\backgrounds\...`.
4. **Penanda Idempotensi**: `%APPDATA%\KRONABEL\.legacy_migration_done.json` ditulis dengan `migration_version=2` agar peluncuran berikutnya tidak mengulang proses migrasi.

---

## 6. Prosedur Rollback (Jika Terjadi Kegagalan Upgrade / Data)

Apabila hasil upgrade v1.2.5 tidak sesuai ekspektasi atau terjadi masalah fungsi/data:
1. **Hentikan aplikasi** (`KRONABEL.exe`) melalui menu `Tutup Aplikasi` atau System Tray → `Keluar`.
2. **Pulihkan Data Pengguna via Aplikasi** *(Cara Tercepat)*: Buka `Setting` → tab `Pengaturan & Backup` → klik **`Pulihkan Data (Restore)`** → pilih [Backup_PrePhase4_KRONABEL.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_phase4_appdata_backups/Backup_PrePhase4_KRONABEL.zip) (atau [Backup_PrePhase4_BelOtomatisSekolah.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_phase4_appdata_backups/Backup_PrePhase4_BelOtomatisSekolah.zip) bila menginginkan snapshot 2 Nov).
3. **Pulihkan File Installer Versi v1.2.4**:
   - Uninstall `Kronabel version 1.2.5` lewat *Windows Settings → Apps → Installed Apps* (data `%APPDATA%` tetap aman).
   - Pasang kembali [KRONABEL_Setup_v1.2.4.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.4.exe) (`SHA-256: d0357d...`).
4. **Rollback Darurat Manual** *(Jika aplikasi gagal start)*: Ekstrak `bel_sekolah.db`, `sounds/`, dan `backgrounds/` dari `Backup_PrePhase4_KRONABEL.zip` ke `%APPDATA%\KRONABEL\` (setelah menyimpan salinan folder bermasalah terlebih dahulu).

---

## 7. Langkah GUI Untuk Project Owner

### A. Skenario 1 — Upgrade `v1.2.4 → v1.2.5` di Komputer Utama
*(Jalankan hanya setelah Anda menyetujui laporan Tahap 2 ini.)*
1. Buka Explorer ke `D:\BelOtomatisSekolah\release\` dan klik ganda **`KRONABEL_Setup_v1.2.5.exe`**.
2. Pada halaman *Select Destination Location*, verifikasi path tujuan adalah **`C:\Users\Eko\AppData\Local\Programs\Kronabel`**.
3. Pada halaman *Select Additional Tasks*, **ambil screenshot `01_installer_tasks.png`** lalu pastikan kedua opsi berikut tampak tercentang default:
   - `[x] Create a desktop icon` / shortcut desktop
   - `[x] Jalankan KRONABEL saat komputer Windows dinyalakan`
   *(Anda dapat memilih mempertahankan atau uncheck sesuai kebutuhan uji startup.)*
4. Klik **Next → Install** hingga selesai. Biarkan aplikasi **Kronabel** terbuka.
5. Periksa hasil di panel utama & masuk ke `Setting` (login dengan password v1.2.4 lama):
   - Verifikasi `1` profil (`Reguler`), `65` jadwal, `19` lagu audio (`✔ Tersedia`), `53` riwayat bel, volume `80%`, latar custom `clock_custom.png` & `main_custom.png` muncul (`KRONABEL\backgrounds\` terbentuk), serta file `.legacy_migration_done.json` & arsip `bel_sekolah_legacy_conflict_*.db` terbentuk tanpa merusak `%APPDATA%\BelOtomatisSekolah`.
   - Buka **Windows Settings → Apps → Installed Apps**, pastikan tampil satu entri **`Kronabel version 1.2.5`**, dan **ambil screenshot `02_installed_apps.png`** serta **`03_post_upgrade_data.png`**.

### B. Skenario 2 — Uji Terisolasi Upgrade `v1.2.3 → v1.2.5` (Di VM / PC Uji Terpisah)
*(Jangan jalankan `BelOtomatisSekolah_Setup_v1.2.3.exe` di komputer utama.)*
1. Pada VM / PC Windows pengujian terpisah, pasang **`BelOtomatisSekolah_Setup_v1.2.3.exe`** (`SHA-256: 5e66fa...`), jalankan dan buat/isi 1 profil, minimal 1 jadwal, 1 audio kustom, dan 1 background kustom.
2. **Biarkan `BelOtomatisSekolah.exe` v1.2.3 aktif di tray.**
3. Jalankan **`KRONABEL_Setup_v1.2.5.exe`** melalui GUI -> amati apakah `BelOtomatisSekolah.exe` v1.2.3 tertutup otomatis tanpa error file terkunci, biner lama terhapus, hanya tersisa **1 entri `Kronabel version 1.2.5`** di *Installed Apps*, dan seluruh data bermigrasi dari `%APPDATA%\BelOtomatisSekolah` ke `%APPDATA%\KRONABEL`.

---

**Status Tahap 2:** **SIAP MENUNGGU PERSETUJUAN PROJECT OWNER** *(Installer belum dijalankan; data `%APPDATA%` tetap utuh 100%.)*
