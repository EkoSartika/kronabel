# KRONABEL v1.2.5 — PERSIAPAN PENGUJIAN PT-08
## CLEAN INSTALL & UNINSTALL TERISOLASI

**Tanggal Persiapan:** 23 Desember 2026 (`22:00 WIB`)  
**Status Saat Ini:** **TAHAP PERSIAPAN SELESAI — MENUNGGU PERSETUJUAN PROJECT OWNER**  
**Kepatuhan Batasan:** KRONABEL aktif (`PID 19668`) **tidak dihentikan/di-uninstall**, tidak ada folder maupun registry yang dihapus/diubah, source code/installer/database/konfigurasi **tidak diubah**, dan **tidak ada release baru**.

---

## 1. Kondisi Awal Komputer (Tahap 1 — Audit Read-Only)

### A. Sistem Operasi & Kapasitas PC
- **OS:** `Microsoft Windows 11 Home Single Language` (`Build 26300`)
- **Perangkat:** `ASUSTeK COMPUTER INC. ASUS TUF Gaming F16 FX607VJB_FX607VJB` (`HYPERVISOR_PRESENT=True`)
- **Ruang Kosong Disk:** Drive `C:\` = `62,01 GB` | Drive `D:\` = `95,59 GB`
- **Akun Pengguna Windows Aktif:** Hanya `Eko` (`Enabled=True`)

### B. Instalasi KRONABEL Aktif & Artefak Installer
- **Proses Aktif:** `KRONABEL.exe` (`PID: 19668`)
- **Executable Aktif:** `C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe`
  - `FileVersion`: `1.2.5.0` | `ProductVersion`: `1.2.5.0` | `ProductName`: `Kronabel`
  - Ukuran: `2.007.088 bytes` | SHA-256: `AA4121C09735E037152121D26FCA7DE03A5E740B6032BF70EBC1283E882B3757`
- **Installer v1.2.5 ([KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe)):**
  - Ukuran: `47.882.680 bytes`
  - SHA-256: `D4AE12CB08FECCA413A72E80AF73A369CBA487579BC1C05823F02C8937BCC7CC` (**100% cocok dengan target**)
- **Folder Instalasi Aktif & Legacy:**
  - Aktif: `C:\Users\Eko\AppData\Local\Programs\Kronabel\` (memuat `KRONABEL.exe`, `unins000.exe`, `unins000.dat`, `_internal\`, `assets\`)
  - Legacy (dipertahankan sesuai tahap sebelumnya, tanpa entri Uninstall): `C:\Users\Eko\AppData\Local\Programs\Bel Otomatis Sekolah\KRONABEL.exe` (`v1.2.4.0`, `1.975.155 bytes`)

### C. Registry & Shortcut Terdaftar (`HKCU` Akun `Eko`)
- **Registry Uninstall:** `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}_is1`
  - `DisplayName`: `Kronabel version 1.2.5`
  - `DisplayVersion`: `1.2.5`
  - `Publisher`: `Pengembang Kronabel`
  - `InstallLocation`: `C:\Users\Eko\AppData\Local\Programs\Kronabel\`
  - `UninstallString`: `"C:\Users\Eko\AppData\Local\Programs\Kronabel\unins000.exe"`
- **Registry Autostart (`Run`):** `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`
  - Nama: `KRONABEL` → `"C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe"`
- **Shortcut Aktif:**
  - Desktop (OneDrive): `C:\Users\Eko\OneDrive\Desktop\Kronabel.lnk` → `C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe`
  - Start Menu: `C:\Users\Eko\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Kronabel\Kronabel.lnk`
  - Start Menu Uninstall: `C:\Users\Eko\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Kronabel\Uninstall Kronabel.lnk`

### D. Data Pengguna & Database Aktif (`C:\Users\Eko\AppData\Roaming\KRONABEL`)
- **Lokasi Data Aktif:** `C:\Users\Eko\AppData\Roaming\KRONABEL\data\bel_sekolah.db` (`73.728 bytes`, SHA-256 `3942105bb442e162b5c918858a296aa9a869bf1e035b65df79df840bcce1cbc2`)
- **Folder Legacy AppData (utuh):** `C:\Users\Eko\AppData\Roaming\BelOtomatisSekolah`
- **SQLite `PRAGMA integrity_check`:** `ok`
- **Ringkasan Isi Data Aktif:**
  - **Profil:** `1`
  - **Jadwal (`schedules`):** `65`
  - **Audio (`audio_files`):** `19` *(seluruh file di `sounds\` tersedia, `missing_audios = []`)*
  - **Riwayat Bel (`bell_logs`):** `55`
  - **Background Kustom (`backgrounds\`):** `2` berkas (`clock_custom.png`, `main_custom.png`)
- *(Tidak ada password, hash, maupun salt yang dicetak atau disimpan pada laporan ini.)*

---

## 2. Bukti Backup & Verifikasi Integritas (Tahap 2)

Backup resmi dibuat menggunakan `BackupService.create_backup()` (SQLite Backup API + SHA-256 manifest + uji CRC ZIP + `inspect_backup()`):

| Atribut Verifikasi | Nilai Aktual Terobservasi |
|---|---|
| **Lokasi File Backup** | [Backup_PrePT08_KRONABEL_20261223.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_pt08_backups/Backup_PrePT08_KRONABEL_20261223.zip) |
| **Ukuran ZIP** | `9.777.104 bytes` |
| **SHA-256 ZIP** | `5EBB21612CB9C4522FDB697CEBAB93DC35C9AF7D4118EBE9DD64083BFD10B7F1` |
| **Uji CRC ZIP (`zipfile.testzip()`)** | `None` (**Lulus — 20 entri valid, `missing_audios = []`**) |
| **Manifest Terverifikasi (`inspect_backup`)** | `v1.2.5`, Profil `1`, Jadwal `65`, Riwayat `55`, Audio `19`, Background `2` |
| **Integritas SQLite DB di Dalam Backup** | `PRAGMA integrity_check` = `ok` |
| **SHA-256 `bel_sekolah.db` di Dalam Backup** | `DFF09BA5F1F31D22B8B82EFAD17F5629F10F990C329ECFF98569023FD3F8E625` *(snapshot WAL-merged bersih)* |
| **Keutuhan Database Aktif Sebelum & Sesudah** | Identik (`3942105bb442e162b5c918858a296aa9a869bf1e035b65df79df840bcce1cbc2`) |

---

## 3. Ketersediaan Lingkungan Pengujian Terisolasi (Tahap 3)

### A. Hasil Pemeriksaan Kapabilitas Isolasi pada Komputer Ini
| Opsi Isolasi | Status di PC Saat Ini | Keterangan Teknis |
|---|---|---|
| **Windows Sandbox** (`WindowsSandbox.exe`) | **Tidak Tersedia (`False`)** | OS adalah **Windows 11 Home Single Language** (fitur Windows Sandbox hanya tersedia pada edisi Pro/Enterprise/Education). |
| **Hyper-V Manager** (`vmconnect.exe`) | **Tidak Tersedia (`False`)** | Edisi Windows 11 Home tidak menyertakan Hyper-V management/VM client bawaan. |
| **VirtualBox / VMware / QEMU / Docker** | **Belum Terpasang (`False`)** | Belum ada perangkat lunak VM desktop terinstal di komputer ini (ruang disk cukup: `C: 62 GB`, `D: 95,5 GB`; `HYPERVISOR_PRESENT=True`). |
| **WSL 2** | Terpasang (Linux) | Tidak dapat menjalankan installer GUI Windows & registry Windows secara native. |

### B. Mengapa Pengujian Tidak Boleh Dilakukan di Akun Windows `Eko`
Berdasarkan pemeriksaan [BelOtomatisSekolah.iss](file:///D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss):
- Installer memakai `PrivilegesRequired=lowest` dan `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}`.
- Instalasi menulis ke scope **`HKCU`** (bukan `HKLM`), folder per-user `%LOCALAPPDATA%\Programs\Kronabel`, dan `%APPDATA%\KRONABEL`.
- Fungsi `PrepareToInstall` mengeksekusi `taskkill.exe /IM KRONABEL.exe /T` (`/F`).
- **Akibatnya:** Menjalankan installer pada akun Windows `Eko` — meskipun mengganti folder instalasi tujuan — tetap akan mematikan `KRONABEL.exe` aktif serta menimpa key tunggal `HKCU\...\Uninstall\{C47F892A-...}_is1`, `HKCU\...\Run\KRONABEL`, dan shortcut Start Menu / Desktop milik `Eko`.

---

## 4. Rencana Pengujian Clean Install & Uninstall (`PT-08`)

Terdapat **2 pilihan lingkungan isolasi** untuk dipilih Project Owner:

### Opsi A *(Direkomendasikan — Isolasi Total + Mencakup Windows 10 & `PT-07`)*: VM Windows 10/11 atau PC/Laptop Uji Terpisah
1. Gunakan PC uji terpisah **atau** pasang **VMware Workstation Player / VirtualBox** di PC ini (buat snapshot awal VM bersih Windows 10/11).
2. Salin hanya [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) ke VM/PC uji dan verifikasi SHA-256 (`d4ae12cb08fecca413a72e80af73a369cba487579bc1c05823f02c8937bcc7cc`).
3. Jalankan skenario `I-01`–`I-03` checklist `PT-08`:
   - Uji clean install tanpa hak Administrator (`PrivilegesRequired=lowest`), pastikan kedua checkbox task (*Desktop shortcut* & *Startup Windows*) **default tercentang**.
   - **Uncheck** opsi *Startup Windows* saat instalasi, selesaikan instalasi, pastikan `HKCU\...\Run\KRONABEL` **belum dibuat**.
   - Buka `KRONABEL` → klik `Setting` → buat password uji awal → buka `Pengaturan & Backup` → aktifkan *"Jalankan aplikasi otomatis saat komputer Windows dinyalakan"* → simpan & tutup aplikasi → verifikasi `HKCU\...\Run\KRONABEL` **terbentuk**.
   - Jalankan **Uninstall** `Kronabel version 1.2.5` dari *Installed Apps*.
   - Verifikasi pasca-uninstall: folder program terhapus, entri *Installed Apps* hilang, shortcut hilang, **`HKCU\...\Run\KRONABEL` ikut terhapus bersih**, dan folder data pengguna `%APPDATA%\KRONABEL` **tetap utuh**.

### Opsi B *(Tanpa Mengunduh VM — Akun Windows Local Standard User Terpisah di PC Ini)*
1. Buat akun Windows **Standard User** (non-Administrator) baru di Windows 11 ini (misal `UjiKronabel`).
2. **Sign out** dari akun `Eko` terlebih dahulu (agar sesi `Eko` tidak aktif/terganggu dan registry `HKCU` `Eko` tidak dimuat), lalu **Sign in** ke `UjiKronabel`.
3. Jalankan seluruh langkah poin 2–3 Opsi A di dalam profil `UjiKronabel` (`C:\Users\UjiKronabel\AppData\Local\Programs\Kronabel`, `C:\Users\UjiKronabel\AppData\Roaming\KRONABEL`, `HKCU` milik `UjiKronabel`).
4. Setelah verifikasi dan screenshot `07_vm_clean_install_dan_uninstall.png` diambil, sign out `UjiKronabel`, login kembali ke `Eko`, verifikasi KRONABEL milik `Eko` masih utuh `100%`, lalu hapus akun sementara `UjiKronabel`.

---

## 5. Risiko yang Masih Tersisa

1. **Kesalahan Pilihan Akun/Folder saat Uji Lokal (Opsi B):** Jika pengujian Opsi B dijalankan di akun `Eko` (lupa berpindah user) atau memakai akun Administrator yang memicu `taskkill` lintas sesi saat `Eko` masih login, instalasi/uninstall aktif milik `Eko` bisa tertimpa atau proses aktif `PID 19668` terhenti. *(Mitigasi: akun `UjiKronabel` harus Standard User dan akun `Eko` wajib di-Sign Out sebelum masuk ke akun uji, atau gunakan Opsi A).*
2. **Keterbatasan Cakupan OS Windows 10 (Opsi B):** Pengujian menggunakan akun terpisah di PC ini hanya memverifikasi **Windows 11 Home (Build 26300)**, bukan **Windows 10** dan tidak menguji upgrade lintas versi `v1.2.3 → v1.2.5` (`PT-07`) secara terpisah tanpa VM/PC lain.
3. **OneDrive Desktop Redirection (PC `Eko`):** Pada akun `Eko`, shortcut Desktop berada di `C:\Users\Eko\OneDrive\Desktop\Kronabel.lnk`; saat testing clean install pada akun lokal baru tanpa OneDrive atau VM bersih, perilaku pembuatan/penghapusan shortcut Desktop lokal standar akan teruji langsung.
4. **Ketidaksinkronan Riwayat Pasca Backup (Jika Ada Bel Terbunyi Selama Menunggu):** Selama KRONABEL aktif berjalan di akun `Eko`, setiap bel uji/otomatis baru menambah entri ke `bell_logs` (`55` pada snapshot ini); backup [Backup_PrePT08_KRONABEL_20261223.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_pt08_backups/Backup_PrePT08_KRONABEL_20261223.zip) mencerminkan keadaan tepat saat `22:00 WIB`.

---

**Tahap Persiapan PT-08 Selesai.** Pekerjaan dihentikan di sini — menunggu persetujuan Project Owner mengenai lingkungan uji yang akan digunakan (**Opsi A: VM / PC terpisah** atau **Opsi B: Akun Local Standard User sementara**).
