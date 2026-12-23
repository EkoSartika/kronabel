# LAPORAN AUDIT & PERBAIKAN RESPONSIVITAS KRONABEL v1.2.5
**Tanggal Audit**: 23 Desember 2026  
**Target OS**: Windows 10 & Windows 11 (64-bit) — Lintas Resolusi & Scaling  
**Status Rilis**: Siap Ditinjau (Belum Diterbitkan ke GitHub Release / Website)

---

## 1. Akar Penyebab Tampilan Berantakan / Tidak Konsisten

1. **Manifest Executable Tidak Memiliki `PerMonitorV2` DPI Awareness (`KRONABEL.exe`)**:
   Executable v1.2.4 hanya memiliki manifest standar PyInstaller tanpa deklarasi `<dpiAware>true/pm</dpiAware>` dan `<dpiAwareness>PerMonitorV2, PerMonitor</dpiAwareness>`, dan `win7_compat.py` hanya menyetel variabel lawas Qt 5 (`QT_AUTO_SCREEN_SCALE_FACTOR=1`). Akibatnya pada sebagian PC Windows 10/11 dengan *Display Scaling* berbeda (100%–175%) atau *per-monitor scaling*, Windows/Qt menerapkan pembulatan atau scaling tidak presisi.
2. **Tinggi Jendela Utama Lebih Kecil dari `sizeHint` & Tumpang Tindih dengan Kotak Jam (`src/ui/main_window.py`)**:
   `MainWindow` dipaksa pada ukuran `740×380` dengan tinggi tetap `clock_box = 126 px`, `control_bar = 34 px`, `manual_scroll = 114 px`, dan margin total `393 px`. Secara faktual sebelum perbaikan, baris tombol **ON, OFF, AKTIF, Stop, Setting bertumpuk 5 piksel** (`y=167`) menimpa tepi bawah kotak jam (`bottom=172`), dan di komputer lain dengan fallback/text scaling berbeda, tombol `Tes 1–5` atau tepi kanan `BEL G/N` terpotong.
3. **Gambar Latar Belakang QSS `background-image` Tidak Mengikuti Ukuran & DPI (`main_window.py`, `admin_window.py`)**:
   Aset `clock_bg_clean.png` (`534×126 px`) dan `bg_main_window_full.png` (`1024×539 px`) dirender memakai QSS `background-image` 1:1 tanpa penskalaan, sehingga ornamen sudut emas di kiri & kanan kotak jam terpotong pada panel standar (`396 px`).
4. **`AdminWindow` Memaksa Ukuran Minimum Melebihi Layar Kerja Laptop/Scaling Tinggi (`src/ui/admin_window.py`)**:
   `AdminWindow` sebelumnya memakai `resize(1024, 680)` dan `setMinimumSize(920, 580)` tanpa tombol Minimize/Maximize. Pada laptop standar sekolah `1366×768 @ 125%` (`1092×576`), `1280×720 @ 100%` (`1280×672`), `1280×720 @ 150%` (`853×448`), serta `1920×1080 @ 175%` (`1097×589`), jendela pengelola terpotong keluar batas bawah/kanan layar.
5. **Komponen `QComboBox` & `HistoryPage` / `SettingsPage` Tidak Adaptif di Layar Sempit**:
   - Di `SettingsPage`, `QComboBox` perangkat audio default memakai kebijakan `AdjustToContentsOnFirstShow` sehingga nama speaker Windows yang panjang mendorong tombol **Tes Suara** keluar tepi kanan layar.
   - Di `HistoryPage`, 7 widget filter di baris kedua bertabrakan dan saling menutupi saat lebar jendela pengelola `< 900 px`.
   - Di `AudioCodePage`, teks `✔ Tersedia` pada kolom *Status File* mewarisi warna teks terang dari parent sehingga tidak tampak, dan di `ProfilePage` tombol aksi terpotong di lebar `801 px`.
6. **Dialog Memakai `setFixedSize` Kaku (`auth_dialogs.py`, `audio_code_page.py`, `profile_page.py`, `batch_schedule_page.py`)**:
   Pada *Windows Text Scaling* tinggi (125%–150%), label yang memanjang dapat memotong tombol `Simpan` / `Masuk` di bagian bawah dialog.

---

## 2. Perbaikan Menyeluruh yang Diterapkan

- **`kronabel.manifest` & `BelOtomatisSekolah.spec` & `src/core/win7_compat.py`**:
  Menyematkan deklarasi `PerMonitorV2, PerMonitor` di manifest executable, `SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2)` di Windows 10/11, serta `PassThrough` DPI rounding policy Qt 6 sebelum `QApplication` dibuat (tetap menjaga jalur fallback GDI/software OpenGL untuk Windows 7/8).
- **`src/ui/responsive_helper.py` (Baru)**:
  Menambahkan utilitas `fit_window_to_screen()`, `clamp_window_to_screen()`, `elide_label_text()`, dan kelas `ScaledBgFrame` berbasis `QPainter` dengan *Device Pixel Ratio* (`devicePixelRatioF`) & kliping sudut membulat.
- **`src/ui/main_window.py`**:
  - Menghapus tumpang tindih 5 px antara kotak jam dan baris kontrol (kini memiliki jarak bersih **7 px** baik pada `740×380` maupun `700×350`).
  - Memusatkan tulisan **`KRONABEL`** dengan grid simetris 3 kolom sejajar vertikal tepat dengan pusat jam digital (selisih pusat `0.5 px`), dan mencegah tabrakan dengan `profile_badge` meski nama profil panjang.
  - Menggunakan `ScaledBgFrame` agar ornamen emas kiri & kanan pada `clock_bg_clean.png` tampil utuh dan proporsional.
  - Menggunakan ukuran font jam digital adaptif (`26–44 px`) mengikuti dimensi `clock_box`.
