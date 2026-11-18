# LAPORAN AUDIT KESIAPAN PILOT AKUISISI DATA SUSHI NYATA (TAHAP 5C)
**Verifikasi Kesiapan Lapangan, Pengamanan Mode Produksi, Audit Kelaikan 11 Kelas Private11, dan Quality Gate Penerimaan Data**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Penulis / Tim:** Senior Machine Learning Engineer & Scientific Data Engineer  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  
**Dokumen:** LAPORAN_PILOT_AKUISISI_READINESS.md  
**Tanggal Verifikasi:** 17 November 2026  
**Status Kesiapan Keseluruhan:** **READY (MENUNGGU PENGUKURAN OPERATOR MANUSIA)**  

---

## 1. Status Ringkas & Kepatuhan Batasan Ilmiah

Tahap 5C memastikan bahwa dataset **SushiPortion-Bench** telah $100\%$ siap menerima hasil pengukuran fisik nyata di laboratorium tanpa risiko pencemaran data fiktif atau kebocoran data (*zero synthetic contamination risk*).

### Deklarasi Batasan Ilmiah:
- **TIDAK ADA** data sintetis baru yang dibuat.
- **TIDAK ADA** model machine learning yang dilatih.
- **TIDAK ADA** checkpoint E1/E2 atau dataset asli (Private11/Public10) yang diubah.
- Form pengukuran aktual telah dikosongkan secara mutlak dari data fiktif maupun baris komentar.
- Seluruh pengujian pipeline dijalankan secara eksplisit menggunakan flag `--mode production`.

---

## 2. Kesiapan Lapangan: Form, Direktori, dan Instrumen

| Komponen Lapangan | Lokasi / Spesifikasi | Status Audit | Catatan Verifikasi Kepatuhan |
| :--- | :--- | :---: | :--- |
| **Form Pengukuran Aktual** | [`FORM_PENGUKURAN_SUSHI_AKTUAL.csv`](../../data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv) | **READY** | $100\%$ bersih dari data fiktif. Hanya memuat header 20 kolom terstandarisasi. Seluruh nilai yang belum diukur dibiarkan kosong (*blank*), bukan diisi nol atau estimasi. |
| **Form Salinan Data** | `data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv` | **READY** | Identik dengan form root, siap diakses langsung oleh operator di folder data. |
| **Direktori Foto Nyata** | `data/sushiportion_bench_real/images/` | **READY** | Direktori kosong, siap menampung citra resolusi tinggi dengan format `{portion_id}_{angle}.jpg`. |
| **Checklist Lapangan** | [`CHECKLIST_PENGAMBILAN_SAMPEL.md`](./05_checklist_pengambilan_sampel.md) | **READY** | Memuat checklist H-1, kalibrasi H-2 jam, protokol diseksi, dan batas penguapan $< 10\text{ menit}$. |
| **Timbangan Digital** | Resolusi $0.1\text{ g}$ (atau $0.01\text{ g}$), kapasitas $\ge 500\text{ g}$ | **READY** | Wajib ditera menggunakan anak timbangan standar $100.0\text{ g} \pm 0.05\text{ g}$ sebelum sesi dimulai. |
| **Marker Kalibrasi ArUco** | $50.0\text{ mm} \times 50.0\text{ mm}$ (`DICT_4X4_50`, ID 0) | **READY** | Dicetak pada kertas matte tebal *non-reflective* untuk mencegah pantulan kilap cahaya boks LED. |

---

## 3. Pengamanan Pipeline: Penolakan Eksplisit Data Sintetis

Untuk memastikan tidak ada model sintetis yang secara tidak sengaja dipakai dalam evaluasi penelitian ilmiah, sistem telah dikonfigurasi untuk **hanya menerima mode produksi eksplisit**:

