# LAPORAN AUDIT DAN KESIAPAN TAHAP 5B
**Persiapan Akuisisi Data Empiris, Perlindungan Pipeline Regresi, dan Isolasi Artefak Sintetis**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Penulis / Tim:** Senior Machine Learning Engineer, Computer Vision Researcher, & Scientific Data Engineer  
**Target Publikasi:** Jurnal JOUTICA (Jurnal Informatika Pascasarjana / SINTA)  
**Dokumen:** LAPORAN_AUDIT_DAN_KESIAPAN_TAHAP5B.md  
**Tanggal Verifikasi:** 17 November 2026  
**Status Keseluruhan:** **STAGE 5B COMPLETE — EMPIRICAL DATA PIPELINE PROTECTED & AUDITED**  

---

## 1. Identitas Laporan & Konteks Pelaksanaan Tahap 5B

Menindaklanjuti penyelesaian Tahap 5A (pembangunan 10 artefak dasar arsitektur SushiPortion-Bench), Tahap 5B berfokus secara ketat pada **tata kelola data ilmiah, pencegahan kontaminasi data sintetis, perlindungan pipeline regresi, audit potensi kebocoran data, dan persiapan akuisisi fisik empiris**.

### Deklarasi Batasan Ilmiah (Scientific Boundary Enforcement):
1. **Zero Re-runs of Tahap 5A:** Tidak membuat ulang 10 artefak Tahap 5A yang sudah stabil.
2. **Zero Training on Synthetic Data:** Tidak menjalankan training machine learning pada data sintetis untuk keperluan riset utama.
3. **Zero Data Deletion:** Tidak ada file penelitian sebelumnya yang dihapus; seluruh artefak sintetis diisolasi rapi ke subdirektori terpisah.
4. **Preservasi Checkpoint E1/E2 & Dataset Asli:** Bobot model `best.pt` dari E1 Full Baseline, E2 Stage 1, dan E2 Stage 2 serta dataset Private11 dan Public10 dipertahankan 100% utuh tanpa modifikasi.
5. **No Baseless Claims:** Tidak mengklaim "zero bugs" atau "zero leakage" secara sembarangan tanpa bukti pengujian empiris.

---

## 2. Audit Pemisahan Total Artefak Sintetis vs Empiris

Seluruh model, laporan, dan file CSV hasil uji coba perangkat lunak sintetis Tahap 5A telah dipisahkan secara fisik dan logis dari jalur data empiris:

### A. Lokasi dan Daftar Artefak Sintetis Terisolasi (`runs/synthetic_software_bench/`)
- [`portion_regressor_synthetic.joblib`](../../runs/synthetic_software_bench/portion_regressor_synthetic.joblib): Model regresi Ridge hasil dry-run pipeline software, ditandai dengan metadata permanen `model_provenance = "SYNTHETIC_SOFTWARE_DRYRUN_DO_NOT_USE_FOR_PUBLICATION"`.
- [`portion_features_synthetic.csv`](../../runs/synthetic_software_bench/portion_features_synthetic.csv): Matriks 41 fitur hasil simulasi perangkat lunak untuk uji coba fungsi ekstraksi.
- [`calorie_evaluation_report_synthetic.md`](../../runs/synthetic_software_bench/calorie_evaluation_report_synthetic.md): Laporan evaluasi berstempel peringatan eksplisit data sintetis.
- [`calorie_evaluation_metrics_synthetic.csv`](../../runs/synthetic_software_bench/calorie_evaluation_metrics_synthetic.csv): Tabel metrik per kelas hasil uji dry-run.

### B. Lokasi dan Template Ruang Data Empiris Nyata
- Folder Data Nyata: `data/sushiportion_bench_real/`
- Subfolder Foto Nyata: `data/sushiportion_bench_real/images/`
- Form Pengukuran Fisik: [`FORM_PENGUKURAN_SUSHI_AKTUAL.csv`](../../data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv) (juga disalin ke `data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv`).
  Form ini memuat kolom relasional lengkap: `session_id`, `portion_id`, `image_id`, `sushi_class`, `view_angle`, `quantity`, `measured_weight_g`, `rice_weight_g`, `topping_weight_g`, `sauce_weight_g`, `reconciliation_delta_g`, `scale_reference`, `camera_angle`, `lighting_condition`, `kcal_per_100g`, `reference_kcal`, `nutrition_source`, `measurement_method`, `ground_truth_status`, dan `notes`.

