# Laporan split v10 (jeda 30 frame)

Dataset baru: `backend/data/sushi_v10_gap30_split/`. Dataset v9, checkpoint, dan laporan lama tidak diubah.
Skrip pembuat: `build_v10.py`. Manifest: `revised_{train,val,test}_manifest.csv`, `excluded_gap_manifest.csv`, `revised_data.yaml`.

## Aturan
- Valid dan test_internal **sama persis dengan v9** (SHA-256 identik), supaya baseline E11-B dan model revisi dievaluasi pada test yang sama.
- Gambar train privat yang nomor frame sumbernya berjarak **< 30** dari frame valid/test mana pun dikeluarkan beserta seluruh salinan augmentasinya.
- Gambar publik, sintetis, dan hard negative tidak diubah (lihat batasan).

## Hasil
| Split | Gambar v9 | Gambar v10 | Frame privat v9 | Frame privat v10 |
|---|---|---|---|---|
| train | 3.231 | 2.874 | 277 | 196 |
| valid | 549 | 549 | 48 | 48 |
| test_internal | 484 | 484 | 61 | 61 |

Dikeluarkan dari train: **357 gambar privat** (81 frame sumber), tersimpan di `excluded_gap_manifest.csv`, tidak masuk split lain.
Jarak minimum antar-split (frame privat): train-valid 30, train-test 30, valid-test 109. Tidak ada nomor frame yang sama di dua split.
Total kotak: train 8.294 (v9: 9.974), valid 1.520, test 2.083.

Blok frame train v10: 45-52, 58-128, 133-174, 265-278, 280-314, 465-490.

## Kotak per kelas
| ID | Kelas | Train v9 | Train v10 | Valid | Test |
|---|---|---|---|---|---|
| 0 | hokkigai_surf_clam_nigiri | 255 | 255 | 113 | 42 |
| 1 | capelin_roe_gunkan | 509 | 509 | 105 | 72 |
| 2 | crab_meat_nigiri | 457 | 457 | 78 | 8 |
| 3 | plain_inari | 349 | 349 | 64 | 75 |
| 4 | tako_octopus_nigiri | 323 | 323 | 47 | 33 |
| 5 | salmon_nigiri | 220 | 220 | 53 | 127 |
| 6 | ebi_shrimp_nigiri | 768 | 768 | 185 | 258 |
| 7 | tamago_nigiri_classic | 72 | 72 | 13 | 8 |
| 8 | tilapia_nigiri | 296 | 296 | 67 | 16 |
| 9 | maguro_tuna_nigiri | 404 | 404 | 67 | 43 |
| 10 | aburi_salmon_nigiri | 337 | 251 | 23 | 125 |
| 11 | aburi_salmon_nigiri_mayo | 366 | 216 | 11 | 69 |
| 12 | corn_mayo_gunkan | 339 | 201 | 78 | 136 |
| 13 | gunkan_nori | 609 | 417 | 34 | 0 |
| 14 | kani_nigiri | 220 | 146 | 44 | 51 |
| 15 | kani_salad_inari | 304 | 212 | 70 | 53 |
| 16 | kappa_maki | 1065 | 648 | 246 | 295 |
| 17 | tamago_kani_uramaki | 765 | 651 | 52 | 186 |
| 18 | tamago_maki | 1206 | 1030 | 39 | 230 |
| 19 | tamago_nigiri | 434 | 346 | 34 | 76 |
| 20 | tobiko_gunkan | 676 | 523 | 97 | 180 |

## Batasan dan keputusan terbuka
1. **Kelas 13 (`gunkan_nori`) tetap tidak punya anotasi di test.** Frame yang memuat kelas ini ada pada frame 0-116, sedangkan test ada di frame 344-435. Memperbaikinya berarti mengubah test dan memutus perbandingan dengan angka naskah.
2. **Privat kehilangan 36% gambar train.** Kelas privat paling terdampak (kotak hilang dari v9): kappa_maki 417/1.065, gunkan_nori 192/609, tamago_maki 176/1.206, aburi_mayo 150/366. Kelas publik 0-9 tidak berubah.
3. **Gambar publik belum diberi jeda.** Nomor IMG antar-split hanya berjarak 8 (train-valid) dan 9 (train-test). Nomor IMG bukan frame video, sehingga bukan bukti kebocoran. Varian ketat (jeda 30 nomor IMG) di-dry-run: mengeluarkan 356 gambar publik tambahan, dan `maguro_tuna_nigiri` kehilangan 290 dari 404 kotak. Varian ini belum dibangun.
4. Test tetap satu blok kontigu dari satu rekaman, sehingga independensi antar-sesi tetap tidak terbukti.
5. Retraining belum dijalankan.
