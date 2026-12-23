# KRONABEL — LAPORAN PENGHAPUSAN DISTRIBUSI PORTABLE v1.2.5

**Tanggal Pelaksanaan:** 23 Desember 2026  
**Keputusan Project Owner:** Menghentikan distribusi paket **Portable ZIP** untuk KRONABEL v1.2.5 dan menetapkan **Windows Setup Installer (`.exe`)** sebagai satu-satunya paket distribusi resmi.  
**Kepatuhan Batasan:** Source code & fitur aplikasi **tidak dihapus**, `KRONABEL_Setup_v1.2.5.exe` **tidak diubah**, rilis `v1.2.4` beserta asetnya **tetap utuh**, database & konfigurasi pengguna **tidak disentuh**, v1.2.5 **tidak dipublikasikan**, dan **tidak ada build baru**.

---

## 1. Berkas Lokal yang Dihapus & Verifikasi Penghapusan

| Item | Nilai Terverifikasi |
|---|---|
| **Nama Berkas** | `KRONABEL_Portable_v1.2.5.zip` |
| **Lokasi Sebelumnya** | `D:\BelOtomatisSekolah\release\KRONABEL_Portable_v1.2.5.zip` |
| **Ukuran Sebelum Dihapus** | `83.709.385` bytes (`79,83 MB`) |
| **SHA-256 Sebelum Dihapus** | `DD82C33494E288EBAF3AB50CF264C119D3A0F6A560F5F9FC481CAF15515E6979` |
| **Status Penghapusan** | **DIHAPUS (`Remove-Item`)** |
| **Verifikasi Keberadaan (`Test-Path`)** | `False` (`PORTABLE_V125_EXISTS=False`) |

---

## 2. Pemeriksaan Repositori & Rilis GitHub (`EkoSartika/kronabel`)

- **Pemeriksaan Tag Remote (`git ls-remote --tags origin`)**: Hanya ditemukan `refs/tags/v1.2.2` dan `refs/tags/v1.2.4`. Tidak ada tag `v1.2.5`.
- **Pemeriksaan GitHub Releases API (`https://api.github.com/repos/EkoSartika/kronabel/releases`)**: Hanya terdapat rilis **`v1.2.4`** dan **`v1.2.2`** dengan aset:
  - `KRONABEL_Portable_v1.2.4.zip`
  - `KRONABEL_Setup_v1.2.4.exe`
  - `BelOtomatisSekolah_Portable_v1.2.2.zip`
  - `BelOtomatisSekolah_Setup_v1.2.2.exe`
- **Kesimpulan GitHub:** `KRONABEL_Portable_v1.2.5.zip` **tidak pernah diunggah ke GitHub**. Tidak ada aset GitHub yang perlu dihapus, dan seluruh aset rilis `v1.2.4` tetap utuh.

---

## 3. Pembaruan Dokumentasi Distribusi, Checklist Pengujian, & Laporan Kelayakan Rilis

Kriteria distribusi v1.2.5 telah disesuaikan sehingga **`KRONABEL_Setup_v1.2.5.exe`** menjadi **satu-satunya paket distribusi resmi**, referensi aktif paket Portable v1.2.5 dihapus dari dokumen distribusi/uji, dan item **`PT-09`** (`P-01`–`P-03`) ditandai **`CANCELLED — PRODUCT OWNER DECISION`** (bukan `FAIL`):

