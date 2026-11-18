# Laporan Kesiapan Eksperimen Machine Learning Sushi AI (Tahap 3)

**Tanggal**: 16 November 2026  
**Status**: Persiapan Selesai — **Menunggu Persetujuan Pelatihan (`APPROVE TRAINING`)**  
**Root Proyek**: `/data/workspace/sushi_dataset` (Workspace: `/run/media/salahudin/New Volume1/github/analisi_for_research_2`)  
**Penulis**: Rinna-chan & Tim Riset AI  

---

## 1. Ringkasan Eksekutif

Tahap 3 (Persiapan Training) untuk proyek **Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi dan Regresi Porsi** telah diselesaikan secara penuh tanpa melakukan pelatihan prematur, tanpa menginstal dependensi eksternal secara liar, dan tanpa memanipulasi pembagian data (*zero data tampering*).

Seluruh infrastruktur eksperimen, skrip eksekusi modular, skema database nutrisi USDA, formulasi matematis estimasi volume dan kalori, serta protokol akuisisi data bobot aktual telah siap digunakan dan lolos uji validasi kering (*dry-run passed*).

---

## 2. Audit Dataset dan Status Jalur Konfigurasi

Berdasarkan verifikasi struktur file dan metadata Tahap 2, status kesiapan dataset adalah sebagai berikut:

| Nama Dataset | Level Semantik | Jumlah Kelas | Train Images | Valid Images | Test Images | Total Pasangan | Status Validasi |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **`private11`** | Hidangan Lengkap (*Dish/Recipe*) | 11 | 731 | 144 | 137 | **1.012** | **SIAP (Dataset Utama)** |
| **`public10`** | Komponen Bahan (*Topping/Ingredient*) | 10 | 1.636 | 433 | 347 | **2.416** | **SIAP (Transfer & Validator)** |
| **`combined21`** | Campuran Heterogen | 21 | 2.367 | 577 | 484 | **3.428** | **DISIMPAN (Pembanding Saja)** |

### Konfirmasi Jalur File:
- `extracted/sushi_dua_tahap/private11/data.yaml` $\to$ **VALID & TERVERIFIKASI**
- `extracted/sushi_dua_tahap/public10/data.yaml` $\to$ **VALID & TERVERIFIKASI**
- `extracted/combined21/data.yaml` $\to$ **VALID & TERVERIFIKASI**
- Seluruh 3.428 file citra dan anotasi memiliki koordinat $x, y, w, h \in [0.0, 1.0]$ yang valid tanpa *orphan images*.

---

## 3. Audit Spesifikasi Hardware dan Profil Komputasi

Pemeriksaan aktual terhadap lingkungan sistem host menghasilkan spesifikasi teknis berikut:

| Komponen Hardware | Spesifikasi Riil Terdeteksi | Dampak pada Desain Pelatihan |
|---|---|---|
| **GPU** | **NVIDIA GeForce RTX 3080 Laptop GPU** (8.192 MiB / 8 GB GDDR6) | Cukup untuk pelatihan YOLOv8n/s pada resolusi 640px dengan batch size 16. Memerlukan Automatic Mixed Precision (`fp16`/AMP). |
| **Driver & CUDA** | Driver 580.178.04, CUDA 13.0 | Kompatibel penuh dengan PyTorch modern dan akselerasi TensorRT/CUDA. |
| **CPU** | **AMD Ryzen 7 5800H** (8 Cores / 16 Threads @ 3.20 GHz - 4.40 GHz) | Kemampuan dataloading tinggi; disarankan 4 worker threads per dataloader untuk menghindari overhead CPU. |
| **RAM Sistem** | **14 GiB Total** (~2.1 GiB Available, Swap 30 GiB dengan 10 GiB terpakai) | **Titik Kritis**: RAM fisik relatif ketat. Dilarang mengaktifkan `cache: true` pada dataloader YOLO agar tidak memicu OOM (*Out-of-Memory*) pada swap. |
| **Penyimpanan** | **NVMe SSD**: Partisi kerja memiliki **55 GB Free Space** | Sangat memadai untuk menyimpan *checkpoint weights* (estimasi ~15 MB per checkpoint) dan log eksperimen TensorBoard. |

### Rekomendasi Parameter Komputasi:
- `device: "0"` (Akselerasi GPU CUDA)
- `batch_size: 16`
- `imgsz: 640`
- `workers: 4`
- `amp: true` (Automatic Mixed Precision / fp16)
- `cache: false` (Mencegah lonjakan RAM ke swap disk)

