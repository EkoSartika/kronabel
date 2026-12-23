# KRONABEL v1.2.5 — PHASE 4
## FORMULIR & PROSEDUR PENGUJIAN FISIK AKHIR (WINDOWS 10 & WINDOWS 11)

**Kandidat Rilis:** **KRONABEL v1.2.5** *(Build Hardening Phase 3 — Belum Dipublikasikan)*  
**Status Saat Ini:** **`READY FOR PHYSICAL TESTING`** *(Seluruh item di bawah belum diuji fisik; diisi langsung oleh Project Owner / Tester pada PC Windows target)*  
**Artefak Pengujian Resmi:**
- **Windows Setup Installer *(Satu-satunya paket distribusi resmi v1.2.5)*:** [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) (`47.882.680 bytes` | SHA-256 `d4ae12cb08fecca413a72e80af73a369cba487579bc1c05823f02c8937bcc7cc`)
- **Rilis Pembanding Upgrade (v1.2.3):** `release\BelOtomatisSekolah_Setup_v1.2.3.exe`
- **Versi Sebelumnya yang Dipertahankan:** `release\KRONABEL_Setup_v1.2.4.exe` & `release\KRONABEL_Portable_v1.2.4.zip`

> **PENTING:** Seluruh pengujian di dokumen ini **harus dilakukan terlebih dahulu pada komputer/VM uji atau setelah membuat cadangan data penuh**. Jangan menghapus `%APPDATA%\BelOtomatisSekolah` maupun `%APPDATA%\KRONABEL` sebelum hasil perbandingan data pasca-upgrade dinyatakan lengkap dan valid.

---

## 1. Verifikasi Pra-Uji & Identitas Mesin Penguji

Isi tabel berikut sebelum memulai pengujian pada masing-masing komputer uji:

| Informasi Mesin | PC Uji #1 (Windows 10) | PC Uji #2 (Windows 11) | PC Uji #3 (Laptop Layar Kecil / Scaling Tinggi) |
|---|---|---|---|
| **Nama / Model PC** | | | |
| **Versi & Build Windows** | | | |
| **Resolusi Layar Fisik** | | | |
| **Display Scaling (%)** | | | |
| **Text Scaling (%)** | | | |
| **Perangkat Audio Uji** | Internal + Speaker Jack 3,5 mm | Internal + Speaker Jack 3,5 mm | Internal + Speaker Jack 3,5 mm |
| **Tanggal & Penguji** | | | |
| **Verifikasi SHA-256 Setup** | `[ ] Cocok` | `[ ] Cocok` | `[ ] Cocok` |

Verifikasi cepat hash file di PowerShell sebelum menyalin ke flashdisk:
```powershell
Get-FileHash KRONABEL_Setup_v1.2.5.exe -Algorithm SHA256
```

---

## 2. Pengamanan Data Sebelum Upgrade (`Pre-Upgrade Snapshot`)

Wajib dilakukan pada PC uji yang memiliki instalasi **v1.2.3** (atau **v1.2.4**) **sebelum** menjalankan `KRONABEL_Setup_v1.2.5.exe`:

1. Buka aplikasi versi lama (`Setting` → login → tab `Pengaturan & Backup`).
2. Klik **`Cadangkan Data (Backup)`**, simpan file ZIP cadangan ke lokasi aman di luar `%APPDATA%` (misal `D:\Backup_Sebelum_Upgrade_v125.zip`).
3. Catat nilai aktual sebelum upgrade ke kolom di bawah ini:

