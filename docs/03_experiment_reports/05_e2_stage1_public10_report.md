# LAPORAN EKSEKUSI TRAINING E2 STAGE 1 — SUSHI AI OPSI C
**Pre-training Model YOLOv8n pada Dataset Public10 (10 Kelas Bahan & Topping Seafood)**

Tanggal: 16 November 2026  
Status: **SELESAI PENUH (SUCCESS)**  
Arsitektur Pipeline: Opsi C — Tahap 1 Pre-training Fitur Bahan  
Tujuan: Membangun representasi visual fitur tingkat rendah dan menengah (*low & mid-level features*) pada 10 bahan baku sushi sebelum ditransfer ke 11 kelas hidangan Private11 pada Stage 2.

---

## 1. Ringkasan Eksekutif & Temuan Kunci

1. **Pelatihan 60 Epoch Tuntas Penuh:**
   - Pelatihan YOLOv8n dari bobot dasar `yolov8n.pt` (COCO pretrained) pada split `train` Public10 (1.636 citra, 3.221 bounding box) diselesaikan tanpa interupsi atau CUDA OOM.
   - Durasi total pelatihan: **11 menit 28 detik** (~688 detik), dengan kecepatan rata-rata $\sim 23.2\text{ it/s}$ ($\sim 10.6$ detik per epoch).
2. **Performa Validasi Luar Biasa (Best Checkpoint):**
   - Checkpoint terbaik (`best.pt`) diraih pada **Epoch 56** (berdasarkan metrik fitness default YOLO: $0.1 \times \text{mAP50} + 0.9 \times \text{mAP50-95}$).
   - **Validation Precision:** **95.92% (0.9592)**
   - **Validation Recall:** **95.52% (0.9552)**
   - **Validation mAP50:** **97.26% (0.9726)**
   - **Validation mAP50-95:** **85.39% (0.8539)**
   - Model menunjukkan konvergensi fitur yang sangat kuat dan presisi lokalisasi tinggi pada seluruh 10 kelas bahan baku laut.
3. **Audit Kebocoran Data (Data Leakage Audit):**
   - Public10 terbukti bebas dari kebocoran data augmentasi lintas split: Overlap Train $\cap$ Valid = **0**, Train $\cap$ Test = **0**, Valid $\cap$ Test = **0**.
4. **Kesiapan Transfer Learning ke Stage 2:**
   - Bobot representasi visual pada backbone dan neck telah matang untuk ditransfer ke Private11 guna mengatasi keterbatasan *cold-start* Baseline E1.

---

## 2. Snapshot Konfigurasi Pelatihan Aktual

### 2.1 Spesifikasi Runtime & Hardware
- **Operating System:** Linux 6.18.2-zen2-1-zen (x86_64)
- **Virtual Environment:** `/run/media/salahudin/New Volume1/github/analisi_for_research_2/Env`
- **Python Version:** 3.14.7
- **PyTorch Version:** 2.15.0+cu132 (CUDA 13.2 capability)
- **Ultralytics Version:** 8.4.215
- **GPU Hardware:** NVIDIA GeForce RTX 3080 Laptop GPU (8.192 MiB VRAM)
- **Peak CUDA Allocated:** $\sim 1.40\text{ GiB}$ (sangat aman, sisa VRAM bebas $\sim 6.7\text{ GiB}$)
- **Batch Size & Workers:** Batch 8, Workers 2, AMP aktif, Cache nonaktif.

### 2.2 Hyperparameter Training
```yaml
experiment: E2_stage1_public10
model_type: yolov8n.pt (COCO Pretrained, fresh init)
dataset_yaml: extracted/sushi_dua_tahap/public10/data.yaml
epochs: 60
batch_size: 8
imgsz: 640
workers: 2
amp: true
cache: false
seed: 42
patience: 15
optimizer: AdamW
lr0: 0.001
lrf: 0.01
momentum: 0.937
weight_decay: 0.0005
close_mosaic: 10 # Dinonaktifkan pada epoch 51-60
project: runs/sushi
name: E2_stage1_public10
```

---

## 3. Hasil Validasi per Kelas (Epoch 56 — Best Checkpoint)

Evaluasi resmi dihitung pada split `valid` Public10 (433 citra, 792 bounding box):

