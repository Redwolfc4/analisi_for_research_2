# RANCANGAN DATASET BENCHMARK: SUSHIPORTION-BENCH
**Spesifikasi Desain Dataset Ground Truth untuk Regresi Berat Porsi dan Estimasi Kalori Sushi**

**Peran:** Senior Machine Learning Researcher & Scientific Validation Engineer  
**Proyek Penelitian:** "Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression"  
**Dokumen:** Spesifikasi Skema dan Protokol Akuisisi Data Ground Truth  
**Tanggal:** 17 November 2026  
**Status:** **AUDITED & DESIGNED (RIGOROUS BENCHMARK SPECIFICATION)**

---

## 1. Audit Ketersediaan Ground Truth Saat Ini

Sebelum merancang regresi berat dan estimasi kalori, dilakukan audit terhadap repositori dan dataset yang ada (`extracted/sushi_dua_tahap` dan `extracted/combined21`):

> [!WARNING]
> **Hasil Temuan Audit Kritis:**
> 1. **Zero Measured Physical Weights:** Tidak ada satupun nilai timbangan gram fisik nyata (*measured ground truth weights*) di dalam dataset citra saat ini (`private11`, `public10`, maupun `combined21`). Dataset saat ini murni berupa bounding box anotasi koordinat 2D ($x, y, w, h$).
> 2. **Status Tabel Nutrisi Saat Ini:** File `nutrition_dataset_schema.csv` yang telah disiapkan sebelumnya berisi referensi USDA FoodData Central dan estimasi gramatur rata-rata buku resep, namun diberi label resmi: `proxy_baseline_not_ground_truth`.
> 3. **Larangan Ilmiah:** **Dilarang keras mengarang atau mensintesis angka timbangan fiktif** untuk melatih model regresi seolah-olah data tersebut berasal dari penimbangan fisik.

Oleh karena itu, dirancang dataset benchmark ilmiah baru yang dinamakan **SushiPortion-Bench** sebagai standar akuisisi ground truth fisik nyata.

---

## 2. Skema Atribut Dataset `SushiPortion-Bench`

Dataset dirancang dalam format terstruktur (`csv` / `parquet`) yang terikat pada citra dan anotasi bounding box:

| Nama Kolom Atribut | Tipe Data | Deskripsi & Nilai Valid | Contoh Nilai |
| :--- | :---: | :--- | :--- |
| `image_id` | String | Identifier unik citra (path/filename) | `sushi_bench_sess01_0042.jpg` |
| `session_id` | String | Identifier sesi akuisisi untuk group-aware split | `session_20261120_lab_A` |
| `sushi_class` | String | Nama kelas sushi (11 hidangan / 21 kelas) | `aburi_salmon_nigiri_mayo` |
| `quantity` | Integer | Jumlah potongan sushi dalam bounding box | `1` (atau `2` untuk sepiring nigiri) |
| `measured_weight_g` | Float | **Total berat fisik tertimbang (skala 0.1g)** | `38.4` (Timbangan digital lab) |
| `rice_weight_g` | Float | Berat komponen nasi shari tertimbang (0.1g) | `21.2` (Penimbangan dekonstruktif) |
| `topping_weight_g` | Float | Berat komponen topping/lauk tertimbang (0.1g) | `14.8` (Penimbangan dekonstruktif) |
| `sauce_weight_g` | Float | Berat komponen saus/mayo tertimbang (0.1g) | `2.4` (Penimbangan dekonstruktif) |
| `scale_reference` | String | Referensi metrik fisik pada bidang citra | `aruco_marker_50mm` / `plate_150mm` |
| `camera_angle` | String | Sudut elevasi kamera terhadap piring | `top_down_90deg` / `oblique_45deg` |
| `lighting_condition` | String | Kondisi pencahayaan saat pengambilan | `diffuse_indoor_5000k` / `direct_spot` |
| `kcal_per_100g` | Float | Kepadatan energi per 100g dari basis data nutrisi | `182.5` |
| `reference_kcal` | Float | Total energi kalori terhitung: $(W \times \text{densitas})/100$ | `70.08` |
| `nutrition_source` | String | Sumber profil makronutrien dan kalori | `usda_fooddata_central_172000` |
| `measurement_method` | String | Prosedur penimbangan yang digunakan | `digital_scale_0.1g_deconstructive` |
| `ground_truth_status`| String | Label verifikasi status keabsahan data | `measured_ground_truth` |

