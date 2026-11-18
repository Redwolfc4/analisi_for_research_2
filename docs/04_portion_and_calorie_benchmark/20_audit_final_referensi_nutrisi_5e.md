# 🥗 AUDIT FINAL REFERENSI NUTRISI & PORSI — TAHAP 5E

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Tahap:** 5E Fase 2 — Rekonsiliasi Final Basis Data Nutrisi & Porsi Standar  
**Status Audit:** SCIENTIFIC NUTRITION AUDIT LOCKED & VERIFIED  
**Tanggal:** 18 November 2026  
**Standar Basis Data:** USDA FoodData Central (SR Legacy) & MEXT Japan Standard Tables (Rev. 8)  
**Penulis:** Senior Machine Learning Engineer, Computer Vision Researcher, & Scientific Data Engineer  

---

## 1. Eksekutif Ringkasan Audit

Audit ini merupakan rekonsiliasi final dan penetapan sumber kebenaran (*single source of truth*) untuk seluruh nilai densitas energi, identitas FDC ID, dekonstruksi bahan kuliner, dan status validitas nutrisi pada 11 kelas hidangan Private11. Seluruh kekeliruan FDC ID warisan masa lalu (seperti FDC daging sapi untuk mayones, atau kacang babi untuk surimi) telah **DIELIMINASI TOTAL** pada Fase 1.1 dan diverifikasi secara independen sebelum implementasi Fase 2.

### Prinsip Ilmiah yang Ditetapkan:
1. **Transparansi Integritas Data:** Tidak ada data fiktif atau pembulatan spekulatif. Setiap bahan memiliki FDC ID resmi USDA SR Legacy atau kode MEXT Jepang yang dapat dilacak secara publik.
2. **Dekonstruksi Termodinamika Presisi:** Kalori porsi komposit dihitung berdasarkan hukum kekekalan massa dan penjumlahan energi komponen ($E = \sum W_k \rho_k / 100$).
3. **Pembedaan Olahan & Varietas:** Menolak penyederhanaan bahwa semua salmon identik (membedakan penambahan saus mayo aburi), membedakan beras putih tawar dengan nasi sushi cuka (*su-meshi*), serta membedakan rumput laut basah mentah dengan lembaran *yaki-nori* kering panggang.

---

## 2. Taksonomi 6 Status Validitas & Provenance

Untuk menghindari misrepresentasi akademik dalam artikel jurnal JOUTICA, setiap estimasi kalori dan asumsi berat wajib membawa satu dari 6 label status validitas resmi berikut:

| Status Klasifikasi | Kode Label Sistem | Definisi Metodologis | Contoh Penggunaan |
|---|---|---|---|
| **Direct USDA Verification** | `VERIFIED_DIRECT_USDA` | Bahan tunggal cocok 100% dengan item resmi USDA SR Legacy (nama, kondisi olahan, dan densitas energi cocok). | Beras matang medium-grain (FDC 168930: 130 kcal/100g), Salmon Atlantik mentah (FDC 175167: 208 kcal/100g). |
| **Comparable Reference** | `VERIFIED_COMPARABLE_REFERENCE` | Bahan menggunakan proxy komparabel resmi USDA karena ketiadaan spesies spesifik (analogi taksonomi terdekat). | Tobiko (telur ikan terbang) dipetakan ke telur ikan campuran (*fish roe mixed species raw*, FDC 175132: 143 kcal/100g). |
| **External Standard** | `VERIFIED_EXTERNAL_STANDARD` | Bahan tidak tersedia dalam bentuk olahan yang tepat di USDA SR Legacy, sehingga mengadopsi standar resmi eksternal yang diakui secara internasional. | Nori kering panggang (*yaki-nori*) mengadopsi standar MEXT Jepang Item 09004 (297 kcal/100g), karena USDA hanya mencatat laver mentah berkadar air tinggi. |
| **Recipe-Derived Proxy** | `RECIPE_DERIVED_PROXY` | Kalori komposit hidangan dihitung dari sintesis matematis komponen-komponen terverifikasi (B2/B1). | Estimasi kalori komposit `aburi_salmon_nigiri`, `corn_mayo_gunkan`, dll. |
| **Unverified Portion Assumption** | `UNVERIFIED_PORTION_ASSUMPTION` | Gramasi atau porsi berat yang diasumsikan berdasarkan praktik kuliner sushi standar, namun belum ditimbang secara analitik empiris di lab. | Asumsi 34g untuk sebutir nigiri (18g shari + 16g neta). |
| **Ambiguous Component** | `AMBIGUOUS_COMPONENT` | Bounding box komponen tunggal yang tidak memiliki konteks wadah hidangan utuh. | Deteksi `gunkan_nori` terisolasi tanpa piring atau isian topping (quantity=0, kcal=0.0). |

