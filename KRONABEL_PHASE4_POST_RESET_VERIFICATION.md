# KRONABEL — PHASE 4 STAGE 2.1
## POST-PASSWORD-RESET VERIFICATION REPORT (READ-ONLY)

**Tanggal Verifikasi:** 23 Desember 2026 (`21:42 WIB`)  
**Mode Pelaksanaan:** **READ-ONLY** *(Tidak menghentikan/memulai ulang aplikasi, tidak menjalankan installer, tidak mengubah source code, database, konfigurasi, maupun folder lama, dan tidak menampilkan password/hash/salt.)*

---

## 1. Ringkasan Eksekutif

Pemeriksaan *read-only* pasca-reset password administrator menunjukkan bahwa instans KRONABEL yang aktif berjalan di komputer utama (`PID 19668`) adalah **biner resmi kandidat KRONABEL v1.2.5 (`FileVersion 1.2.5.0`, `ProductVersion 1.2.5.0`) dengan SHA-256 identik 100% terhadap build final Phase 3**. Selain itu, penyimpanan ulang kunci autentikasi baru sudah tercatat kembali pada database aktif, integritas SQLite berstatus `ok`, seluruh data (`1` profil, `65` jadwal, `19` audio, `53` riwayat) utuh, folder `backgrounds/` beserta 2 berkas latar kustom telah bermigrasi ke `%APPDATA%\KRONABEL\backgrounds\`, dan `app.log` tidak mencatat error baru.

Satu item tetap diberi status **`BLOCKED`** secara jujur: **verifikasi interaktif pembukaan menu `Setting` dengan password baru** membutuhkan input rahasia oleh Project Owner di GUI dan tidak mencatat log khusus pada `app.log`, sehingga tidak dapat diverifikasi secara otonom oleh agen tanpa interaksi/password Project Owner.

---

## 2. Matriks Hasil Pemeriksaan (7 Tujuan Audit)

| No | Tujuan Pemeriksaan | Status | Bukti Terverifikasi (Langsung dari Sistem & Salinan Temp DB) |
|---|---|---|---|
| **1** | Identifikasi proses KRONABEL berjalan & lokasi executable | **`PASS`** | Proses tunggal aktif: `KRONABEL` (`PID: 19668`, `Responding: True`, `MainWindowTitle: KRONABEL v1.2.5 - KRONABEL`, `visible=True`) berjalan dari `C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe`. |
| **2** | Verifikasi `FileVersion` & `ProductVersion` executable secara langsung | **`PASS`** | Properti PE `C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe`: **`FileVersion: 1.2.5.0`**, **`ProductVersion: 1.2.5.0`**, **`ProductName: Kronabel`**, Ukuran **`2.007.088 bytes`** (`12/23/2026 9:17:40 PM`). |
| **3** | Verifikasi SHA-256 executable terhadap kandidat v1.2.5 | **`PASS`** | SHA-256 terukur: `aa4121c09735e037152121d26fca7de03a5e740b6032bf70ebc1283e882b3757` — **100% cocok** dengan hash kandidat final v1.2.5. |
| **4** | Verifikasi password administrator tersimpan kembali *(tanpa tampilkan nilai)* | **`PASS`** | Pada tabel `app_settings` (`%APPDATA%\KRONABEL\data\bel_sekolah.db`): `admin_password_hash` **ada (`True`, panjang `64` karakter)** dan `admin_password_salt` **ada (`True`, panjang `32` karakter)**. |
| **5** | Pastikan menu `Setting` dapat dibuka dengan autentikasi password baru | **`BLOCKED`** | Jendela `Pengelola Bel Sekolah Otomatis` saat ini tidak sedang terbuka, `app.log` tidak menulis event pembukaan `AdminWindow`, dan pemeriksaan dilarang meminta/mencatat password maupun menyentuh sesi UI secara paksa. Hanya dapat dikonfirmasi langsung oleh Project Owner di GUI. |
| **6** | Integritas SQLite & verifikasi jumlah data (`1`, `65`, `19`, `53`, `2` background) | **`PASS`** | `PRAGMA integrity_check`: **`ok`**; `profiles`: **`1`** (`Reguler`, `is_active=1`); `schedules`: **`65`**; `audio_files`: **`19`**; `bell_logs`: **`53`**; `%APPDATA%\KRONABEL\backgrounds\` ada dan berisi **2 file** (`clock_custom.png` `88.306 bytes`, `main_custom.png` `336.754 bytes`) dengan path DB mengarah ke `C:\Users\Eko\AppData\Roaming\KRONABEL\backgrounds\...`; `volume = 80`, `panel_transparency = 85`. |
| **7** | Proses KRONABEL berjalan normal tanpa error kritis baru | **`PASS`** | Status proses `Responding: True`; 35 baris terakhir `%APPDATA%\KRONABEL\app.log` (hingga `2026-12-23 21:41:32,398`) hanya berisi entri `[INFO]` (inisialisasi aplikasi, DB, scheduler aktif, deteksi perangkat `QMediaDevices`) tanpa `[ERROR]`/`[CRITICAL]`/`Traceback`. |

---

## 3. Catatan Kondisi Penting yang Terobservasi

1. **Sinkronisasi Versi Biner & Migrasi v1.2.5 Sudah Aktif di Komputer Utama**:
   - Berbeda dari kondisi sebelum `21:32 WIB` (ketika biner di folder `Local\Programs\Kronabel\` masih `1.2.4.0`), verifikasi langsung saat ini membuktikan biner di `C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe` sudah merupakan **`v1.2.5.0`** (`2.007.088 bytes`, SHA-256 cocok), dan modul migrasi v1.2.5 telah menyalin 2 berkas latar kustom ke `%APPDATA%\KRONABEL\backgrounds\` serta memperbarui `clock_background_path` dan `main_background_path` pada database aktif.
2. **Keutuhan Folder Legacy**:
   - `%APPDATA%\BelOtomatisSekolah\backgrounds\` tetap utuh (`clock_custom.png` & `main_custom.png`) dan tidak dihapus.

---

## 4. Tindakan Konfirmasi Terakhir untuk Project Owner

Untuk menutup status `BLOCKED` pada pemeriksaan **#5** (secara fisik di layar Anda):
1. Pada jendela **KRONABEL v1.2.5** yang sedang aktif, klik **`Setting`** sekali lagi.
2. Pastikan yang muncul adalah **`Login Pengelola`** (bukan lagi *Inisialisasi Akun Pengelola*) dan masukkan password baru yang tadi Anda tetapkan.
3. Konfirmasikan apakah jendela **`Pengelola Bel Sekolah Otomatis`** terbuka normal tanpa pesan error, serta cek sekilas tampilan gambar latar belakang di panel utama/tab `Latar Belakang`.

**Ringkasan Status Stage 2.1:** **`6 PASS, 0 FAIL, 1 BLOCKED (butuh konfirmasi login GUI oleh Project Owner)`** — Tetap pada jalur **`READY FOR PHYSICAL TESTING`**.
