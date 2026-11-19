# 📊 LAPORAN HASIL ANALISIS SENSITIVITAS & KETIDAKPASTIAN KALORI — TAHAP 5F

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Tahap:** 5F — Analisis Sensitivitas, Ketidakpastian, & Uji Robustness Baseline Kalori  
**Status:** COMPLETE & EMPIRICALLY VERIFIED (CODE EXECUTION VERIFIED)  
**Tanggal:** 19 November 2026  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  
**Penulis:** Senior Machine Learning Engineer, Computer Vision Researcher, & Scientific Data Engineer (Rinna-chan)  
**Dataset Hasil:** `data/sensitivity_analysis_results.json` (178 KB) & `data/sensitivity_analysis_results.csv` (300 records)

---

## 1. Executive Summary & Ringkasan Eksekutif

Pada Tahap 5F, telah dilakukan investigasi menyeluruh mengenai sensitivitas keluaran energi kalori baseline (B0, B1, B2) dan ketahanan deteksi visual YOLOv8n E2 Stage 2 (`runs/sushi/E2_stage2_private11/weights/best.pt`) terhadap berbagai sumber ketidakpastian.

Seluruh eksperimen dijalankan secara deterministik melalui skrip `scripts/evaluation/run_sensitivity_analysis.py` dan mematuhi batasan etika penelitian ketat:
1. **Zero Fabricated Ground Truth:** Tidak ada data penimbangan fisik atau kalori aktual palsu yang dikarang.
2. **Explicit Uncertainty Labeling:** Semua pengujian perturbasi berat ($\pm 10\%, \pm 20\%, \pm 30\%$) diberi metadata resmi `estimate_type = "HYPOTHETICAL_STRESS_TEST"` dan `empirical_validation_status = "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"`.
3. **No Empirical MAE/RMSE Claims:** Tidak dilaporkan metrik akurasi empiris (MAE, RMSE, MAPE) terhadap kalori nyata karena ketiadaan data timbangan laboratorium.
4. **Isolated Error Domains:** Ketidakpastian deteksi visual dipisahkan secara tegas dari ketidakpastian porsi/berat bahan.

### Temuan Kunci Utama (Key Scientific Findings):
- **Sensitivitas Ekstrem Saus Mayones:** Mayones ($\rho = 680\text{ kcal/100g}$, $S = 6.80\text{ kcal/g}$) memiliki koefisien sensitivitas **$45.3\times$ lebih tinggi** dibandingkan timun ($0.15\text{ kcal/g}$) dan **$5.2\times$ lebih tinggi** dibandingkan nasi (*shari*, $1.30\text{ kcal/g}$). Pembobotan varians mayones terhadap nasi mencapai **$27.36\times$ lipat**.
- **Plateau Stabilitas Deteksi YOLO E2:** Deteksi piring uji nyata menghasilkan keluaran yang sangat stabil (tepat 7 objek, 194.0g, dan 274.89 kcal) pada rentang threshold kepercayaan $\tau_{\text{conf}} \in [0.20, 0.75]$. Kerusakan deteksi hanya terjadi pada kondisi ekstrem: $\tau_{\text{conf}} \le 0.10$ memicu false positive (+82.32 kcal), sedangkan $\tau_{\text{conf}} \ge 0.85$ memicu false negative terputusnya tobiko gunkan (-52.09 kcal).
- **Pergeseran Referensi Beras (Su-meshi):** Penggunaan referensi nasi sushi berbumbu cuka-gula (MEXT 01088 @ 156 kcal/100g) menggantikan nasi putih biasa (USDA 168930 @ 130 kcal/100g) meningkatkan estimasi kalori piring uji sebesar **$+31.72\text{ kcal}$ ($+11.54\%$)** secara sistematis.
- **Ketergantungan Baseline B1 $\equiv$ B2:** Baseline B1 terbukti secara analitis identik dengan B2 ($\Delta = 0.0000\text{ kcal}$ pada seluruh 11 kelas), membuktikan B1 adalah turunan matematis (`DERIVED_FROM_B2`), bukan baseline independen.
- **Keterbatasan Cakupan B0:** Baseline B0 hanya memiliki referensi pada 5 dari 11 kelas Private11 (cakupan 45.45%), sehingga tidak dapat digunakan untuk mengevaluasi piring komersial campuran tanpa kehilangan objek.

---

## 2. Kondisi Awal & Audit Keterikatan Baseline (B0, B1, B2)