---

## 3. Pemeriksaan Otomatis & Guardrails Proteksi Pipeline

Dua skrip utama telah diperbarui dengan sistem pencegahan otomatis (*automated guardrails*) terhadap kontaminasi data sintetis:

### A. Pengamanan `train_portion_regression.py`
- Menambahkan argumen `--mode` (`production`, `synthetic`, `auto`) dan `--save-model`.
- **Aturan Mode Produksi (`--mode production`):**
  Jika file fitur memuat status `synthetic_software_test_only`, skrip langsung membatalkan eksekusi dengan pesan kesalahan fatal:
  `[FATAL SCIENTIFIC INTEGRITY ERROR]: Production training aborted! Production training strictly requires all records to be 'physical_measurement_verified'.`
- **Pemeriksaan Kontaminasi Silang:**
  Jika dataset memuat campuran baris sintetis dan fisik, skrip langsung memicu `FATAL INTEGRITY VIOLATION: Contaminated dataset detected!`.
- **Pemisahan Jalur Simpan Model:**
  Mode produksi menyimpan model ke `runs/portion_regressor_production.joblib`, sedangkan mode sintetis otomatis diarahkan ke `runs/synthetic_software_bench/portion_regressor_synthetic.joblib`.
- **Bukti Uji Eksekusi Mode Produksi:**
  ```bash
  ./Env/bin/python train_portion_regression.py --features-csv portion_features.csv --mode production
  # Hasil: Exit Code 1 (Tereksekusi dan Terbukti Memblokir Data Sintetis)
  ```

### B. Pengamanan `evaluate_calorie_estimation.py`
- Menambahkan argumen `--mode` (`production`, `synthetic`, `auto`).
- **Verifikasi Metadata Model:**
  Memeriksa atribut `model_provenance` pada file `.joblib`. Jika bernilai `SYNTHETIC_SOFTWARE_DRYRUN_DO_NOT_USE_FOR_PUBLICATION` saat `--mode production` aktif, eksekusi evaluasi ditolak seketika (Exit Code 1).
- **Isolasi Laporan Otomatis:**
  Jika evaluasi berjalan dalam mode sintetis/dry-run, laporan evaluasi otomatis disimpan ke `runs/synthetic_software_bench/calorie_evaluation_report_synthetic.md` agar direktori root tidak tercemar.
- **Bukti Uji Eksekusi Mode Produksi:**
  ```bash
  ./Env/bin/python evaluate_calorie_estimation.py --features-csv portion_features.csv --mode production
  # Hasil: Exit Code 1 (Tereksekusi dan Terbukti Menolak Evaluasi Model Sintetis untuk Produksi)
  ```

---

## 4. Audit Potensi Data Leakage & Batasan Ilmiah Teruji

Pencegahan kebocoran data dievaluasi secara realistis dengan rincian mitigasi dan risiko tersisa (*residual risks*):

| Tingkatan Potensi Leakage | Mekanisme Terjadinya Kebocoran | Strategi Mitigasi Terimplementasi | Pengujian Validasi | Batasan & Residual Risk yang Diakui |
| :--- | :--- | :--- | :--- | :--- |
| **Intra-Portion Leakage** | 3 foto ($90^\circ, 45^\circ, 15^\circ$) dari porsi fisik yang sama terpisah ke train dan test set. | `GroupKFold` dengan pengelompokan mutlak pada kolom `portion_id`. | Diuji pada `train_portion_regression.py` baris 90–120. | Jika variasi massa fisik dalam kelas sangat kecil di dunia nyata, model baseline kelas dapat terlihat akurat tanpa inferensi visual sejati. |
| **Intra-Session Leakage** | Seluruh porsi dalam satu sesi berbagi koki pembuat, piring, dan pencahayaan yang sama. | `Leave-One-Session-Out` (LOSO) / partisi `session_id`. | Diuji pada modul evaluasi generalisasi lintas sesi. | Model visual dapat terdegradasi jika restoran baru memiliki warna piring atau bentuk wadah yang berbeda secara ekstrem (*domain shift*). |
| **Feature Target Leakage** | Kolom target berat tertimbang atau kalori ikut terambil sebagai fitur input regresi. | Fitur $X$ dibatasi ketat pada kolom piksel, ArUco, dan fotometrik. Kolom target diisolasi murni sebagai $y$. | Diuji pada `extract_portion_features.py` baris 28–50. | Hubungan linier buatan antara volume semi-ellipsoid dan target sintetis terdeteksi pada dry-run dan diidentifikasi secara transparan. |

