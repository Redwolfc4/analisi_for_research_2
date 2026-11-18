# LAPORAN EVALUASI ESTIMASI KALORI SUSHI AI
**Evaluasi Akurasi Estimasi Berat & Energi Berbasis Dekomposisi Resep-USDA**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  
**Status Audit:** SYNTHETIC PIPELINE TEST ONLY  

---

> [!WARNING]
> **STATUS: SOFTWARE_TEST_SYNTHETIC ONLY**
> Seluruh metrik di bawah ini dihasilkan dari pipeline simulasi software/uji coba sintetik.
> Hasil ini membuktikan **arsitektur kode, penghitungan MAPE, dan dekomposisi USDA bekerja 100% tanpa error**,
> tetapi **BELUM MERUPAKAN BUKTI VALIDASI ILMIAH FISIK** hingga data timbangan laboratorium terkumpul.

## 1. Ringkasan Metrik Keseluruhan

| Metrik Evaluasi | Estimasi Bobot Porsi (Gram) | Estimasi Energi (Kcal) |
| :--- | :---: | :---: |
| **Mean Absolute Error (MAE)** | **2.39 g** | **3.98 kcal** |
| **Root Mean Squared Error (RMSE)** | 2.77 g | 4.63 kcal |
| **Mean Absolute Percentage Error (MAPE)** | **5.22%** | **5.23%** |
| **Mean Bias Error (Signed)** | +0.00 g | +0.27 kcal |

---

## 2. Penguraian Galat per Kelas Sushi (Class-Wise Breakdown)

| Kelas Hidangan Sushi | N Porsi | Weight MAE (g) | Weight MAPE (%) | Calorie MAE (kcal) | Calorie MAPE (%) | Calorie Bias (kcal) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `aburi_salmon_nigiri` | 2 | 1.11 | 3.15% | 1.83 | 3.15% | -0.53 |
| `aburi_salmon_nigiri_mayo` | 1 | 3.45 | 8.95% | 6.74 | 8.95% | +6.74 |
| `tamago_nigiri` | 1 | 4.55 | 6.28% | 6.91 | 6.28% | -6.91 |
| `tobiko_gunkan` | 1 | 1.74 | 4.60% | 2.57 | 4.60% | +2.57 |


### Cross-Session Generalization Breakdown

| Session ID | Samples | Calorie MAPE (%) |
| :--- | :---: | :---: |
| `sess_test_01` | 4 | 4.96% |
| `sess_test_02` | 1 | 6.28% |

---

## 3. Ketentuan Pengutipan & Klaim Ilmiah

1. **Integritas Penilaian Ilmiah:** Sesuai etika publikasi ilmiah JOUTICA, klaim akurasi kalori tidak boleh menggunakan dataset Private11/Public10 yang hanya memiliki anotasi 2D bounding box tanpa ground truth gram tertimbang.
2. **Kesiapan Tahap Selanjutnya:** Pipeline regresi siap menerima data fisik terukur dari pelaksanaan `SOP_PENGAMBILAN_DATA_SUSHI.md`.
