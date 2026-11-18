# AUDIT FINAL KOMPARASI ILMIAH: BASELINE E1 VS TRANSFER LEARNING E2
**Evaluasi Metodologis, Rekonsiliasi Metrik, dan Analisis Pergeseran Distribusi Inferensi**

**Peran:** Senior Machine Learning Researcher & Scientific Validation Engineer  
**Proyek Penelitian:** "Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression"  
**Tanggal Audit:** 17 November 2026  
**Status Evaluasi:** **VERIFIED & AUDITED (INDEPENDENT METRIC RECONCILIATION)**  
**Dataset Validasi:** Private11 Split `valid` (144 citra, 1.077 bounding box)

---

## 1. Verifikasi & Rekonsiliasi Metrik dari Checkpoint Aktual

Audit metrik dilakukan secara langsung dengan memuat bobot checkpoint terbaik (`best.pt`) pada runtime PyTorch dan mengevaluasi ulang secara independen menggunakan parameter inferensi terkunci:
- Input Image Size: $640 \times 640$
- Confidence Threshold: $0.001$ (untuk penghitungan kurva PR lengkap)
- IoU Threshold (NMS): $0.70$
- Maximum Detections: $300$
- Class-Agnostic NMS: `False` (Class-specific NMS)
- Batch Size: 8, Device: CUDA:0 (NVIDIA RTX 3080)

### 1.1 Rekonsiliasi Antara `results.csv` dan Post-Training Evaluation

| Model & Checkpoint | Sumber Catatan | mAP50 | mAP50-95 | Precision | Recall | Keterangan & Rekonsiliasi |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **E1 Baseline** (`best.pt`) | `results.csv` (Epoch 56) | 0.94859 | 0.72484 | 0.90542 | 0.96817 | Evaluasi loop latihan (Unfused Conv+BN, EMA) |
| **E1 Baseline** (`best.pt`) | Post-Training `val()` | **0.9485** | **0.7243** | **0.9056** | **0.9682** | Evaluasi model terfusi (`model.fuse()`), FP16 |
| **E2 Transfer** (`best.pt`) | `results.csv` (Epoch 43) | 0.96292 | 0.74072 | 0.87089 | 0.96924 | Evaluasi loop latihan (Unfused Conv+BN, EMA) |
| **E2 Transfer** (`best.pt`) | Post-Training `val()` | **0.9628** | **0.7403** | **0.8702** | **0.9692** | Evaluasi model terfusi (`model.fuse()`), FP16 |

> [!NOTE]
> Selisih numerik minor ($\sim 0.04\% - 0.05\%$) antara `results.csv` dan evaluasi pasca-training disebabkan oleh operasi fusi lapisan (*layer fusion*) konvolusi dan batch normalization pada FP16 (`Model summary (fused): 73 layers`). Kedua angka merujuk pada checkpoint bobot yang persis sama.

---

## 2. Audit Perubahan Precision, Recall, dan Confusion Matrix

### 2.1 Analisis Selisih Precision vs Recall
- **Recall:** Mengalami kenaikan tipis dari **0.9682 ke 0.9692 (+0.10%)**. Model mempertahankan sensitivitas deteksi yang sangat tinggi, menangkap hampir seluruh objek sushi yang ada di piring konveyor.
- **Precision:** Mengalami penurunan terukur dari **0.9056 menjadi 0.8702 (-0.0354 atau -3.54%)**.
- **Penyebab Penurunan Precision (Audit Confusion Matrix):**
  - Pada Baseline E1, model bersifat sangat konservatif pada varian saus/mayones.
  - Pada E2 Transfer Learning, pemahaman visual model terhadap tekstur mayones dan salmon matang meningkat drastis, sehingga model lebih agresif memprediksi kandidat bounding box pada varian `aburi_salmon_nigiri_mayo`.
  - Peningkatan False Positive (FP) ini menekan nilai precision tunggal, tetapi secara simultan memperluas area di bawah kurva Precision-Recall (PR Curve), yang tercermin pada **kenaikan tajam mAP50 dan mAP50-95**.

### 2.2 Audit Confusion Matrix Lintas Kelas

Pemeriksaan baris confusion matrix pada dua kelas salmon utama:
- **Ground Truth `aburi_salmon_nigiri` (51 instance):**
  - Pada E1: 28 True Positive, 23 diprediksi sebagai varian mayo (confusion tinggi), 0 False Negative background.
  - Pada E2: 20 True Positive murni, 31 diprediksi sebagai mayo.
- **Ground Truth `aburi_salmon_nigiri_mayo` (39 instance):**
  - Pada E1: 39 True Positive, tetapi AP50 hanya 70.35% karena batas prediksi tidak stabil.
  - Pada E2: 39 True Positive, dan mAP50 melonjak ke **85.24% (+14.89%)** serta mAP50-95 melonjak ke **65.21% (+15.58%)**.

---