1. **Pemeriksaan Provenance Model:** Checkpoint yang dihasilkan dalam pengujian software ditandai secara permanen dengan metadata `model_provenance = "SYNTHETIC_SOFTWARE_DRYRUN_DO_NOT_USE_FOR_PUBLICATION"`.
2. **Uji Penolakan Mode Produksi:**
   ```bash
   ./Env/bin/python train_portion_regression.py --features-csv portion_features.csv --mode production
   # Hasil: Exit Code 1 [FATAL SCIENTIFIC INTEGRITY ERROR]
   ```
   ```bash
   ./Env/bin/python evaluate_calorie_estimation.py --features-csv portion_features.csv --mode production
   # Hasil: Exit Code 1 [FATAL SCIENTIFIC INTEGRITY ERROR]
   ```
   Kedua skrip terbukti menolak secara mutlak dataset atau model apa pun yang mengandung label sintetis.
3. **Penyimpanan Terpisah:** Model produksi nantinya akan disimpan khusus pada `runs/portion_regressor_production.joblib`, terpisah total dari `runs/synthetic_software_bench/`.

---

## 4. Audit Pengukuran & Status Asumsi Parameter Fisik

Reviewer jurnal ilmiah menuntut transparansi antara angka empiris terukur dan parameter asumsi. Berikut adalah status audit parameter pengukuran:

### A. Penetapan Status "ASUMSI" pada Parameter Pengukuran
- **Toleransi Rekonsiliasi Massa ($\Delta \le 0.5\text{ g}$):**  
  *Status:* **ASUMSI SEMENTARA (PENDING LAB CONFIRMATION)**  
  *Justifikasi:* Angka $0.5\text{ g}$ merupakan batas teoritis toleransi cairan/butiran nasi yang hilang selama pemotongan. Angka toleransi aktual baru akan disahkan setelah 10 sampel pertama diuji dengan timbangan analitik fisik.
- **Bias Magnifikasi Optik 2D ($\approx 9.3\%$):**  
  *Status:* **ASUMSI TEORITIS PERSPEKTIF**  
  *Justifikasi:* Dihitung berdasarkan rumus optik $\frac{D_{\text{plate}}}{D_{\text{plate}} - h_{\text{sushi}}}$ pada jarak $35\text{ cm}$ dan asumsi tinggi sushi $30\text{ mm}$. Variasi tinggi sushi nyata ($18 - 35\text{ mm}$) akan diukur menggunakan kaliper pada pilot fisik.

### B. Audit Kelaikan Pengukuran Dekonstruktif 11 Kelas Private11

| No | Kelas Sushi Private11 | Tipe Porsi | Status Kelaikan Diseksi | Tantangan & Prosedur Khusus Laboratorium |
| :---: | :--- | :---: | :---: | :--- |
| **1** | `salmon_nigiri` | Nigiri | **READY** | Neta ikan mudah dipisahkan dari shari tanpa residu. |
| **2** | `aburi_salmon_nigiri` | Nigiri | **READY** | Ikan panggang torch kering, mudah dipisahkan. |
| **3** | `aburi_salmon_nigiri_mayo` | Nigiri + Saus | **READY WITH CARE** | Saus mayones wajib dikikis dengan spatula silikon sebelum neta diangkat. Residu pada neta dicatat di `notes`. |
| **4** | `tuna_nigiri` (Maguro) | Nigiri | **READY** | Daging merah padat, bersih, minim cairan. |
| **5** | `ebi_nigiri` (Udang) | Nigiri | **READY** | Udang rebus kupu-kupu utuh, sangat mudah dipisahkan. |
| **6** | `tako_nigiri` (Gurita) | Nigiri + Nori | **READY WITH CARE** | Gunting pita nori tipis pengikat lebih dulu, lalu timbang neta gurita. |
| **7** | `tamago_nigiri` (Telur) | Nigiri + Nori | **READY** | Buka pita nori pengikat, angkat tamagoyaki dadar. |
| **8** | `kani_nigiri` (Crabstick) | Nigiri + Nori | **READY** | Buka pita nori, angkat kani surimi. |
| **9** | `tobiko_gunkan` | Gunkan | **READY WITH CARE** | Sendok butiran telur tobiko perlahan dengan spatula mikro ke cawan tara. Buka nori melingkar, timbang shari. |
| **10** | `corn_mayo_gunkan` | Gunkan | **READY WITH CARE** | Sendok campuran jagung mayones dengan spatula silikon. Catat residu saus pada nori. |
| **11** | `inari_sushi` | Pouch Kulit Tahu | **READY WITH SPECIAL CARE** | Nasi berada *di dalam* kantong tahu. Sobek lipatan tahu hati-hati, keluarkan shari sampai bersih. Tahu berminyak dashi, timbang terpisah seketika. |

