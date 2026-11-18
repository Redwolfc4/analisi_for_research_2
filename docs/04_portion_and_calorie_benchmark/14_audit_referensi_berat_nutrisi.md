# AUDIT REFERENSI BERAT & NUTRISI 11 KELAS PRIVATE11 (TAHAP 5E FASE 1.1)
**Verifikasi Kritis USDA FoodData Central, Koreksi FDC ID Asli, Dekomposisi Komponen, dan Penetapan Status Ilmiah**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Dokumen:** `AUDIT_REFERENSI_BERAT_NUTRISI.md`  
**Tanggal:** 18 November 2026  
**Status:** Terkoreksi Penuh (Fase 1.1 Approved Ready)  

---

## 1. Pendahuluan & Latar Belakang Koreksi

Pada evaluasi metodologis Tahap 5E Fase 1.1, ditemukan bahwa basis data nutrisi warisan (`nutrition_dataset_schema.csv`) memuat nomor FDC ID yang keliru (misalnya mayones tertukar dengan daging sapi giling mentah, surimi tertukar dengan kacang panggang babi, dll). Dokumen ini menyajikan koreksi total terhadap seluruh FDC ID dan mengaudit secara jujur pemisahan antara berat komponen dan estimasi kalori.

---

## 2. Audit Komponen Berat Porsi (Pemisahan Nasi, Topping, Nori, Saus)

Berdasarkan literatur industri sushi (mesin cetak otomatis Suzumo Machinery dan standar conveyor-belt sushi), berat nasi per kepal nigiri terstandarisasi pada kisaran $16 - 22\text{ gram}$. Namun, berat lauk (*neta*), lembaran nori, dan saus merupakan estimasi resep (*culinary assumption*), bukan hasil penimbangan laboratorium empiris.

Oleh karena itu, seluruh berat komponen diklasifikasikan dengan status **`UNVERIFIED_PORTION_ASSUMPTION`**:

| ID | Kelas Private11 | Nasi (*Shari*) | Topping (*Neta*) | Nori | Saus / Mayo | Total Porsi | Status Validitas Berat | Catatan Metodologis |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | `aburi_salmon_nigiri` | $20.0\text{ g}$ | $14.0\text{ g}$ | $0.0\text{ g}$ | $0.0\text{ g}$ | $34.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Nasi $20\text{g}$ terstandarisasi mesin; salmon $14\text{g}$ estimasi porsi rata-rata. |
| **1** | `aburi_salmon_nigiri_mayo` | $20.0\text{ g}$ | $14.0\text{ g}$ | $0.0\text{ g}$ | $4.0\text{ g}$ | $38.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Volume saus mayones torch $4\text{g}$ belum diukur laboratorium. |
| **2** | `corn_mayo_gunkan` | $19.0\text{ g}$ | $11.0\text{ g}$ | $2.0\text{ g}$ | $4.0\text{ g}$ | $36.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Isian jagung dan mayones dicampur; rasio $11:4$ berbasis resep kuliner. |
| **3** | `gunkan_nori`* | $19.0\text{ g}$ | $0.0\text{ g}$ | $3.0\text{ g}$ | $0.0\text{ g}$ | $22.0\text{ g}$ | `AMBIGUOUS_COMPONENT` | Wadah nasi-nori kosong; bukan porsi saji mandiri normal. |
| **4** | `kani_nigiri` | $20.0\text{ g}$ | $13.0\text{ g}$ | $1.0\text{ g}$ | $0.0\text{ g}$ | $34.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Batang surimi kepiting berkisar $10-15\text{g}$; nori sabuk $\approx 1\text{g}$. |
| **5** | `kani_salad_inari` | $24.0\text{ g}$ | $24.0\text{ g}$ (inari+kani) | $0.0\text{ g}$ | $4.0\text{ g}$ | $52.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Tahu inari manis menyerap cairan; berat $52\text{g}$ adalah estimasi porsi besar. |
| **6** | `kappa_maki` | $12.0\text{ g}$ | $5.0\text{ g}$ | $1.0\text{ g}$ | $0.0\text{ g}$ | $18.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | 1 potong hosomaki roll isi 6 ($108\text{g}$); timun kyuri segar. |
| **7** | `tamago_kani_uramaki` | $18.0\text{ g}$ | $11.0\text{ g}$ (tamago+kani)| $1.0\text{ g}$ | $0.0\text{ g}$ | $30.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Uramaki nasi luar; proporsi isian ganda adalah estimasi resep. |
| **8** | `tamago_maki` | $12.0\text{ g}$ | $6.0\text{ g}$ | $1.0\text{ g}$ | $0.0\text{ g}$ | $19.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Hosomaki gulung telur manis; nori pembungkus luar. |
| **9** | `tamago_nigiri` | $20.0\text{ g}$ | $17.0\text{ g}$ | $1.0\text{ g}$ | $0.0\text{ g}$ | $38.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Tamagoyaki tebal berkisar $15-20\text{g}$. |
| **10**| `tobiko_gunkan` | $19.0\text{ g}$ | $15.0\text{ g}$ | $2.0\text{ g}$ | $0.0\text{ g}$ | $36.0\text{ g}$ | `UNVERIFIED_PORTION_ASSUMPTION` | Isian telur ikan masago/tobiko $15\text{g}$ berbasis sendok takar standar. |

