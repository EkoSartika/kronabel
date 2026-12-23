# KRONABEL v1.2.5 — PHASE 4 STAGE 4
## LAPORAN PERSIAPAN PENGUJIAN FISIK (PHYSICAL TEST PREPARATION)

**Tanggal Persiapan:** 23 Desember 2026  
**Acuan:** [KRONABEL_PHASE4_FINAL_TEST_REPORT.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHASE4_FINAL_TEST_REPORT.md)  
**Kepatuhan Batasan:** Installer & uninstaller **tidak dijalankan**, source code & build **tidak diubah/dibangun ulang**, database aktif **tidak disentuh**, v1.2.4 utuh, dan v1.2.5 **belum dipublikasikan**.

---

## 1. Verifikasi Lokasi, Keterbacaan, & Checksum SHA-256 Artefak v1.2.5

| Artefak | Lokasi Lengkap | Ukuran (Bytes) | Keterbacaan & Integritas Berkas | SHA-256 Terverifikasi vs Target | Status |
|---|---|---|---|---|---|
| **Setup Installer** | [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) | `47.882.680` | Terbaca (`4d5a5000` PE/MZ header valid) — **Satu-satunya paket distribusi resmi v1.2.5** | `d4ae12cb08fecca413a72e80af73a369cba487579bc1c05823f02c8937bcc7cc` (**100% COCOK**) | **`PASS`** |

