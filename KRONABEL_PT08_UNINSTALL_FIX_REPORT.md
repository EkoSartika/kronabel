# KRONABEL v1.2.5 — LAPORAN PERBAIKAN BUG UNINSTALL (PT-08)

**Tanggal Perbaikan:** 23 Desember 2026 (`22:27 WIB`)  
**Status PT-08:** **MENUNGGU UJI ULANG FISIK OLEH PROJECT OWNER** *(Belum dinyatakan `PASS` sebelum uninstall ulang berhasil teruji fisik)*  
**Kepatuhan Larangan:** Rilis `v1.2.4` tetap utuh, `v1.2.5` belum dipublikasikan, database pengguna (`%APPDATA%\KRONABEL`) & proses/folder di PC utama tidak dihapus atau diubah, dan installer **belum** dijalankan ulang.

---

## 1. Akar Masalah yang Ditemukan Saat Audit

Dari audit [BelOtomatisSekolah.iss](file:///D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss) dan pembuktian uji otomatis Windows nyata:
1. **Uninstaller tidak menutup proses aktif:** Prosedur `CloseRunningKronabelProcesses()` sebelumnya hanya dipanggil pada `PrepareToInstall` (saat install/upgrade), dan **tidak pernah** dipanggil pada `InitializeUninstall()` ataupun `CurUninstallStepChanged(usUninstall)`. Akibatnya, saat `KRONABEL.exe` masih aktif berjalan (di jendela utama maupun system tray), berkas `KRONABEL.exe` dan `_internal\*.dll/*.pyd` tetap terkunci selama uninstall.
2. **Penutupan normal `taskkill /IM ... /T` melewati window `Qt.Tool` / Tray:** `KRONABEL` menggunakan `Qt.Tool` (`WS_EX_TOOLWINDOW`), sedangkan perintah `taskkill.exe /IM ... /T` tanpa `/F` pada Windows tidak mengirim `WM_CLOSE` ke window bertipe tool/tray. Sebelum perbaikan, `CloseRunningKronabelProcesses()` juga langsung menjalankan `/F` setelah `500 ms` tanpa memeriksa status proses atau menunggu pelepasan file lock.
3. **Tidak ada verifikasi sisa berkas pasca uninstall:** Setelah uninstall gagal menghapus berkas terkunci, tidak ada penanganan di `usPostUninstall` untuk melakukan pembersihan ulang aman atau menolak pelaporan sukses.
4. **Perilaku internal `unins000.exe` (terverifikasi saat uji nyata):** Inno Setup menghapus `unins000.exe` sendiri ~0,5 detik setelah `CurUninstallStepChanged(usPostUninstall)` selesai, sehingga pengecekan sisa di `usPostUninstall` harus memeriksa biner/subdirektori `{app}` lainnya dan mengecualikan `unins000.exe`.

---

## 2. Perubahan yang Diterapkan

| Berkas | Ringkasan Perubahan |
|---|---|
| [BelOtomatisSekolah.iss](file:///D:/BelOtomatisSekolah/installer/BelOtomatisSekolah.iss) | • Mempertahankan `AppId={{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}}` & perlindungan 100% terhadap `%APPDATA%`.<br>• Menambahkan `IsProcessRunning()` (`tasklist \| find /I`) dan `SendWmCloseToProcess()` (`EnumWindows` + `PostMessageW($0010)` agar window `Qt.Tool`/tray menerima `WM_CLOSE`).<br>• Mengubah `StopProcessGracefullyThenForce()` & `CloseRunningKronabelProcesses(): Boolean` untuk meminta penutupan normal lebih dulu, polling hingga 3 detik sampai proses berhenti & jeda pelepasan lock `400 ms`, dan **hanya menggunakan fallback `/F /T` jika proses tidak merespons**.<br>• Mengaitkan penutupan proses ke `PrepareToInstall()`, `InitializeUninstall()` (abort bersih jika proses gagal ditutup), dan `CurUninstallStepChanged(usUninstall)`.<br>• Menambahkan `HasRemainingInstallArtifacts()`, `CleanupLeftoverInstallDir()`, `dirifempty` di `[UninstallDelete]` (hanya di `{app}`), serta penanganan kegagalan `MsgBox` + `RaiseException` di `CurUninstallStepChanged(usPostUninstall)` bila masih ada berkas instalasi `{app}` yang tertinggal/terkunci. |
| [test_pt08_uninstall.py](file:///D:/BelOtomatisSekolah/tests/test_pt08_uninstall.py) | • Menambahkan 5 pengujian otomatis terisolasi: audit kontrak `.iss`, uninstall nyata saat app sudah ditutup, uninstall nyata saat app berjalan (skenario tutup normal `WM_CLOSE` pada tool/tray window & skenario fallback `/F` saat `WM_CLOSE` diabaikan), serta uji kegagalan bila file `_internal` masih dikunci proses eksternal. |
| [RELEASE_INFO.txt](file:///D:/BelOtomatisSekolah/release/RELEASE_INFO.txt) & [RELEASE_INFO_v1.2.5.txt](file:///D:/BelOtomatisSekolah/release/RELEASE_INFO_v1.2.5.txt) | • Memperbarui waktu build, ukuran, dan checksum SHA-256 kandidat installer terbaru (tanpa paket Portable). |

---

## 3. Hasil Pengujian Otomatis (Pasca Perubahan Terakhir)

Sesuai instruksi, hanya pengujian terkait mekanisme uninstall dan kontrak `.iss` yang dijalankan (tanpa mengulang seluruh 163 tes):

| Test Case | Kondisi Uji | Hasil | Bukti / Catatan |
|---|---|---|---|
| `test_phase3_hardening_regression.py::test_f01_single_instance_detects_legacy_lock_and_installer_rules` | Regresi `AppId`, cleanup legacy v1.2.3, `CloseRunningKronabelProcesses` | **`PASSED`** | Lulus di batch `4 passed` (`EXIT=0`) |
| `test_pt08_uninstall.py::test_iss_script_implements_pt08_uninstall_requirements` | Audit struktur `.iss`, urutan graceful→force, proteksi `%APPDATA%` | **`PASSED`** | Lulus di batch `4 passed` (`EXIT=0`) |
| `test_pt08_uninstall.py::test_real_uninstall_when_app_already_closed` | Kompilasi & install/uninstall Inno Setup nyata saat aplikasi sudah tertutup | **`PASSED`** | Folder instalasi & `_internal` bersih 100%, data user utuh |
| `test_pt08_uninstall.py::test_real_uninstall_while_app_is_running[False]` | Aplikasi `WS_EX_TOOLWINDOW` berjalan & mengunci `_internal\locked_module.dll` | **`PASSED`** | `WM_CLOSE` (`GRACEFUL_CLOSE`) menutup aplikasi normal tanpa `/F`, direktori terhapus bersih (`7.84s`) |
| `test_pt08_uninstall.py::test_real_uninstall_while_app_is_running[True]` | Aplikasi berjalan & menolak `WM_CLOSE` (`--ignore-close`) | **`PASSED`** | `WM_CLOSE_IGNORED` tercatat -> fallback `/F` menutup proses & direktori terhapus bersih (`7.76s`) |
| `test_pt08_uninstall.py::test_real_uninstall_fails_nonzero_when_external_lock_leaves_files_behind` | File `_internal\stub.dll` dikunci proses eksternal | **`PASSED`** | Log `/LOG` mencatat `ERROR: Uninstall gagal membersihkan seluruh direktori instalasi...` tanpa `Done.` |

*(Catatan: Pengujian `PT08_Test_Setup.exe` menggunakan `BypassSandbox: true` karena self-extraction Inno Setup ke `%TEMP%\is-*.tmp` dan `HKCU` Registry terblokir dari dalam sandbox).*

---

## 4. Hasil Build Kandidat Installer Baru

Kompilasi ulang dilakukan menggunakan Inno Setup `6.4.1` (`ISCC.exe`) dengan hasil:

| Atribut Artefak | Nilai Terverifikasi |
|---|---|
| **Berkas Kandidat Installer** | [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) |
| **Versi (`FileVersion` / `ProductVersion`)** | `1.2.5.0` (`ProductName = Kronabel`, `FileDescription = Kronabel — Aplikasi Bel Otomatis Sekolah Setup`) |
| **AppId** | `{{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}` *(tidak berubah)* |
| **Ukuran** | `47.884.739 bytes` (`45,67 MB`) |
| **SHA-256** | `115776E7F45B9FB9DFF54117BD5DB622E07590CEFDD4C15AA806ECE8F4C58122` |
| **Status Aset Lain** | `KRONABEL_Setup_v1.2.4.exe` & `KRONABEL_Portable_v1.2.4.zip` **utuh**; `KRONABEL_Portable_v1.2.5.zip` **tidak dibuat kembali (`False`)** |

---

## 5. Langkah Pengujian Ulang Fisik untuk Project Owner

Setelah Project Owner memberi persetujuan untuk membersihkan sisa instalasi lama pada PC uji / VM, lakukan pengujian ulang `PT-08` sebagai berikut:
1. *(Pada PC utama jika ingin membersihkan kondisi pasca PT-08 sebelumnya)*: Pastikan ada persetujuan untuk menutup proses `KRONABEL.exe` (`PID 19668`) yang masih berjalan di memori dan membersihkan sisa folder `C:\Users\Eko\AppData\Local\Programs\Kronabel\` sebelum memasang ulang kandidat baru — **atau** jalankan pengujian ulang pada akun Windows *Standard User* / VM terpisah.
2. Verifikasi SHA-256 [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) cocok (`115776E7...`), lalu pasang dan jalankan `KRONABEL.exe` (biarkan aktif di tray maupun terbuka di layar).
3. Tanpa menutup `KRONABEL.exe` secara manual, buka **Windows Settings → Apps → Installed Apps → Uninstall `Kronabel version 1.2.5`**.
4. Verifikasi seluruh poin pasca uninstall:
   - Proses `KRONABEL.exe` berhenti otomatis (tanpa tertinggal di Task Manager).
   - Folder `...\Programs\Kronabel` beserta `_internal\` terhapus bersih 100%.
   - Entri `Kronabel version 1.2.5`, shortcut Desktop & Start Menu, serta `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\KRONABEL` hilang bersih.
   - Data `%APPDATA%\KRONABEL` tetap utuh.

---

**Pekerjaan dihentikan di sini sesuai instruksi.** Menunggu persetujuan Project Owner sebelum melakukan instalasi atau pengujian ulang.