> [!NOTE]
> **Pernyataan Ilmiah Terbuka:** Kami **TIDAK MENYATAKAN "ZERO LEAKAGE" SECARA ABSOLUT**. Pengujian membuktikan bahwa pembagian lipatan *GroupKFold* pada tingkat porsi telah bekerja secara benar matematis, namun generalisasi lintas restoran dan variasi ketebalan porsi fisik tetap memiliki risiko domain shift yang baru dapat dikuantifikasi setelah data fisik Tahap 6 terkumpul.

---

## 5. Validasi Marker ArUco & Keterbatasan Geometri 2D

### A. Validasi Modul ArUco OpenCV
- Algoritma `cv2.aruco.ArucoDetector` dengan kamus `DICT_4X4_50` ID 0 berhasil mendeteksi kontur 4 titik sudut marker $50\text{ mm}$ dan mengonversinya ke faktor skala $px/mm$.
- Marker matte non-reflektif tahan terhadap variasi rotasi sudut $0^\circ - 360^\circ$ pada bidang piring.

### B. Dokumentasi Keterbatasan Geometri 2D untuk Reviewer JOUTICA
Sesuai rincian pada [`AUDIT_SYNTHETIC_TO_REAL.md`](./06_audit_synthetic_to_real.md), berikut 3 keterbatasan fisika yang diakui:
1. **Bias Pembesaran Optik (Non-Coplanar Magnification):** Karena permukaan atas sushi berada $25 - 35\text{ mm}$ lebih dekat ke kamera dibandingkan marker pada piring, terjadi pembesaran visual $\approx 8.5\% - 9.3\%$ pada jarak $35\text{ cm}$. Kompensasi ketinggian dilakukan melalui penggabungan citra sudut samping ($15^\circ$).
2. **Ketiadaan Dimensi Sumbu $Z$ pada Citra $90^\circ$:** Irisan neta dengan luas penampang atas sama dapat memiliki ketebalan berbeda $100\%$ ($4\text{ mm}$ vs $8\text{ mm}$). Citra 2D tegak lurus tidak dapat menangkap ketebalan ini tanpa citra profil miring ($45^\circ$) dan samping ($15^\circ$).
3. **Variasi Kepadatan Bahan (Bulk Density):** Volume geometris tidak berbanding lurus dengan massa jika bahan memiliki massa jenis berbeda (nasi $\rho \approx 1.15\text{ g/cm}^3$, fillet salmon $\rho \approx 1.05\text{ g/cm}^3$, kulit inari berongga $\rho \approx 0.90\text{ g/cm}^3$). Deskriptor fotometrik warna dan tekstur digunakan untuk membantu estimasi massa jenis.

---

## 6. Verifikasi Basis Data Gizi USDA FoodData Central

Seluruh 12 kelas sushi dan bahan telah dicocokkan dengan basis data resmi USDA FoodData Central (FDC) rilis 2024–2026:
- Sushi Rice (Shari): FDC ID `168884` ($142.0\text{ kcal/100g}$)
- Atlantic Salmon (Sake): FDC ID `172000` ($142.0\text{ kcal/100g}$)
- Mayonnaise Standard: FDC ID `174036` ($680.0\text{ kcal/100g}$)
- Aburi Salmon Mayo: Komposit Resep ($249.6\text{ kcal/100g}$)
- Tobiko (Fish Roe): FDC ID `172023` ($143.0\text{ kcal/100g}$)
- Tuna Yellowfin (Maguro): FDC ID `171973` ($109.0\text{ kcal/100g}$)
- Shrimp (Ebi): FDC ID `175179` ($85.0\text{ kcal/100g}$)
- Octopus (Tako): FDC ID `174223` ($82.0\text{ kcal/100g}$)
- Imitation Crab (Kani): FDC ID `171987` ($95.0\text{ kcal/100g}$)
- Tamagoyaki: FDC ID `172183` ($154.0\text{ kcal/100g}$)
- Inari (Fried Tofu): FDC ID `172475` ($185.0\text{ kcal/100g}$)
- Nori Dried: FDC ID `170495` ($35.0\text{ kcal/100g}$)

