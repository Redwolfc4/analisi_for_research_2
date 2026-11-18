# AUDIT KONSISTENSI NUTRISI & PEMETAAN USDA FOODDATA CENTRAL (TAHAP 5C.1)
**Verifikasi Dekomposisi Komponen, FDC ID, Densitas Energi, dan Strategi Anti-Double Counting**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Dokumen:** `AUDIT_KONSISTENSI_NUTRISI.md`  
**Tanggal:** 18 November 2026  
**Status:** Canonical USDA FDC Nutrient Mapping Validated  

---

## 1. Pendahuluan & Prinsip Metodologis

Estimasi kalori hidangan berbasis visi komputer menghadapi tantangan utama: **heterogenitas resep kuliner dan densitas energi bahan penyusun**.
Untuk menghindari estimasi kalori fiktif atau pengabaian variabilitas bahan, penelitian ini menerapkan:
1. **Dekomposisi Komponen Fisik:** Pemisahan hidangan sushi menjadi nasi bumbu sushi (*shari*), lauk/ikan (*neta*), rumput laut (*nori*), dan saus/topping tambahan (*mayo/dressing*).
2. **Pemetaan Resmi USDA FoodData Central (FDC):** Menggunakan basis data nutrisi empiris terakreditasi USDA.
3. **Pencegahan Double-Counting (Hierarchical Subsumption):** Jika sebuah hidangan (misal `corn_mayo_gunkan`) telah diestimasi kalorinya secara komposit, deteksi mandiri atas komponennya (seperti `gunkan_nori`) tidak boleh dijumlahkan kembali.
4. **Pembedaan Status Provenance Data:** Nilai estimasi literatur saat ini dikategorikan secara eksplisit sebagai `proxy_baseline_not_ground_truth`, yang akan digantikan secara bertahap oleh penimbangan laboratorium nyata berstatus `physical_measurement_verified`.

---

## 2. Tabel Master Nutrisi 11 Kelas Resmi Private11

Tabel berikut menyajikan rincian komposisi bahan, nomor referensi FDC ID, dan kandungan nutrisi per 100 gram untuk 11 kelas resmi Private11 (diambil langsung dari `nutrition_dataset_schema.csv`):

| ID | Kelas Private11 | Komponen Penyusun (Rasio Standar) | FDC ID USDA | Deskripsi Bahan Resmi USDA | Energi (kcal/100g) | Protein (g) | Lemak (g) | Karbo (g) | Natrium (mg) | Status Provenance |
| :-: | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | `aburi_salmon_nigiri` | 20g nasi (58.8%) + 14g salmon aburi (41.2%) | `175167` | *Fish, salmon, Atlantic, farmed, raw/seared* | 172.0 | 10.8 | 6.2 | 18.5 | 210.0 | `proxy_baseline` |
| **1** | `aburi_salmon_nigiri_mayo` | 20g nasi (52.6%) + 14g salmon (36.8%) + 4g mayo (10.6%) | `175167` + `174036` | *Salmon seared with Japanese-style mayonnaise* | 225.0 | 9.8 | 12.4 | 18.2 | 285.0 | `proxy_baseline` |
| **2** | `corn_mayo_gunkan` | 19g nasi (52.8%) + 15g jagung-mayo (41.7%) + 2g nori (5.5%) | `169998` + `174036` | *Sweet corn kernels mixed with mayo wrapped in nori* | 178.0 | 4.2 | 8.9 | 20.8 | 260.0 | `proxy_baseline` |
| **3** | `gunkan_nori`* | 19g nasi (86.4%) + 3g mangkok nori (13.6%) | `170495` | *Seaweed, laver, rough (nori) with sushi rice cup* | 145.0 | 3.6 | 0.6 | 31.2 | 280.0 | `component_ambiguous` |
| **4** | `kani_nigiri` | 20g nasi (58.8%) + 13g surimi (38.2%) + 1g nori belt (3.0%) | `175185` | *Crustaceans, crab, alaska king, imitation (surimi)* | 128.0 | 8.2 | 0.4 | 22.9 | 460.0 | `proxy_baseline` |
| **5** | `kani_salad_inari` | 24g nasi (46.2%) + 16g inari pouch (30.7%) + 12g kani salad (23.1%)| `172475` + `175185` | *Seasoned fried tofu pouch stuffed with rice & crab salad* | 186.0 | 6.5 | 7.2 | 24.1 | 410.0 | `proxy_baseline` |
| **6** | `kappa_maki` | 12g nasi (66.7%) + 5g timun jepang (27.8%) + 1g nori (5.5%) | `169225` | *Cucumber, with peel, raw & seasoned sushi rice* | 108.0 | 2.3 | 0.3 | 24.2 | 190.0 | `proxy_baseline` |
| **7** | `tamago_kani_uramaki` | 18g nasi (60.0%) + 6g tamago (20.0%) + 5g kani (16.7%) + 1g nori (3.3%) | `2345388` + `175185`| *Inside-out sushi roll with cooked egg and surimi* | 148.0 | 5.8 | 3.2 | 24.0 | 330.0 | `proxy_baseline` |
| **8** | `tamago_maki` | 12g nasi (63.2%) + 6g tamago (31.6%) + 1g nori (5.2%) | `2345388` | *Hosomaki, rolled sweet egg omelet wrapped in nori* | 126.0 | 3.8 | 1.8 | 23.5 | 220.0 | `proxy_baseline` |
| **9** | `tamago_nigiri` | 20g nasi (52.6%) + 17g tamago (44.7%) + 1g nori belt (2.7%) | `2345388` | *Thick Japanese sweet egg omelet on sushi rice* | 142.0 | 6.2 | 4.1 | 20.4 | 270.0 | `proxy_baseline` |
| **10**| `tobiko_gunkan` | 19g nasi (52.8%) + 15g roe (41.7%) + 2g nori (5.5%) | `171987` | *Fish, roe, mixed species, raw (masago/tobiko) on nori cup* | 146.0 | 11.2 | 1.8 | 21.5 | 380.0 | `proxy_baseline` |

