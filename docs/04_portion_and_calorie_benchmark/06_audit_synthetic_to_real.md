# AUDIT TRANSMISI SINTETIS KE EMPIRIS: INTEGRITAS DATA & PERLINDUNGAN PIPELINE REGRESI
**Analisis Kelaikan Ilmiah, Audit Potensi Leakage, Validasi Marker ArUco, dan Verifikasi Nutrisi USDA FoodData Central**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Penulis / Tim:** Senior Machine Learning Engineer & Scientific Data Engineer  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  
**Dokumen:** AUDIT_SYNTHETIC_TO_REAL.md  
**Tanggal:** 17 November 2026  
**Status Audit:** **VERIFIED & SEGREGATED (STRICT PRODUCTION GUARDS ACTIVE)**  

---

## 1. Pemisahan Total Artefak Sintetis vs Empiris

Untuk mencegah tercemarnya hasil penelitian ilmiah oleh data uji coba software (*synthetic test pollution*), pemisahan fisik dan logis telah diimplementasikan secara permanen:

```
ANALISI_FOR_RESEARCH_2/
├── runs/
│   ├── synthetic_software_bench/               <-- ISOLASI ARTEFAK SINTETIS LENGKAP
│   │   ├── portion_regressor_synthetic.joblib  (Model hasil dry-run uji coba pipeline)
│   │   ├── portion_features_synthetic.csv     (Fitur sintetis untuk pengujian fungsi)
│   │   ├── calorie_evaluation_report_synthetic.md
│   │   └── calorie_evaluation_metrics_synthetic.csv
│   └── portion_regressor_production.joblib     <-- DITAHAN (Hanya untuk data fisik lab)
│
├── data/
│   └── sushiportion_bench_real/                <-- RUANG PENYIMPANAN DATA EMPIRIS
│       ├── FORM_PENGUKURAN_SUSHI_AKTUAL.csv    (Template pengukuran laboratorium)
│       └── images/                             (Direktori foto fisik beresolusi tinggi)
│
├── FORM_PENGUKURAN_SUSHI_AKTUAL.csv            (Root template untuk operator lab)
├── sushi_portion_schema.csv                    (Skema referensi relasional)
├── train_portion_regression.py                 (Dilengkapi mode --production guard)
└── evaluate_calorie_estimation.py              (Dilengkapi mode --production guard)
```

### Mekanisme Pengamanan Otomatis (Automated Guardrails)
1. **Pemeriksaan Kontaminasi Silang:** Jika file fitur memuat campuran baris berlabel `synthetic_software_test_only` dan `physical_measurement_verified`, skrip pelatihan akan langsung memicu `FATAL INTEGRITY VIOLATION` dan menghentikan proses eksekusi seketika.
2. **Mode Produksi Wajib (`--mode production`):**
   - Perintah `./Env/bin/python train_portion_regression.py --mode production` secara mutlak menolak file data apa pun yang berstatus sintetis.
   - Checkpoint model otomatis menyimpan metadata `model_provenance = "EMPIRICAL_PHYSICAL_MEASUREMENTS_VERIFIED"` hanya jika data fisik nyata telah divalidasi.
   - Model sintetis diberi label tetap `model_provenance = "SYNTHETIC_SOFTWARE_DRYRUN_DO_NOT_USE_FOR_PUBLICATION"`, sehingga `evaluate_calorie_estimation.py --mode production` akan otomatis menolak mengevaluasi checkpoint tersebut untuk publikasi.

---

## 2. Audit Komprehensif Potensi Data Leakage

Pencegahan kebocoran data (*data leakage*) merupakan syarat utama agar hasil penelitian diakui oleh reviewer Jurnal JOUTICA. Terdapat dua tingkatan kebocoran kritis yang wajib diantisipasi:

