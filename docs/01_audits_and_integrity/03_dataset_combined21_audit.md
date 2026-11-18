# Laporan Audit Teknis dan Kesiapan Training Dataset Combined21

**Tanggal**: 14 November 2026 (WIB)  
**Root Proyek**: `/data/workspace/sushi_dataset`  
**Status Eksekusi**: Ekstraksi Aman dan Persiapan Dataset Selesai (Tanpa Training / Tanpa Instalasi Dependensi ML).

---

## Ringkasan Eksekutif Status Komponen

| Komponen Audit | Status | Keterangan Berbasis Bukti Nyata |
|---|:---:|---|
| **Ekstraksi Arsip Part 1-6** | **PASS** | 6.863 entri diekstrak aman; 0 path traversal, 0 penimpaan file konflik. Arsip asli ZIP dipertahankan utuh. |
| **Integritas Pasangan File (3.428)** | **PASS** | Tepat 3.428 pasang gambar & label (Train: 2.367, Valid: 577, Test: 484). 0 orphan image/label. |
| **Validasi Bounding Box & Class ID** | **PASS** | 11.789 bounding box tervalidasi $x, y, w, h \in [0.0, 1.0]$. Seluruh Class ID berada pada domain eksak `0..20`. |
| **Konfigurasi `data.yaml`** | **PASS** | Dibuat pada `extracted/combined21/data.yaml` dengan 21 pemetaan kelas eksplisit selaras `class_mapping_21.csv`. |
| **Augmentation Leakage (Base Stem)** | **PASS** | 1.448 base stems terisolasi sempurna; 0 varian augmentasi `.rf.` bocor lintas split. |
| **Temporal / Sequence Frame Leakage** | **WARNING** | Frame video privat (`WIN_20260701`) dan nomor urut kamera publik saling tumpang tindih (*interleaved*) antara train, valid, dan test. |
| **Konflik Semantik (Topping vs Dish)** | **WARNING** | Tidak ada citra yang memuat anotasi gabungan; anotasi publik tidak melabeli hidangan, anotasi privat tidak melabeli topping terpisah. |
| **Ketimpangan Kelas (Class Imbalance)** | **WARNING** | Rasio sampel tertinggi vs terendah mencapai 40.7:1 (`kappa_maki`: 1.588 vs `tamagoyaki`: 39). |
| **Label Nutrisi / Kalori Empiris** | **NOT VERIFIED** | Dataset murni memuat koordinat deteksi objek bounding box; tidak tersedia bobot gram atau kalori aktual. |
| **Independensi Test Set (484 Citra)** | **WARNING** | Test set valid untuk *internal controlled benchmarking*, tetapi **tidak independen** untuk generalisasi dunia nyata. |

---

## 1. Hasil Ekstraksi Aman
* Seluruh 6 arsip ZIP diekstrak ke `/data/workspace/sushi_dataset/extracted/`.
* Kontrol keamanan:
  * Path traversal filter: Aktif (0 pelanggaran).
  * Conflict overwrite detection: Aktif (0 konflik).
  * Arsip asli: 100% utuh tanpa modifikasi.

---

## 2. Struktur dan Distribusi Split Dataset Combined21

| Split | Publik (0..9) | Privat (10..20) | Total Pasangan Gambar & Label | Bounding Boxes |
|---|:---:|:---:|:---:|:---:|
| **Train** | 1.636 | 731 | **2.367** | 8.012 |
| **Valid** | 433 | 144 | **577** | 1.954 |
| **Test** | 347 | 137 | **484** | 1.823 |
| **TOTAL** | **2.416** | **1.012** | **3.428** | **11.789** |

*Catatan Background Images*: Ditemukan 3 file label kosong di data train privat (`WIN_20260701_13_58_36_Pro_0077`), yang secara standar YOLO berfungsi sah sebagai citra latar belakang (*negative background samples*).

---

## 3. Distribusi Frekuensi Anotasi per Kelas (21 Kelas)