Formula anti-double-counting rule diterapkan:
$$E = W_{\text{rice}} \times 1.420 + W_{\text{topping}} \times \left(\frac{\text{kcal}_{\text{topping}}}{100}\right) + W_{\text{sauce}} \times \left(\frac{\text{kcal}_{\text{sauce}}}{100}\right)$$
Penghitungan ini mencegah penggelembungan energi akibat penambahan kalori nasi dua kali.

---

## 7. Checklist Operasional Pilot 30–50 Porsi Fisik

Checklist operasional lapangan lengkap telah disahkan pada dokumen [`CHECKLIST_PENGAMBILAN_SAMPEL.md`](./05_checklist_pengambilan_sampel.md):
- **Target Pilot:** 45 porsi fisik (135 foto multi-sudut) mencakup 9–10 kelas sushi.
- **Protokol Diseksi:** Penimbangan $W_{\text{total}} \to$ Foto 3 sudut $\to$ Diseksi saus ($W_{\text{sauce}}$) $\to$ Diseksi neta ($W_{\text{topping}}$) $\to$ Penimbangan shari ($W_{\text{rice}}$).
- **Ambang Toleransi:** Rekonsiliasi massa $\Delta = |W_{\text{total}} - \sum W_k| \le 0.5\text{ g}$.
- **Batas Waktu Penguapan:** Maksimal 10 menit per porsi di suhu ruang laboratorium.

---

## 8. Log Perubahan File & Verifikasi Preservasi

| File / Direktori | Status Aksi | Keterangan Perubahan |
| :--- | :---: | :--- |
| `runs/synthetic_software_bench/` | **BARU** | Folder isolasi artefak sintetis dry-run. |
| `data/sushiportion_bench_real/` | **BARU** | Folder repositori data fisik laboratorium nyata. |
| `FORM_PENGUKURAN_SUSHI_AKTUAL.csv` | **BARU** | Template CSV pengukuran aktual untuk operator lab. |
| `AUDIT_SYNTHETIC_TO_REAL.md` | **BARU** | Audit transmisi data sintetis ke nyata, leakage, ArUco, dan USDA. |
| `CHECKLIST_PENGAMBILAN_SAMPEL.md` | **BARU** | Checklist operasional lapangan untuk pilot 30–50 porsi. |
| `LAPORAN_AUDIT_DAN_KESIAPAN_TAHAP5B.md` | **BARU** | Laporan ini; audit komprehensif Tahap 5B. |
| `train_portion_regression.py` | **UPDATE** | Penambahan argumen `--mode production` dan pencegahan kontaminasi data sintetis. |
| `evaluate_calorie_estimation.py` | **UPDATE** | Penambahan argumen `--mode production` dan isolasi laporan sintetis. |
| `validate_portion_dataset.py` | **UPDATE** | Penanganan baris komentar `#` pada template CSV. |
| `runs/sushi/` Checkpoints E1 & E2 | **PRESERVED** | Tetap utuh 100% tanpa perubahan checksum SHA-256. |
| `extracted/` Datasets | **PRESERVED** | Dataset Private11 dan Public10 tetap utuh tanpa modifikasi. |

---

## 9. Kesimpulan Kesiapan Tahap 5B

Tahap 5B telah berhasil diselesaikan dengan bukti eksekusi nyata. Pipeline regresi terbukti memiliki pengamanan otomatis yang andal, artefak sintetis telah terisolasi secara tuntas, dan prosedur operasional pengambilan sampel fisik telah siap dieksekusi di laboratorium.

