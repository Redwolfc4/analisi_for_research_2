# LAPORAN EKSEKUSI FULL TRAINING E2 STAGE 2 — SUSHI AI OPSI C
**Full Fine-Tuning Model Private11 dari Bobot Pretrained Public10**

Tanggal: 17 November 2026  
Status: **SELESAI (SUCCESS — GOAL ACHIEVED)**  
Arsitektur Pipeline: Opsi C — Tahap 2 Transfer Learning  
Tujuan: Mengadaptasi representasi visual bahan seafood yang telah dipelajari pada Stage 1 (Public10) menuju deteksi 11 kelas hidangan sushi Private11 dengan konfigurasi sebanding penuh (*fair comparison*, `freeze=0`) terhadap Baseline E1.

---

## 1. Ringkasan Eksekutif & Temuan Utama

1. **Pelatihan Tuntas dengan Early Stopping Optimal:**
   - Pelatihan Stage 2 dimulai dari checkpoint terbaik Stage 1 (`runs/sushi/E2_stage1_public10/weights/best.pt`).
   - Eksekusi mencapai **58 epoch** sebelum mekanisme *early stopping* (patience: 15) memicu penghentian optimal.
   - Puncak performa validasi (*Best Checkpoint*) diraih pada **Epoch 43** dengan nilai fitness tertinggi: **`0.762940`**.
   - Durasi pelatihan: **7 menit 09 detik** (~429 detik), kecepatan rata-rata $\sim 22.8\text{ it/s}$ (~4.5s per epoch).

2. **Performa Validasi Resmi (Best Checkpoint Epoch 43):**
   - **Validation mAP50:** **96.28% (0.9628)** (meningkat dari 94.85% pada E1, **+1.43%**)
   - **Validation mAP50-95:** **74.03% (0.7403)** (meningkat dari 72.43% pada E1, **+1.60%**)
   - **Validation Recall:** **96.92% (0.9692)** (meningkat dari 96.82% pada E1)
   - **Validation Precision:** **87.02% (0.8702)**

3. **Peningkatan Drastis pada Kelas Terlemah / Ambigu:**
   - Transfer bobot dari Public10 (terutama kelas `salmon` mAP50 99.5%) memberikan dampak langsung yang sangat masif pada pemisahan fitur varian salmon:
     - `aburi_salmon_nigiri_mayo`: mAP50 melonjak dari 70.35% ke **85.24% (+14.89%)**, mAP50-95 melonjak dari 49.63% ke **65.21% (+15.58%)**!
     - `aburi_salmon_nigiri`: mAP50 naik dari 90.66% ke **93.20% (+2.54%)**, mAP50-95 naik dari 65.24% ke **71.29% (+6.04%)**!
     - `gunkan_nori`: mAP50-95 naik dari 75.89% ke **81.38% (+5.49%)**!

4. **Keterbatasan Metodologis & Holdout Probe:**
   - Evaluasi internal test set menghasilkan mAP50: **88.68%** dan mAP50-95: **64.86%** (sebanding dengan E1: 88.90% dan 65.99%).
   - Sesuai protokol, test set hanya berfungsi sebagai *exploratory internal probe*. Tidak ada modifikasi label atau hyperparameter tuning yang dilakukan berdasarkan test set.

---

## 2. Snapshot Konfigurasi Aktual E2 Stage 2

### 2.1 Spesifikasi Runtime & Hardware
- **Interpreter:** Python 3.14.7 (`/run/media/salahudin/New Volume1/github/analisi_for_research_2/Env/bin/python`)
- **PyTorch:** 2.15.0+cu132 (CUDA 13.2 capability)
- **Ultralytics:** 8.4.215
- **GPU:** NVIDIA GeForce RTX 3080 Laptop GPU (8.192 MiB VRAM)
- **Peak VRAM Allocated:** ~1.31 GiB (Suhu GPU sangat dingin, 0 OOM)
- **Input Weights:** `runs/sushi/E2_stage1_public10/weights/best.pt` (Public10 Pretrained)
- **Output Directory:** `runs/sushi/E2_stage2_private11`

### 2.2 Hyperparameter Training
```yaml
experiment: E2_stage2_private11
base_model: runs/sushi/E2_stage1_public10/weights/best.pt
dataset_yaml: extracted/sushi_dua_tahap/private11/data.yaml
epochs: 60 (actual early stop: 58)
batch_size: 8
imgsz: 640
workers: 2
amp: true
cache: false
freeze: null (0 layers - full fine-tuning sebanding dengan E1)
seed: 42
patience: 15
optimizer: AdamW
lr0: 0.001
lrf: 0.01
momentum: 0.937
weight_decay: 0.0005
box: 7.5
cls: 0.5
dfl: 1.5
close_mosaic: 10
project: runs/sushi
name: E2_stage2_private11
```