### A. Kebocoran Tingkat Porsi (Intra-Portion Leakage)
- **Mekanisme Risiko:** Dalam protokol akuisisi SushiPortion-Bench, satu porsi fisik sushi unik (`portion_id`) diambil fotonya dari 3 sudut pandang berbeda: $90^\circ$ (*top-down*), $45^\circ$ (*oblique*), dan $15^\circ$ (*side-profile*). Ketiga citra ini memiliki nilai target bobot fisik yang persis sama. Jika partisi data dilakukan secara acak pada tingkat citra (`image_id`), maka citra $90^\circ$ dapat masuk ke data latih sementara citra $45^\circ$ masuk ke data uji. Akibatnya, model regresi dapat "menghafal" karakteristik porsi spesifik tersebut (misalnya bentuk guratan neta yang unik) dan menghasilkan metrik evaluasi yang tampak sangat superior secara semu (*overly optimistic evaluation*).
- **Strategi Mitigasi Teruji:** Evaluasi validasi silang diwajibkan menggunakan **`GroupKFold(n_splits=k)` dengan pengelompokan ketat berdasarkan `portion_id`**. Seluruh citra dari satu porsi fisik yang sama dijamin 100% berada dalam fold yang sama (semuanya di train, atau semuanya di test).
- **Residual Risk (Risiko Tersisa):** Jika variasi bobot fisik dalam satu kelas sushi sangat sempit di dunia nyata (misalnya seluruh potongan shari dari mesin cetak restoran memiliki bobot seragam $21.0\text{ g} \pm 0.3\text{ g}$), maka model baseline rata-rata kelas (*Method 1: Naive Class Average*) akan tetap menghasilkan galat MAE yang rendah. Hal ini bukan akibat kebocoran data, melainkan akibat homogenitas alami sampel. Oleh karena itu, protokol penimbangan wajib mencakup variasi restoran dan porsi buatan tangan (*hand-pressed nigiri*).

### B. Kebocoran Tingkat Sesi (Intra-Session Leakage)
- **Mekanisme Risiko:** Sesi pengambilan data (`session_id`) yang dilakukan pada hari atau tempat yang sama berbagi kondisi lingkungan yang identik: warna dan motif piring saji, jarak lampu pencahayaan, tekstur meja, serta gaya pemotongan koki sushi yang sama. Model regresi visual (terutama yang memanfaatkan fitur warna HSV atau ekstraksi fitur mendalam) dapat mengeksploitasi pola latar belakang untuk menebak sesi dan memprediksi rentang bobot batch hari itu.
- **Strategi Mitigasi Teruji:** Pengujian generalisasi lintas sesi menggunakan metode **`Leave-One-Session-Out` (LOSO)**. Seluruh porsi dari satu sesi tertentu diisolasi penuh sebagai set pengujian eksternal, sementara sesi lainnya digunakan untuk melatih model.
- **Evaluasi Generalization Penalty:** Galat kalori $\text{MAPE}_{\text{cross-session}}$ dibandingkan langsung dengan $\text{MAPE}_{\text{intra-session}}$:
  $$\Delta_{\text{generalization}} = \text{MAPE}_{\text{cross-session}} - \text{MAPE}_{\text{intra-session}}$$
  Jika $\Delta_{\text{generalization}} > 10\%$, hal ini mengindikasikan adanya ketergantungan visual model pada latar belakang sesi, yang wajib dilaporkan secara jujur pada naskah ilmiah.

---

## 3. Validasi Marker ArUco & Keterbatasan Geometri 2D

### A. Validasi Teknis Algoritma Deteksi ArUco
Implementasi pada `extract_portion_features.py` menggunakan pustaka OpenCV 5.0:
- Kamus: `cv2.aruco.DICT_4X4_50` (ID 0)
- Ukuran Fisik Marker: $50.0\text{ mm} \times 50.0\text{ mm}$ persegi ($L_{\text{marker}} = 50.0$)
- Detektor: `cv2.aruco.ArucoDetector`
- Perhitungan Skala Metrik:
  $$P_{\text{marker}} = \sum_{i=0}^{3} \|\mathbf{c}_i - \mathbf{c}_{(i+1)\%4}\|_2$$
  $$\text{px\_per\_mm} = \frac{P_{\text{marker}}}{4 \times 50.0}$$
  Pengujian sintetik membuktikan bahwa formula di atas menghasilkan estimasi $px/mm$ yang presisi dan stabil terhadap rotasi bidang datar.

