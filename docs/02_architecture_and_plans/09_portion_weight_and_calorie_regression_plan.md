# RENCANA PENELITIAN REGRESI BERAT PORSI DAN ESTIMASI KALORI SUSHI
**Protokol Metodologis Komparasi 3 Pendekatan Regresi & Evaluasi Group-Aware**

**Peran:** Senior Machine Learning Researcher & Scientific Validation Engineer  
**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra Menggunakan Deteksi dan Regresi Porsi (Opsi C)  
**Dokumen:** Desain Arsitektur Regresi & Metodologi Validasi Kalori  
**Tanggal:** 17 November 2026  
**Status:** **DESIGNED & AUDITED (NO UNVERIFIED PHYSICAL CLAIMS)**

---

## 1. Kerangka Konseptual Pipeline Opsi C

Pipeline lengkap estimasi kalori pada Sushi AI Opsi C dirumuskan dalam hubungan fungsional multi-tahap:

$$\text{Citra Input } I \xrightarrow[\text{E2 Transfer}]{\text{Deteksi 2D}} \{\text{Class } c_i, \text{BBox } \mathbf{b}_i\} \xrightarrow{\text{Regresi Porsi}} \hat{W}_i \xrightarrow[\text{Komposisi USDA}]{\text{Estimasi Kalori}} \hat{E}_i$$

Total energi kalori dari suatu piring atau sajian sushi dihitung dari akumulasi $N$ objek yang terdeteksi:
$$\hat{E}_{\text{total}} = \sum_{i=1}^{N} \hat{W}_i \times \frac{\text{kcal\_per\_100g}(c_i)}{100}$$

---

## 2. Tiga Metode Regresi Pembanding (Benchmarking Framework)

Untuk menguji apakah fitur citra benar-benar memberikan nilai tambah dibanding estimasi tabel naif, dirancang tiga metode pembanding:

### 2.1 Metode 1: Baseline Rata-rata per Kelas (Naive Class-Average Baseline)
- **Mekanisme:** Menggunakan nilai rata-rata empiris tetap ($\mu_c$) untuk setiap kelas sushi $c$:
  $$\hat{W}_{i}^{(\text{M1})} = \mu_c \times q_i$$
  di mana $q_i$ adalah jumlah potongan sushi di dalam bounding box, dan $\mu_c$ diambil dari standar industri (misal: Nigiri standar $\approx 35\text{g}$, Gunkan $\approx 38\text{g}$, Maki $\approx 20\text{g}$ per potong).
- **Keunggulan:** Sangat sederhana, tidak memerlukan kalibrasi kamera, tidak terpengaruh noise piksel.
- **Kelemahan:** Mengabaikan variasi porsi aktual antar-koki, variasi ukuran potongan ikan, dan ketebalan saus.

### 2.2 Metode 2: Regresi Geometri & Metadata Skala (Geometric Ellipsoid Approximation)
- **Mekanisme:** Memanfaatkan dimensi bounding box 2D ($w_{\text{px}}, h_{\text{px}}$) yang dikonversi ke satuan milimeter nyata melalui faktor skala penanda fisik ($s = \text{px}/\text{mm}$ dari ArUco marker atau diameter piring):
  $$L = \frac{\max(w_{\text{px}}, h_{\text{px}})}{s}, \quad W = \frac{\min(w_{\text{px}}, h_{\text{px}})}{s}$$
  Tinggi objek ($H$) diperkirakan dari rasio aspek tipikal kelas atau sudut kamera $\theta$:
  $$H \approx \alpha_c \times W$$
  Volume diperkirakan menggunakan model semi-elipsoida, dan massa diproyeksikan dengan densitas semu $\rho_c$ ($\approx 1.15 - 1.25\text{ g/cm}^3$ untuk sushi nasi padat):
  $$\hat{W}_{i}^{(\text{M2})} = \left( \frac{\pi}{6} \cdot L \cdot W \cdot H \right) \times \rho_c$$
- **Keunggulan:** Berlandaskan prinsip fisika dan geometri optik, lebih tahan terhadap domain shift warna.
- **Kelemahan:** Sangat sensitif terhadap akurasi estimasi tinggi $H$ dan kalibrasi skala $s$.

### 2.3 Metode 3: Regresi Berbasis Fitur Visual & Machine Learning (Visual Embedding ML)
- **Mekanisme:** Mengekstraksi vektor representasi visual $d$-dimensi ($\mathbf{z}_i \in \mathbb{R}^{d}$) dari lapisan *neck* (SPPF / C2f) model YOLOv8 (dari checkpoint `E2_stage2_private11/weights/best.pt`), digabungkan dengan fitur geometri $(w, h, \text{area}, \text{aspect\_ratio})$ dan one-hot encoding kelas $c$:
  $$\mathbf{x}_i = [\mathbf{z}_i \,\|\, w_{\text{px}} \,\|\, h_{\text{px}} \,\|\, A_{\text{px}} \,\|\, \mathbf{c}_i]$$
  Model regressor non-linear (Extra Trees Regressor atau XGBoost Regressor) dilatih untuk memetakan $\mathbf{x}_i \to \hat{W}_i$:
  $$\hat{W}_{i}^{(\text{M3})} = f_{\text{ML}}(\mathbf{x}_i; \mathbf{\Theta})$$