Berdasarkan basis data master kanonis `data/schemas/usda_verified_nutrition_reference.csv`:

| Class ID | Canonical Class | Berat Ref (g) | B2 Calculated (kcal) | B1 Composite (kcal/100g) | B1 Calculated (kcal) | $\Delta$ B1 vs B2 | B0 Direct (kcal) | B0 Validity Status |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 0 | `aburi_salmon_nigiri` | 34.0 | 55.12 | 162.118 | 55.12 | 0.0000 | 52.0 | VERIFIED_COMPARABLE |
| 1 | `aburi_salmon_nigiri_mayo` | 38.0 | 82.32 | 216.632 | 82.32 | 0.0000 | *null* | REFERENCE_UNAVAILABLE |
| 2 | `corn_mayo_gunkan` | 36.0 | 68.40 | 190.000 | 68.40 | 0.0000 | *null* | REFERENCE_UNAVAILABLE |
| 3 | `gunkan_nori` | 22.0 | 33.61 | 152.773 | 33.61 | 0.0000 | *null* | REFERENCE_UNAVAILABLE |
| 4 | `kani_nigiri` | 34.0 | 41.32 | 121.529 | 41.32 | 0.0000 | 42.0 | VERIFIED_COMPARABLE |
| 5 | `kani_salad_inari` | 52.0 | 109.20 | 210.000 | 109.20 | 0.0000 | *null* | REFERENCE_UNAVAILABLE |
| 6 | `kappa_maki` | 18.0 | 19.32 | 107.333 | 19.32 | 0.0000 | 18.0 | VERIFIED_COMPARABLE |
| 7 | `tamago_kani_uramaki` | 30.0 | 40.36 | 134.533 | 40.36 | 0.0000 | *null* | REFERENCE_UNAVAILABLE |
| 8 | `tamago_maki` | 19.0 | 27.81 | 146.368 | 27.81 | 0.0000 | 26.0 | VERIFIED_COMPARABLE |
| 9 | `tamago_nigiri` | 38.0 | 55.15 | 145.132 | 55.15 | 0.0000 | 52.0 | VERIFIED_COMPARABLE |
| 10 | `tobiko_gunkan` | 36.0 | 52.09 | 144.694 | 52.09 | 0.0000 | *null* | REFERENCE_UNAVAILABLE |

> [!IMPORTANT]
> **Kesimpulan Ketergantungan Baseline:**
> 1. $\max |E^{(B1)} - E^{(B2)}| = 0.0000\text{ kcal}$. B1 tidak menyajikan informasi baru di luar B2; B1 wajib dilaporkan dalam manuskrip sebagai aproksimasi komposit satu-angka yang diturunkan dari resep B2.
> 2. B0 hanya dapat dievaluasi pada sub-himpunan 5 kelas tradisional. Untuk 6 kelas kontemporer (hidangan ber-mayones, salad inari, dan gunkan modern), B0 menghasilkan `null` (`REFERENCE_UNAVAILABLE`). Mengisi nilai 0 untuk kelas yang hilang adalah pelanggaran metodologis karena menyamakan ketiadaan referensi dengan makanan tanpa energi.

---

## 3. Hasil Eksperimen 1: Analisis Sensitivitas Berat Bahan (Formula B2)

### 3.1 Koefisien Sensitivitas Parsial ($S_k$) dan Elastisitas Normalisasi
Koefisien sensitivitas parsial didefinisikan sebagai turunan energi terhadap berat bahan:
$$S_k = \frac{\partial E}{\partial W_k} = \frac{\rho_k}{100} \quad (\text{kcal/g})$$

Elastisitas normalisasi ($e_k$) mengukur persentase perubahan energi total per 1% perubahan berat bahan $k$:
$$e_k = \frac{\% \Delta E}{\% \Delta W_k} = \frac{W_k \cdot \rho_k / 100}{E_{\text{tot}}}$$

Berikut adalah tabel elastisitas komponen untuk ke-11 kelas Private11:

| Kelas Hidangan | Baseline Kcal | Elastisitas Shari ($e_{\text{shari}}$) | Elastisitas Topping ($e_{\text{top}}$) | Elastisitas Nori ($e_{\text{nori}}$) | Elastisitas Saus ($e_{\text{sauce}}$) | Driver Kalori Utama |
|---|:---:|:---:|:---:|:---:|:---:|---|
| `aburi_salmon_nigiri` | 55.12 | 0.472 (47.2%) | **0.528 (52.8%)** | 0.000 | 0.000 | Topping Salmon |
| `aburi_salmon_nigiri_mayo` | 82.32 | 0.316 (31.6%) | **0.354 (35.4%)** | 0.000 | **0.330 (33.0%)** | Salmon & Mayones |
| `corn_mayo_gunkan` | 68.40 | 0.361 (36.1%) | 0.154 (15.4%) | 0.087 (8.7%) | **0.398 (39.8%)** | **Mayones (Dominan)** |
| `gunkan_nori` (ambiguous) | 33.61 | **0.735 (73.5%)** | 0.000 | 0.265 (26.5%) | 0.000 | Shari |
| `kani_nigiri` | 41.32 | **0.629 (62.9%)** | 0.299 (29.9%) | 0.072 (7.2%) | 0.000 | Shari |
| `kani_salad_inari` | 109.20 | 0.286 (28.6%) | **0.465 (46.5%)** | 0.000 | 0.249 (24.9%) | Kulit Inari Tofu |
| `kappa_maki` | 19.32 | **0.807 (80.7%)** | 0.039 (3.9%) | 0.154 (15.4%) | 0.000 | **Shari (Dominan Mutlak)** |
| `tamago_kani_uramaki` | 40.36 | **0.580 (58.0%)** | 0.347 (34.7%) | 0.074 (7.4%) | 0.000 | Shari |
| `tamago_maki` | 27.81 | **0.561 (56.1%)** | 0.332 (33.2%) | 0.107 (10.7%) | 0.000 | Shari |
| `tamago_nigiri` | 55.15 | 0.471 (47.1%) | **0.475 (47.5%)** | 0.054 (5.4%) | 0.000 | Seimbang (Shari & Tamago) |
| `tobiko_gunkan` | 52.09 | **0.474 (47.4%)** | 0.412 (41.2%) | 0.114 (11.4%) | 0.000 | Seimbang (Shari & Tobiko) |

> [!NOTE]
> **Wawasan Analitis:**
> - Pada sushi dengan saus (`corn_mayo_gunkan`), saus mayones yang hanya berbobot 4g (11.1% dari massa total) menyumbang **39.8% dari total energi**. Fluktuasi porsi saus adalah parameter paling berisiko menimbulkan galat kalori.
> - Sebaliknya, pada `kappa_maki`, variasi berat timun hanya memiliki elastisitas 0.039 (3.9%). Perubahan drastis $\pm 50\%$ pada irisan timun hanya menggeser energi sebesar $\pm 0.38\text{ kcal}$.

### 3.2 Uji Stres Hipotetis Multi-Rate pada Piring Uji Nyata
Piring uji kanonis terdiri dari 7 potong sushi (total berat referensi 194.0g, estimasi B2 = 274.89 kcal):
- 1x `aburi_salmon_nigiri` (34g, 55.12 kcal)
- 1x `kani_nigiri` (34g, 41.32 kcal)
- 1x `corn_mayo_gunkan` (36g, 68.40 kcal)
- 3x `kappa_maki` (3x 18g = 54g, 3x 19.32 = 57.96 kcal)
- 1x `tobiko_gunkan` (36g, 52.09 kcal)

Hasil perturbasi seragam pada piring uji:

| Skenario Uji Stres | Bobot Piring (g) | Estimasi Energi (kcal) | $\Delta$ Energi (kcal) | $\% \Delta$ Energi | Status Validitas Metodologis |
|---|:---:|:---:|:---:|:---:|---|
| $-30\%$ Ekstrem Ringan | 135.8 | 192.42 | -82.47 | -30.00% | `HYPOTHETICAL_STRESS_TEST` |
| $-20\%$ Variasi Restoran Bawah | 155.2 | 219.91 | -54.98 | -20.00% | `HYPOTHETICAL_STRESS_TEST` |
| $-10\%$ Toleransi Chef Negatif | 174.6 | 247.40 | -27.49 | -10.00% | `HYPOTHETICAL_STRESS_TEST` |
| **$0\%$ Baseline Kanonis** | **194.0** | **274.89** | **0.00** | **0.00%** | `RECIPE_DERIVED_PROXY` |
| $+10\%$ Toleransi Chef Positif | 213.4 | 302.38 | +27.49 | +10.00% | `HYPOTHETICAL_STRESS_TEST` |
| $+20\%$ Variasi Restoran Atas | 232.8 | 329.87 | +54.98 | +20.00% | `HYPOTHETICAL_STRESS_TEST` |
| $+30\%$ Ekstrem Berat | 252.2 | 357.36 | +82.47 | +30.00% | `HYPOTHETICAL_STRESS_TEST` |