*(Arsip installer pembanding `v1.2.3` untuk skenario VM terpisah juga tersedia di [BelOtomatisSekolah_Setup_v1.2.3.exe](file:///D:/BelOtomatisSekolah/release/BelOtomatisSekolah_Setup_v1.2.3.exe).)*

---

## 2. Folder Bukti Pengujian Fisik

Telah disiapkan folder khusus bukti pengujian fisik tanpa mengubah berkas aplikasi apa pun:
- **Lokasi Folder Bukti:** [physical_v1.2.5/](file:///D:/BelOtomatisSekolah/physical_v1.2.5/README.txt) (`D:\BelOtomatisSekolah\physical_v1.2.5\`)
- **Panduan Penamaan Screenshot:** Tersedia di [physical_v1.2.5/README.txt](file:///D:/BelOtomatisSekolah/physical_v1.2.5/README.txt) (`01_panel_utama_v1.2.5.png` s/d `07_vm_clean_install_dan_uninstall.png`).

---

## 3. Checklist Pengujian Fisik Terarah (8 Area Wajib + 1 Dibatalkan)

Silakan jalankan ke-8 pemeriksaan wajib berikut (`PT-01` s/d `PT-08`), isi kolom hasil (`PASS`/`FAIL`), dan simpan screenshot buktinya ke `D:\BelOtomatisSekolah\physical_v1.2.5\`:

| Kode | Area Uji Fisik | Langkah Singkat Pengujian | Kriteria Lulus (`PASS`) | Bukti Wajib | Hasil (`PASS`/`FAIL`) |
|---|---|---|---|---|---|
| **PT-01** | **Audio Internal** *(PC Utama)* | Lepas kabel jack 3,5 mm. Pada KRONABEL v1.2.5 yang aktif, pastikan mode `Otomatis`, lalu klik **`Tes 1`** / **`BEL A`** dan tekan **`Stop`**. | Suara bel keluar jernih dari speaker internal PC/laptop dan langsung berhenti saat **`Stop`** ditekan. | Catatan uji | `[ ] PASS  [ ] FAIL` |
| **PT-02** | **Audio Jack 3,5 mm** *(PC Utama)* | Tanpa menutup KRONABEL, colokkan kabel jack 3,5 mm speaker eksternal. Tunggu 1–2 detik, lalu klik **`BEL A`** atau **`Tes Suara`** di `Setting`. | Suara bel otomatis berpindah dan keluar melalui speaker eksternal tanpa restart aplikasi. | `04_audio_jack_35mm_settings.png` | `[ ] PASS  [ ] FAIL` |
| **PT-03** | **Cabut-Pasang Jack Saat Audio Berjalan** *(PC Utama)* | Putar audio panjang (>15 detik, misal `BEL M`). Pada detik ke-3, **cabut** kabel jack 3,5 mm, amati 2 detik, lalu **pasang kembali**. | Aplikasi **tidak crash**, **tidak mengeluarkan suara ganda**, tombol **`Stop`** tetap bekerja, dan tidak muncul error fatal di UI. *(Catat perilaku aktual chipset audio).* | Catatan perilaku chipset audio | `[ ] PASS  [ ] FAIL` |
| **PT-04** | **Tampilan Panel Utama** *(PC Utama / Layar Kecil)* | Amati jendela utama KRONABEL v1.2.5 pada kondisi normal (dan layar `1366×768@125%` / `1280×720@150%` jika tersedia). | Tulisan **`KRONABEL`** di tengah sejajar pusat jam digital, **0 overlap** kotak jam & baris tombol, ornamen emas utuh, `clock_custom.png` & `main_custom.png` proporsional, label `Berikutnya` menampilkan kode `[BEL]`. | `01_panel_utama_v1.2.5.png` *(+ `05_layar_kecil_atau_scaling.png`)* | `[ ] PASS  [ ] FAIL` |
| **PT-05** | **Tampilan Panel Pengelola** *(PC Utama / Layar Kecil)* | Login ke **`Setting`**, buka semua 6 tab (khususnya **`Riwayat Bel`** — coba uncheck filter `Tanggal:` — serta **`Pengaturan & Backup`**), dan uji tombol Minimize (`—`) & Maximize (`□`). | Seluruh jendela muat di layar, tombol **`Tes Suara`** dan **`Segarkan Perangkat`** tidak terpotong, filter `Riwayat Bel` rapi, status `Lagu Bel` `✔ Tersedia` jelas, dialog tidak terpotong. | `02_pengelola_pengaturan_v1.2.5.png` | `[ ] PASS  [ ] FAIL` |
| **PT-06** | **Installed Apps** *(PC Utama)* | Buka **Windows Settings → Apps → Installed Apps** (atau *Control Panel → Programs and Features*). | Tampil tepat **1 entri**: **`Kronabel version 1.2.5`** (tidak ada entri ganda `Bel Otomatis Sekolah`). | `03_installed_apps_v1.2.5.png` | `[ ] PASS  [ ] FAIL` |
| **PT-07** | **Upgrade `v1.2.3 → v1.2.5`** *(Pada VM / PC Uji Terpisah)* | Di VM/PC terpisah, pasang `BelOtomatisSekolah_Setup_v1.2.3.exe`, buat 1 jadwal uji & biarkan `BelOtomatisSekolah.exe` **aktif di tray**, lalu jalankan `KRONABEL_Setup_v1.2.5.exe`. | Kedua task installer default checked, `BelOtomatisSekolah.exe` ditutup otomatis, file EXE lama terhapus, hanya 1 entri `Kronabel version 1.2.5` di Installed Apps, dan jadwal/suara/background bermigrasi utuh ke `%APPDATA%\KRONABEL`. | `06_vm_upgrade_v123_ke_v125_tasks.png` | `[ ] PASS  [ ] FAIL` |
| **PT-08** | **Clean Install & Uninstall** *(Pada VM / PC Bersih)* | Di VM/PC bersih (Win 10/11), pasang `KRONABEL_Setup_v1.2.5.exe` (uji uncheck autostart saat install → nyalakan autostart di Setting → lalu **Uninstall**). | Clean install lancar tanpa butuh hak Admin; pasca uninstall folder program bersih, entri `HKCU\...\Run\KRONABEL` terhapus, dan `%APPDATA%\KRONABEL` **tetap utuh**. | `07_vm_clean_install_dan_uninstall.png` | `[ ] PASS  [ ] FAIL` |
| **PT-09** | **Distribusi Portable** *(Dihentikan)* | Dihapus oleh Project Owner — Installer Windows `.exe` menjadi satu-satunya paket distribusi resmi v1.2.5. | Tidak berlaku | Tidak diperlukan | **`CANCELLED — PRODUCT OWNER DECISION`** |

---

## 4. Ringkasan Kesiapan Stage 4

- **Setup Installer v1.2.5** *(satu-satunya paket distribusi resmi)*: Terverifikasi ada, dapat dibaca, dan checksum SHA-256 **100% cocok**. Paket Portable v1.2.5 telah dihentikan & dihapus sesuai keputusan Project Owner.
- **Folder Bukti Fisik**: Siap dipakai di `D:\BelOtomatisSekolah\physical_v1.2.5\`.
- **Status**: **SIAP EKSEKUSI UJI FISIK OLEH PROJECT OWNER** *(Keputusan rilis publik tetap ditahan pada `NOT READY FOR RELEASE` sampai bukti dari ke-8 item wajib `PT-01`–`PT-08` diselesaikan.)*
