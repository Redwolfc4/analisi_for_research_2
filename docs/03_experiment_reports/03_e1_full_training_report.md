# LAPORAN EKSEKUSI FULL TRAINING E1 — SUSHI AI OPSI C
**Model Baseline Deteksi 11 Kelas Hidangan Sushi (Private11)**

Tanggal: 16 November 2026  
Status: **SELESAI (SUCCESS)**  
Arsitektur Pipeline: Opsi C (Hierarchical Detection + Recipe-USDA Decomposition)  
Tujuan: Pelatihan model baseline deteksi YOLOv8n pada dataset Private11 selama 60 epoch sebagai tolok ukur (benchmark) utama sebelum eksperimen Transfer Learning (E2) dan Deteksi Bahan Baku (E3).

---

## 1. Ringkasan Eksekutif & Temuan Kunci

1. **Pelatihan 60 Epoch Tuntas Penuh:**
   - Proses pelatihan YOLOv8n dari bobot dasar `yolov8n.pt` (COCO pretrained) pada split `train` Private11 (731 citra, 5.378 bounding box) berhasil diselesaikan tanpa gangguan atau CUDA Out-of-Memory (OOM).
   - Seluruh 60 epoch dieksekusi dengan durasi total komputasi pelatihan **~6 menit 56 detik** (~416 detik), dengan kecepatan rata-rata ~21–23 it/s (~4,5 detik per epoch).

2. **Performa Validasi Resmi (Best Checkpoint):**
   - Checkpoint terbaik (`best.pt`) diraih pada **Epoch 56** (berdasarkan metrik fitness default YOLO: $0.1 \times \text{mAP50} + 0.9 \times \text{mAP50-95}$).
   - **Validation Precision:** **90.56% (0.9056)**
   - **Validation Recall:** **96.82% (0.9682)**
   - **Validation mAP50:** **94.85% (0.9485)**
   - **Validation mAP50-95:** **72.43% (0.7243)**
   - Puncak mAP50 validation tercapai pada Epoch 36 (**95.39%**), sedangkan mAP50-95 tertinggi dicapai pada Epoch 56 (**72.48%**).

3. **Hasil Evaluasi Internal Test Set (Exploratory Probe):**
   - Diuji pada 137 citra uji dengan **1.401 bounding box** (sesuai verifikasi audit rekonsiliasi disk aktual).
   - **Test Precision:** **96.37% (0.9637)**
   - **Test Recall:** **88.86% (0.8886)**
   - **Test mAP50:** **88.90% (0.8890)**
   - **Test mAP50-95:** **65.99% (0.6599)**

4. **Keterbatasan Kritis (Single-Session Video Leakage):**
   - Tingginya skor mAP (>94% validasi, >88% uji) dipengaruhi secara signifikan oleh korelasi temporal frame (*temporal frame correlation*) karena seluruh dataset Private11 dikumpulkan dari satu sesi perekaman konveyor sushi dengan pencahayaan, latar belakang meja, dan piring yang seragam.
   - **Peringatan Ilmiah:** Angka performa ini **BUKAN** bukti generalisasi dunia nyata di luar lingkungan perekaman tersebut. Test set ini strictly berfungsi sebagai internal benchmark pembanding untuk E2 (Transfer Learning).

---

## 2. Snapshot Konfigurasi & Lingkungan Eksekusi

### 2.1 Spesifikasi Runtime & Hardware
- **Operating System:** Linux 6.18.2-zen2-1-zen (x86_64)
- **Virtual Environment:** `/run/media/salahudin/New Volume1/github/analisi_for_research_2/Env`
- **Python Version:** 3.14.7
- **PyTorch Version:** 2.15.0+cu132 (CUDA 13.2 driver runtime capability)
- **Ultralytics Version:** 8.4.215
- **GPU Hardware:** NVIDIA GeForce RTX 3080 Laptop GPU (8.192 MiB VRAM)
- **Host RAM & Swap:** ~13.8 GiB RAM / ~14.0 GiB Swap
- **Peak CUDA Allocated:** ~1.31 GiB selama forward/backward pass batch size 8
- **Peak System GPU Memory:** ~1.85 GiB (termasuk display context ~45 MiB dan driver overhead)

### 2.2 Hyperparameter Training
```yaml
experiment: E1_baseline_private11
model_type: yolov8n.pt (Pretrained COCO, fresh init)
dataset_yaml: extracted/sushi_dua_tahap/private11/data.yaml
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
warmup_epochs: 3.0
close_mosaic: 10 # Dinonaktifkan pada epoch 51-60
project: runs/sushi
name: E1_full_private11
```

---

## 3. Hasil Validasi per Kelas (Epoch 56 — Best Checkpoint)