---

## 3. Pemisahan Ketat: Ground Truth Nyata vs Proksi Resep

Setiap baris data dalam `SushiPortion-Bench` wajib memiliki bendera (*flag*) `ground_truth_status` yang membedakan dua tingkatan data:

```
                                  [DATA STATUS FLAG]
                                          │
            ┌─────────────────────────────┴─────────────────────────────┐
            ▼                                                           ▼
   [measured_ground_truth]                                   [proxy_baseline_not_ground_truth]
   - Ditimbang fisik di timbangan digital 0.1g               - Menggunakan nilai rata-rata buku resep
   - Komponen nasi, lauk, saus dipisahkan (dekonstruktif)    - Nilai referensi teoritis dari tabel gizi
   - Digunakan untuk: Training & Evaluasi Akhir Regresi      - Digunakan untuk: Baseline Naif (Metode 1)
```

1. **`measured_ground_truth`:**  
   Hanya berlaku jika piring sushi ditimbang di atas timbangan digital laboratorium berkalibrasi ($\pm 0.1\text{g}$) dan difoto secara simultan bersama penanda skala fisik (Fiducial ArUco Marker $50\text{mm}$).
2. **`proxy_baseline_not_ground_truth`:**  
   Nilai perkiraan yang diturunkan dari asumsi resep standar (misal: 1 nigiri = 35g). Data ini **hanya boleh digunakan sebagai baseline komparatif pembanding**, bukan sebagai target supervisi model machine learning yang diklaim sebagai ground truth empiris.

---

## 4. Protokol Akuisisi Data Multi-Angle & Dekonstruksi Fisik

Untuk membangun dataset `SushiPortion-Bench`, protokol laboratorium berikut telah disiapkan:

1. **Penimbangan Total ($W_{\text{total}}$):**  
   Piring sushi utuh ditimbang bersama piringnya, kemudian dikurangi bobot tare piring kosong ($W_{\text{piring}}$).
2. **Pengambilan Citra Multi-Sudut (Tri-Angle Capture):**  
   - Sudut $90^\circ$ (Nadir / Top-down orthogonal) untuk mengukur area penampang $2\text{D}$ ($A_{\text{bbox}}, A_{\text{mask}}$).
   - Sudut $45^\circ$ (Oblique view) untuk merekam ketebalan topping dan profil ketinggian.
   - Sudut $15^\circ$ (Profile view) untuk merekam tinggi objek ($H_{\text{obj}}$).
   - Penempatan ArUco Marker $50 \times 50\text{ mm}$ di samping piring untuk konversi resolusi piksel ke milimeter nyata ($\text{px}/\text{mm}$).
3. **Penimbangan Dekonstruktif Komponen ($W_{\text{topping}}, W_{\text{rice}}, W_{\text{sauce}}$):**  
   - Mengikis dan menimbang topping mayones/saus secara terpisah.
   - Mengangkat potongan ikan/lauk dan menimbang massa topping.
   - Menimbang kepalan nasi shari yang tersisa.
   - Memverifikasi hukum kekekalan massa:
     $$\left| W_{\text{total}} - (W_{\text{rice}} + W_{\text{topping}} + W_{\text{sauce}}) \right| \le 0.2\text{ g}$$

---

## 5. Status Kesiapan Dataset

Format template schema telah disiapkan di file:  
`nutrition_dataset_schema.csv` (dengan status proksi tervalidasi).  
Rancangan dataset fisik `SushiPortion-Bench` ini menjadi prasyarat mutlak sebelum klaim validasi regresi berat berbasis citra dapat dipublikasikan secara ilmiah.

