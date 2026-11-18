# Rencana Operasional Akuisisi Data Berat Aktual dan Kalori Empiris Sushi

**Dokumen**: Protokol Akuisisi Data Multimodal (Citra, Gramasi, Nutrisi)  
**Tujuan**: Menghilangkan Keterbatasan Dataset Tunggal & Membangun Ground Truth Porsi  
**Status**: Proposal Metodologi Riset Tahap 3  
**Tanggal**: 16 November 2026  
**Penulis**: Rinna-chan & Tim Riset AI  

---

## 1. Latar Belakang dan Evaluasi Keterbatasan Data Saat Ini

Berdasarkan audit teknis terhadap dataset gabungan (*Combined21*) dan paket dua tahap (`private11` serta `public10`), ditemukan dua keterbatasan struktural yang menghalangi klaim ilmiah terkait estimasi kalori dan regresi berat:

### 1.1. Ketiadaan Ground Truth Bobot Fisik dan Kalori (Zero Weight Labels)
* Seluruh anotasi yang tersedia saat ini murni berupa **koordinat spasial 2D bounding box ($x_{\text{center}}, y_{\text{center}}, w, h$)**.
* Tidak ada satu pun sampel yang memiliki catatan berat timbangan aktual (gram), volume objek ($\text{cm}^3$), atau kalori riil yang diuji di laboratorium kalorimetri bom maupun penimbangan nutrisi.
* Model deteksi YOLO saat ini hanya mampu menjawab **"Objek apa ini dan di mana posisinya?"**, bukan **"Berapa beratnya dan berapa energinya?"**.

### 1.2. Kerentanan Korelasi Temporal dan Single-Session Video Leakage
* Dataset privat (1.012 citra) diekstraksi dari **satu sesi perekaman video tunggal** (`WIN_20260701_13_58_36_Pro`).
* Frame-frame video yang diekstraksi memiliki latar belakang piring melamin, sudut pencahayaan, posisi meja, dan jenis piring yang 100% identik antarsplit (Train, Validation, dan Test).
* Meskipun variasi augmentasi `.rf.` telah diisolasi per blok frame, indeks frame pada split train (frame 24–490), valid (0–395), dan test (344–435) saling bersilangan secara temporal.
* **Konsekuensi Ilmiah**: Metrik performa deteksi (mAP50, mAP50-95) pada Test Set internal (484 citra) akan mengalami **bias optimistik semu (*optimistic overestimation*)**, dan tidak dapat digeneralisasi langsung ke sushi pada kondisi piring, restoran, atau pencahayaan yang berbeda di dunia nyata.

---

## 2. Tujuan dan Standar Keberhasilan Akuisisi

1. Menghasilkan dataset primer baru (*SushiPortion-Bench*) yang menghubungkan citra sushi beresolusi tinggi dengan berat fisik aktual per komponen (shari, neta, nori, saus).
2. Menyediakan penanda skala metrik nyata (*fiducial metric marker*) pada setiap citra guna menghilangkan ambiguitas skala perspektif.
3. Memastikan independensi dataset pengujian (*out-of-domain independent test set*) yang diambil dari multi-sesi, multi-pencahayaan, dan minimal 3 vendor sushi komersial berbeda.

---

## 3. Protokol Penimbangan Terurai (Deconstructive Weighing Protocol)

Untuk memperoleh data kalori yang akurat, berat sushi tidak boleh diukur hanya secara gelondongan, melainkan harus diurai menjadi komponen makro sesuai hukum nutrisi:

```
[Total Sushi Weight] = [Shari (Rice)] + [Neta (Topping)] + [Nori (Seaweed)] + [Sauces & Mayo]
```

### 3.1. Spesifikasi Instrumen Pengukuran
* **Timbangan Digital Presisi**: Timbangan analitik atau kitchen scale dengan akurasi **0.01g / 0.1g** (kapasitas minimal 500g, sertifikasi kalibrasi terverifikasi).
* **Alat Pemisah**: Pinset bedah / kuliner stainless steel, spatula silikon kecil, dan cawan petri tare.

