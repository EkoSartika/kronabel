# KRONABEL v1.2.5 — AUDIT PEMULIHAN PASSWORD ADMINISTRATOR

**Tanggal Audit:** 23 Desember 2026  
**Kondisi Target:** Project Owner lupa password administrator (pengelola), dengan backup data pra-Phase 4 sudah tersedia & terverifikasi.  
**Kepatuhan Aturan:** **READ-ONLY Audit** — Tidak ada perubahan source code, installer, database pengguna, maupun hash password; reset **belum dijalankan** dan menunggu persetujuan Project Owner.

---

## 1. Audit Mekanisme Autentikasi KRONABEL

Berdasarkan pemeriksaan statis terhadap [auth_service.py](file:///D:/BelOtomatisSekolah/src/services/auth_service.py), [auth_dialogs.py](file:///D:/BelOtomatisSekolah/src/ui/auth_dialogs.py), dan [main_window.py](file:///D:/BelOtomatisSekolah/src/ui/main_window.py#L1117-L1129):

1. **Algoritma Penyimpanan Password**:
   - Menggunakan **`PBKDF2-HMAC-SHA256`** (`hashlib.pbkdf2_hmac`) dengan **`100.000` iterasi**, salt acak 16-byte (`secrets.token_hex(16)`), dan perbandingan konstanta-waktu (`hmac.compare_digest`).
   - Panjang password minimum: `4` karakter (`AuthService.set_password()`).
   - Aplikasi ini 100% *offline standalone*, sehingga tidak memiliki password master bawaan, *backdoor*, akun admin cadangan, maupun enkripsi kunci eksternal.
2. **Proteksi Brute-Force (`v1.2.5` Phase 3)**:
   - `AuthService` menerapkan *rate limiting* di memori: setelah **`5` kali** percobaan gagal berturut-turut, dialog login mengunci verifikasi selama **`15` detik** (`MAX_FAILED_ATTEMPTS = 5`, `LOCKOUT_SECONDS = 15`).
3. **Alur Pembukaan Area Pengelola (`Setting`)** (`main_window.py:1117-1129`):
   - Ketika tombol **`Setting`** diklik, aplikasi memanggil `self.auth.is_password_set()`:
     - Jika **`True`** (`admin_password_hash` dan `admin_password_salt` terisi): membuka `LoginDialog`.
     - Jika **`False`** (salah satu atau kedua kunci kosong/tidak ada di database): otomatis membuka **`SetupPasswordDialog(self.auth, is_initial=True)`** ("Inisialisasi Akun Pengelola") agar operator dapat membuat password baru, lalu melanjutkan ke `LoginDialog`.
4. **Penggantian Password Saat Sudah Login** (`admin_window.py:409-412`, `auth_dialogs.py:446-455`):
   - Tombol **`Ganti Password`** membuka `SetupPasswordDialog(is_initial=False)`, yang tetap mewajibkan verifikasi **`Password Lama`** terlebih dahulu sebelum menyimpan password baru.

---

## 2. Lokasi Penyimpanan Hash Password

Hash dan salt password pengelola disimpan secara lokal di database SQLite pada tabel **`app_settings`**:

| Komponen | Lokasi File Database | Tabel & Kunci |
|---|---|---|
| **Database Aktif (KRONABEL)** | `%APPDATA%\KRONABEL\data\bel_sekolah.db` | Tabel `app_settings`: `key = 'admin_password_hash'` & `key = 'admin_password_salt'` |
| **Database Legacy (BelOtomatisSekolah)** | `%APPDATA%\BelOtomatisSekolah\data\bel_sekolah.db` | Tabel `app_settings`: `key = 'admin_password_hash'` & `key = 'admin_password_salt'` |

*Catatan Privasi & Keamanan:* Nilai hash maupun salt aktual di komputer pengguna **tidak dicatat dan tidak ditampilkan** dalam laporan ini.

---

## 3. Status Ketersediaan Fitur Reset Password Resmi

**Hasil Pemeriksaan:** **TIDAK TERSEDIA** (`0` fitur pemulihan resmi).

Pencarian di seluruh modul Python (`src/**/*.py`) memastikan tidak ada:
- Tombol atau alur **"Lupa Password"** pada `LoginDialog`.
- Pertanyaan keamanan, kode pemulihan (*recovery key*), integrasi email/OTP, maupun opsi CLI `--reset-password`.
- Kredensial bawaan/master untuk membypass `LoginDialog`.

---

## 4. Prosedur Reset Password Administrator yang Aman & Non-Destruktif

Untuk memulihkan akses tanpa menghapus database dan tanpa menyentuh `profiles`, `schedules`, `audio_files`, `bell_logs`, serta pengaturan lain (`volume`, `playback_busy_policy`, `confirm_manual_bell`, latar belakang, dan `panel_transparency`), tersedia **2 opsi prosedur resmi yang aman**:

### Prasyarat Wajib Sebelum Eksekusi (Berlaku untuk Semua Opsi)
1. **Pastikan aplikasi tertutup total**: Tidak ada proses `KRONABEL.exe` atau `BelOtomatisSekolah.exe` berjalan di Task Manager / System Tray.
2. **Verifikasi backup sudah ada & valid**: Gunakan arsip terverifikasi Tahap 1 ([Backup_PrePhase4_KRONABEL.zip](file:///D:/BelOtomatisSekolah/backups_source/pre_phase4_appdata_backups/Backup_PrePhase4_KRONABEL.zip), SHA-256: `ac81df2cd90f0f198a1037de35ec416dc8b3814e4ab1445d1e21210d2039ee8b`).
3. **Buat salinan pengaman (*pre-reset copy*)**: Salin `%APPDATA%\KRONABEL\data\bel_sekolah.db` ke file sementara ber-timestamp sebelum transaksi SQLite dijalankan.
4. **Target Database yang Direset**: Hanya **`%APPDATA%\KRONABEL\data\bel_sekolah.db`** (karena pada saat upgrade ke v1.2.5, migrasi akan mempertahankan DB `KRONABEL` yang lebih baru dengan `53` log dan mengarsipkan DB lama `BelOtomatisSekolah`).

---

### Opsi A (DIREKOMENDASIKAN) — Hapus Hanya 2 Kunci Auth agar Memakai Alur Inisialisasi Resmi Aplikasi

Prosedur ini memanfaatkan mekanisme resmi `SetupPasswordDialog(is_initial=True)` milik KRONABEL tanpa menaruh password sementara, tanpa password default lemah, dan tanpa mengetik password di terminal/riwayat perintah:

1. Tutup seluruh instance `KRONABEL.exe`.
2. Jalankan perintah SQLite terisolasi (via skrip Python terverifikasi dengan `sqlite3.connect` + `PRAGMA integrity_check`) **hanya** untuk mengeksekusi transaksi atomik berikut pada `%APPDATA%\KRONABEL\data\bel_sekolah.db`:
   ```sql
   BEGIN IMMEDIATE;
   DELETE FROM app_settings WHERE key IN ('admin_password_hash', 'admin_password_salt');
   COMMIT;
   ```
   *(Tidak menyentuh baris `app_settings` lain maupun tabel `profiles`, `schedules`, `audio_files`, `bell_logs`.)*
3. Segera buka KRONABEL dan klik **`Setting`**.
4. Karena `is_password_set()` kini bernilai `False`, aplikasi otomatis membuka dialog resmi **`Inisialisasi Akun Pengelola`**.
5. Masukkan password baru yang kuat secara langsung di antarmuka GUI (tersimpan otomatis dengan `PBKDF2-HMAC-SHA256`, `100.000` iterasi, dan salt 16-byte acak baru).

**Evaluasi Keamanan Opsi A:**
- **Kelebihan**: Password baru tidak pernah muncul di terminal, log, atau chat; memakai fungsi hashing resmi `AuthService.set_password()` di GUI; tidak meninggalkan password default lemah (`1234`/`admin`).
- **Perhatian Jeda Waktu**: Selama jeda antara langkah 2 dan langkah 5, siapa pun yang mengeklik `Setting` dapat membuat password awal baru. Oleh karena itu, langkah 3–5 **harus langsung dilakukan seketika oleh Project Owner** setelah langkah 2.

---

### Opsi B — Penetapan Hash Langsung Secara Interaktif Lokal (`getpass`) Tanpa Jeda Kosong

Jika diperlukan agar database tidak pernah berada pada kondisi `is_password_set() == False` walau sesaat:
1. Project Owner menjalankan skrip Python lokal secara langsung di komputer (memakai `getpass.getpass()` interaktif di konsol, bukan parameter teks) yang memanggil `AuthService(SettingsRepository(db)).set_password(pw_baru)` terhadap `%APPDATA%\KRONABEL\data\bel_sekolah.db`.
2. Skrip menghasilkan salt 16-byte acak + hash `PBKDF2-HMAC-SHA256` baru secara atomik dalam 1 transaksi tanpa memutus atau mengubah baris data lain.
3. Setelah selesai, langsung uji login di tombol `Setting` KRONABEL.

---

## 5. Verifikasi Pasca-Reset (Wajib Diperiksa Setelah Disetujui & Dijalankan)

| Parameter Pemeriksaan | Nilai Acuan Pra-Reset (`%APPDATA%\KRONABEL`) | Kriteria Lulus Pasca-Reset |
|---|---|---|
| **Integritas SQLite (`PRAGMA integrity_check`)** | `ok` | Harus tetap `ok` |
| **Jumlah Profil & Profil Aktif** | `1` (`Reguler`) | Tetap `1` (`Reguler`) |
| **Jumlah Jadwal Bel** | `65` (Senin–Jumat @ 13) | Tetap `65` tanpa perubahan jam/audio |
| **Jumlah Lagu Audio** | `19` (`0` hilang) | Tetap `19` |
| **Jumlah Riwayat Bel** | `53` baris | Tetap `53` baris |
| **Pengaturan Volume, Sibuk, & Background** | `80%`, `interrupt`, `85%`, path BG custom | Tetap sama persis |
| **Kekuatan Autentikasi Baru** | `PBKDF2-HMAC-SHA256`, `100_000` iterasi, salt acak 16-byte | Password lama ditolak; login baru berhasil; password minimal 4+ karakter (disarankan ≥ 8 karakter alfanumerik) |

---

## 6. Rekomendasi Penguatan Masa Depan *(Untuk Versi Setelah v1.2.5, Opsional)*

Mengingat KRONABEL v1.2.5 saat ini sudah dibekukan untuk uji fisik (tidak diubah), untuk rilis lanjutan setelah v1.2.5 disarankan mempertimbangkan:
- Mekanisme **Kode Pemulihan Sekali Pakai (*Recovery Key*)** yang dicetak/disimpan saat inisialisasi password awal (di-hash PBKDF2-HMAC-SHA256 terpisah di `app_settings` dengan kunci `admin_recovery_hash`/`salt`), sehingga operator sekolah yang lupa password dapat mereset secara resmi melalui UI tanpa harus menyentuh SQLite maupun melemahkan keamanan.

---

**Status Saat Ini:** **AUDIT SELESAI — MENUNGGU PERSETUJUAN PROJECT OWNER**  
*(Belum ada modifikasi pada hash password, database `%APPDATA%`, source code, maupun installer. Mohon konfirmasi apakah Anda menyetujui pelaksanaan **Opsi A** atau **Opsi B**, serta apakah installer v1.2.5 tetap ditahan hingga akses password baru terverifikasi.)*
