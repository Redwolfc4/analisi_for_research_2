# Laporan uji ulang `gunkan_nori`

**Kesimpulan.** Pada set test internal, E12 menemukan 373 dari 397 gunkan. Pada foto dari tempat lain, hanya 6 dari 41. Model ini belum bisa diandalkan untuk gunkan di luar data internal.

Pengaturan: seed 42, confidence 0,30, NMS IoU 0,55, cocok bila IoU ≥ 0,50.

## Per topping, set test internal

| Variasi | Total objek | Terdeteksi benar | False Negative | Recall (%) | Recall tiga seed (%) |
|---|---|---|---|---|---|
| Krim | 136 | 135 | 1 | 99,26 | 97,79 ± 1,47 |
| Telur ikan | 261 | 238 | 23 | 91,19 | 92,98 ± 1,93 |
| Tuna | 0 | – | – | tidak ada data | – |
| Tanpa topping | 0 | – | – | tidak ada data | – |
| Lainnya | 0 | – | – | tidak ada data | – |

## Per topping, foto dari tempat lain (22 foto)

| Variasi | Total objek | Terdeteksi benar | False Negative | Recall (%) | Recall tiga seed (%) |
|---|---|---|---|---|---|
| Krim | 0 | – | – | tidak ada data | – |
| Telur ikan | 17 | 3 | 14 | 17,65 | 17,65 ± 0,00 |
| Tuna | 3 | 0 | 3 | 0,00 | 0,00 ± 0,00 |
| Tanpa topping | 0 | – | – | tidak ada data | – |
| Lainnya | 21 | 3 | 18 | 14,29 | 15,87 ± 2,75 |

Model lama pada 41 gunkan yang sama: E11-B 8, E11-control 10, E11-B (v10) 4. Selisih sekecil ini tidak cukup untuk memilih model.

## False positive dan false negative

| Set | Seed 42 | Seed 123 | Seed 2026 |
|---|---|---|---|
| Test internal, FP `gunkan_nori` | 17 | 17 | 15 |
| Test internal, FN `gunkan_nori` | 24 | 24 | 16 |
| Foto topping, kotak gunkan tanpa pasangan | 2 | 1 | 2 |
| Empat foto tanpa gunkan, kotak kelas apa pun | 0 | 0 | 0 |

Empat foto terlalu sedikit untuk menghitung tingkat salah deteksi.

## Per kelas, set test internal, seed 42

| Kelas | Objek | TP | FP | FN | Precision (%) | Recall (%) |
|---|---|---|---|---|---|---|
| hokkigai_surf_clam_nigiri | 42 | 42 | 1 | 0 | 97,67 | 100,00 |
| crab_meat_nigiri | 8 | 8 | 2 | 0 | 80,00 | 100,00 |
| plain_inari | 75 | 71 | 15 | 4 | 82,56 | 94,67 |
| tako_octopus_nigiri | 33 | 32 | 8 | 1 | 80,00 | 96,97 |
| salmon_nigiri | 127 | 124 | 8 | 3 | 93,94 | 97,64 |
| ebi_shrimp_nigiri | 258 | 243 | 20 | 15 | 92,40 | 94,19 |
| tamago_nigiri_classic | 8 | 8 | 3 | 0 | 72,73 | 100,00 |
| tilapia_nigiri | 16 | 16 | 1 | 0 | 94,12 | 100,00 |
| maguro_tuna_nigiri | 43 | 43 | 7 | 0 | 86,00 | 100,00 |
| aburi_salmon_nigiri | 125 | 99 | 14 | 26 | 87,61 | 79,20 |
| aburi_salmon_nigiri_mayo | 69 | 19 | 12 | 50 | 61,29 | 27,54 |
| gunkan_nori | 397 | 373 | 17 | 24 | 95,64 | 93,95 |
| kani_nigiri | 51 | 42 | 6 | 9 | 87,50 | 82,35 |
| kani_salad_inari | 53 | 53 | 57 | 0 | 48,18 | 100,00 |
| kappa_maki | 295 | 289 | 12 | 6 | 96,01 | 97,97 |
| tamago_kani_uramaki | 186 | 179 | 18 | 7 | 90,86 | 96,24 |
| tamago_maki | 230 | 221 | 10 | 9 | 95,67 | 96,09 |
| tamago_nigiri | 76 | 72 | 8 | 4 | 90,00 | 94,74 |

**Batas.** Dua puluh tujuh foto real pernah dilihat selama pengembangan model sebelumnya, jadi ini pemeriksaan tambahan, bukan uji independen. Untuk memperbaiki hasil di luar data internal diperlukan foto gunkan baru dari beberapa tempat, termasuk tuna dan tanpa topping.

![Recall per topping](figures/fig_topping_recall.png)
![Anotasi foto uji](visual/topping_test_boxes.png)