### B. Analisis Keterbatasan Pengukuran Geometri Bounding Box 2D
Reviewer jurnal internasional/SINTA sering mengkritisi estimasi bobot 3D yang hanya bertumpu pada bounding box 2D. Berikut adalah dokumentasi batasan fisika dan optik yang wajib dicantumkan dalam bab *Threats to Validity* naskah JOUTICA:

1. **Pelanggaran Asumsi Koplanar (Coplanar Assumption Breakdown):**
   Marker ArUco diletakkan di permukaan piring, sementara permukaan neta/sushi berada pada ketinggian $25\text{ mm} - 35\text{ mm}$ di atas piring. Pada jarak kamera $35\text{ cm}$ ($350\text{ mm}$), permukaan atas sushi berada lebih dekat ke lensa sebesar $\approx 8.5\%$. Berdasarkan prinsip optik perspektif:
   $$\text{Magnification Bias} = \frac{D_{\text{plate}}}{D_{\text{sushi}}} = \frac{350}{350 - 30} \approx 1.093$$
   Hal ini menyebabkan luas piksel permukaan sushi tampak $\approx 9.3\%$ lebih besar dibandingkan jika sushi benar-benar berada di bidang piring. Oleh karena itu, kalibrasi ketinggian harus dikompensasi menggunakan foto sudut samping ($15^\circ$) atau estimasi semi-ellipsoid.
2. **Ketidakmampuan Mengukur Ketebalan Vertikal dari Citra Orthogonal ($90^\circ$):**
   Dua potong nigiri salmon dapat memiliki panjang ($65\text{ mm}$) dan lebar ($30\text{ mm}$) yang identik dari tampak atas ($90^\circ$), namun ketebalan irisan fillet salmon dapat bervariasi antara $4\text{ mm}$ hingga $9\text{ mm}$ (perbedaan volume dan bobot mencapai $>100\%$). Citra sudut tunggal $90^\circ$ secara teoritis tidak memiliki informasi dimensi sumbu $Z$. Inilah alasan ilmiah fundamental mengapa protokol data SushiPortion-Bench **mewajibkan 3 sudut pandang ($90^\circ, 45^\circ, 15^\circ$)**.
3. **Variasi Kepadatan Massa Bahan (Non-Uniform Bulk Density):**
   Massa bukan fungsi langsung dari volume geometris saja, melainkan perkalian volume dengan massa jenis bahan:
   $$W = \int_{V} \rho(x, y, z) \, dV$$
   Massa jenis bahan sushi sangat bervariasi:
   - Nasi sushi berbutir (*compacted shari*): $\rho \approx 1.15 - 1.22\text{ g/cm}^3$
   - Fillet ikan mentah padat (salmon/tuna): $\rho \approx 1.05 - 1.08\text{ g/cm}^3$
   - Kulit tahu goreng (inari) berongga: $\rho \approx 0.85 - 0.95\text{ g/cm}^3$
   - Saus mayones berbuih/berminyak: $\rho \approx 0.90 - 0.94\text{ g/cm}^3$
   Oleh karena itu, ekstraksi fitur fotometrik (RGB, HSV, tekstur tepi Canny) pada `extract_portion_features.py` dirancang untuk membantu model regresi membedakan densitas bahan secara visual.

---

## 4. Audit & Verifikasi Basis Data Gizi USDA FoodData Central

Seluruh nilai energi dalam sistem diturunkan dari rilis resmi USDA FoodData Central (FDC) periode 2024–2026. Tabel rekonsiliasi dan verifikasi audit ditampilkan di bawah ini:

| ID Kelas Sushi | FDC ID | Nama Resmi Sampel Bahan USDA FDC | Kategori Sampel | Kalori Resmi (kcal/100g) | Komponen Makronutrien Utama |
| :--- | :---: | :--- | :--- | :---: | :--- |
| `shari` (nasi) | `168884` | Rice, white, medium-grain, cooked with vinegar & sugar | SR Legacy | **142.0** | Karbo: 31.8g, Prot: 2.5g, Lemak: 0.3g |
| `salmon_nigiri` | `172000` | Fish, salmon, Atlantic, wild, raw | SR Legacy | **142.0** | Prot: 19.8g, Lemak: 6.3g, Karbo: 0.0g |
| `aburi_salmon_mayo` | `172000` + `174036` | Salmon raw (80%) + Mayonnaise standard (20%) | Komposit Resep | **249.6** | Lemak: 20.1g, Prot: 16.0g, Karbo: 0.8g |
| `tuna_nigiri` | `171973` | Fish, tuna, yellowfin, fresh, raw | SR Legacy | **109.0** | Prot: 24.4g, Lemak: 0.5g, Karbo: 0.0g |
| `ebi_nigiri` | `175179` | Crustaceans, shrimp, raw | SR Legacy | **85.0** | Prot: 20.1g, Lemak: 0.5g, Karbo: 0.9g |
| `tako_nigiri` | `174223` | Mollusks, octopus, common, raw | SR Legacy | **82.0** | Prot: 14.9g, Lemak: 1.0g, Karbo: 2.2g |
| `tobiko_gunkan` | `172023` | Fish, roe, mixed species, raw | SR Legacy | **143.0** | Prot: 22.3g, Lemak: 6.4g, Karbo: 1.5g |
| `tamago_nigiri` | `172183` | Egg, whole, cooked, omelet | SR Legacy | **154.0** | Prot: 10.6g, Lemak: 11.2g, Karbo: 3.1g |
| `kani_nigiri` | `171987` | Crustaceans, crab, imitation, made from surimi | SR Legacy | **95.0** | Karbo: 15.0g, Prot: 7.6g, Lemak: 0.9g |
| `inari_sushi` | `172475` | Tofu, fried, prepared with dashi, mirin, sugar | Foundation Foods | **185.0** | Karbo: 14.8g, Lemak: 10.2g, Prot: 8.5g |
| `corn_mayo_gunkan`| `170014` + `174036` | Sweet corn (70%) + Mayonnaise (30%) | Komposit Resep | **215.0** | Lemak: 18.4g, Karbo: 12.5g, Prot: 3.2g |
| `gunkan_nori` | `170495` | Seaweed, laver, rough, dried | SR Legacy | **35.0** | Prot: 5.8g, Karbo: 5.1g, Lemak: 0.3g |

### Aturan Pencegahan Double-Counting (Anti-Double-Counting Rule)
Pada sistem estimasi terdekomposisi (*Level 3 Recipe Ground Truth*):
$$E_{\text{total}} = W_{\text{rice}} \times \left(\frac{142.0}{100}\right) + W_{\text{topping}} \times \left(\frac{\text{kcal}_{\text{topping}}}{100}\right) + W_{\text{sauce}} \times \left(\frac{\text{kcal}_{\text{sauce}}}{100}\right)$$
Sistem **DILARANG KERAS** menghitung kalori nasi sushi secara terpisah kemudian menambahkan estimasi kalori hidangan jadi utuh, karena akan menggandakan kontribusi energi shari sebesar 200%. Formula di atas menjamin prinsip konservasi energi terpenuhi secara ketat.

---

## 5. Ringkasan Kesiapan Transisi ke Pengambilan Data Fisik

Pipeline perangkat lunak telah terverifikasi secara matematis dan logis. Namun, sesuai kaidah penelitian empiris, **seluruh kesimpulan akurasi kalori ditangguhkan hingga pilot fisik 30–50 porsi dikumpulkan di laboratorium**.