| No | Kelas Bahan / Topping | Jumlah Box | Precision | Recall | mAP50 | mAP50-95 | Karakteristik Fitur |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `arctic_surf_clam` | 113 | 0.9790 | 0.9650 | 0.9930 | 0.8370 | Sangat tinggi, bentuk kerang stabil |
| 2 | `capelin_roe` | 105 | 0.9190 | 0.9730 | 0.9510 | 0.8790 | Tekstur butiran telur ikan tertangkap baik |
| 3 | `crab_meat` | 78 | 0.9910 | 1.0000 | 0.9950 | 0.9050 | Sempurna, serat daging kepiting sangat distingtif |
| 4 | `fried_tofu_pouch` | 64 | 0.9540 | 0.9810 | 0.9740 | 0.8840 | Tekstur kulit tahu inari terdeteksi konsisten |
| 5 | `octopus` | 47 | 0.9180 | 0.9570 | 0.9700 | 0.8480 | Pola tentakel dan warna ungu/putih kuat |
| 6 | `salmon` | 53 | 0.9660 | 1.0000 | 0.9950 | 0.8520 | Sangat tinggi, garis lemak salmon terdeteksi sempurna |
| 7 | `shrimp` | 185 | 0.9530 | 0.8740 | 0.9160 | 0.8080 | Kelas terbanyak, segmentasi ekor dan badan stabil |
| 8 | `tamagoyaki` | 13 | 1.0000 | 0.9210 | 0.9900 | 0.9280 | Precision 100%, blok telur dadar sangat jelas |
| 9 | `tilapia` | 67 | 0.9810 | 0.8810 | 0.9470 | 0.8210 | Tekstur irisan ikan putih stabil |
| 10 | `tuna` | 67 | 0.9300 | 1.0000 | 0.9950 | 0.7780 | Recall 100%, daging merah maguro tertangkap utuh |
| **-** | **Rata-rata Keseluruhan (All)** | **792** | **0.9592** | **0.9552** | **0.9726** | **0.8539** | **Pencapaian mAP50-95 > 85%** |

---

## 4. Analisis Manfaat Transfer Fitur untuk E2 Stage 2

1. **Pengenalan Fitur Salmon & Telur Ikan:**  
   Keberhasilan deteksi kelas `salmon` (mAP50 99.5%) dan `capelin_roe` (mAP50 95.1%) pada Stage 1 akan menjadi bekal representasi krusial bagi Stage 2 dalam membedakan varian `aburi_salmon_nigiri` vs `aburi_salmon_nigiri_mayo` dan deteksi `tobiko_gunkan`.
2. **Kekuatan Generalisasi Ekstraktor Fitur:**  
   Karena Public10 berasal dari variasi citra independen tanpa korelasi video single-session, backbone model kini memiliki *inductive bias* yang jauh lebih kaya terhadap dunia kuliner sushi dibanding sekadar bobot COCO umum.

---

## 5. Integritas Artefak Checkpoint & Reproduksibilitas

Direktori Output: `/run/media/salahudin/New Volume1/github/analisi_for_research_2/runs/sushi/E2_stage1_public10/`

| File Artefak | Ukuran File | SHA-256 Checksum |
| :--- | :---: | :--- |
| `weights/best.pt` | 6.512.554 bytes | `9d8588b470c591f38f410aeab6014e68d2559b0d577c138ead6275fbc72ed646` |
| `weights/last.pt` | 6.512.554 bytes | `7e5442a1c4dda1ecb32d21dd9bed80b46c74b6490419c611a62321173af676d5` |
| `args.yaml` | 1.888 bytes | `33b000216ae93cb3489b02a6fa58e0a2e3796dcfc6ddb1c97a5b3a6ea2d9fbe7` |
| `results.csv` | 7.290 bytes | `3bb86016e3c5000579e0a0ee447b8ae251780c80c2f300c016cf7306fbc62c01` |
| `confusion_matrix.png` | 206.529 bytes | `784b069d2729a43a0d33568c078028f8f2b3e4f71a93e3612d4dca8a7bb14b0b` |
| `results.png` | 293.771 bytes | `1d30325faeef2f205a109866ff315fc81e4b38faeec197f225576a4df617887e` |

---

## 6. Status Akhir & Kesiapan Stage 2

- **E2 Stage 1 (Public10):** **SELESAI PENUH (VERIFIED).**
- **Checkpoint Input Stage 2:** `runs/sushi/E2_stage1_public10/weights/best.pt` telah siap dan terverifikasi utuh.
- **Rencana Stage 2:** Telah terdokumentasi di [05_e2_stage2_fine_tuning_plan.md](../02_architecture_and_plans/05_e2_stage2_fine_tuning_plan.md) dengan konfigurasi komparatif utama **`freeze=0` (Full Fine-Tuning)** agar sebanding langsung dengan Baseline E1.

---

> [!WARNING]
> **STOP PROTOCOL:**  
> Sesuai instruksi sensei, sistem **BERHENTI DI SINI (STOP)**. Eksperimen E2 Stage 2, E3, E4, regresi porsi, maupun estimasi kalori **TIDAK DIJALANKAN SECARA OTOMATIS**.  
> Menunggu keputusan dan perintah persetujuan khusus: **`APPROVE E2 STAGE 2`**.

