# RENCANA EKSPERIMEN E2: TWO-STAGE TRANSFER LEARNING (PUBLIC10 $\to$ PRIVATE11)

**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra Menggunakan Deteksi dan Regresi Porsi (Opsi C)  
**Dokumen:** Desain & Protokol Eksperimen E2  
**Tanggal:** 16 November 2026  
**Status:** **DISIAPKAN & TERVERIFIKASI (MENUNGGU APPROVAL STAGE 1)**

---

## 1. Latar Belakang & Hipotesis Ilmiah

### 1.1 Keterbatasan Baseline E1
Eksperimen E1 melatih YOLOv8n secara langsung (*from scratch / COCO-init*) pada dataset Private11 (731 citra train). Meskipun menghasilkan validasi mAP50 tinggi (94.85%), model E1 rentan mengalami pergeseran representasi fitur (*domain shift*) karena seluruh data Private11 berasal dari satu sesi perekaman konveyor sushi dengan variasi latar belakang dan pencahayaan yang terbatas (*temporal leakage*).

### 1.2 Hipotesis Transfer Learning E2
Dengan memanfaatkan dataset **Public10** (1.636 citra train) yang mencakup 10 kelas bahan baku laut dan topping sushi (*arctic_surf_clam, capelin_roe, crab_meat, fried_tofu_pouch, octopus, salmon, shrimp, tamagoyaki, tilapia, tuna*), kita dapat:
1. Membangun representasi fitur visual tingkat rendah dan menengah (*texture, edge, specular highlight, seafood surface patterns*) yang lebih kaya dan robust pada tahap pre-training (Stage 1).
2. Mentransfer representasi tersebut ke model hidangan Private11 pada tahap fine-tuning (Stage 2) dengan membekukan (*freezing*) lapisan awal backbone (lapisan 0..9) guna mencegah *catastrophic forgetting*.
3. **Hipotesis Uji:** Model E2 akan menunjukkan konvergensi loss validasi yang lebih stabil, representasi fitur yang lebih diskriminatif untuk kelas sulit (seperti `aburi_salmon_nigiri` vs `aburi_salmon_nigiri_mayo`), dan bobot fitur yang lebih tahan uji.

---

## 2. Struktur Dua Tahap (Two-Stage Pipeline)

```
[Bobot Dasar COCO: yolov8n.pt]
             │
             ▼
┌──────────────────────────────────────────────────────────┐
│ STAGE 1: Pre-training pada Public10 (10 Kelas Bahan)     │
│ - Dataset: Public10 (1.636 train, 433 valid)             │
│ - Epochs: 60, Batch: 8, AMP: True, Seed: 42             │
│ - Output: runs/sushi/E2_stage1_public10/weights/best.pt   │
└──────────────────────────────────────────────────────────┘
             │
             ▼ (Bobot representasi visual ditransfer)
┌──────────────────────────────────────────────────────────┐
│ STAGE 2: Fine-tuning pada Private11 (11 Kelas Hidangan)  │
│ - Detection Head: Disesuaikan dari 10 ke 11 kelas         │
│ - Backbone: Freeze 10 layer awal (0..9)                  │
│ - Dataset: Private11 (731 train, 144 valid)              │
│ - Epochs: 60, Batch: 8, LR0: 0.0005, Seed: 42            │
│ - Output: runs/sushi/E2_stage2_private11/weights/best.pt  │
└──────────────────────────────────────────────────────────┘
```

---

## 3. Spesifikasi Teknis Stage 1 (Pre-training Public10)

| Parameter | Spesifikasi Stage 1 | Keterangan & Batasan |
| :--- | :--- | :--- |
| **Model Inisial** | `yolov8n.pt` (COCO Pretrained) | **Dilarang** menggunakan checkpoint E1 sebagai bobot awal |
| **Dataset** | `extracted/sushi_dua_tahap/public10/data.yaml` | 10 kelas bahan baku / topping |
| **Jumlah Data** | Train: 1.636 citra (3.221 box)<br>Valid: 433 citra (792 box)<br>Test: 347 citra (682 box) | Volume 2,24x lebih besar dari Private11 |
| **Resolusi Citra** | 640 $\times$ 640 | Setara dengan E1 |
| **Batch Size** | 8 (Fallback 4 jika OOM) | Memori VRAM diproyeksikan ~1,31 GiB |
| **Maksimum Epoch** | 60 | Identik dengan E1 |
| **Early Stopping** | Patience: 15 epoch | Berbasis metrik validation fitness |
| **Optimizer & LR** | AdamW, lr0 = 0.001, lrf = 0.01 | Setara dengan baseline E1 |
| **Workers & Cache** | Workers: 2, Cache: False | Mencegah swap thrashing pada RAM host |
| **Random Seed** | 42 | Reproduksibilitas deterministik |
| **Direktori Output** | `runs/sushi/E2_stage1_public10` | Terisolasi dari E1 |