- **`src/ui/admin_window.py`**:
  - Ukuran awal dan minimum jendela menyesuaikan `availableGeometry()` layar aktif.
  - Menambahkan tombol **Minimize (`—`)**, **Maximize/Restore (`□`)**, dan klik ganda header bar, serta `QScrollArea` pada sidebar navigasi dengan gradasi halus pada ilustrasi Pendopo.
- **`src/ui/history_page.py`, `src/ui/settings_page.py`, `src/ui/batch_schedule_page.py`, `src/ui/audio_code_page.py`, `src/ui/profile_page.py`, `src/ui/background_page.py`, `src/ui/auth_dialogs.py`**:
  - `HistoryPage`: layout filter adaptif (otomatis turun ke baris tombol tersendiri bila lebar `< 660 px`) sehingga 0 tumpang tindih.
  - `SettingsPage`: `QComboBox` memakai `AdjustToMinimumContentsLengthWithIcon` agar tombol **Segarkan Perangkat** dan **Tes Suara** tidak pernah terpotong.
  - `AudioCodePage` & `ProfilePage`: warna teks eksplisit kontras tinggi dan lebar kolom proporsional agar seluruh tombol aksi terlihat utuh.
  - Dialog autentikasi, profil, audio, dan salin jadwal diubah dari `setFixedSize` ke `setMinimumSize` + `resize` adaptif agar aman terhadap *Windows Text Scaling*.

---

## 3. Matriks Hasil Pengujian Resolusi & Scaling

| Resolusi | Scaling Windows | Area Kerja Logis | Ukuran `MainWindow` | Ukuran `AdminWindow` | Status |
|---|---|---|---|---|---|
| 1920×1080 | 100% | 1920×1032 | 740×380 | 1024×680 | **LULUS (Muat & Rapi)** |
| 1920×1080 | 125% | 1536×825 | 740×380 | 1024×680 | **LULUS (Muat & Rapi)** |
| 1600×900 | 100% | 1600×852 | 740×380 | 1024×680 | **LULUS (Muat & Rapi)** |
| 1366×768 | 100% | 1366×720 | 740×380 | 1024×676 | **LULUS (Muat & Rapi)** |
| 1366×768 | 125% | 1092×576 | 740×380 | 1024×541 | **LULUS (Adaptif Fit)** |
| 1280×720 | 100% | 1280×672 | 740×380 | 1024×631 | **LULUS (Adaptif Fit)** |
| 1280×720 | 150% | 853×448 | 740×380 | 801×421 | **LULUS (Adaptif Fit, 0 Overlap)** |
| 1920×1080 | 175% | 1097×589 | 740×380 | 1024×553 | **LULUS (Adaptif Fit)** |

---

## 4. Artefak Build v1.2.5 (Terisolasi, Tidak Menimpa v1.2.4)

| Artefak | Jalur Berkas | Ukuran | Checksum SHA-256 |
|---|---|---|---|
| **Executable Standalone** | `D:\BelOtomatisSekolah\dist\KRONABEL\KRONABEL.exe` | 1.90 MB (1.988.605 bytes) | `f734fb794e1ccc1cc51f0807cdecc0030586b4eb53722f4ed93bc3abe479f0ac` |
| **Setup Installer** | `D:\BelOtomatisSekolah\release\KRONABEL_Setup_v1.2.5.exe` | 45.65 MB (47.863.188 bytes) | `f466becd829531accfd7b3835a78d356a9eb4d72ea8b166f005b94e6862c7f0f` |
| **Portable ZIP** | `D:\BelOtomatisSekolah\release\KRONABEL_Portable_v1.2.5.zip` | 79.81 MB (83.690.225 bytes) | `d8986d7184faffeaed9463e63d9c76096d6f58d29853e928d6dd718640fc53c5` |

Seluruh artefak v1.2.4 (`KRONABEL_Setup_v1.2.4.exe` dan `KRONABEL_Portable_v1.2.4.zip`) tetap utuh dan tidak tertimpa.

---

## 5. Screenshot Hasil Pengujian Sebelum vs Sesudah

Tersimpan di `docs/screenshots/audit_v1.2.5/`:
- **Sebelum Perbaikan**: `main_default.png`, `admin_default.png`, `admin_small_0_schedule.png` s/d `admin_small_5_settings.png`
- **Sesudah Perbaikan**: `after_main_default.png`, `after_main_700x350.png`, `after_main_large_1000x520.png`, `after_admin_normal.png`, `after_admin_1280x720_150_0_schedule.png` s/d `after_admin_1280x720_150_5_settings.png`

---

## 6. Risiko yang Masih Tersisa

1. **Pengujian fisik di berbagai komputer sekolah nyata**: Simulasi DPI/resolusi dan *Text Scaling* dijalankan pada lingkungan Windows 11 mesin pengembangan dan headless `QT_QPA_PLATFORM=offscreen`. Pengujian fisik langsung di komputer sekolah ber-Windows 10 (termasuk laptop 1366×768 125% atau monitor 1280×720 proyektor) tetap disarankan sebelum publikasi rilis v1.2.5.
2. **Pengaturan Text Scaling ekstrem (>175%)**: Aplikasi sudah adaptif hingga Text Scaling ~140%–150%, namun kombinasi sangat ekstrem (mis. layar 800×600 dengan Text Scale 200%) tetap mengandalkan scroll area pada panel pengaturan.
3. **Kustomisasi Tema Latar Belakang Pengguna**: Gambar latar belakang kustom bertipe foto beresolusi rendah dari pengguna tetap dapat terlihat buram jika diunggah lebih kecil dari ukuran panel (`740×380` / `440×126`), karena sistem melakukan pembesaran proporsional (*cover*).
