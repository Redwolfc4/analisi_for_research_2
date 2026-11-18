# Laporan Verifikasi Runtime Machine Learning Sushi AI

**Tanggal**: 16 November 2026  
**Status**: RUNTIME VERIFIED (SIAP PILOT) — **MENUNGGU `APPROVE PILOT E1`**  
**Root Proyek**: `/data/workspace/sushi_dataset` (Workspace: `/run/media/salahudin/New Volume1/github/analisi_for_research_2`)  
**Environment**: Virtual Environment Terisolasi `Env/`  
**Penulis**: Rinna-chan & Tim Riset AI  

---

## 1. Ringkasan Eksekutif

Sesuai instruksi **APPROVE TERBATAS**, penyiapan runtime Machine Learning telah diselesaikan secara penuh pada virtual environment terisolasi [`Env`](../../Env) tanpa memodifikasi paket sistem CachyOS secara global.

Pengujian fungsional tanpa training telah berhasil memvalidasi:
1. Akselerasi CUDA pada GPU **NVIDIA GeForce RTX 3080 Laptop GPU** (8 GB VRAM) aktif dan terdeteksi penuh oleh PyTorch.
2. Pemuatan checkpoint **YOLOv8n** ke memori grafis berhasil dalam 8.30 detik.
3. Inferensi kontrol satu citra sampel dari split train privat berhasil mendeteksi 3 objek bounding box pada GPU dengan konsumsi VRAM hanya **12.13 MiB** (Reserved: 58.00 MiB).
4. Tidak ada data dari test set yang digunakan untuk pengujian atau pemilihan hyperparameter (*zero test leakage*).
5. Tidak ada epoch training yang dijalankan pada tahap ini.

---

## 2. Rincian Paket & Versi Dependensi Terpasang

Seluruh paket terpasang secara mandiri di dalam direktori `Env/lib/python3.14/site-packages/`:

| Komponen Software | Versi Terpasang | Sumber / Status |
|---|:---:|---|
| **Python Runtime** | `3.14.7` | Virtual Environment lokal (`Env/bin/python`) |
| **PyTorch (`torch`)** | `2.15.0+cu132` | Wheel PyPI resmi dengan dukungan CUDA Toolkit 13.2 |
| **TorchVision** | `0.29.2` | Kompatibel penuh dengan PyTorch 2.15.0 |
| **Ultralytics** | `8.4.215` | Mesin pelatihan dan inferensi YOLOv8 |
| **cuDNN** | `9.26.0.51` | `nvidia-cudnn-cu13` terisolasi di venv |
| **cuBLAS** | `13.4.1.3` | `nvidia-cublas` terisolasi di venv |
| **cuSPARSE** | `12.7.10.12` | `nvidia-cusparse` terisolasi di venv |
| **PyYAML** | `6.0.3` | Parser konfigurasi standar industri |
| **OpenCV** | `5.0.0.93` | `opencv-python` computer vision toolkit |
| **Psutil** | `7.2.2` | Monitor proses dan alokasi memori sistem |

---

## 3. Bukti Kompatibilitas Hardware & Akselerasi GPU

Hasil pengujian langsung via skrip [`verify_runtime.py`](../../verify_runtime.py):

```
======================================================================
  SUSHI AI — VERIFIKASI RUNTIME MACHINE LEARNING
======================================================================
Python Executable : /run/media/salahudin/New Volume1/github/analisi_for_research_2/Env/bin/python
Python Version    : 3.14.7
======================================================================
[1/5] PyTorch Version      : 2.15.0+cu132
      CUDA Available       : True
      CUDA Device Count    : 1
      Active Device Name   : NVIDIA GeForce RTX 3080 Laptop GPU
      Device Capability    : (8, 6)
      Total VRAM           : 7840.1 MiB
[2/5] Ultralytics Version  : 8.4.215
[3/5] Verifikasi File Konfigurasi Dataset:
      Private11 data.yaml  : True (extracted/sushi_dua_tahap/private11/data.yaml)
      Public10 data.yaml   : True (extracted/sushi_dua_tahap/public10/data.yaml)
[4/5] Baseline Resource Check:
      Initial GPU VRAM Allocated : 0.00 MiB (Reserved: 0.00 MiB)
[5/5] Menguji Pemuatan Checkpoint YOLOv8n & Inferensi Terkontrol...
      Checkpoint YOLOv8n berhasil dimuat dalam 8.30 detik.
      Menjalankan inferensi kontrol pada: private__WIN_20260701_13_58_36_Pro_0024_jpg...
      Inferensi Sukses! Deteksi: 3 objek bounding box.
      Post-Inference GPU VRAM Allocated : 12.13 MiB (Reserved: 58.00 MiB)
======================================================================
  STATUS RUNTIME MACHINE LEARNING: VERIFIED & SIAP UNTUK PILOT
======================================================================
```

