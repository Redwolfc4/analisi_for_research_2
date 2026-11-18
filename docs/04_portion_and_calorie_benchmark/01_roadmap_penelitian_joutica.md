# ROADMAP PENELITIAN JOUTICA: ESTIMASI KALORI SUSHI BERBASIS CITRA
**Rencana Induk Publikasi Ilmiah Jurnal Nasional Terakreditasi (JOUTICA)**

**Judul Target Naskah:**  
*"Evaluation of Image-Based Sushi Calorie Estimation Using Hierarchical Detection and Portion Regression"*  
**Jurnal Sasaran:** JOUTICA (Jurnal Informatika Universitas Nurul Jadid) / Akreditasi SINTA  
**Bidang Fokus:** Visi Komputer, Pengenalan Pola, Estimasi Nutrisi Dietetik Berbasis AI  
**Tanggal Penyusunan:** 17 November 2026  
**Status Naskah:** Tahap Eksperimen Deteksi Selesai (E1 & E2 Validated) $\to$ Memasuki Tahap 5 (Ground Truth & Regresi)

---

## 1. Posisi Strategis & Novelty Ilmiah Penelitian

### 1.1 Kesenjangan Penelitian (Research Gap)
Banyak penelitian estimasi kalori makanan berbasis citra hanya memperlakukan makanan sebagai klasifikasi kelas tunggal atau mengasumsikan berat porsi konstan (*flat portion assumption*). Pada makanan multi-komponen kompleks seperti sushi:
1. Terjadi oklusi dan hierarki antara komponen bahan (*topping* ikan, rumput laut *nori*, kepalan nasi *shari*, saus).
2. Terdapat variasi gramatur porsi nyata yang signifikan antar-koki (*chef-to-chef variability*).
3. Penentuan kalori yang mengalikan label kelas dengan tabel referensi tanpa estimasi massa fisik menghasilkan galat (*error*) di atas 25–40%.

### 1.2 Kebaruan (Novelty) yang Ditawarkan
1. **Arsitektur Deteksi Hirarkis (Opsi C):** Mengintegrasikan pra-pelatihan representasi bahan baku laut (*Public10 Pre-training*) dengan adaptasi hidangan (*Private11 Fine-tuning*), memecahkan masalah ambiguitas visual pada kelas sulit (seperti `aburi_salmon_nigiri_mayo` dengan peningkatan mAP50 $+14.89\%$).
2. **Protokol Regresi Porsi Berbasis Geometri dan Visual:** Menghubungkan fitur bounding box 2D, skala metrik fisik ArUco, dan embedding visual deep learning ke bobot timbangan nyata.
3. **Audit Integritas Data & Anti-Leakage:** Menerapkan evaluasi berbasis kelompok (*Group-Aware Evaluation / Leave-One-Session-Out*) untuk mencegah ilusi akurasi akibat korelasi temporal frame video (*temporal frame correlation*).

---

## 2. Peta Jalan Metodologis (Methodological Roadmap)