*Catatan untuk kelas anotasi `gunkan_nori`:* Merupakan komponen lembaran nori pada gunkan. Massa nori ($0.5 - 1.0\text{ g}$) ditimbang sebagai bagian dari dekonstruksi komponen gunkan.

---

## 5. Audit Nutrisi & Aturan Status INCOMPLETE

1. **Basis Data Terverifikasi:** Seluruh 12 bahan dasar telah dicocokkan dengan FDC ID resmi USDA FoodData Central 2024–2026 (lihat rincian pada [`AUDIT_SYNTHETIC_TO_REAL.md`](./06_audit_synthetic_to_real.md)).
2. **Kebijakan Status INCOMPLETE:**  
   Jika sampel sushi yang dibeli berasal dari restoran yang memiliki resep rahasia/proprietari (misalnya saus unagi khusus, mayones racikan khusus, atau rasio gula-cuka shari yang tidak standar), operator **DILARANG MENGISI ESTIMASI ATAU TEBAKAN KALORI**.
   - Kolom `reference_kcal` dan `kcal_per_100g` **WAJIB DIBIARKAN KOSONG (*BLANK*)**.
   - Sistem akan menandai baris tersebut sebagai **`[INCOMPLETE NUTRITION]`** (status `WARNING`).
   - Bobot gram fisik ($W_{\text{total}}$) tetap valid dan dapat digunakan untuk regresi bobot, namun dieksklusi dari benchmark galat kalori hingga resep terkonfirmasi.

---

## 6. Alat Verifikasi Penerimaan Data Otomatis (`check_sample_ingestion.py`)

Telah dibuat skrip quality-gate otomatis [`check_sample_ingestion.py`](../../scripts/data/check_sample_ingestion.py) untuk memverifikasi data saat operator memasukkan batch sampel pertama:

### Fitur Pemeriksaan Otomatis:
- **Verifikasi Integritas File Citra:** Memeriksa keberadaan file di `data/sushiportion_bench_real/images/`, kelayakan dekode OpenCV, dan resolusi minimum $640 \times 480$.
- **Verifikasi Multi-Sudut per Porsi:** Memastikan setiap `portion_id` memiliki tepat 3 citra ($90^\circ, 45^\circ, 15^\circ$) pada sesi yang konsisten.
- **Verifikasi Bobot Fisik Positif:** Memastikan bobot $> 0$ dan berada pada rentang realistis porsi sushi ($10\text{ g} - 250\text{ g}$).
- **Verifikasi Status Data:** Menolak secara mutlak label `synthetic_software_test_only` pada file fisik.
- **Pendeteksi ArUco & YOLO:** Memeriksa apakah marker 50mm terdeteksi pada citra sudut $90^\circ$ dan $45^\circ$, serta memeriksa apakah objek sushi terdeteksi oleh checkpoint YOLOv8 E2 Stage 2.
- **Tanpa Training:** Skrip murni bersifat analitik dan validasi, tanpa eksekusi loop pelatihan model.

### Bukti Uji Coba Eksekusi pada Template Bersih:
```bash
./Env/bin/python check_sample_ingestion.py --csv FORM_PENGUKURAN_SUSHI_AKTUAL.csv --images-dir data/sushiportion_bench_real/images
```
*Hasil:* **`INGESTION GATE: READY (Clean Empty Template Awaiting Laboratory Input)` (Exit Code 0)**

---

## 7. Panduan Praktis Operator untuk Sampel Pertama

