# KRONABEL v1.2.5 — PT-08 POST-UNINSTALL VERIFICATION REPORT

**Tanggal Pemeriksaan:** 23 Desember 2026 (`22:04 WIB`)  
**Metode Pemeriksaan:** Audit **READ-ONLY** pada proses Windows, sistem berkas lokal, Windows Registry, Shortcut, dan SQLite (`mode=ro`) setelah Project Owner menjalankan uninstall secara manual.  
**Kepatuhan Batasan:** Tidak ada folder sisa, registry, database, maupun data yang dihapus; tidak ada proses yang dihentikan; dan installer **tidak** dijalankan ulang.

---

## 1. Ringkasan Hasil Pemeriksaan (7 Poin Wajib)

| No | Poin Pemeriksaan | Status | Ringkasan Bukti Aktual |
|---|---|---|---|
| **1** | Proses `KRONABEL.exe` masih berjalan | **`FAIL`** | `KRONABEL.exe` (`PID: 19668`) **masih aktif berjalan** dari `C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe`. Uninstaller tidak menutup instans aplikasi yang sedang berjalan (tray/latar belakang). |
| **2** | Folder instalasi `...\Programs\Kronabel` masih ada | **`FAIL`** | `C:\Users\Eko\AppData\Local\Programs\Kronabel` **masih ada** (`KRONABEL_DIR_EXISTS=True`) dan menyisakan `KRONABEL.exe` (`2.007.088 bytes`) serta biner terkunci di `_internal\` (`python311.dll`, `Qt6*.dll`, `*.pyd`, dll.) karena proses `PID 19668` masih mengunci berkas tersebut. Sebaliknya, `unins000.exe`, `unins000.dat`, `assets\`, dan berkas tak terkunci lainnya telah terhapus (`UNINS000_EXISTS=False`). |
| **3** | Entri `Kronabel version 1.2.5` di Installed Apps / Registry Uninstall | **`PASS`** | Tidak ada lagi entri `Kronabel` / `Bel Otomatis Sekolah` / GUID `{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}_is1` pada `HKCU\...\Uninstall`, `HKLM\...\Uninstall`, maupun `WOW6432Node` (`UNINSTALL_ENTRY=NONE`). |
| **4** | Shortcut Desktop dan Start Menu | **`PASS`** | `SHORTCUT_COUNT=0` di Desktop lokal, `OneDrive\Desktop`, Public Desktop, dan Start Menu; folder `C:\Users\Eko\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Kronabel` sudah tidak ada (`STARTMENU_KRONABEL_DIR_EXISTS=False`). |
| **5** | Registry autostart `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\KRONABEL` | **`PASS`** | Entri `KRONABEL` pada `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` **terhapus bersih** (`RUN_MATCH_HKCU=NONE`, `RUN_MATCH_HKLM=NONE`). |
| **6** | `%APPDATA%\KRONABEL` ada dan data pengguna tetap utuh | **`PASS`** | `C:\Users\Eko\AppData\Roaming\KRONABEL` **masih ada** (`APPDATA_KRONABEL_EXISTS=True`). DB `bel_sekolah.db` (`73.728 bytes`, SHA-256 `3942105bb442e162b5c918858a296aa9a869bf1e035b65df79df840bcce1cbc2` **identik 100%** sebelum & sesudah uninstall), `PRAGMA integrity_check = ok`, `profiles = 1`, `schedules = 65`, `audio_files = 19` (`20` file fisik di `sounds\`), `bell_logs = 55`, dan `backgrounds\ = 2` file (`clock_custom.png`, `main_custom.png`). |
| **7** | Folder legacy `Bel Otomatis Sekolah` tidak berubah | **`PASS`** | Folder program `C:\Users\Eko\AppData\Local\Programs\Bel Otomatis Sekolah\` tetap utuh (`KRONABEL.exe`, `1.975.155 bytes`, `FileVersion=1.2.4.0`, `ProductName=Kronabel`) dan folder data `C:\Users\Eko\AppData\Roaming\BelOtomatisSekolah\` tetap ada (`bel_sekolah.db`, `73.728 bytes`, SHA-256 `F249DC55E726FABFE179327EFB554F61F29DE54E4B2499FED2DEF09F17A0DCF0`). |

---

## 2. Bukti Aktual & Analisis Akar Masalah Temuan `FAIL`

### A. Bukti Output Sistem (`Read-Only`)
- **Proses Aktif (`Win32_Process`):**
  - `ProcessId: 19668`
  - `Name: KRONABEL.exe`
  - `ExecutablePath: C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe`
- **Sisa Folder Instalasi (`C:\Users\Eko\AppData\Local\Programs\Kronabel`):**
  - Tersisa: `KRONABEL.exe` (`2.007.088 bytes`), serta DLL & modul Python/Qt di `_internal\` (`python3.dll`, `python311.dll`, `sqlite3.dll`, `libcrypto-3.dll`, `libffi-8.dll`, `VCRUNTIME140.dll`, `PySide6\*.dll`/`*.pyd`, `shiboken6\*`).
  - Sudah terhapus: `unins000.exe` (`UNINS000_EXISTS=False`), `unins000.dat`, `assets\`.
- **Registry & Shortcut:**
  - `UNINSTALL_ENTRY=NONE`
  - `SHORTCUT_COUNT=0` | `STARTMENU_KRONABEL_DIR_EXISTS=False`
  - `RUN_MATCH_HKCU:\Software\Microsoft\Windows\CurrentVersion\Run=NONE`
- **Data Pengguna `%APPDATA%\KRONABEL`:**
  - `DB_EXISTS: True` | `DB_SIZE: 73728` | `DB_SHA256: 3942105bb442e162b5c918858a296aa9a869bf1e035b65df79df840bcce1cbc2`
  - `SQLITE_INTEGRITY: ok` | `PROFILES: 1` | `SCHEDULES: 65` | `AUDIO_FILES: 19` | `BELL_LOGS: 55` | `SOUNDS_FILES_COUNT: 20` | `BACKGROUNDS_FILES: 2 ['clock_custom.png', 'main_custom.png']`

### B. Penyebab Teknis Sisa Proses & Folder (`Poin #1` dan `#2`)
Pada skrip [BelOtomatisSekolah.iss](file:///D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss), prosedur `CloseRunningKronabelProcesses()` hanya dipanggil dari `PrepareToInstall` (saat install/upgrade), **belum** dipanggil dari `InitializeUninstall()` (saat uninstall). Akibatnya, ketika pengguna menjalankan uninstall selagi `KRONABEL.exe` masih aktif berjalan (terutama karena aplikasi KRONABEL berjalan di system tray / latar belakang), proses `KRONABEL.exe` tetap hidup dan mengunci berkas `KRONABEL.exe` + `_internal\*.dll/*.pyd` sehingga Windows mencegah uninstaller menghapus folder `Programs\Kronabel`.

---

## 3. Simpulan

1. **Pembersihan Registry, Shortcut, Autostart (`F-19`), & Preservasi Data: BERHASIL PENUH (`5 PASS`).** Uninstall berhasil menghapus entri Installed Apps, shortcut Desktop & Start Menu, serta kunci autostart `HKCU\...\Run\KRONABEL`, sambil mempertahankan 100% database (`PRAGMA integrity_check = ok`, SHA-256 tidak berubah), suara bel, latar belakang, dan folder legacy `Bel Otomatis Sekolah`.
2. **Pembersihan Proses & Folder Instalasi Saat Aplikasi Aktif: GAGAL / BELUM BERSIH (`2 FAIL`).** Karena `KRONABEL.exe` (`PID 19668`) masih berjalan saat uninstall dilakukan dan skrip uninstall Inno Setup belum menutup instans aktif via `InitializeUninstall()`, biner `KRONABEL.exe` dan folder `_internal\` masih tertinggal di `C:\Users\Eko\AppData\Local\Programs\Kronabel` (sementara `unins000.exe` sudah ikut terhapus).
3. **Catatan Kondisi PC Utama Saat Ini:** Akibat proses uninstall manual tadi, pada PC utama saat ini KRONABEL `PID 19668` masih berjalan di memori, tetapi entri Installed Apps, `unins000.exe`, `assets\`, shortcut, dan registry autostart sudah terhapus. **(Belum ada perubahan atau pembersihan lanjutan yang dilakukan oleh audit ini).**

---

**Pekerjaan dihentikan di sini sesuai instruksi.** Tidak ada file, registry, proses, atau data yang diubah; tidak ada instalasi ulang yang dijalankan. Menunggu arahan Project Owner berikutnya.