```
┌────────────────────────────────────────────────────────────────────────┐
│ TAHAP 1–2: KURASI DATASET & DESAIN ARSITEKTUR OPSI C                   │
│ - Audit dataset Private11 (11 kelas) dan Public10 (10 bahan)           │
│ - Formulasi matematis volume quasi-elipsoida dan dekomposisi kalori    │
│ [STATUS: SELESAI & TERVERIFIKASI]                                      │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│ TAHAP 3: EKSEKUSI DETEKSI BASELINE E1 VS TRANSFER LEARNING E2          │
│ - Baseline E1: 60 Epoch Private11 (Val mAP50: 94.85%, mAP50-95: 72.43%)│
│ - E2 Stage 1: Pre-training Public10 (Val mAP50: 97.26%, mAP-95: 85.39%)│
│ - E2 Stage 2: Fine-tuning Private11 (Val mAP50: 96.28%, mAP-95: 74.03%)│
│ [STATUS: SELESAI & CHECKPOINT AMAN]                                    │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│ TAHAP 4 & 4.5: AUDIT INTEGRITAS & DIAGNOSTIK KELAS                     │
│ - Investigasi 14 anotasi gunkan_nori (suspected_label_issue)           │
│ - Audit transfer bobot: 349/355 tensor (98.3%) ditransfer utuh         │
│ - Desain uji stabilitas multi-seed (seed 42, 100, 2026)                │
│ [STATUS: SELESAI & DOKUMEN LENGKAP]                                    │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│ TAHAP 5 (SAAT INI): IMPLEMENTASI SUSHIPORTION-BENCH & PIPELINE REGRESI │
│ - Desain dataset ground truth fisik timbangan 0.1g (SushiPortion-Bench)│
│ - Validasi referensi energi USDA FoodData Central                      │
│ - Penyiapan skrip ekstraksi fitur (backbone E2) dan 3 model regresi    │
│ - SOP akuisisi penimbangan fisik (Tri-angle + ArUco 50mm)              │
│ [STATUS: DIKERJAKAN — NO UNVERIFIED PHYSICAL CLAIMS]                   │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│ TAHAP 6: AKUISISI DATA PENIMBANGAN FISIK LAB (TIMBANGAN 0.1G)          │
│ - Pengambilan foto multi-sudut (90°, 45°, 15°) piring sushi nyata       │
│ - Penimbangan dekonstruktif (total, nasi, lauk, saus)                  │
│ [STATUS: PENDING APPROVAL & ALAT FISIK]                                │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│ TAHAP 7: TRAINING REGRESI & EVALUASI KALORI BEBAS LEAKAGE              │
│ - Komparasi: Baseline Mean vs Geometri vs Extra Trees/XGBoost          │
│ - Evaluasi Leave-One-Session-Out Cross-Validation (LOSO-CV)            │
│ [STATUS: PENDING TAHAP 6]                                              │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│ TAHAP 8: PENYUSUNAN NASKAH JURNAL JOUTICA & SUBMISI                    │
│ - Penulisan IMRAD, diagram arsitektur, kurva perbandingan E1/E2        │
│ - Tabel propagasi error kalori dan analisis keterbatasan               │
│ [STATUS: TARGET AKHIR RISET]                                           │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Struktur Artikel Ilmiah untuk Jurnal JOUTICA

Naskah dirancang mengikuti format IMRAD (*Introduction, Methods, Results, and Discussion*):

1. **Title, Abstract & Keywords:**  
   Fokus pada *Hierarchical Transfer Learning*, *Portion Weight Regression*, dan *Cross-Session Validation*.
2. **1. Pendahuluan (Introduction):**  
   Urgensi pemantauan asupan nutrisi otomatis pada penderita penyakit metabolik (diabetes, hipertensi), kelemahan estimasi porsi manual, dan hipotesis transfer learning bahan baku.
3. **2. Metode Penelitian (Methodology):**  
   - 2.1 Akuisisi Dataset & Skema SushiPortion-Bench (Tri-angle capture, ArUco fiducial).
   - 2.2 Arsitektur Deteksi Dua Tahap (YOLOv8n Transfer Learning Public10 $\to$ Private11).
   - 2.3 Analisis Transfer Tensor (Backbone/Neck 319 tensor transfer vs Head adaptation).
   - 2.4 Model Regresi Porsi (Class-Average, Geometri Semi-Elipsoida, Extra Trees/XGBoost).
   - 2.5 Dekomposisi Resep & Pemetaan USDA FoodData Central.
   - 2.6 Protokol Evaluasi Bebas Kebocoran (GroupKFold & LOSO-CV).
4. **3. Hasil dan Pembahasan (Results and Discussion):**  
   - 3.1 Evaluasi Deteksi 2D: Baseline E1 vs Transfer Learning E2 ($+1.43\%$ mAP50, $+15.6\%$ pada kelas salmon mayo).
   - 3.2 Analisis Anomali Anotasi: Pembuktian spektrogram RGB pada mislabeling `gunkan_nori`.
   - 3.3 Evaluasi Regresi Berat: MAE & RMSE massa gram pada SushiPortion-Bench.
   - 3.4 Evaluasi Propagasi Error Kalori: MAE kilokalori dan korelasi pearson terhadap berat terukur.
   - 3.5 Analisis Biaya Komputasi & Efisiensi Hardware.
5. **4. Keterbatasan Penelitian (Limitations):**  
   Transparansi ilmiah terkait korelasi temporal frame video konveyor, ketiadaan sensor kedalaman LiDAR aktif, dan perlunya kalibrasi timbangan berkala.
6. **5. Kesimpulan & Saran (Conclusion & Future Work):**  
   Rangkuman kontribusi dan rencana ekspansi ke 3D mesh reconstruction.

---

## 4. Antisipasi Pertanyaan Reviewer Ilmiah (Reviewer Defense Matrix)

| Potensi Pertanyaan Reviewer | Strategi Pertahanan Ilmiah & Bukti yang Disediakan |
| :--- | :--- |
| *"Apakah kenaikan mAP E2 signifikan atau hanya variansi acak?"* | Disiapkan protokol paired multi-seed ($\mathcal{S}=\{42, 100, 2026\}$) dan pembuktian bahwa kenaikan mAP50-95 terkonsentrasi kuat pada fitur salmon yang dipelajari pada Stage 1. |
| *"Apakah frame video menyebabkan kebocoran data (data leakage)?"* | Diakui secara eksplisit sebagai keterbatasan Private11; pembagian evaluasi regresi diwajibkan menggunakan *Group-Aware Validation* berdasarkan `session_id`. |
| *"Bagaimana membuktikan regresi berat akurat tanpa mengarang data?"* | Memisahkan status data secara tegas (`measured_ground_truth` vs `proxy_baseline`). Kode regresi siap dieksekusi hanya jika timbangan fisik telah diisi. |
| *"Apakah nilai kalori divalidasi dengan kalorimeter bom?"* | Transparansi penuh: kalori berasal dari dekomposisi massa terukur dikalikan profil kepadatan energi USDA FDC terverifikasi, bukan kalorimetri bom langsung. |

---

## 5. Jadwal & Milestone Eksekusi

- **Milestone 1 (Deteksi & Benchmark Visi Komputer):** 100% Selesai (E1 & E2 Checkpoints siap).
- **Milestone 2 (Pipeline & SOP SushiPortion-Bench):** Tahap 5 (Selesai pada turn ini).
- **Milestone 3 (Akuisisi Timbangan Fisik):** Tahap 6 (Menunggu penimbangan sampel fisik).
- **Milestone 4 (Regresi & Evaluasi Akhir):** Tahap 7.
- **Milestone 5 (Drafting Naskah & Submisi JOUTICA):** Tahap 8.