---

## 3. Matriks Kanonis 11 Kelas Private11 & Komposisi Bahan

Tabel berikut dirangkum langsung dari file master schema `data/schemas/usda_verified_nutrition_reference.csv`:

| Class ID | Nama Kelas | Tipe Kuliner | Komponen Utama | Dekonstruksi Berat Asumsi ($g$) | Total Berat ($g$) | B2 / B1 (kcal/pc) | B1 Densitas (kcal/100g) | B0 Direct (kcal) | Status Validitas |
|:--:|---|:---:|---|---|:---:|:---:|:---:|:---:|:---:|
| 0 | `aburi_salmon_nigiri` | Complete Dish | Rice + Salmon (No Sauce) | 20g shari + 14g salmon + 0g mayo | 34.0 | 55.12 | 162.12 | 52.0 | `RECIPE_DERIVED_PROXY` |
| 1 | `aburi_salmon_nigiri_mayo` | Complete Dish | Rice + Salmon + Mayo Sauce | 20g shari + 14g salmon + 4g mayo | 38.0 | 82.32 | 216.63 | `null` | `RECIPE_DERIVED_PROXY` |
| 2 | `corn_mayo_gunkan` | Complete Dish | Rice + Nori + Corn + Mayo | 19g shari + 11g corn + 2g nori + 4g mayo | 36.0 | 68.40 | 190.00 | `null` | `RECIPE_DERIVED_PROXY` |
| 3 | `gunkan_nori` | Ambiguous Component | Rice + Nori (Cup Base) | 19g shari + 3g nori | 22.0 | 33.61 | 152.77 | `null` | `AMBIGUOUS_COMPONENT` |
| 4 | `kani_nigiri` | Complete Dish | Rice + Imitation Crab + Nori | 20g shari + 13g surimi + 1g nori | 34.0 | 41.32 | 121.53 | 42.0 | `RECIPE_DERIVED_PROXY` |
| 5 | `kani_salad_inari` | Complete Dish | Rice + Inari/Surimi + Mayo | 24g shari + 24g inari/surimi + 4g mayo | 52.0 | 109.20 | 210.00 | `null` | `RECIPE_DERIVED_PROXY` |
| 6 | `kappa_maki` | Complete Dish | Rice + Nori + Cucumber | 12g shari + 5g timun + 1g nori | 18.0 | 19.32 | 107.33 | 18.0 | `RECIPE_DERIVED_PROXY` |
| 7 | `tamago_kani_uramaki` | Complete Dish | Rice + Tamago/Surimi + Nori | 18g shari + 11g tamago/surimi + 1g nori | 30.0 | 40.36 | 134.53 | `null` | `RECIPE_DERIVED_PROXY` |
| 8 | `tamago_maki` | Complete Dish | Rice + Tamago + Nori | 12g shari + 6g tamago + 1g nori | 19.0 | 27.81 | 146.37 | 26.0 | `RECIPE_DERIVED_PROXY` |
| 9 | `tamago_nigiri` | Complete Dish | Rice + Tamago + Nori | 20g shari + 17g tamago + 1g nori | 38.0 | 55.15 | 145.13 | 52.0 | `RECIPE_DERIVED_PROXY` |
| 10 | `tobiko_gunkan` | Complete Dish | Rice + Tobiko + Nori | 19g shari + 15g tobiko + 2g nori | 36.0 | 52.09 | 144.69 | `null` | `RECIPE_DERIVED_PROXY` |

---

## 4. Analisis Detail Temuan & Koreksi Spesifik