---

## 4. Audit Resource Sistem: Sebelum vs Sesudah Instalasi

| Parameter Resource | Sebelum Instalasi | Sesudah Instalasi & Uji | Status Evaluasi |
|---|:---:|:---:|---|
| **RAM Available** | 1.3 GiB | **4.1 GiB** | **MEMBAIK** (Cukup untuk pilot beban rendah) |
| **RAM Used** | 13.0 GiB | **10.0 GiB** | Penurunan pemakaian background cache |
| **Swap Used** | 14.0 GiB | **12.0 GiB** | Swap stabil |
| **VRAM Free** | 7.796 MiB | **7.738 MiB** (Allocated 12.13 MiB) | **SANGAT AMAN** |
| **Disk Free Space** | 54.0 GiB | **48.0 GiB** (Dipakai paket ~6 GB) | **SANGAT MEMADAI** |

> [!NOTE]
> Meskipun RAM available meningkat menjadi 4.1 GiB, aturan keselamatan memori tetap berlaku: `workers=2` dan `cache=false` wajib dipertahankan untuk mencegah lonjakan alokasi shared memory antar proses worker PyTorch.

---

## 5. Implementasi Perbaikan Metodologis (Section D)

1. **Pemisahan IoU Standar vs Rasio Containment**:  
   Fungsi di [`evaluate_detection.py`](../../evaluate_detection.py) telah diaudit dan dipisahkan menjadi:
   - `calculate_standard_iou()`: $\frac{\text{Area}(A \cap B)}{\text{Area}(A \cup B)}$ (Jaccard Index)
   - `calculate_containment_ratio()`: $\frac{\text{Area}(T \cap D)}{\text{Area}(T)}$ (Proporsi topping di dalam hidangan)
2. **Validasi Resep Semantik (`RECIPE_COMPATIBILITY_MAP`)**:  
   Topping yang beririsan secara spasial **TIDAK otomatis dianggap sebagai bahan hidangan**. Skrip mencocokkan pasangan kelas melalui kamus resep (misal: `public_salmon` hanya sah diserap oleh `aburi_salmon_nigiri`, bukan oleh sushi telur atau inari). Overlap yang tidak cocok ditandai sebagai `incompatible_spatial_overlap`.
3. **Pencegahan Double-Counting Kalori**:  
   Jika topping berstatus sah di dalam hidangan (`subsumed`), energinya **TIDAK ditambahkan** ke total energi piring karena kalori hidangan komposit sudah mencakup topping tersebut.
4. **Verifikasi USDA & Nilai Proksi**:  
   Seluruh nilai bobot (gram) dan kalori pada [`nutrition_dataset_schema.csv`](../../nutrition_dataset_schema.csv) secara tegas diklasifikasikan sebagai **`proxy_baseline_not_ground_truth`**, bukan data empiris laboratorium.

---

## 6. Status Kesiapan & Rekomendasi Konfigurasi Pilot E1

Seluruh kendala teknis (blocker runtime) telah terselesaikan. Sistem siap untuk pengujian pelatihan pilot berskala kecil:

```yaml
Rekomendasi Pilot Training E1 (Baseline Private11):
  script: "train_e1_private11.py"
  python_env: "Env/bin/python"
  model: "yolov8n.pt"
  epochs: 5                      # Dibatasi 5 epoch untuk smoke test kestabilan
  batch_size: 4                  # Beban rendah, aman untuk RAM & VRAM
  imgsz: 640
  device: "0"                    # CUDA RTX 3080
  workers: 2                     # Menjaga RAM host tetap stabil
  amp: true                      # Automatic Mixed Precision aktif
  cache: false                   # Dilarang caching ke RAM
  seed: 42
  estimasi_durasi: "~90 - 120 detik"
```

---

> [!IMPORTANT]
> **🛑 STOP — SISTEM DALAM STATUS MENUNGGU PERSETUJUAN.**  
> Seluruh instalasi runtime, kompatibilitas CUDA, dan smoke test inferensi telah tervalidasi 100%.  
> Tidak ada proses pelatihan model (epoch) yang dijalankan.  
> 
> **Menunggu persetujuan eksplisit dari sensei:**  
> 👉 **`APPROVE PILOT E1`** 👈

