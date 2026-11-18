# Rencana Arsitektur Sistem Sushi AI: Opsi C (Hierarchical Detection, Portion Regression, and Nutritional Breakdown)

**Dokumen**: Spesifikasi Arsitektur Sistem & Formulasi Matematis  
**Status**: Desain Teknis Pra-Pelatihan  
**Tanggal**: 16 November 2026  
**Penulis**: Rinna-chan (Asisten AI) & Research Team  

---

## 1. Konteks dan Justifikasi Keputusan Arsitektur

Berdasarkan audit mendalam terhadap dataset gabungan (*Combined21*) pada Tahap 2, ditemukan anomali fundamental yang melarang model deteksi objek dilatih secara naif (*single flat multi-class detector*) pada 21 kelas secara bersamaan:

1. **Zero Co-occurrence Problem**: Tidak ada satu pun citra dari 3.428 citra yang memiliki label anotasi gabungan dari kedua sumber (*co-occurrence rate = 0*).
2. **Unannotated Ground Truth Penalty**: Pada citra dataset privat (11 kelas resep hidangan), komponen bahan seperti irisan salmon pada `aburi_salmon_nigiri` atau telur pada `tamago_nigiri` tidak dilabeli sebagai kelas publik `salmon` atau `tamagoyaki`. Akibatnya, fungsi *loss* deteksi objek (seperti YOLOv8 *box loss* dan *classification loss*) akan menghukum model (*false penalty*) apabila model mengenali keberadaan irisan salmon di atas piring sushi privat.
3. **Konflik Level Semantik**: Dataset publik (10 kelas) merepresentasikan **komponen/bahan baku (*ingredient/topping level*)**, sedangkan dataset privat (11 kelas) merepresentasikan **nama hidangan lengkap berbasis resep (*recipe/dish level*)**.
4. **Ketimpangan Kelas Ekstrem**: Rasio frekuensi antarkelas mencapai 40.7:1 (1.588 bounding box untuk `kappa_maki` vs hanya 39 bounding box untuk `tamagoyaki`), yang menyebabkan *class imbalance gradient starvation* pada kelas-kelas minoritas.

Oleh karena itu, **Opsi C (Arsitektur Pipeline Hierarkis & Moduler)** dipilih sebagai landasan sistem estimasi kalori sushi berbasis citra.

---

## 2. Diagram Alur Pipeline Opsi C

Berikut adalah arsitektur multi-tahap sistem estimasi kalori dan makronutrisi sushi:

```mermaid
flowchart TD
    subgraph InputStage["1. Input & Pra-pemrosesan"]
        RawImage["Citra Masukan (RGB)"] --> PreProc["Normalisasi & Deteksi Fiducial Marker"]
        PreProc --> ScaleCalc["Hitung Rasio Piksel-ke-Metrik (s = d_ref / p_ref)"]
    end

    subgraph DetectionStage["2. Multi-Model Detection Engine"]
        RawImage --> DetPrivate["Primary Detector (Private11)<br/>YOLOv8 Fine-tuned<br/>Output: Dish Class, BBox, Conf"]
        RawImage --> DetPublic["Secondary Detector (Public10)<br/>YOLOv8 Pretrained<br/>Output: Ingredient Class, BBox, Conf"]
    end

    subgraph AssociationStage["3. Spatial Association & Cross-Validation"]
        DetPrivate --> AssocEngine["Spatial Overlap & IoU Engine<br/>Top-down Spatial Verification"]
        DetPublic --> AssocEngine
        AssocEngine --> VerifiedDish["Hidangan Terverifikasi & Komponen Terpetakan"]
    end

    subgraph PortionStage["4. Portion & Volume Regression Module"]
        VerifiedDish --> BBoxGeometry["Ekstraksi Geometri BBox (w, h, aspect ratio)"]
        ScaleCalc --> VolumeModel["Pemodelan Volume Semu (V = alpha * A^1.5)"]
        BBoxGeometry --> VolumeModel
        VolumeModel --> DensityMatrix["Matriks Densitas Bahan (rho)"]
        DensityMatrix --> WeightEst["Estimasi Berat Total & Bahan (W = rho * V)"]
    end

    subgraph NutritionStage["5. Calorie & Nutritional Decomposition"]
        WeightEst --> RecipeDecomp["Dekomposisi Resep (Nasi, Topping, Nori, Saus)"]
        RecipeDecomp --> USDALookup["USDA FoodData Central Nutritional Matrix"]
        USDALookup --> MacroCalc["Kalkulasi Energi & Makronutrisi (kcal, P, L, K)"]
    end

    subgraph OutputStage["6. Output Profil Nutrisi"]
        MacroCalc --> FinalOutput["Output Terstruktur:<br/>- Deteksi Kelas & Jumlah Pcs<br/>- Estimasi Berat (gram)<br/>- Total Kalori (kcal)<br/>- Rincian Makronutrisi"]
    end
```

---

## 3. Komponen-Komponen Sistem

