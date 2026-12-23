# KRONABEL v1.2.5 — PT-08 FINAL UNINSTALL VERIFICATION REPORT

**Tanggal Pemeriksaan:** 23 Desember 2026 (`22:32 WIB`)  
**Metode:** Audit **READ-ONLY** langsung pada proses Windows, sistem berkas, Windows Registry, Shortcut, SQLite (`mode=ro`), dan folder legacy setelah Project Owner menjalankan instalasi & uninstall ulang manual menggunakan kandidat [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe).  
**Kepatuhan Larangan:** Tidak ada file yang dihapus, tidak ada proses yang dihentikan, tidak ada registry yang diubah, dan installer tidak dijalankan ulang.

---

## 1. Hasil Verifikasi 8 Poin Audit

| No | Poin Pemeriksaan | Status | Bukti Aktual Terobservasi |
|---|---|---|---|
| **1** | Proses `KRONABEL.exe` berhenti | **`PASS`** | `Get-CimInstance Win32_Process` untuk `*KRONABEL*` / `*BelOtomatis*` mengembalikan **`PROCESSES=NONE`**. Tidak ada proses aktif di memori maupun tray. |
| **2** | Folder instalasi `C:\Users\Eko\AppData\Local\Programs\Kronabel` terhapus seluruhnya | **`PASS`** | `KRONABEL_DIR_EXISTS=False` — seluruh folder instalasi `C:\Users\Eko\AppData\Local\Programs\Kronabel` telah terhapus bersih. |
| **3** | Tidak ada file `_internal` atau executable tertinggal | **`PASS`** | Folder induk sudah tidak ada (`KRONABEL_DIR_EXISTS=False`); nol file `_internal`, `KRONABEL.exe`, maupun `unins000.exe` yang tersisa. |
| **4** | Registry Installed Apps / Uninstall bersih | **`PASS`** | Pencarian pada `HKCU\...\Uninstall`, `HKLM\...\Uninstall`, dan `WOW6432Node\...\Uninstall` untuk `Kronabel`, `Bel Otomatis`, dan GUID `{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}` mengembalikan **`UNINSTALL_ENTRY=NONE`**. |
| **5** | Registry autostart `KRONABEL` bersih | **`PASS`** | `RUN_HKCU:\Software\Microsoft\Windows\CurrentVersion\Run=NONE` dan `RUN_HKLM:\Software\Microsoft\Windows\CurrentVersion\Run=NONE`. |
| **6** | Shortcut Desktop dan Start Menu bersih | **`PASS`** | `SHORTCUT_COUNT=0` (termasuk Desktop lokal, `OneDrive\Desktop`, Public Desktop, Start Menu User/All Users) dan `STARTMENU_KRONABEL_DIR_EXISTS=False`. |
| **7** | `%APPDATA%\KRONABEL` & data pengguna tetap utuh | **`PASS`** | `APPDATA_KRONABEL_EXISTS=True` dengan kondisi seluruh elemen:<br>• **Database:** `bel_sekolah.db` (`73.728 bytes`, `PRAGMA integrity_check = ok`, SHA-256 `9c1b6028446b7d710940feda71c855ec117ea4ee37ba6042e6b3747fe5fca8e3`)<br>• **Profil:** `1`<br>• **Jadwal:** `65`<br>• **Audio (`audio_files` / file di `sounds\`):** `19` entri DB / `20` berkas fisik<br>• **Riwayat (`bell_logs`):** `56` *(utuh & mencakup log baru saat uji)*<br>• **Background (`backgrounds\`):** `2` berkas (`clock_custom.png`, `main_custom.png`) |
| **8** | Folder legacy `Bel Otomatis Sekolah` tidak berubah | **`PASS`** | • Program legacy `C:\Users\Eko\AppData\Local\Programs\Bel Otomatis Sekolah\KRONABEL.exe` tetap utuh (`LEGACY_PROG_EXISTS=True`, `1.975.155 bytes`, `Ver=1.2.4.0`, SHA-256 `50238907B7944D68C6689580EDFA35FB9890D6274E9902F89B045D5B5BBC356F`).<br>• Data legacy `C:\Users\Eko\AppData\Roaming\BelOtomatisSekolah\data\bel_sekolah.db` tetap utuh (`LEGACY_APPDATA_EXISTS=True`, `73.728 bytes`, SHA-256 `F249DC55E726FABFE179327EFB554F61F29DE54E4B2499FED2DEF09F17A0DCF0` — identik). |

---

## 2. Simpulan & Keputusan Kriteria Lulus

- **Skor Verifikasi:** **8 / 8 `PASS` (`0 FAIL`, `0 BLOCKED`)**.
- **Kriteria Lulus PT-08 (Uninstall):** **TERPENUHI 100%** — proses `KRONABEL.exe` berhenti penuh, folder `C:\Users\Eko\AppData\Local\Programs\Kronabel` serta `_internal\` bersih tanpa sisa, registry Installed Apps/Uninstall, registry autostart `Run`, dan seluruh shortcut terhapus bersih, serta seluruh data pengguna di `%APPDATA%\KRONABEL` dan folder legacy tetap utuh aman.