| Berkas yang Diperbarui | Perubahan yang Dilakukan |
|---|---|
| [RELEASE_INFO.txt](file:///D:/BelOtomatisSekolah/release/RELEASE_INFO.txt) | Menghapus bagian `3. Paket Portable (.zip)` dan menandai `KRONABEL_Setup_v1.2.5.exe` sebagai `[SATU-SATUNYA PAKET DISTRIBUSI RESMI]` |
| [RELEASE_INFO_v1.2.5.txt](file:///D:/BelOtomatisSekolah/release/RELEASE_INFO_v1.2.5.txt) | Sinkron dengan `RELEASE_INFO.txt`: hanya mencantumkan executable build dan `KRONABEL_Setup_v1.2.5.exe` sebagai satu-satunya paket distribusi resmi |
| [physical_v1.2.5/README.txt](file:///D:/BelOtomatisSekolah/physical_v1.2.5/README.txt) | Menghapus saran tangkapan layar nomor `8. 08_portable_zip_launch.png` |
| [KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHYSICAL_TESTING_CHECKLIST_v1.2.5.md) | Menghapus paket Portable v1.2.5 dari artefak resmi & perintah checksum, membatalkan prosedur `P-01`–`P-03` dengan status `PT-09: CANCELLED — PRODUCT OWNER DECISION`, dan menyesuaikan total item wajib dari `36` menjadi **`33`** |
| [KRONABEL_PHASE4_STAGE4_PHYSICAL_PREPARATION.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHASE4_STAGE4_PHYSICAL_PREPARATION.md) | Menghapus baris artefak Portable ZIP v1.2.5, menandai `PT-09` sebagai **`CANCELLED — PRODUCT OWNER DECISION`**, dan menetapkan `KRONABEL_Setup_v1.2.5.exe` sebagai satu-satunya paket distribusi resmi (checklist wajib: `PT-01`–`PT-08`) |
| [KRONABEL_PHASE4_STAGE4_PHYSICAL_RESULTS.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHASE4_STAGE4_PHYSICAL_RESULTS.md) | Mengubah status `PT-09` dari `BLOCKED` menjadi **`CANCELLED — PRODUCT OWNER DECISION`** dan memperbarui ringkasan status Stage A/B |
| [KRONABEL_PHASE4_FINAL_TEST_REPORT.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHASE4_FINAL_TEST_REPORT.md) | Menghapus baris artefak & instruksi uji Portable ZIP v1.2.5, menandai `Distribusi Portable (PT-09)` sebagai **`CANCELLED — PRODUCT OWNER DECISION`** (bukan `FAIL`), dan menetapkan installer `.exe` sebagai satu-satunya distribusi resmi |
| [KRONABEL_PHASE4_INTERIM_TEST_EVALUATION.md](file:///D:/BelOtomatisSekolah/KRONABEL_PHASE4_INTERIM_TEST_EVALUATION.md) | Menyesuaikan total item fisik wajib menjadi **`33`** (`PT-09` / `P-01`–`P-03` berstatus **`CANCELLED — PRODUCT OWNER DECISION`**) dan memperbarui kriteria paket distribusi resmi |

*(Catatan: Arsip cadangan historis pra-Phase 3 di folder `backups_source/` maupun laporan arsip fase terdahulu tidak diubah sebagai rekaman historis, serta berkas rilis `v1.2.0`–`v1.2.4` di folder `release/` tetap dipertahankan utuh.)*

---

## 4. Aset yang Dipertahankan & Verifikasi Checksum SHA-256

Seluruh aset kandidat `.exe` v1.2.5 dan baseline `v1.2.4` terverifikasi utuh pasca penghapusan:

| Aset Dipertahankan | Lokasi | Ukuran (Bytes) | SHA-256 Terverifikasi |
|---|---|---|---|
| **Setup Installer v1.2.5 *(Satu-satunya distribusi resmi)*** | [KRONABEL_Setup_v1.2.5.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.5.exe) | `47.882.680` | `D4AE12CB08FECCA413A72E80AF73A369CBA487579BC1C05823F02C8937BCC7CC` |
| **Executable Build v1.2.5** | [KRONABEL.exe](file:///D:/BelOtomatisSekolah/dist/KRONABEL/KRONABEL.exe) | — | `AA4121C09735E037152121D26FCA7DE03A5E740B6032BF70EBC1283E882B3757` |
| **Setup Installer v1.2.4 *(Baseline rilis aktif GitHub)*** | [KRONABEL_Setup_v1.2.4.exe](file:///D:/BelOtomatisSekolah/release/KRONABEL_Setup_v1.2.4.exe) | `47.852.146` | `D0357D41E21BA1D8B862BCE1E539962D051274ECDE6B5535FD5E436021F163AB` |
| **Portable ZIP v1.2.4 *(Baseline rilis aktif GitHub)*** | [KRONABEL_Portable_v1.2.4.zip](file:///D:/BelOtomatisSekolah/release/KRONABEL_Portable_v1.2.4.zip) | `83.677.286` | `82A82B4C6DBD282D382319E973DE5C9BD0461A6D8AB7C4ABA1EAEA7FBA6B7761` |

---

**Status Akhir:** Penghapusan paket distribusi Portable v1.2.5 selesai dan terverifikasi. Publikasi v1.2.5 tetap ditahan hingga pengujian fisik wajib (`PT-01`–`PT-08`) untuk installer `.exe` selesai dan disetujui Project Owner.
