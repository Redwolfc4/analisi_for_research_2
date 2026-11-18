# Laporan Hasil Pelaksanaan Pilot Training E1 (Baseline Private11)

**Tanggal**: 16 November 2026  
**Status**: PILOT TRAINING SUKSES PENUH (100% COMPLETE)  
**Model**: YOLOv8n (3.01M Parameters, 8.2 GFLOPs)  
**Dataset**: `Private11` (11 Kelas Hidangan Sushi)  
**Hardware**: NVIDIA GeForce RTX 3080 Laptop GPU (8GB VRAM) & AMD Ryzen 7 5800H  
**Penulis**: Rinna-chan & Tim Riset AI  

---

## 1. Ringkasan Eksekutif

Eksperimen **Pilot Training E1 (Baseline Private11)** telah berhasil diselesaikan dengan aman dan stabil pada sistem CachyOS tanpa kendala memori maupun crash sistem.

Pelatihan pilot 5 epoch ini membuktikan bahwa:
1. **Pipeline Komputasi CUDA Berfungsi Sempurna**: Alokasi FP16 Automatic Mixed Precision (AMP) berjalan lancar dengan kecepatan tinggi (**~10.7 iters/detik**). Total durasi pelatihan hanya memakan waktu **114 detik** (~1.9 menit).
2. **Kestabilan Alokasi Memori**: Penggunaan VRAM puncak selama pelatihan hanya mencapai **~559 MiB** (dari kapasitas 8.192 MiB), dan suhu GPU tetap stabil pada **43°C**.
3. **Konvergensi Model Sangat Cepat**: Meskipun hanya 5 epoch, model dasar COCO berhasil mengadaptasi detection head 11 kelas hidangan dengan capaian **mAP50 sebesar 87.05% pada Validation Set** dan **82.08% pada Internal Test Set**.

---

## 2. Parameter Eksekusi Pilot Training

```yaml
Eksekusi Pilot E1:
  runtime_interpreter: "Env/bin/python"
  script: "train_e1_private11.py --pilot"
  pretrained_weights: "yolov8n.pt"
  epochs: 5
  batch_size: 4
  imgsz: 640
  device: "0" (RTX 3080 Laptop GPU)
  workers: 2
  amp: true (FP16)
  cache: false
  seed: 42
  optimizer: "AdamW"
  lr0: 0.001
  lrf: 0.01
```

---

## 3. Progres Pelatihan Epoch 1 s.d. 5

Data diambil dari catatan resmi `runs/sushi/E1_baseline_private11/results.csv`:

| Epoch | Durasi | Box Loss (Train) | Cls Loss (Train) | DFL Loss (Train) | Precision (Val) | Recall (Val) | mAP50 (Val) | mAP50-95 (Val) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1** | 35.0 s | 1.5202 | 2.4082 | 1.5307 | 0.4690 | 0.6250 | 0.5602 | 0.3253 |
| **2** | 19.8 s | 1.3032 | 1.3458 | 1.3543 | 0.6919 | 0.6725 | 0.7076 | 0.4581 |
| **3** | 19.5 s | 1.2174 | 1.0998 | 1.2725 | 0.6647 | 0.7464 | 0.7722 | 0.4997 |
| **4** | 19.6 s | 1.1784 | 0.9656 | 1.2303 | 0.8298 | 0.8154 | 0.8422 | 0.5774 |
| **5** | 20.4 s | **1.1105** | **0.8693** | **1.1856** | **0.7879** | **0.8441** | **0.8705** | **0.5917** |

---

## 4. Hasil Evaluasi Akhir pada Internal Test Set (137 Citra)

Evaluasi independen terhadap bobot terbaik (`best.pt`) pada 137 citra Test Set privat (1.401 objek bounding box):

