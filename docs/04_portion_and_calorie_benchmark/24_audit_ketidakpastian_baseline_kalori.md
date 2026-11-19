# 🔬 AUDIT KETIDAKPASTIAN BASELINE ESTIMASI KALORI — TAHAP 5F (FASE 1)

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Tahap:** 5F Fase 1 — Audit Formal Ketidakpastian & Propagasi Galat Estimasi Kalori Baseline  
**Status Dokumen:** SCIENTIFIC AUDIT VERIFIED (AWAITING SENSEI'S APPROVAL FOR PHASE 2)  
**Tanggal:** 19 November 2026  
**Penulis:** Senior Machine Learning Engineer, Computer Vision Researcher, & Scientific Data Engineer (Rinna-chan)  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  

---

## 1. Eksekutif Ringkasan

Audit ini membedah secara matematis dan analitis struktur ketidakpastian (*uncertainty landscape*) yang melekat pada model baseline estimasi kalori sushi (B0, B1, B2). Di dalam sistem berbasis visi komputer yang tidak mengukur massa secara langsung, estimasi kalori akhir ($E$) adalah fungsi gabungan dari ketepatan deteksi objek visual, asumsi gramasi porsi kuliner, dan nilai densitas energi tabel nutrisi.

Dokumen ini membuktikan secara ilmiah bagaimana variasi pada masing-masing komponen merambat (*error propagation*) ke dalam estimasi energi total, memetakan bahan mana yang menjadi kontributor galat terbesar, dan menetapkan batasan yang tidak boleh dilanggar dalam pelaporan ilmiah jurnal JOUTICA.

---

## 2. Audit Verifikasi Kondisi Awal Sistem (Tahap 5E Fase 2.2)

Sebelum analisis ketidakpastian dilakukan, seluruh artefak runtime diverifikasi kestabilannya:

1. **Integritas Kode Sumber (`sushi_ai/portion/calorie.py`):**
   - Kelas kanonis `BaselineCalorieEstimator` telah mengimplementasikan B0, B1, dan B2.
   - Penanganan semantik `gunkan_nori` telah diperbaiki (`excluded_from_total = True`, `estimated_kcal = None`, `contribution_to_total_kcal = 0.0`, `validity_status = "AMBIGUOUS_COMPONENT"`).
   - Tiga dimensi status telah aktif: `execution_status: SUCCESS`, `estimate_type: RECIPE_DERIVED_PROXY`, dan `empirical_validation_status: NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH`.
2. **Integritas Skema Nutrisi (`data/schemas/usda_verified_nutrition_reference.csv`):**
   - 11 kelas resmi Private11 telah terkunci dengan selisih numerik $\Delta = 0.0000$ kcal.
   - Menggunakan referensi MEXT 09004 ($297.0$ kcal/100g) untuk nori panggang kering dan FDC 175132 ($143.0$ kcal/100g) untuk tobiko.
   - `aburi_salmon_nigiri` (ID 0) murni tanpa mayo ($34$g, $55.12$ kcal); `aburi_salmon_nigiri_mayo` (ID 1) dengan mayo 4g ($38$g, $82.32$ kcal).
3. **Hasil Inferensi Uji Kontrol (`sample_baseline_output.json`):**
   - 7 objek terdeteksi pada citra uji `private__WIN_20260701_13_58_36_Pro_0344_jpg...`
   - Total massa referensi: $194.0$ gram.
   - Total estimasi energi B2: **$274.89$ kcal**.
   - Seluruh 49 unit test repositori berjalan hijau (100% PASS).

---

## 3. Formulasi Matematika Propagasi Ketidakpastian (*Error Propagation*)

Pada dekonstruksi bahan B2, total energi $E$ dihitung dari penjumlahan linier:
$$E = \sum_{k=1}^{K} \frac{W_k \cdot \rho_k}{100}$$

Jika diasumsikan variasi massa bahan ($\sigma_{W_k}$) dan variasi densitas nutrisi biologis ($\sigma_{\rho_k}$) saling independen, maka varians total energi ($\sigma_E^2$) diturunkan melalui ekspansi deret Taylor orde pertama:
$$\sigma_E^2 = \sum_{k=1}^{K} \left( \frac{\partial E}{\partial W_k} \right)^2 \sigma_{W_k}^2 + \sum_{k=1}^{K} \left( \frac{\partial E}{\partial \rho_k} \right)^2 \sigma_{\rho_k}^2$$

Substitusi turunan parsial:
$$\frac{\partial E}{\partial W_k} = \frac{\rho_k}{100}, \quad \frac{\partial E}{\partial \rho_k} = \frac{W_k}{100}$$

Menghasilkan persamaan propagasi galat analitis:
$$\sigma_E^2 = \sum_{k=1}^{K} \left( \frac{\rho_k}{100} \right)^2 \sigma_{W_k}^2 + \sum_{k=1}^{K} \left( \frac{W_k}{100} \right)^2 \sigma_{\rho_k}^2$$

### Bukti Dominasi Varians Mayones terhadap Total Galat Piring:
Bandingkan faktor bobot kuadrat $(\rho_k / 100)^2$ antara mayones dan nasi:
- Untuk Mayones ($\rho = 680$ kcal/100g):
  $$\left( \frac{680}{100} \right)^2 = 6.80^2 = \mathbf{46.24}$$
- Untuk Nasi Shari ($\rho = 130$ kcal/100g):
  $$\left( \frac{130}{100} \right)^2 = 1.30^2 = \mathbf{1.69}$$
- **Rasio Pembobotan Varians:**
  $$\frac{46.24}{1.69} \approx \mathbf{27.36\times}$$

> [!IMPORTANT]
> **Kesimpulan Matematis:**
> Fluktuasi 1 gram pada saus mayones memberikan kontribusi varians energi **27.4 kali lebih besar** dibandingkan fluktuasi 1 gram pada nasi shari! Hal ini membuktikan bahwa saus adalah faktor ketidakpastian paling sensitif dalam pemodelan kalori sushi berbasis citra.

---

## 4. Evaluasi Dekomposisi Ketidakpastian Lintas Bahan

| Komponen Bahan | Sumber Variasi Fisik | Rentang Variasi Realistis | Dampak Varians ($\sigma_E$) | Tingkat Risiko Metodologis |
|---|---|:---:|:---:|:---:|
| **Saus Mayones** | Variasi tekanan botol saus chef, olesan sendok. | $0\text{g} - 6\text{g}$ (Nominal 4g) | Sangat Tinggi ($> 13$ kcal) | **KRITIS:** Wajib dipisahkan antara kelas ber-saus dan polos. |
| **Nasi Sushi (Shari)** | Tingkat kepadatan kepalan tangan, susut air saat dingin. | $16\text{g} - 24\text{g}$ (Nominal 20g) | Sedang ($\approx 5$ kcal) | **MODERAT:** Massa dominan, tetapi densitas kalori relatif stabil. |
| **Ikan Salmon (Neta)** | Variasi potongan pisau chef, bagian perut (*toro*) vs punggung. | $12\text{g} - 18\text{g}$ (Nominal 14g) | Sedang ($\approx 6$ kcal) | **MODERAT:** Kadar lemak salmon bervariasi secara biologis. |
| **Kulit Inari (Aburaage)** | Tingkat penyerapan minyak goreng dan cairan cuka gula. | $12\text{g} - 18\text{g}$ (Nominal 15g) | Sedang-Tinggi ($\approx 8$ kcal) | **TINGGI:** Densitas energi tinggi ($270$ kcal/100g). |
| **Rumput Laut (Nori)** | Ketebalan lembaran lembar kering ($2.5 - 3.5$g/lembar penuh). | $0.8\text{g} - 2.5\text{g}$ | Rendah ($< 3$ kcal) | **RENDAH:** Massa per potong sushi sangat kecil ($1 - 2$g). |
| **Sayuran (Timun)** | Ketebalan irisan julienne. | $3\text{g} - 7\text{g}$ | Diabaikan ($< 0.6$ kcal) | **MINIMAL:** Densitas energi hanya $15$ kcal/100g (kadar air $> 95\%$). |

---

## 5. Pemisahan Tegas: Analisis Sensitivitas Skenario vs Ketidakpastian Statistik Terkalibrasi

Dalam penulisan naskah ilmiah untuk reviewer JOUTICA, sangat penting membedakan dua konsep yang sering tertukar:

1. **Analisis Sensitivitas Skenario (*Scenario Sensitivity Testing*):**
   - Menguji respon sistem terhadap perturbasi deterministik yang ditentukan peneliti (misalnya $\pm 10\%$, $\pm 20\%$, perubahan confidence threshold).
   - Menjawab pertanyaan: *"Seberapa jauh output berubah jika parameter input bergeser sebesar $X$?"*
   - **Status:** **VALID DAN DAPAT DIKERJAKAN SEKARANG.**
2. **Ketidakpastian Statistik Terkalibrasi (*Calibrated Statistical Uncertainty / Confidence Intervals*):**
   - Menghitung interval kepercayaan empiris ($95\%$ CI) berdasarkan distribusi galat aktual residu observasi fisik ($y - \hat{y}$).
   - Menjawab pertanyaan: *"Berapa probabilitas nilai kalori fisik aktual berada dalam rentang $[\hat{y} - \delta, \hat{y} + \delta]$?"*
   - **Status:** **BELUM DAPAT DIKERJAKAN** karena data penimbangan laboratorium aktual belum diakuisisi.

> [!CAUTION]
> **Larangan Metodologis:**
> Dilarang menyajikan rentang perturbasi $\pm 10\%$ atau $\pm 20\%$ sebagai "Confidence Interval 95%" dalam naskah penelitian sebelum terdapat sampel fisik terukur dari Tahap 5C/5D!

---

## 6. Evaluasi Ketergantungan Antar-Baseline (B0 vs B1 vs B2)

Audit relasional antara ketiga baseline estimasi:

```
[B2: Dekonstruksi Bahan] E = sum(W_k * rho_k / 100)
       │
       ▼ (Menghitung rho_composite = E_B2 / W_tot * 100)
[B1: Densitas Komposit]  E = W_tot * (rho_composite / 100)  <-- DEPENDEN MUTLAK PADA B2
       │
[B0: Direct Survey]     E = FNDDS/MEXT Complete Dish Lookup  <-- HANYA 5 DARI 11 KELAS TERSEDIA
```

### Kesimpulan Audit Ketergantungan:
1. **B1 bukanlah model independen.** B1 secara matematis ekuivalen linier dengan B2 karena nilai densitas kompositnya bersumber dari B2. B1 berfungsi sebagai *abstraksi tingkat porsi* ketika komposisi internal tidak dapat disegmentasi.
2. **B0 memiliki keterbatasan cakupan (*coverage sparsity*).** B0 tidak dapat diterapkan pada sushi modern atau varian lokal (seperti `aburi_salmon_nigiri_mayo`, `corn_mayo_gunkan`, `kani_salad_inari`).

---

## 7. Rekomendasi Pengamanan Audit Menuju Fase 2

1. Pertahankan seluruh 49 unit test agar tetap 100% green selama eksekusi skrip analisis sensitivitas.
2. Beri label `HYPOTHETICAL_STRESS_TEST` pada seluruh tabel dan visualisasi variasi berat.
3. Kunci parameter baseline B0/B1/B2 agar tidak mengalami pergeseran nilai saat pengujian sensitivitas dijalankan.
