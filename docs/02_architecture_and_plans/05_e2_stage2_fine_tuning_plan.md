# RENCANA EKSPERIMEN E2 STAGE 2: FINE-TUNING MENUJU PRIVATE11

**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra Menggunakan Deteksi dan Regresi Porsi (Opsi C)  
**Dokumen:** Desain & Protokol Eksperimen E2 Tahap 2  
**Tanggal:** 16 November 2026  
**Status:** **DISIAPKAN & TERISOLASI (MENUNGGU APPROVAL KHUSUS STAGE 2)**

---

## 1. Tujuan & Desain Komparatif Utama

Tujuan dari Stage 2 adalah mengadaptasi representasi visual bahan baku/topping seafood yang telah dipelajari pada Stage 1 (Public10) menuju deteksi 11 kelas hidangan sushi Private11.

### 1.1 Prinsip Desain: Sebanding Penuh dengan Baseline E1 (Fair Comparison)
Sesuai arahan metodologis:
1. **Eksperimen Komparatif Utama (E2-A — Full Fine-Tuning, `freeze=0`):**
   - Menggunakan bobot awal dari `runs/sushi/E2_stage1_public10/weights/best.pt`.
   - **Tanpa pembekuan lapisan permanen (`freeze=0`)** agar kapasitas representasi model, derajat kebebasan gradien, dan arsitektur target sebanding persis dengan Baseline E1.
   - Menguji apakah *warm-start* dari representasi bahan seafood menghasilkan konvergensi lebih cepat dan akurasi lebih tinggi daripada *cold-start* COCO.
2. **Eksperimen Tambahan / Ablasi (E2-B — Backbone Freeze, `freeze=10`):**
   - Sebagai eksperimen variasi sekunder untuk mengevaluasi dampak pembekuan 10 lapisan awal backbone terhadap stabilitas fitur tingkat rendah.
   - Dijalankan secara terpisah setelah E2-A selesai.

---

## 2. Mekanisme Penyesuaian Detection Head (10 $\to$ 11 Kelas)

Pada arsitektur YOLOv8:
1. Bobot lapisan *Backbone* (lapisan 0 s/d 9) dan *Neck* (lapisan 10 s/d 21) ditransfer secara utuh dari checkpoint terbaik Public10 Stage 1.
2. Lapisan *Detection Head* (lapisan 22) yang sebelumnya memetakan fitur ke 10 kelas Public10 akan secara otomatis diinisialisasi ulang oleh modul `DetectionModel` untuk memetakan ke 11 kelas hidangan Private11.
3. Bobot konvolusi regresi bounding box (DFL/Box) tetap dapat ditransfer sebagian, sementara konvolusi klasifikasi (`cv3`) diinisialisasi baru.

---

## 3. Matriks Konfigurasi Eksperimen E2-A (Komparatif Utama)

| Parameter | Konfigurasi E2 Stage 2 (Primary) | Pembanding Baseline E1 |
| :--- | :---: | :---: |
| **Model Inisial** | `runs/sushi/E2_stage1_public10/weights/best.pt` | `yolov8n.pt` (COCO Pretrained) |
| **Dataset** | Private11 (`extracted/sushi_dua_tahap/private11/data.yaml`) | Private11 (Identik) |
| **Split Data** | Train: 731 citra (5.378 box)<br>Valid: 144 citra (1.077 box)<br>Test: 137 citra (1.401 box) | Identik persis |
| **Freeze Layers** | **0 (Full Fine-Tuning)** | 0 (Full Training) |
| **Epochs Maksimum** | 60 | 60 |
| **Patience Early Stop** | 15 (Validation-based) | 15 (Validation-based) |
| **Batch Size** | 8 (Fallback 4) | 8 |
| **Image Size** | 640 $\times$ 640 | 640 $\times$ 640 |
| **Optimizer** | AdamW | AdamW |
| **Learning Rate (lr0)** | 0.0005 (Fine-tuning adaptive rate) | 0.001 |
| **Final LR Factor (lrf)** | 0.01 | 0.01 |
| **Augmentasi** | Default Ultralytics (Mosaic off 10 epoch akhir) | Identik |
| **Workers & AMP** | Workers: 2, AMP: True, Cache: False | Identik |
| **Random Seed** | 42 | 42 |
| **Direktori Output** | `runs/sushi/E2_stage2_private11` | `runs/sushi/E1_full_private11` |

---

## 4. Protokol Evaluasi & Matriks Komparasi

1. **Pemilihan Checkpoint:**  
   Checkpoint terbaik (`best.pt`) **hanya dipilih berdasarkan validation set** Private11 menggunakan fitness $0.1 \times \text{mAP50} + 0.9 \times \text{mAP50-95}$.
2. **Uji Eksploratif Internal Test Set:**  
   Diuji setelah training selesai untuk perbandingan terisolasi terhadap E1:
   - $\Delta\text{mAP50} = \text{mAP50}_{\text{E2}} - \text{mAP50}_{\text{E1}}$
   - $\Delta\text{mAP50-95} = \text{mAP50-95}_{\text{E2}} - \text{mAP50-95}_{\text{E1}}$
   - Perbandingan per-kelas, terutama `aburi_salmon_nigiri` vs `aburi_salmon_nigiri_mayo`.
3. **Pencatatan Biaya Komputasi Total:**  
   Mencatat total waktu komputasi gabungan (Stage 1 + Stage 2) untuk mengukur rasio *cost-to-accuracy gain*.

---

## 5. Skrip & Kesiapan Perintah

Skrip eksekutor telah disiapkan untuk mendukung opsi `--freeze`:
```bash
# Perintah Stage 2 Utama (Full Fine-Tuning):
Env/bin/python train_e2_transfer.py --stage 2 --epochs 60 --batch-size 8

# Perintah Stage 2 Ablasi (Opsional terpisah):
Env/bin/python train_e2_transfer.py --stage 2 --epochs 60 --batch-size 8 --name runs/sushi/E2_stage2_freeze10
```

---

## 6. Pembatas Keamanan (Safety Boundary)

> [!WARNING]
> Eksperimen E2 Stage 2 ini **DILARANG DIJALANKAN SECARA OTOMATIS**.  
> Sistem akan berhenti (STOP) setelah Stage 1 selesai dan menunggu instruksi persetujuan khusus:  
> **`APPROVE E2 STAGE 2`**