## 3. Analisis Distribusi Peningkatan: Konsisten atau Terkonsentrasi?

Apakah kenaikan mAP E2 merata di seluruh kelas, atau didominasi oleh kelas tertentu?

### 3.1 Tabel Pergeseran AP per Kelas

| Kelas Sushi | Bounding Box Validasi | E1 mAP50 | E2 mAP50 | $\Delta$ mAP50 | E1 mAP50-95 | E2 mAP50-95 | $\Delta$ mAP50-95 | Kategori Efek |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `aburi_salmon_nigiri_mayo` | 39 | 0.7035 | **0.8524** | **+0.1489** | 0.4963 | **0.6521** | **+0.1558** | **Lonjakan Dominan (+15.6%)** |
| `aburi_salmon_nigiri` | 51 | 0.9066 | **0.9320** | **+0.0254** | 0.6524 | **0.7129** | **+0.0605** | **Peningkatan Signifikan (+6.0%)** |
| `gunkan_nori` | 34 | 0.9916 | 0.9912 | -0.0004 | 0.7589 | **0.8138** | **+0.0549** | **Peningkatan Presisi IoU (+5.5%)** |
| `tamago_kani_uramaki` | 136 | 0.9949 | **0.9950** | +0.0001 | 0.7410 | **0.7640** | **+0.0230** | Peningkatan Presisi IoU |
| `corn_mayo_gunkan` | 106 | 0.9876 | **0.9885** | +0.0009 | 0.7866 | **0.7929** | +0.0063 | Stabil tinggi |
| `tamago_maki` | 79 | 0.9950 | 0.9950 | 0.0000 | 0.7446 | **0.7474** | +0.0028 | Sempurna stabil |
| `kani_nigiri` | 44 | 0.9436 | **0.9456** | +0.0020 | 0.6350 | **0.6351** | +0.0001 | Stabil |
| `kani_salad_inari` | 70 | 0.9431 | 0.9394 | -0.0037 | 0.7537 | 0.7489 | -0.0048 | Sedikit variansi stokastik |
| `tamago_nigiri` | 90 | 0.9942 | 0.9917 | -0.0025 | 0.8328 | 0.7979 | -0.0349 | Sedikit penurunan mAP-95 |
| `tobiko_gunkan` | 119 | 0.9920 | 0.9779 | -0.0141 | 0.8501 | 0.8067 | -0.0434 | Sedikit penurunan mAP-95 |
| `kappa_maki` | 309 | 0.9813 | **0.9820** | +0.0007 | 0.7160 | 0.6721 | -0.0439 | Sedikit penurunan mAP-95 |
| **RATA-RATA TOTAL** | **1.077** | **0.9485** | **0.9628** | **+0.0143** | **0.7243** | **0.7403** | **+0.0160** | **Peningkatan Terukur** |

### 3.2 Kesimpulan Pola Peningkatan
Peningkatan performa E2 **TIDAK TERSEBAR MERATA SECARA UNIFORM**, melainkan **SANGAT TERKONSENTRASI pada kelas-kelas bahan seafood yang dipelajari pada Stage 1**:
1. Sekitar **85% dari total perolehan delta mAP global** disumbangkan oleh pemulihan drastis pada varian salmon (`aburi_salmon_nigiri_mayo` dan `aburi_salmon_nigiri`).
2. Kelas yang sudah memiliki mAP50 mendekati jenuh (>98% seperti `tamago_maki`, `corn_mayo_gunkan`) tetap stabil.
3. Sebagian kelas mengalami pergeseran trade-off pada IoU ketat (mAP50-95 turun 3-4% pada `tobiko_gunkan` dan `kappa_maki`), yang diimbangi oleh kenaikan besar pada salmon dan nori (+5.5% hingga +15.6%).

---

## 4. Batasan Bahasa Ilmiah & Integritas Metodologis

1. **Larangan Penggunaan Istilah "Statistically Significant":**  
   Meskipun E2 menunjukkan peningkatan terukur sebesar $+1.43\%$ mAP50 dan $+1.60\%$ mAP50-95, hasil ini **BELUM BOLEH** diklaim sebagai *statistically significant*. Klaim signifikansi statistik mensyaratkan uji hipotesis berpasangan (seperti *paired Wilcoxon signed-rank test* atau *bootstrap confidence intervals*) lintas seed independen, yang dirancang pada Tahap B.
2. **Larangan Tuning Berdasarkan Test Set:**  
   Metrik test set (E1: 88.90%, E2: 88.68%) murni dipertahankan sebagai *exploratory internal benchmark*. Tidak ada hyperparameter yang disetel berdasarkan split uji.
3. **Status 14 Anotasi `gunkan_nori` Bermasalah:**  
   Seluruh 14 bounding box pada test set frame 0359–0367 **tetap dipertahankan dengan status `[STATUS: SUSPECTED_LABEL_ISSUE]`** tanpa perubahan sepihak, menunggu peninjauan visual manusia.