| Kelas Hidangan Sushi | Jumlah Sampel Uji | Precision | Recall | mAP50 | mAP50-95 | Analisis Kinerja Awal |
|---|:---:|:---:|:---:|:---:|:---:|---|
| **`all` (Rata-rata Keseluruhan)** | **1.401** | **0.664** | **0.791** | **0.8208** | **0.5516** | **Kinerja dasar pilot sangat menjanjikan** |
| `aburi_salmon_nigiri` | 125 | 0.941 | 0.772 | **0.935** | 0.672 | Deteksi tajam, konfidensi tinggi |
| `aburi_salmon_nigiri_mayo` | 69 | 0.710 | 0.290 | **0.655** | 0.359 | *Recall* rendah: sering tertukar dengan varian tanpa mayo |
| `corn_mayo_gunkan` | 136 | 0.946 | 0.993 | **0.993** | 0.716 | Hampir sempurna (*near perfect*) |
| `gunkan_nori` | 14 | 0.000 | 0.000 | **0.000** | 0.000 | Sampel sangat sedikit (14 pcs), belum terdeteksi di 5 epoch |
| `kani_nigiri` | 51 | 0.778 | 0.922 | **0.935** | 0.566 | Deteksi stabil |
| `kani_salad_inari` | 53 | 0.490 | 1.000 | **0.972** | 0.711 | *Recall* sempurna, batas box agak lebar |
| `kappa_maki` | 295 | 0.838 | 0.953 | **0.965** | 0.648 | Performa sangat tinggi pada potongan maki |
| `tamago_kani_uramaki` | 186 | 0.723 | 0.898 | **0.922** | 0.634 | Morfologi uramaki terdeteksi akurat |
| `tamago_maki` | 230 | 0.751 | 0.935 | **0.922** | 0.610 | Stabil dan konsisten |
| `tamago_nigiri` | 76 | 0.323 | 1.000 | **0.825** | 0.488 | Sensitivitas tinggi |
| `tobiko_gunkan` | 166 | 0.800 | 0.938 | **0.905** | 0.664 | Tekstur telur ikan dikenali baik |

---

## 5. Analisis Diagnostik & Rencana Perbaikan

1. **Kasus `aburi_salmon_nigiri_mayo` vs `aburi_salmon_nigiri`**:
   - Recall varian mayo hanya 0.290 karena model baru belajar 5 epoch dan saus mayonnaise adalah fitur visual minoritas di atas irisan salmon. Pelatihan 60 epoch penuh diperlukan untuk mempelajari detail tekstur saus.
2. **Kasus `gunkan_nori` (mAP = 0)**:
   - Kelas ini merupakan komponen dasar (cup nori kosong) dengan sampel paling sedikit di test set (14 objek). Fitur belum terisolasi di 5 epoch awal.
3. **Konfirmasi Efek Temporal Leakage**:
   - Angka mAP50 yang langsung menyentuh 82% hanya dalam 5 epoch mengonfirmasi temuan audit Tahap 2: **kondisi visual background dan pencahayaan antara train dan test saling berkorelasi erat**. Ini membuktikan hipotesis bahwa test set internal ini berfungsi sebagai *controlled benchmark*, bukan uji generalisasi liar.

---

## 6. Artefak yang Telah Dihasilkan

Direktori hasil: [`runs/sushi/E1_baseline_private11/`](../../runs/sushi/E1_baseline_private11/)
- Bobot Terbaik: `runs/sushi/E1_baseline_private11/weights/best.pt` (6.3 MB)
- Bobot Terakhir: `runs/sushi/E1_baseline_private11/weights/last.pt` (6.3 MB)
- Visualisasi Kurva: `BoxPR_curve.png`, `confusion_matrix.png`, `results.png`
- Log Metrik: `results.csv`

---

## 7. Rekomendasi Langkah Selanjutnya

Dengan terbuktinya kestabilan eksekusi, hardware, dan efisiensi memori, sistem kini siap untuk melangkah ke tahap eksperimen komparatif sesungguhnya:
1. **Opsi 1**: Menjalankan **Pelatihan Penuh E1 (60 Epochs)** untuk membangun baseline mAP definitif.
2. **Opsi 2**: Menjalankan **Pilot Training E2 Stage 1 (Public10, 5 Epochs)** untuk menguji transfer learning fitur bahan seafood.