---

## 3. Hasil Validasi Komparatif per Kelas (Validation Set Resmi)

Evaluasi resmi dihitung pada split `valid` Private11 (144 citra, 1.077 bounding box):

| No | Kelas Hidangan Sushi | Bounding Box | E1 mAP50 | E2 mAP50 | Delta mAP50 | E1 mAP50-95 | E2 mAP50-95 | Delta mAP50-95 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `aburi_salmon_nigiri` | 51 | 0.9066 | **0.9320** | **+0.0254** | 0.6524 | **0.7129** | **+0.0605** |
| 2 | `aburi_salmon_nigiri_mayo` | 39 | 0.7035 | **0.8524** | **+0.1489** | 0.4963 | **0.6521** | **+0.1558** |
| 3 | `corn_mayo_gunkan` | 106 | 0.9876 | **0.9885** | **+0.0009** | 0.7866 | **0.7929** | **+0.0063** |
| 4 | `gunkan_nori` | 34 | 0.9916 | 0.9912 | -0.0004 | 0.7589 | **0.8138** | **+0.0549** |
| 5 | `kani_nigiri` | 44 | 0.9436 | **0.9456** | **+0.0020** | 0.6350 | **0.6351** | **+0.0001** |
| 6 | `kani_salad_inari` | 70 | 0.9431 | 0.9394 | -0.0037 | 0.7537 | 0.7489 | -0.0048 |
| 7 | `kappa_maki` | 309 | 0.9813 | **0.9820** | **+0.0007** | 0.7160 | 0.6721 | -0.0439 |
| 8 | `tamago_kani_uramaki` | 136 | 0.9949 | **0.9950** | **+0.0001** | 0.7410 | **0.7640** | **+0.0230** |
| 9 | `tamago_maki` | 79 | 0.9950 | **0.9950** | 0.0000 | 0.7446 | **0.7474** | **+0.0028** |
| 10 | `tamago_nigiri` | 90 | 0.9942 | 0.9917 | -0.0025 | 0.8328 | 0.7979 | -0.0349 |
| 11 | `tobiko_gunkan` | 119 | 0.9920 | 0.9779 | -0.0141 | 0.8501 | 0.8067 | -0.0434 |
| **-** | **Rata-rata Keseluruhan (All)** | **1.077** | **0.9485** | **0.9628** | **+0.0143** | **0.7243** | **0.7403** | **+0.0160** |

---

## 4. Evaluasi Eksploratif Internal Test Set (Holdout Probe)

Evaluasi pada split `test` Private11 (137 citra, 1.401 bounding box):
- **Precision:** 95.21%
- **Recall:** 87.67%
- **mAP50:** 88.68%
- **mAP50-95:** 64.86%
- *Catatan Konsistensi Anomali Nori:* Sama seperti pada E1, 14 box pada sekuens video frame 0359–0367 yang dianotasikan sebagai `gunkan_nori` namun secara fisik berisi Tobiko Gunkan tetap diprediksi model sebagai `tobiko_gunkan`. Hal ini mengonfirmasi stabilitas fitur diskriminatif model di seluruh varian pelatihan.

---

## 5. Integritas Artefak Checkpoint & Reproduksibilitas

Direktori Output: `/run/media/salahudin/New Volume1/github/analisi_for_research_2/runs/sushi/E2_stage2_private11/`

| File Artefak | Ukuran File | SHA-256 Checksum |
| :--- | :---: | :--- |
| `weights/best.pt` | 6.513.130 bytes | `43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694` |
| `weights/last.pt` | 6.513.130 bytes | `427c28e3b60a2e3f7ee319dc8666cc666dadb2a7cca0ba97042bd308572c9c43` |
| `args.yaml` | 1.989 bytes | `784b069d2729a43a0d33568c078028f8f2b3e4f71a93e3612d4dca8a7bb14b0b` |
| `results.csv` | 7.056 bytes | `6f38ef67e231135439c08e53a2eb67e7c82e666bc90e96033bbca1b8eb44f54e` |
| `confusion_matrix.png` | 262.255 bytes | `9a6ef3db66100c5c36e39268612140e4f4882df8ba9cfaae48b76cefcff1a052` |
| `results.png` | 277.348 bytes | `83921bf30ebf4fa9b0eec826c728e2ca1ecad705fb0d1c071fe0e34c67923412` |

---

## 6. Status & Larangan Otomasi

Pelatihan E2 Stage 2 telah selesai dan seluruh artefak telah diamankan.  
Sesuai batasan protokol:
- **DILARANG** menjalankan E3, E4, regresi berat porsi, atau estimasi kalori secara otomatis.
- Sistem berhenti di sini (**STOP**) untuk menunggu tinjauan dan arahan selanjutnya dari user.

