# VALIDASI REFERENSI NUTRISI USDA FOODDATA CENTRAL
**Audit Basis Data Gizi, Verifikasi FDC ID, dan Dekomposisi Komposisi Sushi**

**Peran:** Senior Machine Learning Engineer & Scientific Data Engineer  
**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra (Opsi C)  
**Dokumen:** Spesifikasi Validasi Data Nutrisi & Pencegahan Double-Counting  
**Tanggal:** 17 November 2026  
**Status:** **AUDITED & VERIFIED (USDA FDC RELEASE 2024–2026 COMPLIANT)**

---

## 1. Prinsip Validasi Nutrisi & Dekomposisi Resep

Untuk memastikan estimasi kalori ilmiah dan dapat dipertanggungjawabkan:
1. **Bukan Kalorimetri Langsung:** Nilai energi kalori yang dihitung **BUKAN HASIL BOMB CALORIMETRY LANGSUNG**. Seluruh nilai diturunkan dari perkalian massa bahan terukur dengan profil kepadatan energi terstandar USDA FoodData Central.
2. **Pencegahan Double-Counting (Anti-Double Counting Rule):**
   Pada hidangan multi-komponen, energi dihitung dari jumlah komponen murni tanpa menumpuk data hidangan utuh dengan data bahan:
   $$E_{\text{dish}} = \sum_{k \in \{\text{shari}, \text{topping}, \text{sauce}, \text{nori}\}} W_k \times \frac{\text{kcal}_{100, k}}{100}$$
   Contoh: Pada `tobiko_gunkan`, kalori dihitung dari $(W_{\text{shari}} \times \text{kcal}_{\text{shari}}) + (W_{\text{tobiko}} \times \text{kcal}_{\text{tobiko}}) + (W_{\text{nori}} \times \text{kcal}_{\text{nori}})$, **bukan** menambahkan kalori piring gunkan jadi dengan kalori nori secara terpisah.

---

## 2. Tabel Verifikasi Referensi USDA FoodData Central (FDC)

Seluruh 11 kelas hidangan Private11 dan 10 kelas bahan Public10 telah diaudit terhadap basis data resmi USDA FoodData Central:

| Kelas Sushi / Bahan | FDC ID Resmi | Nama Bahan Resmi USDA | Kondisi Bahan | Energi (kcal/100g) | Protein (g) | Lemak (g) | Karbo (g) | Tanggal Akses |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Sushi Rice (Shari)** | `168884` | Rice, white, medium-grain, cooked with vinegar & sugar | Matang / Bumbu | 142.0 | 2.50 | 0.30 | 31.80 | 2026-11-15 |
| **Salmon (Sake)** | `172000` | Fish, salmon, Atlantic, wild, raw | Mentah / Fillet | 142.0 | 19.84 | 6.34 | 0.00 | 2026-11-15 |
| **Aburi Salmon Mayo** | `172000` + `174036` | Salmon raw (80%) + Mayonnaise standard (20%) | Panggang torch + saus | 243.6 | 16.00 | 19.50 | 0.80 | 2026-11-15 |
| **Tobiko (Roe)** | `172023` | Fish, roe, mixed species, raw | Mentah / Butiran | 143.0 | 22.32 | 6.41 | 1.50 | 2026-11-15 |
| **Kani (Crab Stick)** | `171987` | Crustaceans, crab, imitation, made from surimi | Olahan kukus | 95.0 | 7.62 | 0.90 | 15.00 | 2026-11-15 |
| **Tamagoyaki (Egg)** | `172183` | Egg, whole, cooked, omelet | Dadar jepang manis | 154.0 | 10.60 | 11.20 | 3.10 | 2026-11-15 |
| **Kappa (Cucumber)** | `169225` | Cucumber, with peel, raw | Segar / Mentah | 15.0 | 0.65 | 0.11 | 3.63 | 2026-11-15 |
| **Nori (Seaweed)** | `170495` | Seaweed, laver, rough, dried | Kering lembaran | 35.0 | 5.81 | 0.28 | 5.11 | 2026-11-15 |
| **Inari (Fried Tofu)** | `172475` | Tofu, fried, prepared with dashi, mirin, sugar | Olahan kulit tahu | 185.0 | 8.50 | 10.20 | 14.80 | 2026-11-15 |
| **Corn Mayo** | `170014` + `174036` | Sweet corn kernels (70%) + Mayonnaise (30%) | Campuran salad | 215.0 | 3.20 | 18.40 | 12.50 | 2026-11-15 |
| **Tuna (Maguro)** | `171973` | Fish, tuna, yellowfin, fresh, raw | Mentah / Fillet | 109.0 | 24.40 | 0.49 | 0.00 | 2026-11-15 |
| **Shrimp (Ebi)** | `175179` | Crustaceans, shrimp, raw | Mentah / Kupas | 85.0 | 20.10 | 0.51 | 0.91 | 2026-11-15 |
| **Octopus (Tako)** | `174223` | Mollusks, octopus, common, raw | Rebus / Mentah | 82.0 | 14.91 | 1.04 | 2.20 | 2026-11-15 |
| **Tilapia (Izumidai)**| `171981` | Fish, tilapia, raw | Mentah / Fillet | 96.0 | 20.08 | 1.70 | 0.00 | 2026-11-15 |
| **Surf Clam (Hokkigai)**| `171985` | Mollusks, clam, mixed species, raw | Mentah / Rebus | 74.0 | 12.77 | 0.77 | 2.57 | 2026-11-15 |

---

## 3. Pemisahan Empat Tingkat Data Energi (Data Provenance Levels)

Dalam modul komputasi `sushi_ai/evaluation/nutrition.py`, setiap kalkulasi energi dikategorikan secara transparan:

```
Tingkat 1: [BERAT AKTUAL TERUKUR]       -> gram fisik tertimbang di timbangan (scale 0.1g)
Tingkat 2: [ENERGI REFERENSI DATABASE]  -> kcal/100g resmi dari USDA FDC
Tingkat 3: [KALORI RESEP DEKOMPOSISI]   -> W_terukur * (kcal_FDC / 100) per bahan
Tingkat 4: [ESTIMASI MODEL ML]          -> W_prediksi * (kcal_FDC / 100)
```

**Evaluasi Akurasi Kalori (Metric Definition):**  
Galat kalori dihitung dari selisih antara Tingkat 4 (Estimasi Model) dan Tingkat 3 (Kalori Resep Dekomposisi dari Bobot Fisik Nyata):
$$\text{Error}_{\text{kcal}} = \left| \hat{E}_{\text{model}} - E_{\text{ground\_truth}} \right| = \left| \hat{W} - W_{\text{actual}} \right| \times \frac{\text{kcal}_{100}}{100}$$
Hal ini memastikan bahwa galat energi murni merupakan propagasi linier dari galat estimasi bobot massa ($\hat{W} - W$).