### 3.2. Prosedur Operasional Standar (SOP) Penimbangan
1. **Pemeriksaan Suhu & Kondisi**: Pastikan sushi berada pada suhu ruang penyajian ($20^\circ\text{C}\text{--}25^\circ\text{C}$). Catat waktu pembuatan/pembelian.
2. **Tare Wadah**: Letakkan piring saji pada timbangan, lakukan *Tare* hingga indikator menunjukkan `0.00 g`.
3. **Penimbangan Utuh ($W_{\text{total}}$)**:
   - Letakkan 1 porsi sushi utuh di atas piring bersama penanda skala ArUco.
   - Catat $W_{\text{total}}$ (gram) dengan presisi satu desimal.
   - Lakukan pemotretan multi-sudut (Tahap 4).
4. **Dekomposisi Bahan (Dissection)**:
   - Angkat komponen topping utama (*neta*, misal irisan salmon atau kani) menggunakan pinset. Letakkan pada cawan petri terpisah, catat beratnya ($W_{\text{topping}}$).
   - Bersihkan residu saus/mayo pada topping ke wadah terpisah, timbang saus ($W_{\text{sauce}}$).
   - Lepaskan sabuk rumput laut (*nori belt*), timbang ($W_{\text{nori}}$).
   - Timbang kepalan nasi sushi (*shari*) yang tersisa ($W_{\text{shari}}$).
5. **Verifikasi Konservasi Massa**:
   Hitung deviasi residu:
   $$\Delta W = \left| W_{\text{total}} - (W_{\text{topping}} + W_{\text{shari}} + W_{\text{nori}} + W_{\text{sauce}}) \right|$$
   - Toleransi validitas: $\Delta W \le 0.3\text{ gram}$ (kehilangan cairan/uap). Jika $\Delta W > 0.3\text{ g}$, ulangi pencatatan atau beri flag *anomaly*.

---

## 4. Protokol Pengambilan Citra (Multimodal Imaging Protocol)

### 4.1. Setup Lingkungan dan Kamera
- **Sensor Citra**: Kamera mirrorless/smartphone dengan sensor $\ge 12\text{ MP}$, mode manual (kunci ISO 100-200, aperture $f/4.0\text{--}f/5.6$, shutter speed $> 1/125\text{s}$ untuk menghindari *motion blur*).
- **Fiducial Metric Reference**:
  - Pasang **ArUco Marker 4x4** berukuran tepat $30.0\text{ mm} \times 30.0\text{ mm}$ yang dicetak laminasi *matte* (anti-pantulan) pada tepi piring.
  - Alternatif/Redundansi: Piring keramik dengan diameter luar terkalibrasi presisi ($D = 180.0\text{ mm} \pm 0.5\text{ mm}$).

### 4.2. Sudut Pengambilan Citra per Sampel
Setiap satu sampel fisik sushi wajib difoto dalam 3 sudut sudut pandang:
1. **Top-Down Ortogonal ($90^\circ \pm 5^\circ$)**:
   - Kamera tegak lurus tepat di atas piring.
   - Digunakan untuk segmentasi luas area permukaan 2D ($A_{\text{proj}}$).
2. **Oblique / Isometrik ($45^\circ \pm 5^\circ$)**:
   - Sudut pandang tipikal manusia saat melihat makanan di atas meja.
   - Menampilkan proporsi ketinggian dan detail tekstur topping.
3. **Eye-Level Profile ($15^\circ \pm 5^\circ$)**:
   - Sudut rendah dari samping piring.
   - Digunakan untuk estimasi ketebalan/ketinggian objek sushi ($H_{\text{object}}$).

### 4.3. Variasi Lingkungan (Mencegah Single-Session Overfitting)
- **Kondisi Pencahayaan**:
  - Cahaya alami (jendela/daylight: 5500K).
  - Cahaya lampu ruangan hangat (warm white: 3000K).
  - Cahaya lampu meja standar (cool white LED: 4000K).
- **Variasi Latar Belakang / Piring**:
  - Piring putih polos keramik.
  - Piring bermotif kayu / slate gelap.
  - Piring conveyor melamin standar restoran sushi.

---

## 5. Rencana Ukuran Sampel dan Desain Sampling