| ID | Nama Kelas | Train | Valid | Test | Total BBoxes | Kategori Semantik |
|:---:|---|:---:|:---:|:---:|:---:|---|
| 0 | `public_arctic_surf_clam` | 245 | 113 | 42 | **400** | Topping / Ingredient |
| 1 | `public_capelin_roe` | 499 | 105 | 72 | **676** | Topping / Ingredient |
| 2 | `public_crab_meat` | 406 | 78 | 8 | **492** | Topping / Ingredient |
| 3 | `public_fried_tofu_pouch` | 331 | 64 | 75 | **470** | Topping / Ingredient |
| 4 | `public_octopus` | 293 | 47 | 33 | **373** | Topping / Ingredient |
| 5 | `public_salmon` | 210 | 53 | 127 | **390** | Topping / Ingredient |
| 6 | `public_shrimp` | 758 | 185 | 258 | **1.201** | Topping / Ingredient |
| 7 | `public_tamagoyaki` | 18 | 13 | 8 | **39** | Topping / Ingredient (Minoritas) |
| 8 | `public_tilapia` | 264 | 67 | 16 | **347** | Topping / Ingredient |
| 9 | `public_tuna` | 197 | 67 | 43 | **307** | Topping / Ingredient |
| 10 | `private_aburi_salmon_nigiri` | 272 | 51 | 125 | **448** | Complete Dish / Recipe |
| 11 | `private_aburi_salmon_nigiri_mayo` | 164 | 39 | 69 | **272** | Complete Dish / Recipe |
| 12 | `private_corn_mayo_gunkan` | 361 | 106 | 136 | **603** | Complete Dish / Recipe |
| 13 | `private_gunkan_nori` | 82 | 34 | 14 | **130** | Component (Nori Wrap) |
| 14 | `private_kani_nigiri` | 236 | 44 | 51 | **331** | Complete Dish / Recipe |
| 15 | `private_kani_salad_inari` | 317 | 70 | 53 | **440** | Complete Dish / Recipe |
| 16 | `private_kappa_maki` | 984 | 309 | 295 | **1.588** | Complete Dish / Recipe (Mayoritas) |
| 17 | `private_tamago_kani_uramaki` | 467 | 136 | 186 | **789** | Complete Dish / Recipe |
| 18 | `private_tamago_maki` | 865 | 79 | 230 | **1.174** | Complete Dish / Recipe |
| 19 | `private_tamago_nigiri` | 301 | 90 | 76 | **467** | Complete Dish / Recipe |
| 20 | `private_tobiko_gunkan` | 567 | 119 | 166 | **852** | Complete Dish / Recipe |

---

## 4. Analisis Konflik Semantik & Unannotated Objects

1. **Zero Co-occurrence**: Dari 3.428 citra, terdapat 2.416 citra eksklusif publik dan 1.012 citra eksklusif privat. Tidak ada satu pun citra gabungan (*co-occurrence = 0*).
2. **Unannotated Ingredient vs Complete Dish**:
   * Pada citra privat `private_tamago_nigiri` (ID 19), komponen telur dadar Jepang yang tampak jelas **tidak diberi label** `public_tamagoyaki` (ID 7).
   * Pada citra privat `private_aburi_salmon_nigiri` (ID 10), potongan ikan salmon **tidak diberi label** `public_salmon` (ID 5).
   * Pada citra privat `private_kani_nigiri` (ID 14), daging kepiting olahan **tidak diberi label** `public_crab_meat` (ID 2).
3. **Konsekuensi Training Simultan**:
   Loss function detektor objek akan menghukum (*penalize*) model jika mendeteksi fitur salmon pada citra privat sebagai `public_salmon`, karena pada citra tersebut area tersebut dianggap sebagai latar belakang di luar kotak `private_aburi_salmon_nigiri`. Ini dapat memicu peningkatan *false negatives* atau penekanan konfidensi pada kelas topping publik.

---

## 5. Analisis Kebocoran Data (Data Leakage) & Status Test Set

1. **Augmentasi & Near-Duplicate**: **PASS**. Pengelompokan berbasis stem membuktikan bahwa tidak ada gambar varian augmentasi yang tersebar di lebih dari satu split.
2. **Korelasi Temporal Video / Sequence**: **WARNING**.
   * Dataset privat berasal dari rekaman video tunggal dengan indeks frame yang bersilangan:
     * Train: frame 24–490
     * Valid: frame 0–395
     * Test: frame 344–435
   * Kondisi visual (background piring, sudut kamera, pencahayaan) antara train dan test sangat identik.
3. **Status Test Set 484 Citra**:
   * **Bukan Test Set Independen Dunia Nyata**: Nilai mAP pada test set ini akan cenderung optimistik semu (*optimistically biased*).
   * **Fungsi Sah**: Test set ini sah dan valid untuk perbandingan terkontrol internal (*controlled benchmark*) antara eksperimen E1 dan E2 pada distribusi data yang sama.

---

## 6. Daftar Masalah yang Belum Terselesaikan (Unresolved Issues)
1. **Belum Ada Data Bobot/Kalori Empiris**: Dataset ini siap untuk deteksi objek visual, tetapi belum dapat digunakan untuk regresi porsi (gram) atau kalkulasi energi aktual tanpa dataset penimbangan fisik terpisah.
2. **Konflik Label Hierarkis**: Belum ada skema anotasi bertingkat (*multi-label / hierarchical bounding box*) yang menjembatani irisan topping publik di dalam hidangan privat.
3. **Ketimpangan Ekstrem Kelas Minoritas**: Kelas `public_tamagoyaki` hanya memiliki 18 sampel train dan 8 sampel test, rentan menghasilkan $\text{mAP} \approx 0$ tanpa teknik augmentasi terarah atau *focal loss weighting*.