---

## 4. Spesifikasi Teknis Stage 2 (Fine-tuning Private11)

> [!IMPORTANT]
> Stage 2 **TIDAK AKAN DIJALANKAN** sebelum Stage 1 selesai secara penuh dan memperoleh persetujuan terpisah dari user.

| Parameter | Spesifikasi Stage 2 | Keterangan & Batasan |
| :--- | :--- | :--- |
| **Model Inisial** | `runs/sushi/E2_stage1_public10/weights/best.pt` | Checkpoint terbaik dari Stage 1 |
| **Penyesuaian Head** | Deteksi 10 kelas $\to$ 11 kelas | Lapisan konvolusi deteksi akhir diinisialisasi ulang |
| **Freezing Backbone** | 10 layers awal (Index 0 s/d 9) | Mempertahankan fitur ekstraksi bentuk/tekstur bahan |
| **Dataset** | `extracted/sushi_dua_tahap/private11/data.yaml` | Split train/valid/test persis sama dengan E1 |
| **Resolusi Citra** | 640 $\times$ 640 | Setara dengan E1 |
| **Batch Size** | 8 (Fallback 4) | Setara dengan E1 |
| **Maksimum Epoch** | 60 | Setara dengan E1 |
| **Early Stopping** | Patience: 15 epoch | Berbasis validation set Private11 |
| **Optimizer & LR** | AdamW, lr0 = 0.0005, lrf = 0.005 | Learning rate lebih kecil untuk adaptasi head |
| **Direktori Output** | `runs/sushi/E2_stage2_private11` | Terisolasi |

---

## 5. Estimasi Biaya Komputasi & Efisiensi Hardware

Berdasarkan benchmark eksekusi aktual E1 (731 citra = ~4,5 detik/epoch):
1. **Stage 1 (Public10 - 1.636 citra):**
   - Batches per epoch (batch 8): 205 batch.
   - Durasi per epoch: $\approx 9,5 - 10,5$ detik.
   - Estimasi total 60 epoch: $\approx 10$ menit (dengan early stopping rata-rata 35–45 epoch: $\approx 6 - 8$ menit).
2. **Stage 2 (Private11 - 731 citra dengan backbone freeze):**
   - Durasi per epoch: $\approx 3,8 - 4,2$ detik (lebih cepat karena 10 layer tidak menghitung gradien).
   - Estimasi total 60 epoch: $\approx 4,5$ menit.
3. **Total Tambahan Waktu Komputasi E2:** $\approx 12 - 14$ menit.
4. **Beban GPU VRAM:** Tetap di kisaran ~1,31 GiB (sangat aman di NVIDIA RTX 3080 8 GiB).

---

## 6. Protokol Validasi & Komparasi Ilmiah terhadap E1

1. **Aturan Evaluasi:**
   - Pemilihan model terbaik (`best.pt`) pada Stage 1 maupun Stage 2 **wajib menggunakan validation set**.
   - Test set Private11 hanya digunakan sebagai *exploratory internal probe* pasca-training untuk membandingkan secara langsung delta metrik ($\Delta\text{mAP50}$, $\Delta\text{mAP50-95}$) terhadap E1.
   - Dilarang keras melakukan hyperparameter tuning berdasarkan performa test set.
2. **Matriks Evaluasi Komparatif E1 vs E2:**
   - Val mAP50 & mAP50-95 (Private11).
   - Per-class mAP pada kelas ambigu (`aburi_salmon_nigiri` vs `aburi_salmon_nigiri_mayo`).
   - Kecepatan konvergensi epoch (epoch ke berapa mAP50 mencapai 90%).
   - Total FLOPs dan parameter model.

---

## 7. Status Eksekusi

Skrip implementasi: `train_e2_transfer.py`  
Konfigurasi: `experiment_config.yaml`  
**Status Saat Ini:** Dry-run Stage 1 sukses diverifikasi. Sistem berhenti di sini (STOP) dan menunggu instruksi:  
**`APPROVE E2 STAGE 1`**