- **Keunggulan:** Mampu menangkap fitur non-geometri seperti ketebalan topping, persebaran mayones, dan densitas visual.
- **Kelemahan:** Memerlukan dataset ground truth fisik tertimbang yang cukup besar agar tidak overfit.

---

## 3. Analisis Kelayakan Pendekatan Berdasarkan Fitur yang Tersedia

| Aspek / Kebutuhan Fitur | Status pada Dataset Saat Ini (`Private11`) | Status pada Rencana `SushiPortion-Bench` | Kelayakan Metode |
| :--- | :---: | :---: | :--- |
| **Bounding Box 2D ($x, y, w, h$)** | **Tersedia (100%)** | Tersedia | Metode 1, 2, 3 Layak |
| **Timbangan Fisik (Gram)** | **TIDAK TERSEDIA (0%)** | **Direncanakan (Skala 0.1g)** | M2 & M3 **Hold** hingga data ditimbang |
| **Skala Metrik Fisik (px/mm)** | Tidak ada penanda (markerless) | Tersedia (ArUco 50mm) | M2 murni layak pada Bench baru |
| **Fitur Visual Embeddings** | **Tersedia (Backbone E2)** | Tersedia (Backbone E2) | M3 siap pipeline kodenya |

---

## 4. Protokol Evaluasi Bebas Kebocoran: Group-Aware Cross-Validation

> [!IMPORTANT]
> **Larangan Evaluasi K-Fold Acak Tradisional (Data Leakage Risk):**  
> Apabila citra sushi dari video yang sama dibagi secara acak ke dalam train dan test fold regresi, model akan menghafal piring yang sama pada frame berikutnya (*temporal leakage*).  
> **Protokol Wajib:** Evaluasi regresi **wajib menggunakan Group-Aware Validation** berbasis `session_id`:
> - **Leave-One-Session-Out Cross-Validation (LOSO-CV):**  
>   Data dilatih pada $K-1$ sesi akuisisi, dan diuji pada 1 sesi yang sama sekali belum pernah dilihat oleh model.
> - **GroupKFold ($K=5$):**  
>   Memastikan seluruh frame dari satu piring/sesi hanya berada di dalam satu split (train atau test).

---

## 5. Metrik Evaluasi Regresi Berat dan Propagasi Error Kalori

### 5.1 Metrik Evaluasi Berat (Massa Gram)
$$\text{MAE}_{\text{weight}} = \frac{1}{M}\sum_{j=1}^{M} \left| W_j - \hat{W}_j \right| \quad (\text{gram})$$
$$\text{RMSE}_{\text{weight}} = \sqrt{\frac{1}{M}\sum_{j=1}^{M} (W_j - \hat{W}_j)^2} \quad (\text{gram})$$
$$\text{MAPE}_{\text{weight}} = \frac{1}{M}\sum_{j=1}^{M} \frac{\left| W_j - \hat{W}_j \right|}{W_j} \times 100\%$$

### 5.2 Metrik Evaluasi Energi Kalori (Kilokalori)
$$\text{MAE}_{\text{kcal}} = \frac{1}{M}\sum_{j=1}^{M} \left| E_j - \hat{E}_j \right| \quad (\text{kcal})$$
$$\text{RMSE}_{\text{kcal}} = \sqrt{\frac{1}{M}\sum_{j=1}^{M} (E_j - \hat{E}_j)^2} \quad (\text{kcal})$$

### 5.3 Penalti Generalisasi Lintas Sesi (Cross-Session Generalization Penalty)
Mengukur ketahanan model saat diuji di luar sesi pelatihan:
$$\text{Penalty}_{\text{session}} = \text{MAE}_{\text{cross-session}} - \text{MAE}_{\text{within-session}}$$

---

## 6. Pembatas Keamanan & Integritas Publikasi

1. **Larangan Klaim Tanpa Timbangan Fisik:**  
   Dilarang mempublikasikan atau mengeklaim nilai akurasi regresi berat maupun MAE kalori sebelum model diuji pada data penimbangan fisik nyata (`measured_ground_truth`).
2. **Kemandirian Deteksi vs Regresi:**  
   Keberhasilan deteksi objek E2 (mAP50 96.28%) adalah capaian tahap visi komputer 2D. Regresi berat dan kalori adalah tahap terpisah yang menuntut validasi metrologi fisik.
3. **Status Saat Ini:**  
   Desain penelitian dan protokol regresi telah selesai dirumuskan secara komprehensif. Sesuai batasan, sistem berhenti di sini (**STOP**) dan menunggu arahan pengguna selanjutnya.