---

## 4. Desain dan Spesifikasi Empat Eksperimen (E1–E4)

```
[E1: Baseline] ---------> Pretrained YOLOv8 -> Private11 (Evaluasi performa mAP dasar hidangan)
[E2: Transfer] ---------> Pretrained YOLOv8 -> Public10 (Stage 1) -> Private11 (Stage 2 Fine-tuning)
[E3: Standalone] -------> Pretrained YOLOv8 -> Public10 (Evaluasi detektor topping/bahan murni)
[E4: Dual Integration] -> Private11 Detector + Public10 Detector + Spatial IoU Fusion + USDA Nutrition Engine
```

### 4.1. Eksperimen E1: Pretrained YOLO $\to$ Private11
- **File Skrip**: `train_e1_private11.py`
- **Tujuan**: Membangun *baseline* performa deteksi hidangan sushi 11 kelas tanpa bantuan dataset eksternal.
- **Konfigurasi**: 60 Epochs, Optimizer AdamW, LR 0.001, Batch 16, Loss Gain (box=7.5, cls=0.5, dfl=1.5).
- **Target Luaran**: Bobot `runs/sushi/E1_baseline_private11/weights/best.pt`, kurva mAP50 dan mAP50-95.

### 4.2. Eksperimen E2: Pretrained YOLO $\to$ Public10 $\to$ Private11
- **File Skrip**: `train_e2_transfer.py`
- **Tujuan**: Menguji hipotesis transfer learning: Apakah pra-pelatihan representasi visual bahan seafood pada Public10 meningkatkan konvergensi dan generalisasi pada hidangan Private11?
- **Tahap 1**: 50 Epochs pada Public10 $\to$ mengekstrak *feature extractor* visual bahan.
- **Tahap 2**: 60 Epochs fine-tuning pada Private11 dengan 10 layer backbone dibekukan (*frozen*) pada 10 epoch awal, $\text{LR}_0 = 0.0005$.
- **Target Luaran**: Bobot `runs/sushi/E2_stage2_private11/weights/best.pt`.

### 4.3. Eksperimen E3: Pretrained YOLO $\to$ Public10
- **File Skrip**: `train_e3_public10.py`
- **Tujuan**: Melatih model khusus pendeteksi 10 kelas topping dan bahan laut secara mandiri sebagai komponen validator independen dalam pipeline Opsi C.
- **Konfigurasi**: 60 Epochs, AdamW, Batch 16, Image Size 640.
- **Target Luaran**: Bobot `runs/sushi/E3_standalone_public10/weights/best.pt`.

### 4.4. Eksperimen E4: Integrasi Dua Model & Validasi Tambahan
- **File Skrip**: `evaluate_detection.py`
- **Tujuan**: Menggabungkan output prediksi model hidangan (E1/E2) dan model topping (E3) menggunakan logika asosiasi spasial (*Spatial Containment IoU* $\ge 0.65$).
- **Fungsi Tambahan**:
  - Validasi silang: Memastikan hidangan `private_aburi_salmon_nigiri` diverifikasi oleh keberadaan komponen `public_salmon`.
  - Inferensi regresi porsi (gram) dan kalkulasi kalori otomatis via `nutrition_dataset_schema.csv`.

---

## 5. Analisis Ancaman Validitas Ilmiah dan Kebocoran Data

### 5.1. Temporal Leakage pada Dataset Privat
1. **Bukti Sumber Data**: Dataset privat terdiri atas 1.012 citra yang diekstrak dari **satu rekaman video continuous** (`WIN_20260701_13_58_36_Pro`).
2. **Kondisi Visual Statis**: Pencahayaan ruangan, sudut datang sinar, warna piring saji, dan latar belakang meja tidak bervariasi secara independen antarsplit.
3. **Pemisahan Frame Berkelompok**: Meskipun varian augmentasi roboflow (`.rf.`) telah dipisahkan per blok nomor frame, rentang nomor frame pada split train (frame 24–490), validation (0–395), dan test (344–435) saling bersilangan (*interleaved*).
4. **Implikasi Pengujian**:
   - Nilai mAP pada Test Set internal (137 citra privat) **bukan representasi akurasi dunia nyata**, melainkan batas atas performa dalam kondisi visual terkontrol (*in-domain controlled benchmark*).
   - Metrik ini sah digunakan untuk membandingkan E1 vs E2 secara relatif (*head-to-head comparison*), namun tidak boleh diklaim sebagai kemampuan generalisasi ke restoran sushi lain tanpa uji independen.

