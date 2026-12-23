# KRONABEL v1.2.5 — PHASE 4 STAGE A
## HASIL PENGUJIAN FISIK PC UTAMA (`PT-01` s/d `PT-06`)

**Tanggal:** 23 Desember 2026 (`21:51 WIB`)  
**Mesin Uji:** Komputer Utama (Windows 11, Display Scaling `125%` / `DPI=120`)  
**Instans Aktif:** `KRONABEL.exe` (`PID: 19668`, `C:\Users\Eko\AppData\Local\Programs\Kronabel\KRONABEL.exe`, `v1.2.5.0`)  
**Kepatuhan Aturan:** Tidak menjalankan installer, tidak mengubah konfigurasi/jadwal/database/registry/source/build/release v1.2.4, tidak menyentuh `PT-07`–`PT-09`.

---

## 1. Matriks Hasil Sementara Stage A (`PT-01` s/d `PT-06`) & Status Stage B (`PT-07`–`PT-09`)

| Kode | Area Uji | Status Saat Ini | Bukti Terobservasi / Alasan Hambatan |
|---|---|---|---|
| **PT-01** | **Audio Speaker Internal** | **`NOT TESTED`** | Menunggu tindakan fisik & konfirmasi suara dari Project Owner pada KRONABEL v1.2.5. |
| **PT-02** | **Audio Jack 3,5 mm Eksternal** | **`NOT TESTED`** | Menunggu tindakan colok jack & konfirmasi suara eksternal dari Project Owner. |
| **PT-03** | **Cabut-Pasang Jack Saat Audio Berjalan** | **`NOT TESTED`** | Menunggu tindakan cabut/pasang jack saat audio panjang berbunyi & konfirmasi Project Owner. |
| **PT-04** | **Tampilan Panel Utama (PC Utama, 125% DPI)** | **`PASS`** | Dibuktikan langsung oleh screenshot live [01_panel_utama_v1.2.5.png](file:///D:/BelOtomatisSekolah/physical_v1.2.5/01_panel_utama_v1.2.5.png) (`925×475 px` @ `125%` DPI): tulisan `KRONABEL` terpusat sejajar jam `21:51:29`, `0` overlap kotak jam vs tombol kontrol, `clock_custom.png` & `main_custom.png` (`85%`) proporsional, 19 tombol bel manual rapi, jadwal kanan terbaca, dan label `Berikutnya (Kamis): 06:30 [BEL L] (08:38:30)` menampilkan kode lagu nyata (tanpa `[-]`). *(Uji tambahan pada monitor laptop rendah seperti `1366×768@125%` / `1280×720@150%` dilakukan bila perangkat tersedia.)* |
| **PT-05** | **Tampilan Panel Pengelola (`AdminWindow`)** | **`NOT TESTED`** | Jendela `Pengelola Bel Sekolah Otomatis` sedang tidak terbuka dan memerlukan login password admin oleh Project Owner sebelum screenshot `02_pengelola_pengaturan_v1.2.5.png` dapat diambil. |
| **PT-06** | **Windows Installed Apps (Read-Only)** | **`PASS`** | Dibuktikan langsung melalui pemeriksaan *read-only* Windows Uninstall Registry (`HKCU`): tepat **1 entri** terdaftar:<br>• Key: `{C47F892A-3D5E-4B91-81FE-B9E4F5712A80}_is1`<br>• `DisplayName`: **`Kronabel version 1.2.5`**<br>• `DisplayVersion`: **`1.2.5`**<br>• `Publisher`: `Pengembang Kronabel`<br>• `InstallLocation`: `C:\Users\Eko\AppData\Local\Programs\Kronabel\`<br>• `UninstallString`: `"C:\Users\Eko\AppData\Local\Programs\Kronabel\unins000.exe"`<br>*(Tidak ada entri ganda `Bel Otomatis Sekolah`.)* |
| **PT-07** | **Upgrade `v1.2.3 → v1.2.5` (VM/PC Terpisah)** | **`BLOCKED`** | Ditahan sesuai instruksi (#7) sampai PC/VM pengujian terpisah tersedia. |
| **PT-08** | **Clean Install & Uninstall (VM/PC Terpisah)** | **`BLOCKED`** | Ditahan sesuai instruksi (#7) sampai PC/VM pengujian terpisah tersedia. |
| **PT-09** | **Distribusi Portable** | **`CANCELLED — PRODUCT OWNER DECISION`** | Paket distribusi Portable v1.2.5 dihapus atas keputusan Project Owner; installer Windows `.exe` (`KRONABEL_Setup_v1.2.5.exe`) menjadi satu-satunya paket distribusi resmi. |

---

## 2. Langkah Berikutnya untuk Project Owner (Dilakukan Berurutan)

Karena jendela **KRONABEL v1.2.5** (`PID 19668`) sudah aktif di layar Anda, silakan lakukan pengujian berikut satu per satu lalu konfirmasikan hasilnya:

1. **Uji `PT-01` — Speaker Internal**:
   - Pastikan **kabel jack 3,5 mm tidak terpasang**.
   - Klik tombol **`TES 1`** (atau **`BEL A`**) di Panel Utama, dengarkan suara dari speaker internal PC/laptop, lalu klik **`Stop`**.
   - *Laporkan*: Apakah suara terdengar dari speaker internal dan berhenti langsung saat klik **`Stop`**?
2. **Uji `PT-02` — Audio Jack 3,5 mm Eksternal**:
   - **Tanpa menutup KRONABEL**, colokkan kabel jack 3,5 mm speaker eksternal.
   - Tunggu 1–2 detik, lalu klik **`BEL A`** di Panel Utama (atau masuk `Setting` → `Pengaturan & Backup` → klik **`Tes Suara`**).
   - *Laporkan*: Apakah suara otomatis keluar melalui speaker eksternal tanpa restart aplikasi?
3. **Uji `PT-03` — Cabut-Pasang Jack Saat Audio Berjalan**:
   - Klik bel dengan audio berdurasi panjang (misal **`BEL M`** / lagu MP3 >15 detik).
   - Saat suara sedang berbunyi (detik ke-3), **cabut** kabel jack 3,5 mm, amati 2 detik, lalu **pasang kembali** jack 3,5 mm dan klik **`Stop`** jika masih berbunyi.
   - *Laporkan*: Apakah aplikasi tetap stabil (tidak crash, tidak suara ganda, **`Stop`** tetap bekerja) dan bagaimana perpindahan suaranya?
4. **Uji `PT-05` — Tampilan Panel Pengelola**:
   - Klik **`Setting`**, login menggunakan password administrator baru Anda, buka tab **`Riwayat Bel`** (matikan centang `Tanggal:` untuk melihat 53 riwayat) lalu tab **`Pengaturan & Backup`**, serta coba tombol **`□`** (Maximize/Restore).
   - Anda dapat mengirim konfirmasi bahwa tab Pengelola sudah dibuka agar saya bantu mengambil screenshot aktualnya ke `physical_v1.2.5\02_pengelola_pengaturan_v1.2.5.png` (atau simpan screenshotnya langsung di folder tersebut).

---

**Status Saat Ini:** **STAGE A SEDANG BERJALAN (`2 PASS`: `PT-04`, `PT-06`; `4 NOT TESTED`: `PT-01`, `PT-02`, `PT-03`, `PT-05`; `2 BLOCKED`: `PT-07`–`PT-08`; `1 CANCELLED`: `PT-09`)** — Berhenti menunggu konfirmasi tindakan fisik dari Project Owner.