### 4.1 Koreksi Rumput Laut Nori: MEXT 09004 vs USDA FDC 168458
- **Kondisi Lama:** Menggunakan FDC 168458 (*Seaweed, laver, raw*) dengan energi 35 kcal/100g.
- **Koreksi Ilmiah:** FDC 168458 adalah rumput laut mentah basah yang baru dipanen dengan kadar air 85–90%. Lembaran nori yang digunakan membungkus sushi adalah rumput laut kering yang dipanggang (*yaki-nori*). Dalam USDA SR Legacy, tidak terdapat entri spesifik untuk lembaran nori panggang kering.
- **Solusi Terverifikasi:** Menggunakan referensi resmi Kementerian Pendidikan, Kebudayaan, Olahraga, Iptek Jepang (*MEXT Standard Tables of Food Composition in Japan - 2020, 8th Rev.*) **Item 09004** (*Yaki-nori*), dengan densitas energi **297 kcal/100g** (kadar air 2.3%). Karena tidak bersumber langsung dari USDA SR Legacy, statusnya ditandai secara transparan sebagai `UNVERIFIED_IN_USDA_SR_LEGACY` dengan penjaminan `VERIFIED_EXTERNAL_STANDARD`.

### 4.2 Telur Ikan Terbang (Tobiko): FDC 175132
- **Kondisi Lama:** Menggunakan FDC 171987 yang secara fatal merujuk pada ikan tuna kalengan dalam minyak (*canned light tuna in oil*).
- **Koreksi Ilmiah:** FDC 171987 dihapus total. Tobiko dipetakan ke **FDC 175132** (*Fish, roe, mixed species, raw*) dengan energi **143 kcal/100g**.
- **Status Provenance:** Ditandai sebagai `VERIFIED_COMPARABLE_REFERENCE` karena USDA SR Legacy tidak mengisolasi spesies spesifik *flying fish roe* (*Cypselurus heterurus*), melainkan menggunakan campuran spesies telur ikan laut.

### 4.3 Pembedaan Salmon Aburi Polos vs Salmon Aburi Mayo
- **Pembedaan Kuliner:**
  - `aburi_salmon_nigiri` (ID 0) adalah nigiri salmon yang di-seared langsung dengan blowtorch tanpa saus mayones (20g shari + 14g salmon = 34g, **55.12 kcal**).
  - `aburi_salmon_nigiri_mayo` (ID 1) adalah varian dengan tambahan olesan 4g saus mayones Jepang (FDC 171009, 680 kcal/100g) sebelum di-torch (20g shari + 14g salmon + 4g mayo = 38g, **82.32 kcal**, densitas $216.63$ kcal/100g).
  - Pembedaan ini menjamin konsistensi numerik mutlak antara formula dekonstruksi bahan, skema CSV runtime, dan kode evaluasi.

### 4.4 Beras Putih Matang vs Nasi Sushi Berbumbu (*Su-meshi*)
- **Referensi Terpasang:** FDC 168930 (*Rice, white, medium-grain, cooked*) = **130 kcal/100g**.
- **Catatan Dokumentasi:** Nasi sushi autentik (*su-meshi*) dibumbui dengan cuka beras (*komezu*), gula, dan garam, yang dapat menaikkan densitas kalori menjadi ~150–156 kcal/100g tergantung rasio gula resep. Sistem mendokumentasikan batasan ini: basis data saat ini menggunakan beras putih dasar 130 kcal/100g dari USDA SR Legacy, dan akan disesuaikan saat penimbangan dekonstruksi fisik empiris dilakukan.

### 4.5 Penghapusan Anomali FDC Masa Lalu
Berikut bukti rekonsiliasi pembersihan FDC ID yang telah dilakukan:
- **Mayones:** Dari FDC 174036 (Ground beef 80/20) $\to$ **FDC 171009** (*Mayonnaise, regular*, 680 kcal/100g).
- **Surimi (Kani):** Dari FDC 175185 (Baked beans with pork) $\to$ **FDC 174203** (*Crustaceans, crab, Alaska king, imitation, made from surimi*, 95 kcal/100g).
- **Inari (Kulit Tahu Goreng / Aburaage):** Dari FDC 172475 (Raw firm tofu, 83 kcal) $\to$ **FDC 172451** (*Tofu, fried*, 270 kcal/100g).

---

## 5. Kesimpulan Kelaikan Ilmiah

Basis data nutrisi `data/schemas/usda_verified_nutrition_reference.csv` telah **SELESAI DIAUDIT, DIVERIFIKASI, DAN DIKUNCI**. Sistem ini memberikan landasan akademis yang kokoh, transparan, dan dapat direproduksi (*reproducible*) untuk pengujian baseline maupun evaluasi regresi porsi empiris mendatang.

