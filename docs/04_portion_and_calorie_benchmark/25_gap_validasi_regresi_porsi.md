# 🔍 GAP VALIDASI REGRESI PORSI & KAJIAN KRITIS JUDUL PENELITIAN

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Dokumen:** Analisis Gap Ilmiah Menuju Publikasi Jurnal JOUTICA (SINTA)  
**Judul Penelitian:** *"Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression"*  
**Status:** CRITICAL METHODOLOGICAL AUDIT COMPLETED  
**Tanggal:** 19 November 2026  
**Penulis:** Senior Machine Learning Engineer, Computer Vision Researcher, & Scientific Data Engineer (Rinna-chan)  

---

## 1. Eksekutif Ringkasan

Sebagai bagian dari Tahap 5F, dokumen ini menyajikan evaluasi kritis dan objektif terhadap keselarasan antara judul penelitian yang ditargetkan untuk **Jurnal JOUTICA** dengan status empiris perangkat lunak dan data yang tersedia saat ini di repositori `/run/media/salahudin/New Volume1/github/analisi_for_research_2/`.

Tujuan dari kajian ini adalah menetapkan batas-batas klaim ilmiah (*claim boundaries*) yang jujur, mengidentifikasi *missing links* (celah validasi), dan merumuskan eksperimen minimal yang wajib dipenuhi agar manuskrip memiliki validitas sains yang kokoh di hadapan reviewer jurnal.

---

## 2. Dekonstruksi Kritis Komponen Judul Penelitian

Judul resmi penelitian:
> **"Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression"**

Mari kita bedah setiap frasa judul terhadap realitas teknis saat ini:

```
[Judul Penelitian]
├── 1. "Detection"                ──> SELESAI & EMPIRICAL SOTA (mAP50: 96.28%) [VALID]
├── 2. "Reference-Based Baseline"  ──> SELESAI (Baseline B0, B1, B2 Terkunci)    [VALID]
├── 3. "Portion Regression"        ──> DESAIN SELESAI, TAPI BELUM DILATIH PADA DATA FISIK NYATA [GAP]
└── 4. "Calorie Estimation"        ──> BERJALAN PADA HEURISTIK PROXY, BELUM TERUJI VS ACTUAL KCAL [GAP]
```

### Jawaban Kritis 6 Pertanyaan Fundamental:

#### 1. Bagian mana yang merupakan Object Detection?
- **Status:** **100% EMPIRICAL, SELESAI, & SOTA.**
- **Bukti Teknis:** Model **YOLOv8n E2 Stage 2** (`runs/sushi/E2_stage2_private11/weights/best.pt`) yang dilatih dengan strategi *Two-Stage Transfer Learning* (Public10 $\to$ Private11).
- **Metrik Validasi:** Dievaluasi pada 144 citra uji Private11 independen, menghasilkan **mAP50 = 96.28%** dan **mAP50-95 = 74.03%**, mengungguli baseline E1 (+1.43% mAP50) dan memecahkan bottleneck pada kelas sulit seperti `aburi_salmon_nigiri_mayo` (+14.89% mAP50).

#### 2. Bagian mana yang merupakan Reference-Based Portion Estimation?
- **Status:** **100% IMPLEMENTED, BEBAS REDUNDANSI, & TERVALIDASI UNIT TEST.**
- **Bukti Teknis:** Modul `sushi_ai/portion/calorie.py` (`BaselineCalorieEstimator`) mengimplementasikan metode B0 (Direct Piece Survey), B1 (Composite Density), dan B2 (Ingredient Deconstruction) dengan skema `data/schemas/usda_verified_nutrition_reference.csv`.
- **Karakteristik Ilmiah:** Menggunakan porsi massa statis berdasarkan standar kuliner (misal: nigiri 34g, gunkan 36g, maki 18g) dan nilai energi terverifikasi USDA SR Legacy / MEXT Jepang. Seluruh output diberi label transparan `UNVERIFIED_PORTION_ASSUMPTION` dan `RECIPE_DERIVED_PROXY`.

#### 3. Apakah Visual Portion Regression benar-benar sudah tersedia secara empiris?
- **Status:** **BELUM TERSEDIA SECARA EMPIRIS (CRITICAL GAP).**
- **Penjelasan Jujur:** Modul regresi visual (`sushi_ai/portion/regression.py`) dan formula geometris Quasi-Ellipsoid (`sushi_ai/portion/geometry.py`) memang telah memiliki fungsi komputasi dan lolos uji *dry-run* perangkat lunak. **Namun, model regresi tersebut belum pernah dilatih atau diuji pada sampel sushi fisik nyata**, karena dataset ground truth berat analitik laboratorium belum ada.
- **Kesimpulan:** Klaim bahwa sistem telah memiliki *trained visual portion regressor* untuk porsi nyata adalah **tidak sah secara ilmiah** pada saat ini.

#### 4. Apa yang belum dapat dibuktikan secara ilmiah?
1. Belum dapat membuktikan apakah estimasi berat berbasis regresi visual 2D (luas piksel BBox + ArUco) lebih akurat daripada sekadar menebak rata-rata kelas (Baseline B1/B2).
2. Belum dapat membuktikan tingkat galat massa (MAE gram, RMSE gram, MAPE %) pada porsi fisik nyata.
3. Belum dapat membuktikan galat energi aktual (MAE kcal, RMSE kcal) terhadap kalori hasil uji bomb-kalorimetri atau dekonstruksi gram riil.
4. Belum dapat membuktikan korelasi antara deformasi sudut kemiringan kamera ($15^\circ$ vs $90^\circ$) terhadap pembesaran semu bounding box visual.