### 5.2. Ketiadaan Ground Truth Bobot dan Kalori Aktual
- Dataset saat ini murni berisikan anotasi lokalisasi objek 2D.
- Estimasi gramasi dan kalori yang dihasilkan skrip saat ini menggunakan **formulasi proksi geometri dan rata-rata nutrisi USDA**, belum didukung oleh penimbangan fisik empiris.
- Rencana pengadaan ground truth telah disusun secara rinci pada dokumen [06_ground_truth_weight_calorie_acquisition_plan.md](06_ground_truth_weight_calorie_acquisition_plan.md).

---

## 6. Daftar Artefak yang Telah Disiapkan

1. [01_system_architecture_option_c.md](01_system_architecture_option_c.md): Desain sistem hierarkis, diagram alur Mermaid, dan formulasi matematis estimasi volume dan kalori.
2. [02_experiment_readiness_plan.md](02_experiment_readiness_plan.md): Dokumen audit kesiapan hardware, mitigasi kebocoran data, dan parameter teknis.
3. `experiment_config.yaml`: File konfigurasi terpusat mencakup hardware, direktori, hyperparameter E1–E4, dan parameter porsi.
4. `config_utils.py`: Modul pembaca YAML tahan banting dengan fallback pure-Python parser tanpa ketergantungan paket eksternal.
5. `train_e1_private11.py`: Skrip training mandiri E1 (Baseline Private11).
6. `train_e2_transfer.py`: Skrip training transfer learning dua tahap E2 (Public10 $\to$ Private11).
7. `train_e3_public10.py`: Skrip training mandiri E3 (Public10 Topping).
8. `evaluate_detection.py`: Skrip evaluasi komparatif, asosiasi spasial IoU, dan estimasi nutrisi terintegrasi.
9. `nutrition_dataset_schema.csv`: Skema database nutrisi 21 kelas lengkap dengan referensi USDA FoodData Central ID, bobot baku, rasio nasi-topping, dan densitas.
10. [06_ground_truth_weight_calorie_acquisition_plan.md](06_ground_truth_weight_calorie_acquisition_plan.md): SOP penimbangan analitik terurai (*deconstructive weighing*) dan protokol pemotretan multimodal multi-sudut.

---

## 7. Checklist Kesiapan Pelatihan (Training Readiness Checklist)

| No | Item Pemeriksaan | Status | Keterangan |
|:---:|---|:---:|---|
| 1 | Integritas File Dataset (`private11`, `public10`) | **READY** | Jalur YAML valid, 0 pasangan hilang. |
| 2 | Alokasi Hardware & Akselerasi GPU | **READY** | RTX 3080 terdeteksi, CUDA 13.0, batch size 16 disiapkan. |
| 3 | Konfigurasi Hyperparameter Terpusat | **READY** | `experiment_config.yaml` terstruktur dan divalidasi. |
| 4 | Skrip Pelatihan E1, E2, E3, E4 | **READY** | Lolos uji `--dry-run` tanpa error sintaksis. |
| 5 | Skema Nutrisi & Integrasi USDA | **READY** | 21 kelas terpetakan dengan USDA FDC ID dan rasio komponen. |
| 6 | Mitigasi Temporal Leakage & Validitas Data | **READY** | Batasan pengujian didokumentasikan secara ilmiah. |
| 7 | SOP Pengumpulan Data Berat Aktual | **READY** | Protokol akuisisi 3 sudut dan penimbangan disahkan. |
| 8 | **Izin Eksekusi Training ML** | **PENDING** | **MENUNGGU APPROVAL RESMI DARI USER (`APPROVE TRAINING`).** |

---

> [!IMPORTANT]
> **STATUS EKSEKUSI: BERHENTI (STOP).**  
> Seluruh persiapan teknis telah selesai 100%. Tidak ada pelatihan model yang dijalankan, tidak ada dependensi yang diinstal secara prematur, dan tidak ada hasil eksperimen fiktif yang dibuat.  
> Menunggu persetujuan eksplisit dari sensei: **`APPROVE TRAINING`** sebelum memulai eksekusi pelatihan model machine learning.