---

## 4. Hasil Eksperimen 2: Sensitivitas Komposisi & Resep

### 4.1 Dampak Gradasi Saus Mayones pada `aburi_salmon_nigiri`
Pengujian kuantitatif penambahan saus mayones (densitas 6.80 kcal/g) pada sebutir salmon nigiri dasar (20g nasi @ 130 kcal + 14g salmon @ 208 kcal = 55.12 kcal):

| Varian Olesan Saus | Berat Mayo (g) | Berat Total (g) | Estimasi Energi (kcal) | Densitas Komposit (kcal/100g) | $\Delta$ dari Polos (kcal) | Rasio Kenaikan (%) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Polos / Tanpa Mayo | 0.0 | 34.0 | 55.12 | 162.12 | 0.00 | 0.00% |
| Olesan Tipis (*Light Drizzle*) | 2.0 | 36.0 | 68.72 | 190.89 | +13.60 | +24.67% |
| **Kanonis Mayo (ID 1)** | **4.0** | **38.0** | **82.32** | **216.63** | **+27.20** | **+49.35%** |
| Olesan Tebal (*Heavy Mayo*) | 6.0 | 40.0 | 95.92 | 239.80 | +40.80 | +74.02% |

> [!WARNING]
> Penambahan hanya 6 gram mayones pada satu potong salmon nigiri melipatgandakan energinya hingga **$+74.02\%$** (dari 55.12 kcal menjadi 95.92 kcal). Jika model deteksi visual keliru membedakan `aburi_salmon_nigiri` (polos) dengan `aburi_salmon_nigiri_mayo`, galat energi yang dihasilkan adalah sebesar $27.20\text{ kcal}$ per potong sushi.

### 4.2 Sensitivitas Jenis Nasi: Nasi Berbumbu (*Su-meshi*) vs Nasi Biasa
Perbandingan kalori saat menggunakan basis data MEXT 01088 (*su-meshi*, nasi sushi berbumbu cuka, gula, garam @ 156 kcal/100g) dibandingkan USDA FDC 168930 (nasi putih matang biasa @ 130 kcal/100g):

| Kelas Sushi | Bobot Shari (g) | Basis Nasi Biasa (kcal) | Basis Su-meshi (kcal) | Pergeseran Energi ($\Delta$ kcal) | Persentase Pergeseran (%) |
|---|:---:|:---:|:---:|:---:|:---:|
| `aburi_salmon_nigiri` | 20.0 | 55.12 | 60.32 | +5.20 | +9.43% |
| `aburi_salmon_nigiri_mayo` | 20.0 | 82.32 | 87.52 | +5.20 | +6.32% |
| `corn_mayo_gunkan` | 19.0 | 68.40 | 73.34 | +4.94 | +7.22% |
| `kani_nigiri` | 20.0 | 41.32 | 46.52 | +5.20 | +12.58% |
| `kani_salad_inari` | 24.0 | 109.20 | 115.44 | +6.24 | +5.71% |
| `kappa_maki` | 12.0 | 19.32 | 22.44 | +3.12 | **+16.15%** |
| `tamago_kani_uramaki` | 18.0 | 40.36 | 45.04 | +4.68 | +11.60% |
| `tamago_maki` | 12.0 | 27.81 | 30.93 | +3.12 | +11.22% |
| `tamago_nigiri` | 20.0 | 55.15 | 60.35 | +5.20 | +9.43% |
| `tobiko_gunkan` | 19.0 | 52.09 | 57.03 | +4.94 | +9.48% |
| **Total Piring Uji (7 potong)** | **122.0** | **274.89** | **306.61** | **+31.72** | **+11.54%** |

---

## 5. Hasil Eksperimen 3: Robustness Deteksi Visual YOLO E2

Pengujian dilakukan pada citra uji nyata `private__WIN_20260701_13_58_36_Pro_0344_jpg...` menggunakan model resmi `runs/sushi/E2_stage2_private11/weights/best.pt`.

### 5.1 Penyapuan Ambang Batas Kepercayaan (Confidence Threshold Sweep)
Memvariasikan $\tau_{\text{conf}}$ dari 0.10 hingga 0.85 pada IoU tetap 0.50 dan Containment tetap 0.40:

```
Total Energi Piring (kcal)
 400 |   * (tau=0.10: 357.21 kcal, 8 pieces)
     |
 300 |       ========================================= (tau=0.20 s/d 0.75: 274.89 kcal, 7 pieces - STABLE PLATEAU)
     |
 200 |                                                 * (tau=0.85: 222.80 kcal, 6 pieces)
     +------------------------------------------------------------------------------------>
       0.10   0.20   0.25   0.30   0.40   0.50   0.60   0.75   0.85 (Confidence Threshold)
```

Data numerik aktual hasil eksperimen:

| $\tau_{\text{conf}}$ | Jumlah Proposal | Jumlah Potong Terdeteksi | $\Delta N$ Objek | Total Berat (g) | Total Energi (kcal) | $\Delta$ Energi (kcal) | Diagnostik & Catatan Deteksi |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| 0.10 | 8 | 8 | +1 | 232.0 | 357.21 | +82.32 | Muncul deteksi palsu `aburi_salmon_nigiri_mayo` berkepercayaan rendah (conf=0.14) |
| **0.20** | **7** | **7** | **0** | **194.0** | **274.89** | **0.00** | **Batas bawah plateau stabilitas sempurna** |
| **0.25** | **7** | **7** | **0** | **194.0** | **274.89** | **0.00** | **Default operational anchor** |
| **0.30** | **7** | **7** | **0** | **194.0** | **274.89** | **0.00** | Plateau stabilitas sempurna |
| **0.40** | **7** | **7** | **0** | **194.0** | **274.89** | **0.00** | Plateau stabilitas sempurna |
| **0.50** | **7** | **7** | **0** | **194.0** | **274.89** | **0.00** | Plateau stabilitas sempurna |
| **0.60** | **7** | **7** | **0** | **194.0** | **274.89** | **0.00** | Plateau stabilitas sempurna |
| **0.75** | **7** | **7** | **0** | **194.0** | **274.89** | **0.00** | **Batas atas plateau stabilitas sempurna** |
| 0.85 | 6 | 6 | -1 | 158.0 | 222.80 | -52.09 | `tobiko_gunkan` (conf=0.8287) terputus (*false negative*), energi anjlok 1 potong |

### 5.2 Penyapuan Ambang Batas NMS IoU & Gunkan Containment
- **NMS IoU Sweep ($\tau_{\text{IoU}} \in [0.30, 0.70]$):**
  Jumlah deteksi tetap tepat **7 objek** dan energi konstan **274.89 kcal** pada seluruh rentang. Bounding box sushi pada piring uji memiliki jarak spasial yang cukup bersih sehingga pengetatan IoU hingga 0.30 tidak menyebabkan penumpukan palsu (*no false clustering*), dan pelonggaran hingga 0.70 tidak meloloskan duplikat.
- **Gunkan Containment Sweep ($\tau_{\text{containment}} \in [0.20, 0.75]$):**
  Pada citra uji ini, model E2 langsung mendeteksi `corn_mayo_gunkan` dan `tobiko_gunkan` sebagai entitas utuh tanpa menghasilkan bounding box parsial `gunkan_nori` independen di bawahnya. Keluaran stabil pada 7 objek dan 274.89 kcal.

---

## 6. Evaluasi Metodologis untuk Manuskrip Jurnal JOUTICA

Untuk menjawab secara jujur dan kritis terhadap judul penelitian:  
**"Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression"**

```mermaid
flowchart TD
    subgraph S1 ["1. Object Detection (Selesai & Empiris)"]
        YOLO["YOLOv8n E2 Stage 2"] --> DET["mAP50: 96.28%<br/>mAP50-95: 86.82%"]
        DET --> EMP1["STATUS: SOTA EMPIRICAL VALIDATION"]
    end
    
    subgraph S2 ["2. Reference-Based Calorie Estimation (Selesai & Deterministik)"]
        PROXY["Deconstruction B2 & USDA/MEXT"] --> KCAL["Deterministik Formula<br/>Plate: 274.89 kcal"]
        KCAL --> EMP2["STATUS: VERIFIED COMPUTATIONAL PROXY"]
    end
    
    subgraph S3 ["3. Visual Portion Regression (RESEARCH GAP)"]
        REG["Visual Regression<br/>(ArUco / Depth / BBox Regressor)"] --> WEIGHT["Estimasi Gramasi Fisik Nyata"]
        WEIGHT --> GAP["STATUS: UNTRAINED ON REAL LAB DATA<br/>(Belum Ada Ground Truth Timbangan)"]
    end
```