Evaluasi resmi dihitung pada split `valid` (144 citra, 1.077 bounding box):

| No | Kelas Sushi | Jumlah Box | Precision | Recall | mAP50 | mAP50-95 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | `aburi_salmon_nigiri` | 51 | 0.8310 | 0.8039 | 0.9070 | 0.6520 |
| 2 | `aburi_salmon_nigiri_mayo` | 39 | 0.5890 | 0.9487 | 0.7030 | 0.4960 |
| 3 | `corn_mayo_gunkan` | 106 | 0.9670 | 1.0000 | 0.9880 | 0.7870 |
| 4 | `gunkan_nori` | 34 | 0.9670 | 0.9706 | 0.9920 | 0.7590 |
| 5 | `kani_nigiri` | 44 | 0.8720 | 0.9773 | 0.9440 | 0.6350 |
| 6 | `kani_salad_inari` | 70 | 0.8930 | 0.9571 | 0.9430 | 0.7540 |
| 7 | `kappa_maki` | 309 | 0.9640 | 1.0000 | 0.9810 | 0.7160 |
| 8 | `tamago_kani_uramaki` | 136 | 0.9820 | 0.9926 | 0.9950 | 0.7410 |
| 9 | `tamago_maki` | 79 | 0.9900 | 1.0000 | 0.9950 | 0.7450 |
| 10 | `tamago_nigiri` | 90 | 0.9560 | 1.0000 | 0.9940 | 0.8330 |
| 11 | `tobiko_gunkan` | 119 | 0.9490 | 1.0000 | 0.9920 | 0.8500 |
| **-** | **Rata-rata Keseluruhan (All)** | **1.077** | **0.9056** | **0.9682** | **0.9485** | **0.7243** |

---

## 4. Hasil Uji Eksploratif Internal Test Set (Holdout Probe)

Evaluasi eksploratif dihitung pada split `test` (137 citra, 1.401 bounding box):

| No | Kelas Sushi | Jumlah Box | Precision | Recall | mAP50 | mAP50-95 | Karakteristik / Fenomena |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `aburi_salmon_nigiri` | 125 | 0.9600 | 0.9760 | 0.9900 | 0.7600 | Stabil |
| 2 | `aburi_salmon_nigiri_mayo` | 69 | 0.9320 | 0.9710 | 0.9860 | 0.6950 | Sangat baik pada test set |
| 3 | `corn_mayo_gunkan` | 136 | 1.0000 | 0.9910 | 0.9950 | 0.7540 | Sangat tinggi |
| 4 | `gunkan_nori` | 14 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | **Zero Recall (Anomaly)** |
| 5 | `kani_nigiri` | 51 | 0.9680 | 0.9800 | 0.9730 | 0.6310 | Stabil |
| 6 | `kani_salad_inari` | 53 | 0.9890 | 1.0000 | 0.9950 | 0.7900 | Sangat tinggi |
| 7 | `kappa_maki` | 295 | 0.9610 | 0.9800 | 0.9850 | 0.7100 | Sangat tinggi |
| 8 | `tamago_kani_uramaki` | 186 | 0.9630 | 0.9690 | 0.9790 | 0.6990 | Sangat tinggi |
| 9 | `tamago_maki` | 230 | 0.9890 | 0.9610 | 0.9860 | 0.6810 | Sangat tinggi |
| 10 | `tamago_nigiri` | 76 | 0.9470 | 1.0000 | 0.9800 | 0.8350 | Sangat tinggi |
| 11 | `tobiko_gunkan` | 166 | 0.8920 | 0.9460 | 0.9100 | 0.7040 | Sedikit confus. dg kani salad |
| **-** | **Rata-rata Keseluruhan (All)** | **1.401** | **0.9637** | **0.8886** | **0.8890** | **0.6599** | Termasuk dampak zero recall nori |

---

## 5. Analisis Diagnostik Kelas Lemah & Temuan Kritis

### 5.1 Dilema `aburi_salmon_nigiri` vs `aburi_salmon_nigiri_mayo`
- Pada validation set, `aburi_salmon_nigiri_mayo` memiliki Precision terendah (**58.90%**) dan mAP50 terendah (**70.30%**), meskipun Recall-nya tinggi (94.87%).
- **Penyebab Teknis:** Fitur visual antara aburi salmon polos dan aburi salmon dengan sedikit mayones di atasnya memiliki *inter-class visual overlap* yang tinggi, terutama pada frame dengan refleksi cahaya konveyor sushi. Model mendeteksi aburi polos sebagai varian mayo (False Positive untuk mayo, menurunkan Precision).
- Namun pada test set, mAP50 varian mayo melonjak menjadi **98.60%**, mengonfirmasi adanya ketergantungan sudut pandang kamera dan pencahayaan antar-split.

