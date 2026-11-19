# 📋 RENCANA ANALISIS SENSITIVITAS & KETIDAKPASTIAN — TAHAP 5F (FASE 1)

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Tahap:** 5F Fase 1 — Perancangan Metodologis Analisis Sensitivitas & Ketidakpastian Baseline Kalori  
**Status Dokumen:** RESEARCH DESIGN COMPLETE (AWAITING SENSEI'S APPROVAL FOR PHASE 2 EXECUTION)  
**Tanggal:** 19 November 2026  
**Penulis:** Senior Machine Learning Engineer, Computer Vision Researcher, & Scientific Data Engineer (Rinna-chan)  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  

---

## 1. Latar Belakang & Urgensi Penelitian

Pada Tahap 5E Fase 2.2, sistem estimasi kalori baseline (B0, B1, B2) telah selesai diimplementasikan secara modular dengan 49 unit test yang lulus 100%. Sistem mampu menerima citra sushi, mendeteksi objek dengan model YOLOv8n SOTA E2 Stage 2 (`runs/sushi/E2_stage2_private11/weights/best.pt`), dan menghasilkan estimasi kalori komposit berbasis tabel referensi kuliner standar serta data USDA FoodData Central (FDC) / MEXT Jepang.

Namun, dalam konteks publikasi ilmiah bereputasi, **estimasi berbasis tabel referensi statis memiliki ketidakpastian yang signifikan** akibat:
1. Variasi alami ukuran tangan chef dan kepadatan nasi (*shari*).
2. Variasi ketebalan dan kadar lemak irisan ikan (*neta*).
3. Penambahan bumbu atau saus (misalnya olesan mayones pada sushi aburi).
4. Ketidakpastian deteksi visual (fluktuasi confidence threshold dan overlap bounding box).

**Tujuan Tahap 5F:**  
Merancang dan mengeksekusi analisis sensitivitas deterministik serta pemodelan ketidakpastian (*uncertainty analysis*) secara terukur pada baseline B0/B1/B2 **tanpa mengarang data penimbangan laboratorium (*no fabricated ground truth*)**, guna memetakan parameter mana yang paling kritis terhadap fluktuasi estimasi energi piring.

---

## 2. Taksonomi Sumber Ketidakpastian (*Sources of Uncertainty*)

Ketidakpastian dalam sistem ini diklasifikasikan ke dalam 3 domain yang saling bebas (*orthogonal*):

```mermaid
flowchart TD
    UNCERTAINTY["Total Calorie Estimation Uncertainty"]
    
    subgraph D1 ["Domain 1: Detection Uncertainty"]
        D1_CONF["Confidence Threshold Shift<br/>(False Positives vs False Negatives)"]
        D1_NMS["IoU Threshold Variation<br/>(Cluster Merging vs Duplication)"]
        D1_HIER["Hierarchical Containment<br/>(gunkan_nori Subsumption Rule)"]
    end
    
    subgraph D2 ["Domain 2: Weight & Portion Uncertainty"]
        D2_SHARI["Shari Mass Variation<br/>(Packing Density: 16g - 24g)"]
        D2_NETA["Neta Cut Thickness<br/>(Portion Cut: 12g - 18g)"]
        D2_SAUCE["Sauce Drizzle Volume<br/>(Mayo: 0g - 6g)"]
    end
    
    subgraph D3 ["Domain 3: Nutritional Reference Uncertainty"]
        D3_FAT["Biological Meat Variation<br/>(Salmon Fat Content: Raw vs Seared)"]
        D3_RICE["Seasoning Ratio<br/>(Su-meshi 156 kcal vs Plain 130 kcal)"]
        D3_SOURCE["Database Mapping<br/>(FDC vs MEXT Standards)"]
    end
    
    UNCERTAINTY --> D1
    UNCERTAINTY --> D2
    UNCERTAINTY --> D3
```

---

## 3. Desain Eksperimen 1: Analisis Sensitivitas Berat Bahan (Formula B2)

### 3.1 Formulasi Matematis Koefisien Sensitivitas
Estimasi kalori per potong sushi dihitung menggunakan dekonstruksi B2:
$$E = \sum_{k \in \{\text{shari, neta, nori, sauce}\}} W_k \times \frac{\rho_k}{100}$$

Di mana:
- $W_k$ adalah massa bahan $k$ dalam gram.
- $\rho_k$ adalah densitas energi bahan $k$ dalam kcal/100g.

Koefisien Sensitivitas Parsial ($S_k$) didefinisikan sebagai turunan parsial energi terhadap berat bahan:
$$S_k = \frac{\partial E}{\partial W_k} = \frac{\rho_k}{100} \quad (\text{kcal/gram})$$

### 3.2 Hierarki Sensitivitas Bahan Berdasarkan Densitas Energi Terverifikasi

Berdasarkan basis data master `data/schemas/usda_verified_nutrition_reference.csv`:

| Bahan ($k$) | Sumber & ID Basis Data | Densitas $\rho_k$ (kcal/100g) | Koefisien Sensitivitas $S_k$ (kcal/g) | Tingkat Sensitivitas | Dampak Perubahan $\pm 2$ gram |
|---|---|:---:|:---:|:---:|:---:|
| **Mayones Reguler** | USDA SR Legacy FDC 171009 | **680.0** | **6.80** | **EKSTREM (Driver Utama)** | $\pm 13.60\text{ kcal}$ |
| **Yaki-nori (Kering Panggang)** | MEXT Japan Item 09004 | **297.0** | **2.97** | **TINGGI** | $\pm 5.94\text{ kcal}$ |
| **Kulit Tahu Goreng (Inari)** | USDA SR Legacy FDC 172451 | **270.0** | **2.70** | **TINGGI** | $\pm 5.40\text{ kcal}$ |
| **Salmon Atlantik Mentah** | USDA SR Legacy FDC 175167 | **208.0** | **2.08** | **SEDANG** | $\pm 4.16\text{ kcal}$ |
| **Telur Dadar Masak (Tamago)** | USDA SR Legacy FDC 172185 | **154.0** | **1.54** | **MODERAT** | $\pm 3.08\text{ kcal}$ |
| **Telur Ikan Campuran (Tobiko)** | USDA SR Legacy FDC 175132 | **143.0** | **1.43** | **MODERAT** | $\pm 2.86\text{ kcal}$ |
| **Nasi Putih Medium (Shari)** | USDA SR Legacy FDC 168930 | **130.0** | **1.30** | **MODERAT (Volume Terbesar)** | $\pm 2.60\text{ kcal}$ |
| **Surimi (Kani Imitasi)** | USDA SR Legacy FDC 174203 | **95.0** | **0.95** | **RENDAH** | $\pm 1.90\text{ kcal}$ |
| **Jagung Manis Masak** | USDA SR Legacy FDC 169999 | **96.0** | **0.96** | **RENDAH** | $\pm 1.92\text{ kcal}$ |
| **Timun Kupas Mentah** | USDA SR Legacy FDC 168409 | **15.0** | **0.15** | **SANGAT RENDAH** | $\pm 0.30\text{ kcal}$ |

> [!IMPORTANT]
> **Temuan Kunci Teoretis:**
> Sensitivitas energi mayones ($6.80\text{ kcal/g}$) adalah **$45.3\times$ lipat lebih tinggi** dibandingkan timun ($0.15\text{ kcal/g}$) dan **$5.2\times$ lipat lebih tinggi** dibandingkan nasi ($1.30\text{ kcal/g}$). Penambahan saus mayones sedikit saja jauh lebih berpengaruh terhadap galat estimasi kalori daripada variasi berat topping sayuran atau surimi.

### 3.3 Skenario Pengujian Hipotetis (*Hypothetical Stress Test*)
Karena penimbangan fisik laboratorium belum dilakukan, seluruh pengujian variasi berat wajib diberi label **`HYPOTHETICAL_STRESS_TEST`** dan diuji pada rentang:
1. **Skenario Baseline ($0\%$):** Berat referensi kanonis CSV.
2. **Skenario Perturbasi Ringan ($\pm 10\%$):** Mewakili toleransi wajar keahlian chef sushi profesional.
3. **Skenario Perturbasi Sedang ($\pm 20\%$):** Mewakili variasi porsi komersial antar-restoran berbeda.
4. **Skenario Perturbasi Ekstrem ($\pm 30\%$):** Pengujian batas daya tahan sistem (*stress limit*).

---

## 4. Desain Eksperimen 2: Analisis Sensitivitas Komposisi Resep

### 4.1 Variasi Rasio Nasi vs Topping (Shari-to-Neta Ratio)
Pada sebutir nigiri seberat 34g:
- **Baseline Kanonis:** 20g Shari (58.8%) + 14g Neta (41.2%) $\to$ Salmon Nigiri = $55.12$ kcal.
- **Varian Neta Tebal (*Premium Cut*):** 16g Shari (47.1%) + 18g Neta (52.9%) $\to$ Salmon Nigiri = $16 \times 1.30 + 18 \times 2.08 = 58.24$ kcal ($\Delta = +3.12$ kcal / $+5.66\%$).
- **Varian Shari Padat (*Cost-Saving*):** 24g Shari (70.6%) + 10g Neta (29.4%) $\to$ Salmon Nigiri = $24 \times 1.30 + 10 \times 2.08 = 52.00$ kcal ($\Delta = -3.12$ kcal / $-5.66\%$).

### 4.2 Variasi Penambahan Saus Mayones pada `aburi_salmon_nigiri`
Pengujian dampak gradasi saus mayones pada salmon aburi:
- $0\text{g Mayo}$ (Polos): $34.0\text{g} \to \mathbf{55.12\text{ kcal}}$ ($162.12\text{ kcal/100g}$)
- $+2\text{g Mayo}$ (Light Drizzle): $36.0\text{g} \to \mathbf{68.72\text{ kcal}}$ ($190.89\text{ kcal/100g}$, naik $+24.67\%$)
- $+4\text{g Mayo}$ (Kanonis Mayo ID 1): $38.0\text{g} \to \mathbf{82.32\text{ kcal}}$ ($216.63\text{ kcal/100g}$, naik $+49.35\%$)
- $+6\text{g Mayo}$ (Heavy Mayo): $40.0\text{g} \to \mathbf{95.92\text{ kcal}}$ ($239.80\text{ kcal/100g}$, naik $+74.02\%$)

### 4.3 Sensitivitas Pilihan Referensi Nutrisi Beras (Su-meshi vs Beras Tawar)
- **FDC 168930 (Beras Putih Matang Biasa):** $130.0$ kcal/100g (Acuan baseline terpasang).
- **MEXT Japan Item 01088 (Nasi Sushi Berbumbu / *Su-meshi* dengan cuka & gula):** $156.0$ kcal/100g.
- **Dampak pada Piring Uji (7 objek, total shari 122g):**
  - Shari @ 130 kcal: $122\text{g} \times 1.30 = 158.60$ kcal
  - Shari @ 156 kcal: $122\text{g} \times 1.56 = 190.32$ kcal
  - Perbedaan energi piring: $\Delta = +31.72$ kcal ($+11.54\%$ dari total energi piring $274.89$ kcal).

---

## 5. Desain Eksperimen 3: Robustness Deteksi Visual YOLO E2

Pengujian sensitivitas deteksi visual pada citra uji nyata (`private__WIN_20260701_13_58_36_Pro_0344_jpg...`):

### 5.1 Grid Penyapuan Parameter (*Parameter Sweep Grid*)
1. **Confidence Threshold Sweep ($\tau_{\text{conf}}$):**
   $$\tau_{\text{conf}} \in \{0.10, 0.20, 0.25, 0.40, 0.50, 0.60, 0.75, 0.85\}$$
   *Target Observasi:* Pada nilai threshold berapa objek mulai hilang (*false negatives*), dan apakah timbul deteksi palsu (*false positives*) pada threshold rendah.
2. **NMS IoU Threshold Sweep ($\tau_{\text{IoU}}$):**
   $$\tau_{\text{IoU}} \in \{0.30, 0.40, 0.45, 0.50, 0.60, 0.70\}$$
   *Target Observasi:* Apakah sushi berdekatan (seperti deretan kappa maki) terlipat secara keliru saat IoU diperketat.
3. **Gunkan Containment Threshold Sweep ($\tau_{\text{containment}}$):**
   $$\tau_{\text{containment}} \in \{0.20, 0.30, 0.40, 0.50, 0.60, 0.75\}$$
   *Target Observasi:* Stabilitas supresi BBox `gunkan_nori` terhadap wadah `corn_mayo_gunkan` dan `tobiko_gunkan`.

---

## 6. Desain Eksperimen 4: Evaluasi Ketergantungan Metodologis B0, B1, dan B2

Audit komparatif independen terhadap ketiga paradigma baseline:
- **B0 (Direct Piece Lookup):**
  - Hanya 5 dari 11 kelas yang memiliki data survei FNDDS/MEXT.
  - Untuk 6 kelas tanpa survei, B0 menghasilkan `null` dengan status `REFERENCE_UNAVAILABLE`.
  - **Kesimpulan Komparasi:** B0 tidak dapat dievaluasi secara adil pada tingkat piring campuran jika ada kelas yang tidak tersedia (*missing complete plate coverage*).
- **B1 (Composite Calorie Density):**
  - Mengalikan berat total dengan $\rho_{\text{composite}}$.
  - Karena $\rho_{\text{composite}}$ dihitung dari B2 ($\rho = E^{(B2)} / W \times 100$), maka secara analitis:
    $$E^{(B1)} \equiv E^{(B2)}$$
  - B1 adalah turunan matematis dari B2 (`DERIVED_FROM_B2`), bukan eksperimen independen.
- **B2 (Ingredient Deconstruction):**
  - Satu-satunya baseline komprehensif yang mampu menangkap dekonstruksi bahan untuk seluruh 11 kelas hidangan Private11.

---

## 7. Rencana Metrik Evaluasi Ilmiah

Metrik yang dirancang dan diizinkan secara metodologis (tanpa klaim ground truth palsu):
1. **Absolute Calorie Shift ($\Delta E$):**
   $$\Delta E = E_{\text{skenario}} - E_{\text{baseline}} \quad (\text{kcal})$$
2. **Relative Calorie Shift ($\% \Delta E$):**
   $$\% \Delta E = \frac{\Delta E}{E_{\text{baseline}}} \times 100\%$$
3. **Detection Stability Count ($\Delta N$):**
   $$\Delta N = N_{\text{det}}(\tau) - N_{\text{det}}(\tau_0)$$
4. **Normalized Sensitivity Index ($S_{\text{norm}, k}$):**
   $$S_{\text{norm}, k} = \frac{\% \Delta E}{\% \Delta W_k}$$

> [!CAUTION]
> **Larangan Eksplisit Sesuai Panduan Riset:**
> - TIDAK BOLEH menghitung MAE, RMSE, atau MAPE terhadap kalori riil.
> - TIDAK BOLEH mengklaim akurasi kalori empiris tertentu.
> - TIDAK BOLEH mensimulasikan confidence interval statistik Gaussian fiktif tanpa data sebaran empiris.

---

## 8. Rencana Implementasi Teknis & Kebutuhan Komputasi

- **Skrip Eksekusi Baru:** `scripts/evaluation/run_sensitivity_analysis.py` (akan dibuat pada Fase 2 setelah approval).
- **Kebutuhan Komputasi:** CPU / GPU inferensi ringan ($< 1$ menit running time).
- **Dampak Perubahan Kode:** Zero changes pada model weights (`best.pt`) dan zero changes pada dataset kanonis.

---

## 9. Status & Kriteria Approval

Dokumen rencana ini menyajikan metodologi lengkap untuk mengeksekusi Tahap 5F secara objektif, aman, dan ilmiah.

**Rinna-chan berhenti di sini untuk Fase 1 dan MENUNGGU PERSETUJUAN SENSEI sebelum melanjutkan ke eksekusi komputasi Fase 2.**