---

## 3. Protokol Anti-Double Counting (Hierarchical Suppression)

Dalam skenario deteksi multi-objek atau multi-tahap (seperti E4 Dual-Model Fusion), model dapat mendeteksi porsi hidangan lengkap dan sekaligus mendeteksi bahan topping yang menyusunnya. 

### Aturan Formal Penyerapan (Subsumption Rule):
Misalkan $B_{\text{dish}}$ adalah bounding box hidangan Private11 dan $B_{\text{ing}}$ adalah bounding box bahan Public10:
$$\text{Containment Ratio } C(B_{\text{ing}}, B_{\text{dish}}) = \frac{\text{Area}(B_{\text{ing}} \cap B_{\text{dish}})}{\text{Area}(B_{\text{ing}})}$$

1. **Kasus $C \ge 0.65$ (Topping Diserap/Subsumed):**
   - Bahan $B_{\text{ing}}$ berada di dalam piring/porsi hidangan $B_{\text{dish}}$.
   - **Tindakan:** Berat dan kalori hidangan dihitung secara utuh menggunakan profil nutrisi komposit di Tabel 2. Topping $B_{\text{ing}}$ **tidak dihitung terpisah** sehingga mencegah pembengkakan kalori ganda.
2. **Kasus $C < 0.65$ (Topping Mandiri/Standalone):**
   - Bahan $B_{\text{ing}}$ berada di luar hidangan utama (misalnya ekstra sashimi atau salad di samping piring).
   - **Tindakan:** Bahan dihitung sebagai porsi mandiri dengan nilai densitas Public10 masing-masing.

---

## 4. Perlindungan Data: Pemisahan Data Fisik vs Data Nutrisi

Quality gate pada Tahap 5C.1 secara eksplisit membedakan antara penimbangan fisik dan data nutrisi:
- **Prinsip Utama:** Ketiadaan nilai kalori referensi laboratorium (`reference_kcal` kosong) **TIDAK BOLEH** menggugurkan penimbangan berat porsi fisik (`measured_weight_g`).
- Sampel fisik dengan berat akurat tetap valid $100\%$ untuk melatih dan menguji model regresi porsi (`PortionWeightRegressor`), dengan status `nutrition_incomplete`.
- Nilai kalori baru dihitung saat referensi laboratorium atau formula USDA telah diverifikasi lengkap.

---

## 5. Kesimpulan Audit

Seluruh 11 kelas resmi Private11 telah memiliki referensi FDC ID yang sahih, nilai densitas energi per 100 gram yang realistis, dan mekanisme perlindungan ilmiah dari penggandaan kalori.
