# Hasil E14 (YOLOv8n, satu kotak per potong, 16 kelas) untuk naskah

Rata-rata ± SD tiga seed (42, 123, 2026), kecuali disebut lain. Semua angka lengkap ada di `tables.md`. Model di aplikasi: seed 42, seperti E12.

## Sebelum dan sekarang, anotasi baru yang sama (484 gambar uji, 2.800 potong)

| Ukuran | E12 (sebelum) | E14 (sekarang) |
|---|---|---|
| Precision (%) | 89,45 ± 2,95 | 89,28 ± 1,31 |
| Recall (%) | 68,91 ± 0,83 | 91,60 ± 1,60 |
| F1 (%) | 77,82 ± 0,72 | 90,41 ± 0,58 |
| mAP50 (%) | 72,29 ± 0,51 | 95,42 ± 0,17 |
| mAP50-95 (%) | 39,13 ± 0,10 | 65,22 ± 0,32 |
| Jumlah per kelas tepat, satu foto per sumber (%) | 12,46 ± 1,77 | 50,00 ± 2,47 |
| Selisih energi rata-rata (kkal per foto) | 76,92 ± 0,36 | 30,05 ± 1,04 |
| MAPE energi (%) | 37,93 ± 0,15 | 16,80 ± 0,44 |

Yang wajib ditulis bersama tabel ini:
1. E12 dilatih dengan anotasi lama, yang sering memberi satu kotak untuk dua potong yang menempel. Anotasi baru karena itu menguntungkan E14. Pada anotasi lama urutannya terbalik: mAP50 E12 95,48, E14 82,61.
2. Pada foto privat, yang kotaknya tidak berubah, kedua model setara: mAP50 94,80 (E12) dan 95,06 (E14); jumlah per kelas tepat sama-sama 35,52%; selisih energi 40,10 dan 43,55 kkal. Kenaikannya berasal dari anotasi foto publik.
3. Angka naskah lama (mAP50 95,87; mAP50-95 74,86) memakai anotasi lama, sehingga tidak bisa dibandingkan langsung dengan 95,42 dan 65,22.

## Kelemahan
- Dari 79 kotak lebih pada foto publik (seed 42, satu foto per sumber), dilihat satu per satu: sekitar 49 adalah kotak kedua pada sushi yang sudah punya kotak, 28 adalah sushi terlihat yang tidak dianotasi, dan 2 bukan sushi.
- `aburi_salmon_nigiri_mayo` masih tertukar dengan `kani_salad_inari` (12 kali pada seed 42; E12: 39 kali).
- Gunkan dari tempat lain tetap hampir tidak ditemukan: 5, 4, 5 dari 41 (E12: 6, 7, 6). Kotak salah pada 4 foto tanpa gunkan naik dari 0 menjadi 1, 4, 5.
- Data uji tetap internal; semua foto privat dari satu rekaman. Berat bahan adalah asumsi.

## Aturan aplikasi
- Satu kotak = satu potong penuh. Aturan porsi terlihat dihapus.
- Aturan baru: dua kotak beda kelas dengan IoU ≥ 0,80 dihitung satu potong (diambil yang keyakinannya lebih tinggi). Batas dipilih dari data validasi (`evaluation/cross_class_iou_validation.json`), dan dipakai untuk kedua model pada penilaian catatan. Metrik mAP tidak terpengaruh.

## Uji sistem
- Unit test backend 78/78; cakupan baris 89,5% (1.036 dari 1.158); kompleksitas tertinggi 25.
- Black-box 43/43. Frontend 52/52. Uji browser 26/26.
- Hasil lewat HTTP sama dengan hasil offline pada 484/484 gambar. Waktu respons median 11,1 ms; inferensi 7,2 ms.

## Letak gambar di naskah

| Berkas | Letak | Isi |
|---|---|---|
| `figures/fig_labels_before_after.png` | Metode, bagian audit label (gambar baru) | Anotasi sebelum dan sekarang |
| `app_evidence/fig2_workflow.png` | Figure 2 | Alur, v14, 16 kelas |
| `figures/fig3_class_distribution.png` | Figure 3 | Kotak per kelas |
| `figures/fig4_losses.png` | Figure 4 | Loss tahap 3 |
| `figures/fig_before_after_metrics.png` | Hasil, dekat Table 6 (gambar baru) | Sebelum dan sekarang |
| `figures/fig5_pr_f1_test.png` | Figure 5 | Kurva PR dan F1 |
| `figures/fig6_confusion_test.png` | Figure 6 | Confusion matrix |
| `figures/fig_topping_recall.png` | Dekat Table 9 (opsional) | Gunkan per topping |
| `app_evidence/fig9_app.png` | Figure 9 | Tampilan aplikasi, foto 0344 |
| `app_evidence/fig10_0344.png` | Figure 10 dan Table 11 | Rincian foto 0344 |
| `app_evidence/fig_before_now_app.png` | Setelah Figure 10 (gambar baru) | Dua foto uji lewat aplikasi, termasuk satu yang salah |

Figure 7–8 dan Table 8 (uji jarak frame) memakai model lama dan tidak dilatih ulang.

## Rincian kalori dari aplikasi

Kalori 1 potong = jumlah (berat bahan × kkal per 100 g ÷ 100).

**Foto 4505: 9 potong, 268 g, 354,76 kkal (sama dengan anotasi).** Foto ini dipilih sebagai contoh yang berhasil.

| Kelas | 1 potong | Potong | Total |
|---|---|---|---|
| tamago_nigiri | nasi 26,00 + telur 26,18 + nori 2,97 = 55,15 | 2 | 110,30 |
| tako_octopus_nigiri | nasi 26,00 + gurita 22,96 + nori 2,97 = 51,93 | 2 | 103,86 |
| kani_nigiri | nasi 26,00 + surimi 12,35 + nori 2,97 = 41,32 | 2 | 82,64 |
| kappa_maki | nasi 15,60 + mentimun 0,75 + nori 2,97 = 19,32 | 3 | 57,96 |

**Foto 0344: 8 potong, 218 g, 330,82 kkal (anotasi: 7 potong, 221,62 kkal).** Selisih 109,20 kkal berasal dari satu sushi terpotong tepi foto, yang tidak dianotasi tetapi dihitung penuh.

| Kelas | 1 potong | Potong | Total |
|---|---|---|---|
| kani_salad_inari | 109,20 | 1 | 109,20 |
| gunkan_nori (tanpa topping) | 33,61 | 2 | 67,22 |
| kappa_maki | 19,32 | 3 | 57,96 |
| aburi_salmon_nigiri | 55,12 | 1 | 55,12 |
| kani_nigiri | 41,32 | 1 | 41,32 |