### 3.1. Primary Dish Detector (`Private11`)
- **Fungsi**: Mendeteksi 11 kelas hidangan sushi lengkap (`aburi_salmon_nigiri`, `kappa_maki`, `tobiko_gunkan`, dll.).
- **Peran**: Menentukan identitas hidangan dasar, morfologi penyajian (*nigiri*, *maki*, *gunkan*, *inari*, *uramaki*), dan jumlah porsi (*piece count*).

### 3.2. Secondary Ingredient Detector (`Public10`)
- **Fungsi**: Mendeteksi 10 kelas bahan/topping (`salmon`, `tuna`, `shrimp`, `tamagoyaki`, `octopus`, dll.).
- **Peran**: Berfungsi sebagai validator fitur independen. Jika model hidangan privat mendeteksi `private_aburi_salmon_nigiri` dengan konfidensi moderat, kehadiran deteksi `public_salmon` pada koordinat yang tumpang tindih (*overlapping bounding box*) meningkatkan *confidence score* akhir.

### 3.3. Spatial Association & Hierarchical Fusion Logic
- Memverifikasi konsistensi relasi spasial:
  $$\text{IoU}_{\text{containment}} = \frac{\text{Area}(B_{\text{ingredient}} \cap B_{\text{dish}})}{\text{Area}(B_{\text{ingredient}})}$$
  Jika $\text{IoU}_{\text{containment}} \ge 0.70$, maka deteksi bahan $B_{\text{ingredient}}$ diasosiasikan secara hierarkis ke dalam hidangan $B_{\text{dish}}$.

### 3.4. Portion & Volume Regression Engine
- Mengestimasi dimensi fisik (panjang, lebar, tinggi) sushi dalam satuan metrik (milimeter dan sentimeter kubik).
- Memanfaatkan rasio piksel-ke-milimeter dari objek referensi (*reference marker*).

### 3.5. Nutritional Decomposition Engine (USDA-Linked)
- Mengonversi estimasi berat fisik (gram) ke nilai kalori (kcal) dan makronutrisi (protein, lemak, karbohidrat, natrium) berdasarkan formula baku dekomposisi resep dan database USDA.

---

## 4. Formulasi Matematis Sistem

### 4.1. Kalibrasi Skala Piksel ke Metrik (Pixel-to-Metric Scale Ratio)
Apabila citra memuat penanda kalibrasi dengan dimensi fisik nyata yang diketahui (misalnya diameter piring $D_{\text{real}}$ atau fiducial ArUco marker $L_{\text{real}}$):

$$s = \frac{D_{\text{real}}}{D_{\text{pixel}}} \quad [\text{cm/pixel}]$$

Jika penanda kalibrasi tidak tersedia langsung di piring, skala diestimasi menggunakan jarak fokal kamera $f$ dan asumsi tinggi kamera $H_{\text{cam}}$:

$$s_{\text{approx}} = \frac{H_{\text{cam}}}{f}$$

### 4.2. Estimasi Luas Permukaan Terproyeksi ($A_{\text{proj}}$)
Dari bounding box deteksi $(w_{\text{box}}, h_{\text{box}})$ dalam piksel:

$$w_{\text{real}} = w_{\text{box}} \times s, \quad h_{\text{real}} = h_{\text{box}} \times s$$

Untuk bentuk elipsoidal sushi (seperti *nigiri* atau *gunkan*):

$$A_{\text{proj}} = \frac{\pi}{4} \cdot w_{\text{real}} \cdot h_{\text{real}}$$

Untuk bentuk silindris/persegi (seperti *maki* atau *uramaki*):

$$A_{\text{proj}} = k_{\text{shape}} \cdot w_{\text{real}} \cdot h_{\text{real}}$$

di mana $k_{\text{shape}} \in [0.78, 0.95]$ bergantung pada kelas geometri sushi.

### 4.3. Pemodelan Volume Semu (Pseudo-Volume Modeling)
Karena citra monokuler 2D tidak menyediakan kedalaman 3D secara langsung, estimasi tinggi/ketebalan $d_{\text{est}}$ diaproksimasi melalui hukum allometrik atau rasio aspek empiris:

$$d_{\text{est}} = \beta_{\text{class}} \cdot \min(w_{\text{real}}, h_{\text{real}})$$

Sehingga estimasi volume fisik ($V_{\text{pred}}$ dalam $\text{cm}^3$) diformulasikan sebagai:

$$V_{\text{pred}} = A_{\text{proj}} \cdot d_{\text{est}} = \alpha_{\text{class}} \cdot (w_{\text{real}} \cdot h_{\text{real}})^{1.5}$$

di mana $\alpha_{\text{class}}$ adalah koefisien bentuk empiris spesifik per jenis sushi.

### 4.4. Estimasi Massa/Berat ($\hat{W}$)
Massa sushi dihitung berdasarkan densitas volumetrik rata-rata $\rho_{\text{eff}}$ ($\text{g/cm}^3$):

$$\hat{W} = \rho_{\text{eff}} \cdot V_{\text{pred}}$$