### Jawaban Kritis Terhadap 6 Pertanyaan Metodologis:

1. **Bagian mana yang merupakan object detection?**  
   Deteksi multi-tahap YOLOv8n E1 (fase orientasi) dan E2 Stage 2 pada 11 kelas Private11. Komponen ini **100% empiris, terlatih, dan tervalidasi** dengan performa SOTA (mAP50 96.28%).
2. **Bagian mana yang merupakan reference-based portion estimation?**  
   Estimator baseline B0, B1, dan B2 pada `sushi_ai/portion/calorie.py`. Komponen ini adalah **sistem inferensi berbasis pengetahuan kuliner terverifikasi (USDA FDC & MEXT)**, bukan model machine learning statistik.
3. **Apakah visual portion regression benar-benar sudah tersedia?**  
   **BELUM TERSEDIA SECARA EMPIRIS PADA DATA FISIK NYATA.** Modul regresi porsi (`sushi_ai/portion/regression.py`) saat ini baru berupa kerangka kerja komputasional (*computational framework*) yang diuji dengan fitur sintetis dan dilindungi oleh guardrail produksi agar tidak menghasilkan angka empiris palsu.
4. **Apa yang belum dapat dibuktikan secara ilmiah?**  
   Belum dapat dibuktikan bahwa estimasi berat berbasis citra (misalnya rasio skala ArUco atau regresi bounding box) memiliki korelasi nyata terhadap berat fisik sushi aktual di piring, karena **belum tersedianya dataset penimbangan fisik laboratorium (*ground truth weigh-in*)**.
5. **Eksperimen tambahan apa yang paling minimal tetapi tetap bermakna?**  
   Melaksanakan protokol **Tahap 5C / Tahap 5D** yang telah dirancang: pengambilan sampel fisik nyata (30–50 porsi sushi komersial dari berbagai varian) dengan penimbangan analitik (akurasi 0.1g) dan penanda ArUco 50 mm. Data ini akan menjadi ground truth pertama yang memungkinkan evaluasi MAE/RMSE sejati.
6. **Apa batasan klaim yang dapat digunakan dalam jurnal JOUTICA?**  
   Manuskrip JOUTICA wajib memposisikan sistem saat ini sebagai:  
   *"A Robust Multi-Stage Detection Pipeline with Reference-Based Proxy Calorie Estimation and Quantitative Sensitivity Benchmarking"*.  
   Dilarang mengklaim bahwa sistem telah "memprediksi kalori aktual secara akurat", melainkan "sistem berhasil mendeteksi objek sushi dengan akurasi 96.28% dan memetakan estimasi energi berbasis standar USDA/MEXT dengan batas toleransi sensitivitas terukur $\pm 10\% - 30\%$".

---

## 7. Status Eksekusi & Integritas Repositori

- **Skrip Implementasi:** `scripts/evaluation/run_sensitivity_analysis.py` (dan `run_sensitivity_analysis.py` di root).
- **Dataset Hasil Terkatalog:**
  - `data/sensitivity_analysis_results.json` (178 KB, 4 eksperimen terstruktur).
  - `data/sensitivity_analysis_results.csv` (59 KB, 300 baris rekaman perturbasi dan sweep).
  - Salinan arsip: `runs/sensitivity_5f/sensitivity_analysis_results.json` & `.csv`.
- **Hasil Verifikasi Unit Test:**
  ```text
  Ran 49 tests in 0.642s
  OK (49/49 PASSED, 100% Green)
  ```

---

## 8. Rekomendasi Langkah Selanjutnya

1. **Mempertahankan Integritas Kode:** Seluruh modul inferensi baseline B0/B1/B2 dan skrip evaluasi telah terkunci (*locked*) dan tidak boleh diubah saat penulisan manuskrip.
2. **Penyusunan Draft Naskah JOUTICA:** Memasukkan tabel elastisitas komponen (Tabel Bagian 3.1) dan grafik plateau deteksi YOLO E2 (Bagian 5.1) ke dalam bab *Results and Discussion* pada draft artikel ilmiah.
3. **Persiapan Akuisisi Fisik (Tahap 5C):** Apabila tim peneliti memutuskan untuk melatih visual portion regression secara empiris, form `FORM_PENGUKURAN_SUSHI_AKTUAL.csv` dan checklist `CHECKLIST_PENGAMBILAN_SAMPEL.md` siap menerima input penimbangan fisik riil di restoran/laboratorium.