Untuk mencapai signifikansi statistik dalam pengujian regresi berat porsi (dengan margin of error $\le 5\%$ dan interval kepercayaan $95\%$):

| Kategori Sushi | Target Varian Hidangan | Sampel Fisik Unik | Total Foto (3 Sudut $\times$ 2 Cahaya) |
|---|:---:|:---:|:---:|
| **Nigiri** (`aburi_salmon`, `aburi_mayo`, `kani`, `tamago`) | 4 varian | $4 \times 35 = 140$ pcs | 840 citra |
| **Gunkan** (`corn_mayo`, `tobiko`, `gunkan_nori`) | 3 varian | $3 \times 35 = 105$ pcs | 630 citra |
| **Maki / Hosomaki** (`kappa_maki`, `tamago_maki`) | 2 varian | $2 \times 35 = 70$ pcs | 420 citra |
| **Uramaki** (`tamago_kani_uramaki`) | 1 varian | $1 \times 35 = 35$ pcs | 210 citra |
| **Inari** (`kani_salad_inari`) | 1 varian | $1 \times 35 = 35$ pcs | 210 citra |
| **TOTAL TARGET** | **11 kelas** | **385 pcs fisik** | **2.310 citra** |

*Catatan Vendor*: Sampel diperoleh dari 3 sumber independen:
- Vendor A (Restoran Sushi Chain Komersial Grade A): 40%
- Vendor B (Restoran Sushi Chain Komersial Grade B): 35%
- Vendor C (Sushi Supermarket / Retail Pack): 25%

---

## 6. Skema Metadata dan Struktur Penyimpanan Dataset Baru

Setiap sesi akuisisi dicatat ke dalam file metadata relasional:

```
sushi_weight_dataset/
├── raw_images/
│   ├── SESSION_01/
│   │   ├── S01_D01_top_light1.jpg
│   │   ├── S01_D01_obl_light1.jpg
│   │   └── S01_D01_eye_light1.jpg
├── labels_yolo/
│   ├── S01_D01_top_light1.txt
├── metadata_weighing.csv
└── README.md
```

### Struktur Kolom `metadata_weighing.csv`:
1. `sample_id`: Kode unik sampel (misal: `S01_NIG_SALMON_01`).
2. `session_id`: ID sesi pengambilan gambar.
3. `vendor_source`: Asal pembelian sushi.
4. `class_id` & `class_name`: Kelas referensi 11 hidangan privat.
5. `total_weight_g`: Berat total utuh ditimbang (gram).
6. `shari_weight_g`: Berat nasi shari (gram).
7. `topping_weight_g`: Berat topping ikan/telur (gram).
8. `nori_weight_g`: Berat rumput laut (gram).
9. `sauce_weight_g`: Berat saus/mayo jika ada (gram).
10. `calculated_usda_kcal`: Nilai kalori yang dihitung dari tabel nutrisi USDA terbobot.
11. `marker_detected`: Status deteksi ArUco marker (`true`/`false`).
12. `pixel_per_mm_ratio`: Rasio skala piksel per milimeter dari penanda.

---

## 7. Rencana Integrasi ke Tahap Pelatihan Regresi Porsi

Setelah data bobot fisik terkumpul:
1. **Input**: Bounding box / mask poligon dari model YOLOv8 (E1 atau E2) yang dikombinasikan dengan rasio skala metrik.
2. **Feature Extractor**: Ekstraksi fitur luas metrik ($A_{\text{mm}^2}$), rasio aspek ($w/h$), konfidensi deteksi, dan kelas hidangan.
3. **Regression Model**: Melatih model regresi (Gradient Boosting / Ridge Regression / LightGBM, atau Multi-Layer Perceptron) untuk memprediksi `predicted_weight_g`.
4. **Evaluasi Regresi**: Menghitung Mean Absolute Error (MAE dalam gram), Root Mean Squared Error (RMSE), dan Mean Absolute Percentage Error (MAPE $\le 10\%$).
5. **Kalori Output**: Mengalikan `predicted_weight_g` dengan matriks nutrisi USDA pada `nutrition_dataset_schema.csv` untuk menghasilkan profil kalori akhir.