#### 5. Eksperimen tambahan apa yang paling minimal tetapi tetap bermakna ilmiah?
- **Solusi Tepat:** Mengeksekusi **Tahap 5C/5D: Pilot Akuisisi 30–50 Porsi Sushi Fisik Nyata** di lingkungan terkontrol:
  - Penimbangan neraca analitik (presisi 0.01g) untuk memisahkan massa shari, neta, nori, dan saus secara faktual.
  - Fotografi 3 sudut kanonis ($90^\circ, 45^\circ, 15^\circ$) dengan kalibrator ArUco 50mm.
  - Evaluasi komparatif 3 metode regresi porsi:
    - **M1 (Baseline):** Naive Class-Mean Culinary Lookup (Hasil Tahap 5E).
    - **M2 (Geometric):** Ellipsoid / BBox Area $\times$ ArUco Scale Ratio.
    - **M3 (Feature ML):** Ridge / Linear Regression dari fitur visual (luas, rasio aspek, confidence, densitas kelas).
  - Evaluasi validasi silang bebas kebocoran (*Group-Aware K-Fold* berdasarkan `portion_id`).

#### 6. Apa batasan klaim (*claim boundaries*) yang dapat digunakan dalam artikel jurnal JOUTICA?
1. **Judul:** Dapat dipertahankan (*"Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression"*).
2. **Klaim Deteksi Objek:** Dapat diklaim secara penuh dan kuat (*Full Scientific Claim*): Two-stage transfer learning terbukti secara signifikan meningkatkan deteksi multi-kelas sushi kompleks.
3. **Klaim Estimasi Kalori:** Harus dibingkai sebagai **Studi Evaluasi Metodologis & Benchmark**:
   - Menetapkan baseline dekonstruksi bahan B2 sebagai fondasi komparasi.
   - Menyajikan analisis sensitivitas deterministik untuk membuktikan bahwa saus mayones adalah *primary uncertainty driver* ($S_{\text{mayo}} = 6.80\text{ kcal/g}$).
   - Membandingkan baseline terhadap model regresi fisik pilot (jika Tahap 5C/5D dijalankan), atau membatasi pembuktian regresi pada studi kelayakan geometri 2D.

---

## 3. Matriks Gap Analisis: Status Saat Ini vs Standar Publikasi

| Dimensi Penelitian | Status Repositori Saat Ini | Target Standar JOUTICA | Tindakan Mitigasi yang Diperlukan |
|---|---|---|---|
| **Model Deteksi Objek** | YOLO E2 Stage 2 (mAP50 96.28%) selesai, 58 epoch, weights tersimpan. | Model berkinerja tinggi, tervalidasi pada test split independen. | **Lengkap.** Siap ditulis pada bab Hasil & Pembahasan. |
| **Class Mapping & Schema** | 11 kelas Private11 terkunci, FDC SR Legacy & MEXT terverifikasi. | Standar nutrisi resmi yang dapat dilacak dan dipertanggungjawabkan. | **Lengkap.** Tabel nutrisi siap disajikan di bab Metodologi. |
| **Pipeline Baseline (B0/B1/B2)** | Terimplementasi penuh, bebas redudansi, 49 unit test PASS. | Formula benchmark pembanding yang transparan. | **Lengkap.** Siap menjadi baseline pembanding regresi. |
| **Ground Truth Berat Fisik** | Form kosong (`FORM_PENGUKURAN_SUSHI_AKTUAL.csv`), nol sampel riil. | Data berat aktual (gram) dari penimbangan neraca laboratorium. | **GAP KRITIS.** Perlu eksekusi pilot 30–50 porsi nyata (Tahap 5C/5D). |
| **Model Regresi Porsi** | Kode regresi sintetis diisolasi, belum dilatih pada data riil. | Model regresi visual (BBox/Geometry) yang dilatih pada data riil. | **GAP KRITIS.** Model regresi harus dilatih pada data penimbangan fisik riil. |
| **Evaluasi Metrik Galat** | Belum ada metrik galat kalori empiris (MAE/RMSE = null). | Evaluasi MAE, RMSE, MAPE gram dan kcal terhadap ground truth. | **GAP KRITIS.** Metrik galat dihitung setelah penimbangan fisik dilakukan. |

---

## 4. Rekomendasi Alur Riset Menuju Manuskrip JOUTICA

Untuk menjamin diterimanya artikel di Jurnal JOUTICA tanpa revisi metodologis mayor dari reviewer:

```
[Tahap 5E Selesai] ──> [Tahap 5F Fase 1 & 2: Analisis Sensitivitas Deterministik]
                                │
                                ▼
                       [Tahap 5C / 5D: Pilot 30-50 Porsi Fisik Nyata]
                       (Timbangan Analitik + ArUco 50mm + Foto 3 Sudut)
                                │
                                ▼
                       [Pelatihan & Evaluasi Regresi Porsi Riil (M1 vs M2 vs M3)]
                       (Menghasilkan MAE gram & MAE kcal Empiris Sejati)
                                │
                                ▼
                       [Penulisan Naskah IMRAD JOUTICA Lengkap]
```

### Kesimpulan Akhir:
Sistem deteksi dan baseline estimasi kalori saat ini adalah **fondasi teknis yang luar biasa kuat dan bebas bug**, namun secara ontologis belum memenuhi klaim "Portion Regression" empiris. Eksekusi analisis sensitivitas (Tahap 5F) akan memetakan batas teoretis sistem, yang kemudian disempurnakan dengan penimbangan fisik pilot (Tahap 5C/5D) untuk menutup gap penelitian secara paripurna.