Saat timbang dan foto sampel fisik pertama dimulai:

1. **Langkah 1: Siapkan Foto**  
   Simpan 3 file foto porsi pertama ke folder:  
   `data/sushiportion_bench_real/images/p01_001_90deg.jpg`  
   `data/sushiportion_bench_real/images/p01_001_45deg.jpg`  
   `data/sushiportion_bench_real/images/p01_001_15deg.jpg`  
2. **Langkah 2: Isi Data pada CSV**  
   Buka [`FORM_PENGUKURAN_SUSHI_AKTUAL.csv`](../../data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv) dan tambahkan 3 baris data:
   - `session_id`: contoh `sess_20261120_lab01`
   - `portion_id`: contoh `p01_001`
   - `view_angle`: `top_down_90deg` (baris 1), `oblique_45deg` (baris 2), `side_15deg` (baris 3)
   - `measured_weight_g`: bobot total porsi utuh (contoh `36.4`)
   - `rice_weight_g`, `topping_weight_g`, `sauce_weight_g`: bobot hasil dekonstruksi (biarkan kosong jika tidak didekonstruksi)
   - `ground_truth_status`: wajib ditulis persis `physical_measurement_verified`
3. **Langkah 3: Jalankan Quality Gate**  
   ```bash
   ./Env/bin/python check_sample_ingestion.py --csv FORM_PENGUKURAN_SUSHI_AKTUAL.csv --images-dir data/sushiportion_bench_real/images
   ```
4. **Langkah 4: Evaluasi Hasil Gate**  
   - Jika `READY`: Data aman dan sah untuk diproses lebih lanjut.
   - Jika `BLOCKED`: Perbaiki kesalahan (misal ada foto tertinggal atau salah tulis ID) sebelum melanjutkan ke porsi berikutnya.

---

## 8. Kriteria Penerimaan Data (Ingestion Quality Gate Matrix)

| Kategori Pemeriksaan | Status PASS (READY) | Status WARNING | Status REJECT (BLOCKED) |
| :--- | :--- | :--- | :--- |
| **Keberadaan Citra** | 3 file foto per porsi ada dan terbaca tajam di disk. | Citra memiliki resolusi $< 640\times 480$ namun masih terbaca. | File foto tidak ditemukan atau korup (gagal dekode). |
| **Identitas Porsi & Sesi** | Format `portion_id` unik, 1 sesi per porsi. | Sudut foto berjumlah selain 3. | Duplikasi `image_id`, atau porsi terbagi di multi-sesi. |
| **Bobot Gram Fisik** | $W_{\text{total}} > 0$ dan berada di rentang $10 - 250\text{ g}$. | Bobot di luar $10 - 250\text{ g}$ (misal sushi platter jumbo). | $W_{\text{total}} \le 0$ atau kosong. |
| **Komponen & Rekonsiliasi** | $\Delta = |W_{\text{tot}} - \sum W_k| \le 0.5\text{ g}$ (atau kosong terencana). | Komponen tidak didekonstruksi (dibiarkan kosong sah). | $\Delta > 0.5\text{ g}$ tanpa keterangan residu di `notes`. |
| **Label Status Data** | `physical_measurement_verified`. | — | `synthetic_software_test_only` atau kosong. |
| **Informasi Nutrisi** | FDC ID dan `reference_kcal` terisi sesuai bukti. | `reference_kcal` kosong berstatus `INCOMPLETE`. | Nilai negatif atau asal menebak tanpa sumber FDC. |

---

## 9. Kesimpulan Kesiapan Tahap 5C

Semua sistem verifikasi perangkat lunak, template data, dan pengamanan mode produksi telah diaudit tuntas:
- **Status Akhir Tahap 5C:** **`READY`**
- **Tindakan Selanjutnya:** **STOP**. Eksekusi pengukuran fisik di laboratorium diserahkan kepada operator manusia sesuai protokol [`CHECKLIST_PENGAMBILAN_SAMPEL.md`](./05_checklist_pengambilan_sampel.md).