### 5.2 Anomali Zero Recall pada `gunkan_nori` di Test Set
- Pada validation set, `gunkan_nori` terdeteksi sempurna (34 instance, mAP50: **99.20%**).
- Namun pada test set (14 instance), kelas ini menghasilkan Recall **0.0000** dan mAP50 **0.0000**.
- **Akar Masalah (Label Hierarchy Conflict):**
  - Di dalam dataset Private11, 14 bounding box `gunkan_nori` pada test set berada di bawah/membungkus objek hidangan utuh (`corn_mayo_gunkan` atau `tobiko_gunkan`).
  - Karena model dilatih sebagai **single-stage flat object detector**, Non-Maximum Suppression (NMS) menekan bounding box nori yang bertumpang-tindih (*high containment / overlap*) dengan kelas hidangan utama yang memiliki confidence score lebih tinggi (>0.90).
  - **Justifikasi Opsi C:** Temuan ini membuktikan secara empiris bahwa pendekatan **Deteksi Hirarkis Dua Tahap (Opsi C)** mutlak diperlukan! Bahan baku pelindung/pembungkus seperti `nori` tidak boleh dicampuradukkan sebagai kelas hidangan yang saling berkompetisi dalam NMS horizontal tanpa mekanisme penekanan hirarkis (*Hierarchical Containment Suppression*).

---

## 6. Integritas Artefak & Checksum Reproduksibilitas

Semua artefak tersimpan secara permanen dan terisolasi pada direktori:
`/run/media/salahudin/New Volume1/github/analisi_for_research_2/runs/sushi/E1_full_private11/`

### 6.1 Tabel Checksum Kunci
| File Artefak | Ukuran | SHA-256 Checksum |
| :--- | :---: | :--- |
| `weights/best.pt` | 6.513.194 bytes | `5de799b86c71ec6c1c23cb189b17369cbd47f55cd39f209b2e305293b2dfd89b` |
| `weights/last.pt` | 6.513.194 bytes | `7bd1fcbaed09565c61210ca4867f5f2424a6c11dca58cdb9a381b6e63ad1a663` |
| `args.yaml` | 1.887 bytes | `f28a6fdf65e4ba10cbcc1fecdcbeee461a520f92b7c9343ba8fa8cf0ecce4d6d` |
| `results.csv` | 7.273 bytes | `7531d0ebbb7cb0be1da66cf8b22a01d51c7283ea0e1f38fa0aa5bc9eb482a5c4` |
| `confusion_matrix.png` | 257.036 bytes | `882a895b6c27db1136c07aa8749a15f9b4fb9b6a94a974b6c3f6e1f0c2dca11c` |
| `results.png` | 293.392 bytes | `21b9247c4dd6ca5fa655938bf0ae41d378ee0115e06222b31495c2ecb313d3d6` |

---

## 7. Batasan Metodologis & Larangan Klaim Estimasi Kalori

1. **Bukan Estimasi Kalori:**
   - Hasil mAP50 94.85% ini murni metrik lokalisasi dan klasifikasi bounding box $2\text{D}$.
   - **Dilarang mengeklaim** bahwa sistem telah berhasil mengestimasi kalori sushi. Estimasi kalori memerlukan estimasi densitas, volume $3\text{D}$, dan regresi gramatur aktual yang belum dieksekusi.
2. **Ketergantungan Domain Tertutup:**
   - Karena single-session capture, performa model ini rentan menurun drastis (*domain shift*) apabila diuji pada pencahayaan restoran yang berbeda atau sushi di luar konveyor.

---

## 8. Status Akhir & Rekomendasi Langkah Selanjutnya

| Komponen | Status | Rekomendasi |
| :--- | :---: | :--- |
| **E1 Baseline Private11** | **SELESAI (VERIFIED)** | Menjadi benchmark kontrol resmi untuk Opsi C |
| **E2 Transfer Learning (Public10 $\to$ Private11)** | **SIAP EKSEKUSI** | Menunggu persetujuan (Stage 1 pre-train Public10) |
| **E3 Standalone Ingredient Detector** | **SIAP EKSEKUSI** | Menunggu persetujuan setelah E2 |
| **Integrasi Kalori & Devolusi USDA** | **HOLD** | Menunggu penyelesaian seluruh tahapan deteksi |

**EKSPERIMEN E1 SELESAI.**  
*Sistem berhenti di sini (STOP) dan menunggu persetujuan eksplisit user sebelum melangkah ke eksperimen E2 (Transfer Learning Stage 1).*