---

## 3. Matriks Referensi Nutrisi USDA FoodData Central Terkoreksi

Seluruh bahan penyusun dipetakan langsung ke FDC ID resmi USDA SR Legacy:

| Bahan Penyusun | FDC ID Resmi Baru | Deskripsi Resmi USDA FoodData Central | Bentuk / Keadaan Pangan | Densitas Resmi (kcal/100g) | Status Kecocokan FDC | URL Sumber Resmi |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- |
| **Nasi Putih Medium-Grain** | **168930** | *Rice, white, medium-grain, cooked, unenriched* | Cooked | $130.0$ | `VERIFIED_COMPARABLE` | [FDC 168930](https://fdc.nal.usda.gov/fdc-app.html#/food-details/168930/nutrients) |
| **Salmon Atlantik Budidaya**| **175167** | *Fish, salmon, Atlantic, farmed, raw* | Raw | $208.0$ | `VERIFIED_EXACT` | [FDC 175167](https://fdc.nal.usda.gov/fdc-app.html#/food-details/175167/nutrients) |
| **Mayones Reguler** | **171009** | *Mayonnaise, regular* | Ready-to-serve | $680.0$ | `VERIFIED_COMPARABLE` | [FDC 171009](https://fdc.nal.usda.gov/fdc-app.html#/food-details/171009/nutrients) |
| **Jagung Manis Kuning Rebus**| **169999** | *Corn, sweet, yellow, cooked, boiled, drained* | Cooked | $96.0$ | `VERIFIED_EXACT` | [FDC 169999](https://fdc.nal.usda.gov/fdc-app.html#/food-details/169999/nutrients) |
| **Rumput Laut Nori (*Laver*)**| **168458** | *Seaweed, laver, raw* | Raw sheet | $35.0$ | `VERIFIED_EXACT` | [FDC 168458](https://fdc.nal.usda.gov/fdc-app.html#/food-details/168458/nutrients) |
| **Surimi Kepiting Imitasi** | **174203** | *Crustaceans, crab, alaska king, imitation, from surimi* | Cooked stick | $95.0$ | `VERIFIED_EXACT` | [FDC 174203](https://fdc.nal.usda.gov/fdc-app.html#/food-details/174203/nutrients) |
| **Tahu Goreng (*Aburaage*)** | **172451** | *Tofu, fried* | Fried | $270.0$ | `VERIFIED_COMPARABLE` | [FDC 172451](https://fdc.nal.usda.gov/fdc-app.html#/food-details/172451/nutrients) |
| **Timun Segar dengan Kulit** | **168409** | *Cucumber, with peel, raw* | Raw | $15.0$ | `VERIFIED_EXACT` | [FDC 168409](https://fdc.nal.usda.gov/fdc-app.html#/food-details/168409/nutrients) |
| **Telur Omelet (*Tamago*)** | **172185** | *Egg, whole, cooked, omelet* | Cooked | $154.0$ | `VERIFIED_COMPARABLE` | [FDC 172185](https://fdc.nal.usda.gov/fdc-app.html#/food-details/172185/nutrients) |
| **Telur Ikan Mentah (*Tobiko*)**| **175132** | *Fish, roe, mixed species, raw* | Raw | $143.0$ | `VERIFIED_EXACT` | [FDC 175132](https://fdc.nal.usda.gov/fdc-app.html#/food-details/175132/nutrients) |

---

## 4. Rekalkulasi Energi per Porsi (Formula Komponen B2)

Menggunakan formula analitis murni $E = \sum [W_k \times \rho_k / 100]$:

1. `aburi_salmon_nigiri`: $(20.0 \times 1.30) + (14.0 \times 2.08) = 26.00 + 29.12 = \mathbf{55.12\text{ kcal}}$
2. `aburi_salmon_nigiri_mayo`: $55.12 + (4.0 \times 6.80) = 55.12 + 27.20 = \mathbf{82.32\text{ kcal}}$
3. `corn_mayo_gunkan`: $(19.0 \times 1.30) + (11.0 \times 0.96) + (2.0 \times 0.35) + (4.0 \times 6.80) = \mathbf{63.16\text{ kcal}}$
4. `gunkan_nori`: $(19.0 \times 1.30) + (3.0 \times 0.35) = \mathbf{25.75\text{ kcal}}$ *(Catatan: Komponen anatomis, bukan menu mandiri!)*
5. `kani_nigiri`: $(20.0 \times 1.30) + (13.0 \times 0.95) + (1.0 \times 0.35) = \mathbf{38.70\text{ kcal}}$
6. `kani_salad_inari`: $(24.0 \times 1.30) + (16.0 \times 2.70) + (8.0 \times 0.95) + (4.0 \times 6.80) = 31.20 + 43.20 + 7.60 + 27.20 = \mathbf{109.20\text{ kcal}}$
7. `kappa_maki`: $(12.0 \times 1.30) + (5.0 \times 0.15) + (1.0 \times 0.35) = \mathbf{16.70\text{ kcal}}$
8. `tamago_kani_uramaki`: $(18.0 \times 1.30) + (6.0 \times 1.54) + (5.0 \times 0.95) + (1.0 \times 0.35) = \mathbf{37.74\text{ kcal}}$
9. `tamago_maki`: $(12.0 \times 1.30) + (6.0 \times 1.54) + (1.0 \times 0.35) = \mathbf{25.19\text{ kcal}}$
10. `tamago_nigiri`: $(20.0 \times 1.30) + (17.0 \times 1.54) + (1.0 \times 0.35) = \mathbf{52.53\text{ kcal}}$
11. `tobiko_gunkan`: $(19.0 \times 1.30) + (15.0 \times 1.43) + (2.0 \times 0.35) = \mathbf{46.85\text{ kcal}}$

---

## 5. Status Validitas Metodologis

Mengikuti 6 tingkatan status ilmiah resmi:
- **`VERIFIED_EXACT_MATCH`**: Salmon (#175167), Jagung Rebus (#169999), Nori (#168458), Surimi (#174203), Timun (#168409), Tobiko (#175132).
- **`VERIFIED_COMPARABLE_REFERENCE`**: Nasi Medium-Grain (#168930), Mayones (#171009), Omelet (#172185), Tahu Goreng (#172451).
- **`RECIPE_DERIVED_PROXY`**: Seluruh 10 hidangan Private11 (karena nilai energi diturunkan dari asumsi resep komponen).
- **`UNVERIFIED_PORTION_ASSUMPTION`**: Berat porsi neta, saus, dan total hidangan.
- **`AMBIGUOUS_COMPONENT`**: `gunkan_nori` (ID 3).
- **`REFERENCE_UNAVAILABLE`**: Tidak ada (seluruh bahan dasar telah memiliki referensi).