| Parameter Data Asli (Pra-Upgrade) | Nilai Tercatat Sebelum Upgrade | Nilai Tercatat Sesudah Upgrade | Cocok / Utuh? |
|---|---|---|---|
| **Versi Aplikasi Sebelumnya** | **v1.2.4.0** di `%LOCALAPPDATA%\Programs\Kronabel\KRONABEL.exe` & `%LOCALAPPDATA%\Programs\Bel Otomatis Sekolah\KRONABEL.exe` *(Catatan: v1.2.3 tidak terpasang saat ini; registry Uninstall & HKCU\Run kosong)* | Harus tampil: **Kronabel version 1.2.5** | `[ ] PASS  [ ] FAIL` |
| **Nama Aplikasi di Installed Apps** | *(Belum terdaftar di registry Uninstall saat pra-uji)* | Hanya 1 entri: `Kronabel version 1.2.5` (tanpa entri ganda) | `[ ] PASS  [ ] FAIL` |
| **Jumlah Profil Jadwal & Profil Aktif** | Total: **1** \| Aktif: **Reguler** (ID 1) | Total: ___ \| Aktif: _________ | `[ ] PASS  [ ] FAIL` |
| **Jumlah Jadwal per Hari (Senin–Sabtu)** | Total **65**: Sen:**13** Sel:**13** Rab:**13** Kam:**13** Jum:**13** Sab:**0** | Sen:__ Sel:__ Rab:__ Kam:__ Jum:__ Sab:__ | `[ ] PASS  [ ] FAIL` |
| **Jumlah & Nama Suara Kustom** | Total lagu: **19** (`0` file hilang; terdapat varian `Jam Pelajaran 1_BEL_A.mp3`, `Jam Pelajaran 2_BEL_B.mp3`, `bell_sample.wav`, `bel_masuk.wav`) | Total lagu: ___ \| Kustom: _________ | `[ ] PASS  [ ] FAIL` |
| **Background Kustom (Jam / Panel / Transparansi %)** | Jam & Panel menunjuk `%APPDATA%\BelOtomatisSekolah\backgrounds\clock_custom.png` & `main_custom.png` (`KRONABEL\backgrounds\` belum ada) \| Transp: **85%** | Jam: ___ Panel: ___ Transp: ___% | `[ ] PASS  [ ] FAIL` |
| **Level Volume Tersimpan (%)** | **80%** | ___% (langsung berlaku sejak startup!) | `[ ] PASS  [ ] FAIL` |
| **Kebijakan Sibuk & Konfirmasi Manual** | Sibuk: **interrupt** \| Konfirm: **(belum disetel)** | Sibuk: _______ \| Konfirm: ___ | `[ ] PASS  [ ] FAIL` |
| **Total Riwayat Bel (`Riwayat Bel`)** | `%APPDATA%\KRONABEL`: **53** baris *(terakhir `2026-11-09T06:20:11`)*; `%APPDATA%\BelOtomatisSekolah`: **52** baris *(terakhir `2026-11-02T15:55:00`)* | Total baris log: ___ (tidak berkurang / duplikat) | `[ ] PASS  [ ] FAIL` |
| **Password Pengelola** | **Sudah disetel** (`admin_password_hash` ada; nilai tidak dicatat) | Password lama tetap dapat digunakan login | `[ ] PASS  [ ] FAIL` |

**Bukti Verifikasi Backup Pra-Upgrade (Tahap 1 Selesai & Terverifikasi):**
- Backup Data Aktif (`%APPDATA%\KRONABEL`): [Backup_PrePhase4_KRONABEL.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_phase4_appdata_backups/Backup_PrePhase4_KRONABEL.zip) | Ukuran: **9.776.977 bytes** | SHA-256: `ac81df2cd90f0f198a1037de35ec416dc8b3814e4ab1445d1e21210d2039ee8b` | Status `inspect_backup`: **`valid: true`** (`1` profil, `65` jadwal, `53` log, `19` audio, `2` file background, `0` audio hilang).
- Backup Data Legacy (`%APPDATA%\BelOtomatisSekolah`): [Backup_PrePhase4_BelOtomatisSekolah.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_phase4_appdata_backups/Backup_PrePhase4_BelOtomatisSekolah.zip) | Ukuran: **9.776.942 bytes** | SHA-256: `2959b173075b87d3f7cfb1b1512282ff0c4f2e6778645257ba4ff0da2550f596` | Status `inspect_backup`: **`valid: true`** (`1` profil, `65` jadwal, `52` log, `19` audio, `2` file background, `0` audio hilang).

4. Salin folder data lama secara pasif (*read-only copy*) untuk pembanding pasca-uji jika dibutuhkan (misal `%APPDATA%\BelOtomatisSekolah` dan/atau `%APPDATA%\KRONABEL`).

---

## 3. Prosedur Uji #1 — Upgrade `v1.2.3` → `v1.2.5` (Fokus `F-01`, `F-02`, `F-19`)

**Tujuan:** Memastikan upgrade in-place dari `BelOtomatisSekolah` v1.2.3 ke `KRONABEL` v1.2.5 berjalan mulus tanpa dual-instance, tanpa aplikasi ganda di Installed Apps, dan memigrasikan data `%APPDATA%\BelOtomatisSekolah` → `%APPDATA%\KRONABEL` secara utuh.

| No | Langkah Pengujian | Hasil yang Diharapkan | Status | Catatan / Bukti |
|---|---|---|---|---|
| **U-01** | Biarkan `BelOtomatisSekolah.exe` v1.2.3 **aktif berjalan** di sistem tray. | Proses v1.2.3 tampak aktif di tray / Task Manager. | `[ ] PASS  [ ] FAIL` | |
| **U-02** | Jalankan `KRONABEL_Setup_v1.2.5.exe`. | Wizard menampilkan **Kronabel version 1.2.5**. Halaman *Select Additional Tasks* menampilkan **kedua opsi default tercentang**: (1) *Create a desktop shortcut*, (2) *Jalankan KRONABEL saat komputer Windows dinyalakan*. | `[ ] PASS  [ ] FAIL` | Screenshot: `01_installer_tasks.png` |
| **U-03** | Lanjutkan instalasi hingga selesai (uji juga kondisi *lock* file saat `PrepareToInstall` berjalan). | Proses lama `BelOtomatisSekolah.exe` **ditutup otomatis** sebelum file disalin; tidak muncul error file terkunci; instalasi tuntas. | `[ ] PASS  [ ] FAIL` | |
| **U-04** | Periksa folder instalasi lama/baru serta shortcut Start Menu & Desktop. | File lama `BelOtomatisSekolah.exe` **sudah terhapus** (`[InstallDelete]`); shortcut lama *Bel Otomatis Sekolah* diganti menjadi **Kronabel**. | `[ ] PASS  [ ] FAIL` | |
| **U-05** | Buka **Windows Settings → Apps → Installed Apps** (atau *Control Panel → Programs and Features*). | Hanya ada **1 entri**: **`Kronabel version 1.2.5`** (tidak ada entri ganda `Bel Otomatis Sekolah` terpisah karena `AppId` sama). | `[ ] PASS  [ ] FAIL` | Screenshot: `02_installed_apps.png` |
| **U-06** | Jalankan **KRONABEL v1.2.5** dan periksa `%APPDATA%\KRONABEL` serta isi tabel Perbandingan Data di Bagian 2. | Seluruh profil, jadwal, lagu kustom (`sounds/`), `backgrounds/`, cadangan (`backups/`), dan log riwayat v1.2.3 tampil utuh; tidak ada duplikasi; file `.legacy_migration_done.json` terbentuk. | `[ ] PASS  [ ] FAIL` | Screenshot: `03_post_upgrade_data.png` |
| **U-07** | Login ke `Setting` dengan **password v1.2.3 lama**, lalu uji memutar **1 lagu kustom hasil migrasi** di tab `Lagu Bel`. | Login berhasil dengan password lama; lagu kustom berstatus `✔ Tersedia` dan berbunyi normal (path DB telah diperbarui ke `%APPDATA%\KRONABEL\sounds\`). | `[ ] PASS  [ ] FAIL` | |
| **U-08** | Uji proteksi dual-instance: klik ganda lagi shortcut **Kronabel** selagi aplikasi sudah berjalan. | Muncul peringatan bahwa KRONABEL sudah berjalan; di Task Manager tetap hanya ada **1 proses** `KRONABEL.exe`. | `[ ] PASS  [ ] FAIL` | |
| **U-09** | Cek **Task Manager → Startup** / Restart PC uji (bila opsi autostart dicentang). | Entri startup `KRONABEL` aktif & meluncurkan KRONABEL otomatis setelah Windows login (dan entri lama `BelOtomatisSekolah` bersih). | `[ ] PASS  [ ] FAIL` | |

---

## 4. Prosedur Uji #2 — Instalasi Baru (*Clean Install*) & Uninstall (Windows 10 & Windows 11)

**Tujuan:** Memverifikasi instalasi bersih pada komputer sekolah baru yang belum pernah memasang KRONABEL, termasuk skenario uninstall.

| No | Langkah Pengujian | Hasil yang Diharapkan | Status | Catatan |
|---|---|---|---|---|
| **I-01** | Jalankan `KRONABEL_Setup_v1.2.5.exe` pada PC bersih (Windows 10 dan Windows 11). | Instalasi berhasil tanpa memerlukan akses Administrator (`PrivilegesRequired=lowest`) dan tanpa meminta instalasi Python/Qt tambahan. | `[ ] PASS  [ ] FAIL` | |
| **I-02** | Buka KRONABEL pertama kali & tekan `Setting`. | Wizard pembuatan password pengelola awal tampil; setelah disetel, terbuka jendela pengelola 6 tab dengan 19 kode bel (`BEL A`–`BEL N`, `Tes 1`–`Tes 5`) dan status `✔ Tersedia`. | `[ ] PASS  [ ] FAIL` | |
| **I-03** | Uji `F-19`: Pasang dengan **uncheck** autostart → buka `Setting` → aktifkan *"Jalankan aplikasi otomatis saat komputer Windows dinyalakan"* → lalu **Uninstall** `Kronabel`. | Setelah uninstall, entri `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\KRONABEL` **ikut terhapus bersih** dan folder `%APPDATA%\KRONABEL` **tidak ikut terhapus**. | `[ ] PASS  [ ] FAIL` | |

---

## 5. Prosedur Uji #3 — Distribusi Portable (DIBATALKAN)

> **Status (`PT-09`):** **`CANCELLED — PRODUCT OWNER DECISION`** (bukan `FAIL`). Paket distribusi Portable v1.2.5 telah dihentikan dan dihapus; installer Windows `.exe` (`KRONABEL_Setup_v1.2.5.exe`) menjadi satu-satunya paket distribusi resmi KRONABEL v1.2.5.

---

## 6. Prosedur Uji #4 — Audio Speaker Internal, Jack 3,5 mm Eksternal, & Volume (`F-03`, `F-04`, `F-16`)

| No | Langkah Pengujian | Hasil yang Diharapkan | Status | Catatan / Bukti |
|---|---|---|---|---|
| **A-01** | **Volume Startup (`F-03`)**: Login `Setting` → ubah Volume Master ke `30%` → **tutup total** KRONABEL (`Tutup Aplikasi`) → buka kembali KRONABEL → langsung tekan `Tes 1` di panel utama (tanpa masuk `Setting`). | Suara langsung keluar pada tingkat volume pelan **`30%`** (tidak kembali ke 80%). Kembalikan volume ke `80%` setelah selesai. | `[ ] PASS  [ ] FAIL` | |
| **A-02** | **Speaker Internal**: Pastikan jack 3,5 mm tidak tercolok; mode output audio = `Otomatis mengikuti output Windows (default)`. Tekan `BEL A` atau `Tes Suara`. | Suara keluar jernih dari speaker internal laptop/PC. | `[ ] PASS  [ ] FAIL` | |
| **A-03** | **Colok Jack 3,5 mm Saat Aplikasi Berjalan**: Selagi KRONABEL tetap terbuka (tanpa restart), pasang kabel jack 3,5 mm speaker eksternal/sound system sekolah. | Tunggu 1–2 detik, lalu tekan `BEL A` atau `Tes Suara` di `Setting`. Suara **keluar dari speaker eksternal** tanpa restart aplikasi. (Cek di `Setting` → nama perangkat aktif berubah / klik `Segarkan Perangkat`). | `[ ] PASS  [ ] FAIL` | |
| **A-04** | **Pemilihan Manual Device**: Di `Setting` → `Pengaturan & Backup`, pilih speaker eksternal secara manual → tutup `Setting` → putar bel manual & otomatis. | Audio tetap keluar melalui perangkat yang dipilih hingga diganti kembali ke mode Otomatis. | `[ ] PASS  [ ] FAIL` | |
| **A-05** | **Cabut Jack Saat Audio Berjalan (`F-16`)**: Putar lagu bel berdurasi >15 detik (`BEL A` atau lagu MP3 panjang); di detik ke-3–5 **cabut kabel jack 3,5 mm** (dan pasang kembali jika mode auto). | Aplikasi **tidak crash**, **tidak mengeluarkan suara ganda**, tombol `Stop` tetap responsif, dan status riwayat tidak tercatat keliru secara kacau. Catat perilaku riil (berlanjut di internal / fallback / berhenti aman) pada kolom catatan. | `[ ] PASS  [ ] FAIL` | Perilaku aktual chipset audio: ___________________ |
| **A-06** | **Kebijakan Sibuk `reject`, `queue`, `interrupt` (`F-04`)**: Uji ketiganya di `Setting`: <br>1) Pilih `Tolak pemutaran baru` (`reject`), putar `BEL A` lalu klik `BEL B` selagi berbunyi.<br>2) Pilih `Antrekan` (`queue`), putar `BEL A` lalu klik `BEL B`.<br>3) Pilih `Hentikan audio lama` (`interrupt`), putar `BEL A` lalu klik `BEL B`. | 1) `BEL A` terus selesai, muncul banner penolakan untuk `BEL B`.<br>2) `BEL A` selesai dulu, lalu `BEL B` otomatis berbunyi.<br>3) `BEL A` berhenti dan `BEL B` langsung berbunyi. | `[ ] PASS  [ ] FAIL` | |
| **A-07** | **Konfirmasi Bel Manual (`F-04`)**: Centang *"Tampilkan dialog konfirmasi sebelum membunyikan bel manual"* di `Setting` → klik `BEL A` di panel utama lalu klik `No`, ulangi dan klik `Yes`. | Klik `No` membatalkan bel; klik `Yes` membunyikan bel. *(Jangan lupa kembalikan ke pengaturan yang diinginkan sekolah.)* | `[ ] PASS  [ ] FAIL` | |

---

## 7. Prosedur Uji #5 — Scheduler, Edit Jam Hari Ini, Emergency Stop, & Tengah Malam (`F-07`, `F-08`, `F-11`, `F-12`)

| No | Langkah Pengujian | Hasil yang Diharapkan | Status | Catatan / Bukti |
|---|---|---|---|---|
| **S-01** | **Scheduler ON/OFF & Countdown (`F-12`)**: Aktifkan `ON` dengan beberapa jadwal hari ini + esok hari. Setelah seluruh jadwal hari ini selesai (atau uji jam malam), amati teks `Berikutnya:` di kanan bawah. | Teks menampilkan kode audio nyata & hari target (contoh: `Berikutnya (Senin): 06:30 [BEL A] (...)`), **tidak lagi menampilkan `[-]`**. | `[ ] PASS  [ ] FAIL` | Screenshot: `04_next_bell_code.png` |
| **S-02** | **Bel Otomatis & Emergency Stop**: Buat jadwal uji 2 menit ke depan (audio panjang). Tunggu hingga berbunyi otomatis, lalu tekan tombol **`Stop`**. | Bel berbunyi tepat waktu (≤ 5 detik toleransi), lalu **`Stop`** menghentikan suara seketika (termasuk mengosongkan antrean `queue` jika ada), status di `Riwayat Bel` tercatat `interrupted`, dan scheduler **tetap `AKTIF`**. | `[ ] PASS  [ ] FAIL` | |
| **S-03** | **Edit Jam Jadwal Hari Sama (`F-08`)**: Setelah jadwal uji baru saja berbunyi (misal pukul `10:00`), buka `Jadwal Pelajaran`, ubah jam baris **yang sama** menjadi 2 menit berikutnya (misal `10:02`), klik `Simpan`, keluar ke panel utama. | Pada pukul `10:02`, jadwal yang baru diedit **tetap berbunyi 1×** (tidak terblokir idempotensi jam `10:00`), dan tidak berbunyi 2× pada detik berikutnya. | `[ ] PASS  [ ] FAIL` | |
| **S-04** | **Backup & Restore (`F-15`) + Anti-Freeze (`F-07`)**: Tambahkan gambar kustom di `Latar Belakang`, lalu klik `Cadangkan Data (Backup)` → buka file ZIP hasilnya dan periksa ada folder `backgrounds/`. Jika 1 audio dummy dihapus sementara dari `sounds/`, klik Backup dan pilih `Yes` pada dialog konfirmasi skip audio hilang. | Arsip ZIP memuat `bel_sekolah.db`, `sounds/`, dan `backgrounds/`; backup parsial tetap berhasil sambil melaporkan file yang hilang; `Pulihkan Data (Restore)` mengembalikan gambar latar & jadwal utuh. | `[ ] PASS  [ ] FAIL` | |
| **S-05** | **Rate Limit Login (`F-17`) & Context Menu (`F-14`)**: Klik `Setting`, salah masukkan password **5× berturut-turut**; lalu klik kanan area panel utama. | Pada percobaan ke-5 muncul pesan penguncian sementara (~15 detik). Menu klik kanan hanya menampilkan `"Buka Pengaturan"`, `"Sembunyikan ke Tray"`, `"Tutup Aplikasi"` (tidak ada `"Minimize"` yang membuat jendela hilang dari taskbar). | `[ ] PASS  [ ] FAIL` | |
| **S-06** | **Operasi Berkelanjutan / Pergantian Hari (`F-11`) & Sleep/Wake**: Uji perubahan jam Windows melewati `23:59:55` → `00:00:05` (pada PC uji terisolasi, kembalikan jam Windows setelahnya) atau biarkan PC menyala melewati tengah malam. | Judul `Jadwal Hari ...` dan isi tabel kanan **otomatis berganti** ke jadwal hari baru tanpa restart aplikasi. | `[ ] PASS  [ ] FAIL` | |

---

## 8. Prosedur Uji #6 — Matriks Resolusi & Display Scaling Windows (`F-05`, `F-06`, `F-09`, `F-13`)

Uji langsung tampilan visual **KRONABEL v1.2.5** pada PC/monitor target dengan kombinasi resolusi & scaling Windows (*Settings → System → Display → Scale & Layout*). Periksa:
1. Tulisan **`KRONABEL`** di tengah sejajar pusat jam digital dan tidak bertabrakan dengan badge profil.
2. Kotak jam & ornamen emas kanan-kiri utuh, **0 tumpang tindih** dengan baris tombol `ON`, `OFF`, `AKTIF`, `Stop`, `Setting`.
3. Seluruh tombol bel manual terbaca & dapat di-scroll tanpa bertumpuk.
4. `AdminWindow` (*Area Pengelola*) muat di layar, tombol **`—`**, **`□`**, `Ganti Password`, `Logout` terlihat; 6 tab (terutama **`Riwayat Bel`** dan tombol **`Tes Suara`** di **`Pengaturan & Backup`**) tidak terpotong; tombol Maximize/Restore berfungsi.

| Skenario Resolusi & Scaling Target | Target OS Uji | MainWindow Rapi & Bebas Overlap? | AdminWindow Muat & Bebas Terpotong? | Dialog & Text Scale Aman? | Status | Nama File Screenshot Bukti |
|---|---|---|---|---|---|---|
| **1920×1080 @ 100%** | Win 10 / 11 | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] PASS  [ ] FAIL` | `05_1920x1080_100.png` |
| **1920×1080 @ 125%** | Win 10 / 11 | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] PASS  [ ] FAIL` | `06_1920x1080_125.png` |
| **1600×900 @ 100%** | Win 10 / 11 | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] PASS  [ ] FAIL` | `07_1600x900_100.png` |
| **1366×768 @ 100%** | Win 10 / 11 | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] PASS  [ ] FAIL` | `08_1366x768_100.png` |
| **1366×768 @ 125%** | Win 10 / 11 | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] PASS  [ ] FAIL` | `09_1366x768_125.png` |
| **1280×720 @ 100%** | Win 10 / 11 | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] PASS  [ ] FAIL` | `10_1280x720_100.png` |
| **1280×720 @ 150%** | Win 10 / 11 | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] PASS  [ ] FAIL` | `11_1280x720_150.png` |
| **Text Scaling 125%–150%** *(Accessibility → Text size)* | Win 10 / 11 | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] Ya  [ ] Tidak` | `[ ] PASS  [ ] FAIL` | `12_text_scaling.png` |

---

## 9. Formulir Ringkasan Hasil Pengujian Fisik & Daftar Bukti Screenshot

Simpan seluruh screenshot hasil pengujian fisik pada folder terpisah (misal `docs\screenshots\physical_v1.2.5\`), lalu lengkapi ringkasan akhir:

| Kelompok Pengujian | Total Item | Lulus (`PASS`) | Gagal (`FAIL`) | Terhambat / Belum Diuji | Catatan Singkat Project Owner |
|---|---|---|---|---|---|
| Upgrade `v1.2.3` → `v1.2.5` & Data Safety | 9 | | | | |
| Instalasi Baru & Uninstall (Win 10 & Win 11) | 3 | | | | |
| Distribusi Portable (`PT-09`) | 0 *(3 dibatalkan)* | — | — | — | `CANCELLED — PRODUCT OWNER DECISION` |
| Audio Internal, Jack 3,5 mm, Volume, Busy Policy | 7 | | | | |
| Scheduler, Edit Jam, Stop, Backup/Restore, Login | 6 | | | | |
| Matriks Resolusi & Display/Text Scaling | 8 | | | | |
| **TOTAL WAJIB** | **33** | | | | |

### Tanda Tangan Persetujuan Rilis (Diisi Setelah Uji Fisik Selesai)
- **Nama Project Owner / Penguji:** ______________________________________
- **Tanggal Selesai Uji Fisik:** ______________________________________
- **Keputusan Pasca Uji Fisik:** `[ ] SETUJUI RILIS v1.2.5`  |  `[ ] PERLU PERBAIKAN LANJUTAN`
- **Status Dokumen Saat Ini:** **`READY FOR PHYSICAL TESTING`** *(Belum dilaksanakan secara fisik; publikasi GitHub Release & pembaruan website tetap ditahan hingga keputusan persetujuan diisi.)*
