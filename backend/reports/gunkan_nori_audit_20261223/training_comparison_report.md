# Laporan perbandingan training

**Kesimpulan.** Koreksi membuat label konsisten, tetapi tidak menaikkan skor. Pada tingkat kotak, E12 setara dengan E11-B yang dilatih dengan jarak frame yang sama. Pada foto privat, jumlah catatan yang tepat rata-rata lebih rendah untuk E12, tetapi hasilnya sangat bergantung pada seed. Sumber kesalahannya terutama dua kelas salmon bakar.

**Cara training.** YOLOv8n, tiga tahap dari bobot COCO: 20 / 30 / 20 epoch pada 2.444 / 2.664 / 2.664 gambar, seed 42, 123, dan 2026. Checkpoint dipilih dari data validasi. Seed 42 ditetapkan sebagai model aplikasi sebelum hasil terlihat. Checkpoint lama tidak ditimpa; hasil baru ada di `runs/sushi_v11/`.

**Cara menilai.** Semua model dinilai pada label v11 yang sama. Untuk model lama, prediksi tiga kelas yang digabung dihitung sebagai `gunkan_nori`.

## Tingkat kotak, set test (%)

| Model | Precision | Recall | F1 | mAP50 | mAP50-95 |
|---|---|---|---|---|---|
| **E12, rata-rata ± SD tiga seed** | 89,76 ± 3,59 | 93,40 ± 0,44 | 91,51 ± 1,68 | 95,87 ± 0,49 | 74,86 ± 0,51 |
| E12 seed 42 (dipakai aplikasi) | 85,90 | 93,91 | 89,73 | 95,83 | 75,41 |
| E12 seed 123 | 93,00 | 93,13 | 93,06 | 96,38 | 74,76 |
| E12 seed 2026 | 90,38 | 93,17 | 91,75 | 95,40 | 74,41 |
| E11-B, jarak 30 (v10), seed 42 | 90,12 | 93,61 | 91,83 | 96,66 | 74,98 |
| E11-B, jarak 30 (v10), seed 123 | 91,78 | 92,49 | 92,13 | 96,29 | 74,95 |
| E11-B, jarak 30 (v10), seed 2026 | 92,78 | 94,11 | 93,44 | 97,22 | 75,62 |
| E11-B asli (v9) | 94,94 | 93,89 | 94,41 | 96,86 | 76,25 |
| E11-control (v8, tanpa hard negative) | 95,42 | 94,56 | 94,99 | 97,15 | 76,54 |

Validasi E12: F1 95,30 ± 0,66, mAP50 97,60 ± 0,23.

## Tingkat catatan, confidence 0,30, satu gambar per foto sumber

Energi potong yang terpotong tepi foto dihitung sesuai bagian yang terlihat (diperbarui 24 Desember 2026).

| Model | Semua kelas tepat (%) | MAE energi (kcal) | MAPE (%) | Tepat, privat (%) | Tepat, publik (%) |
|---|---|---|---|---|---|
| E12 seed 42 | 61,21 | 22,62 | 16,66 | 24,59 | 75,82 |
| E12 seed 123 | 63,08 | 19,85 | 16,86 | 34,43 | 74,51 |
| E12 seed 2026 | 62,15 | 21,86 | 16,94 | 39,34 | 71,24 |
| E11-B, jarak 30 (v10), seed 42 | 68,69 | 19,43 | 16,15 | 54,10 | 74,51 |
| E11-B, jarak 30 (v10), seed 123 | 62,15 | 19,57 | 14,52 | 27,87 | 75,82 |
| E11-B, jarak 30 (v10), seed 2026 | 69,16 | 17,28 | 13,45 | 55,74 | 74,51 |
| E11-B asli (v9) | 67,76 | 17,04 | 13,27 | 54,10 | 73,20 |
| E11-control (v8) | 69,16 | 15,04 | 12,82 | 54,10 | 75,16 |

**Yang menurunkan hasil**
- Seed 42 membaca satu nigiri salmon bakar mayo sebagai `kani_salad_inari` 31 kali; seed 123 tiga kali dan seed 2026 tujuh kali.
- E11-B asli dan E11-control dilatih dengan frame yang lebih dekat ke data uji, sehingga bukan pembanding yang setara. Keduanya hanya punya satu seed.

## Mengapa catatan foto privat turun

Jumlah foto privat yang semua kelasnya tepat, dari 61 foto. Setiap baris dilatih dengan tiga seed.

| Model | Seed 42 | Seed 123 | Seed 2026 | Rata-rata ± SD | Bila kesalahan salmon bakar diabaikan | F1 set test (%) |
|---|---|---|---|---|---|---|
| E11-B, jarak 30 (v10) | 33 | 17 | 34 | 28,00 ± 9,54 | 37,33 ± 1,53 | 92,47 ± 0,86 |
| E12 | 15 | 21 | 24 | 20,00 ± 4,58 | 35,00 ± 1,73 | 91,51 ± 1,68 |
| E12, label salmon lama | 19 | 21 | 28 | 22,67 ± 4,73 | 35,00 ± 1,73 | 90,67 ± 0,65 |
| E12, hard negative dikembalikan | 17 | 11 | 25 | 17,67 ± 7,02 | 35,67 ± 1,53 | 90,38 ± 0,36 |

- **Letak kesalahan:** kelas `aburi_salmon_nigiri` dan `aburi_salmon_nigiri_mayo`. Tanpa kesalahan di dua kelas ini, selisih E11-B dan E12 tinggal sekitar dua foto.
- **Bukan koreksi label salmon dan bukan penghapusan hard negative.** Mengembalikan salah satunya tidak menutup selisih, dan F1 set test justru lebih rendah.
- **Penjelasan yang paling cocok dengan kesalahannya:** bentuk salmon bakar di data training berbeda dari data uji. Rasio sisi panjang terhadap sisi pendek (median, satu gambar per frame) sekitar 1,1 di training, tetapi 1,9 dan 1,7 di set test. Di training, rasio sekitar 2 dimiliki `kani_salad_inari`, kelas yang sering tertukar dengannya. Penjelasan ini belum diuji dengan menambah foto dari sudut lain.
- **Yang belum terpisah:** pengaruh penggabungan kelas gunkan tidak diuji tersendiri. Dengan tiga seed, selisih rata-rata juga masih bisa berupa kebetulan.
- Model tambahan ini hanya dipakai untuk mencari penyebab. Hasil set test tidak dipakai untuk mengganti model aplikasi.

![Kurva loss](figures/fig4_losses.png)
![PR dan F1](figures/fig5_pr_f1_test.png)
![Confusion matrix](figures/fig6_confusion_test.png)