Secara umum, sushi memiliki densitas gabungan antara nasi kepal padat ($\rho_{\text{shari}} \approx 1.15\text{--}1.25\text{ g/cm}^3$) dan neta/topping ($\rho_{\text{topping}} \approx 1.02\text{--}1.10\text{ g/cm}^3$). Densitas efektif rata-rata adalah $\bar{\rho} \approx 1.12\text{ g/cm}^3$.

### 4.5. Dekomposisi Komponen Resep dan Kalkulasi Energi Nutrisi
Untuk hidangan sushi $k$, berat total $\hat{W}_k$ didekomposisi menjadi $M$ komponen bahan:

$$\hat{W}_{k,m} = \omega_{k,m} \cdot \hat{W}_k, \quad \sum_{m=1}^{M} \omega_{k,m} = 1.0$$

di mana:
- $\omega_{k,\text{shari}}$: Fraksi berat nasi sushi (shari), umumnya $0.55\text{--}0.70$.
- $\omega_{k,\text{topping}}$: Fraksi berat irisan ikan/telur/topping utama, umumnya $0.25\text{--}0.40$.
- $\omega_{k,\text{sauce}}$: Fraksi bahan pelengkap (mayonnaise, saus aburi), umumnya $0.00\text{--}0.10$.
- $\omega_{k,\text{nori}}$: Fraksi rumput laut kering (nori), umumnya $0.01\text{--}0.03$.

Total kalori (energi metabolis, $\hat{E}_{\text{total}}$ dalam $\text{kcal}$) dihitung melalui *matrix dot-product* terhadap densitas energi baku USDA:

$$\hat{E}_{\text{total}} = \sum_{k=1}^{N_{\text{detected}}} \sum_{m=1}^{M} \left( \hat{W}_{k,m} \times \frac{C_m}{100} \right)$$

di mana $C_m$ adalah kandungan kalori per 100 gram dari komponen bahan $m$ berdasarkan USDA FoodData Central.

---

## 5. Analisis Perambatan Kesalahan (Error Propagation Analysis)

Ketidakpastian dalam estimasi akhir kalori merupakan fungsi perambatan dari kesalahan tiap modul:

$$\sigma_{E}^2 \approx \left( \frac{\partial E}{\partial \text{Class}} \right)^2 \sigma_{\text{det}}^2 + \left( \frac{\partial E}{\partial s} \right)^2 \sigma_{s}^2 + \left( \frac{\partial E}{\partial V} \right)^2 \sigma_{V}^2 + \left( \frac{\partial E}{\partial \rho} \right)^2 \sigma_{\rho}^2 + \left( \frac{\partial E}{\partial C} \right)^2 \sigma_{C}^2$$

1. **Detection Error ($\sigma_{\text{det}}$)**:
   - Kesalahan klasifikasi jenis sushi (misal `aburi_salmon_nigiri` vs `aburi_salmon_nigiri_mayo`). Mayonnaise memiliki densitas kalori $\approx 680\text{ kcal}/100\text{g}$, sedangkan salmon mentah $\approx 142\text{ kcal}/100\text{g}$. Kesalahan mendeteksi *topping mayo* pada 5 gram saus dapat mendistorsi $\pm 34\text{ kcal}$ per potong.
2. **Scale & Perspective Distortion ($\sigma_{s}$)**:
   - Karena $V \propto s^3$, kesalahan 10% pada kalibrasi skala metrik $s$ melipatgandakan kesalahan estimasi volume hingga:
     $$(1 + 0.10)^3 - 1 \approx 33.1\%$$
   - Inilah mengapa fiducial marker atau referensi dimensi piring standar sangat krusial.
3. **Volume / Shape Approximation Error ($\sigma_{V}$)**:
   - Variasi tinggi gundukan nasi (*shari packing density*) yang tidak tertangkap dari sudut pandang *top-down* (90°).
4. **Density & Recipe Variance ($\sigma_{\rho}, \sigma_{C}$)**:
   - Variasi kandungan gula/cuka dalam nasi sushi antar-restoran, serta variasi kadar lemak (*marbling*) pada ikan salmon liar vs salmon budidaya (perbedaan lemak bisa berkisar 6% hingga 13%).

---

## 6. Langkah Implementasi Bertahap

| Tahap | Modul | Luaran Teknis |
|---|---|---|
| **Fase 1** | Benchmarking Model Deteksi | Model YOLOv8 terlatih untuk E1 (Private11), E2 (Transfer Public10 $\to$ Private11), dan E3 (Public10). |
| **Fase 2** | Integrasi Deteksi Ganda (E4) | Skrip inferensi gabungan dengan aturan spasial IoU dan rekonsiliasi label topping. |
| **Fase 3** | Akuisisi Data Berat Fisik | Pengumpulan dataset penimbangan aktual ($N \ge 330$ sampel sushi fisik dengan penanda skala). |
| **Fase 4** | Kalibrasi Regresi Regresi Porsi | Pelatihan regresi multivariat (atau fine-tuning Depth/Segmentation) untuk memprediksi gram aktual. |
| **Fase 5** | Validasi End-to-End Nutrisi | Evaluasi Mean Absolute Percentage Error (MAPE) kalori prediksi vs kalori laboratorium/tabel. |

