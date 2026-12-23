# Audit `gunkan_nori` dan implementation plan (Fase 1)

Tanggal: 23 Desember 2026. Status: **menunggu persetujuan**. Belum ada label, gambar, split, atau checkpoint yang diubah untuk pekerjaan ini.

Definisi yang dipakai: nasi + balutan nori + bentuk mangkuk/perahu = satu kelas `gunkan_nori`, apa pun toppingnya. Topping saja tidak cukup; struktur dasarnya harus terlihat.

Daftar per gambar: `per_image_audit.csv` (dibuat oleh `build_audit_csv.py`, hanya membaca). Bukti visual: folder `visual/`.

## 0. Empat keputusan yang dibutuhkan

| # | Keputusan | Mengapa perlu | Usulan |
|---|---|---|---|
| K1 | Nasib `capelin_roe_gunkan`, `corn_mayo_gunkan`, `tobiko_gunkan` | Ketiganya gunkan bertopping. "Semua topping = `gunkan_nori`" bertentangan dengan "jangan ubah ID kelas lain" | Pertahankan. Definisi kelas 13 menjadi "gunkan apa pun **selain** tiga kelas itu" |
| K2 | Nasib 210 gambar `syn_hn` (hard negative) | Isinya gunkan bertopping dengan label kosong. Menurut definisi baru semuanya positif | Keluarkan dari training versi baru; jangan dijadikan positif karena berasal dari 12 potongan satu foto |
| K3 | Nasib 27 foto negatif real | Sebagian besar juga gunkan bertopping | Jadikan set uji eksternal per topping, tidak pernah masuk training |
| K4 | Energi `gunkan_nori` | Resep sekarang 19 g nasi + 3 g nori = 33,61 kcal, tanpa topping | Laporkan 33,61 kcal sebagai "energi dasar tanpa topping" dan tandai topping belum dihitung |

K2 adalah yang paling berat. E11-B dibuat khusus dengan hard negative itu, dan Tabel 9 serta tujuan penelitian keempat menyebut deteksi pada foto tersebut sebagai kesalahan. Dengan definisi baru, deteksi yang sama menjadi **benar**. Bagian itu harus ditulis ulang, bukan hanya diganti angkanya.

## 1. Lokasi dataset

| Isi | Lokasi (dari `backend/`) |
|---|---|
| Dataset utama v9 | `data/sushi_v9_hard_negative_curated/{train,valid,test_internal}` (3.231 / 549 / 484) |
| Varian jarak 30 frame | `data/sushi_v10_gap30_split` (train 2.874; valid dan test sama) |
| Foto negatif real | `data/sushi_v9_hard_negative_curated/{hard_negative_dev, test_hard_negative_historical, test_hard_negative_fresh}` (6 / 15 / 6) |
| Sumber sintetis dan manifest lisensi | `datasets/gunkan_nori_expansion`, `datasets/gunkan_nori_hard_negative` |
| Model yang dipakai aplikasi | `runs/sushi/E11_B_hard_negative_200/weights/best.pt` |

## 2. Jumlah `gunkan_nori` per sumber

| Sumber | Split | Gambar | Kotak | Topping |
|---|---|---|---|---|
| Privat, asli | train | 75 | 82 | krim |
| Privat, augmentasi offline | train | 225 | 246 | krim |
| Sintetis `syn_gn` | train | 220 | 275 | tanpa topping |
| Sintetis lama | train | 6 | 6 | tanpa topping |
| Privat, asli | valid | 34 | 34 | krim |
| Semua | test | 0 | 0 | – |
| Publik | semua | 0 | 0 | – |
| **Total** | | **560** | **643** | |

Semua gambar privat berasal dari 49 frame yang memperlihatkan **satu potong gunkan yang sama**. Tidak ada contoh berlabel untuk telur ikan, tuna, atau topping lain, dan tidak ada foto real tanpa topping.

Kelas gunkan lain (kotak train / valid / test): `capelin_roe_gunkan` 509 / 105 / 72, `corn_mayo_gunkan` 339 / 78 / 136, `tobiko_gunkan` 676 / 97 / 180.

## 3. Contoh gambar tidak konsisten

![Contoh tiap kategori](visual/examples.png)

- F, salmon nigiri diberi label `gunkan_nori`: frame 38, 39, 40.
- G, gunkan terlihat tetapi tanpa kotak: frame 29, 34, 37, 43, 48, 50, 109, 117.
- G*, gunkan bertopping dengan label kosong: `syn_hn_*`.

Lembar lain: `private_frames_24_62.png`, `private_frames_94_plus.png`, `synthetic_syn_gn_sample.png`, `synthetic_syn_hn_sample.png`, `real_negative_photos_27.png`, dan `gunkan_nori_vs_corn_mayo.png` (memastikan potongan krim ini bukan `corn_mayo_gunkan`).

## 4–6. Hasil per kategori

| Kategori | Asli | Augmentasi | Total gambar | Tindakan |
|---|---|---|---|---|
| A, krim, benar | 84 | 177 | 261 | pertahankan |
| B, telur ikan, benar | 0 | 0 | 0 | tidak ada data |
| C, tuna, benar | 0 | 0 | 0 | tidak ada data |
| D, tanpa topping | 226 | 0 | 226 | pertahankan setelah dicek satu per satu (baru 36 sampel yang dilihat) |
| E, gunkan berkelas salah | 0 ditemukan | – | – | tergantung K1 |
| F, bukan gunkan | 7 | 21 | **28** | ganti kelas satu kotak per gambar; kotak lainnya benar |
| G, belum dianotasi | 24 | 12 | **36** | gambar kotak baru secara manual |
| G*, `syn_hn` label kosong | 210 | 0 | **210** | tergantung K2 |
| H, kotak buruk | 0 ditemukan | – | – | dicek lagi saat pass manual |
| I, blur berat | 18 | 27 | **45** | tinjauan manual |

Tambahan di luar tabel: satu foto publik (`IMG_5902`, train) memuat gunkan ikura tanpa kotak.

Batas audit: kategori F, G, dan I berasal dari pemeriksaan visual frame privat asli. Salinan augmentasinya ditandai lewat nomor frame. Foto publik hanya disaring dengan model lalu dilihat, jadi gunkan yang juga dilewatkan model bisa belum tercatat. Pass manual penuh ada di langkah P2.

**Temuan di luar permintaan, tetapi memengaruhi hasil:** sampai frame 116, satu nigiri salmon dengan mayones yang sama diberi label `aburi_salmon_nigiri` di 30 frame dan `aburi_salmon_nigiri_mayo` di 31 frame. Ini penyebab yang paling mungkin untuk recall 0,043/0,087 di validasi. Saya sarankan diperbaiki dalam putaran yang sama. Bukti: `visual/aburi_label_noise.png`.

## 7. Rencana gambar sintetis

- `syn_gn` (220): dipertahankan setelah dicek visual. Kotak ditambah bila ada gunkan kedua di tepi gambar.
- `syn_hn` (210): sesuai K2. Banyak yang memuat garis putih sisa potongan, jadi kualitasnya lemah sebagai contoh positif.
- Gambar baru: maksimal 60 per topping (krim, telur ikan, tuna), hanya untuk **training**, lewat pipeline img2img yang sama. Syarat terima: dinding nori dan nasi terlihat, tidak ada artefak, kotak digambar manual, seed dan sumber dicatat.
- Hanya foto berlisensi yang belum dipakai untuk uji yang boleh menjadi acuan img2img. Jika tidak, set uji bocor ke training.
- Foto real lebih berharga daripada sintetis. Bila memungkinkan, foto sekitar 20–30 potong gunkan berbeda per topping.

## 8. Rencana pengerjaan, training, dan pengujian

| Langkah | Isi | Hasil |
|---|---|---|
| P1 | Salin v9 ke `data/sushi_v11_gunkan_relabel`; simpan checksum v9 | v9 tetap utuh |
| P2 | Koreksi F, G, I, D secara manual; label salinan augmentasi dibuat ulang dari aslinya | `gunkan_nori_relabeling_report.md` + log per gambar |
| P3 | Gambar sintetis | `synthetic_data_consistency_report.md` |
| P4 | Split per blok frame dengan jarak ≥30; frame uji tidak pindah ke train | `dataset_validation_report.md` |
| P5 | Training 3 tahap dari COCO dengan resep E11-B, seed 42, 123, 2026 | folder run baru; checkpoint lama tidak ditimpa |
| P6 | Uji model lama dan baru pada label yang sudah dikoreksi, dengan protokol Tabel 6 | `training_comparison_report.md` |
| P7 | Uji per topping pada foto real eksternal | `gunkan_nori_retesting_report.md` |

Aturan perbandingan: model lama **dan** baru dinilai pada label valid/test yang sama. Tanpa itu, perubahan angka bisa berasal dari label, bukan model.

Ketersediaan data uji per topping, dari 27 foto real (perlu dianotasi dulu):

| Topping | Foto real yang jelas | Catatan |
|---|---|---|
| Telur ikan | 10 | cukup untuk gambaran awal |
| Tuna | 1 (negitoro) | tidak cukup |
| Krim | 0 | ada satu shirako yang mirip krim |
| Tanpa topping | 0 | perlu foto baru |
| Lainnya (uni, cumi, udang, dll.) | sekitar 13 | sebagian memuat lebih dari satu topping |

Baris krim, tuna, dan tanpa topping akan ditulis "data tidak cukup" sampai ada foto baru. Set ini juga sudah pernah dilihat selama pengembangan E11, sehingga harus disebut diagnostik, bukan uji independen.

**Berkas yang akan dibuat atau diubah:** `data/sushi_v11_gunkan_relabel/` (baru), `runs/sushi_v11/` (baru), `reports/gunkan_nori_audit_20261223/` (laporan). Skema nutrisi dan konfigurasi model aplikasi hanya diubah bila K4 dan penggantian model disetujui.

## 9. Risiko validitas

1. **Hampir semua angka naskah berubah.** Tabel 5–11, 14, dan Gambar 3–8, 10 harus dihitung ulang bila model diganti.
2. **Klaim hard negative gugur** bila definisi baru dipakai (lihat K2).
3. **Satu potong gunkan** mewakili seluruh data real kelas ini. Relabeling memperbaiki konsistensi, bukan keragaman.
4. **Validasi `gunkan_nori` tidak independen**: potongan yang sama ada di train dan valid.
5. **Test internal tidak memuat `gunkan_nori`.** Recall kelas ini di test tetap tidak bisa dilaporkan.
6. **Energi**: menyatukan semua topping ke satu kelas membuat satu nilai kcal tidak mewakili isinya.
7. **Bias pelabel**: koreksi dilakukan setelah melihat hasil model. Aturan label ditulis lebih dulu dan sebagian gambar diperiksa orang kedua.
8. **Foto publik satu lokasi**: sekitar separuh foto uji publik berbagi lokasi dengan train/valid. Relabeling tidak mengubah hal ini.

## Pilihan jalur

- **Jalur 1, tanpa retraining:** naskah v2 menyatakan ketidakkonsistenan kelas 14 sebagai keterbatasan. Paling cepat; komentar pertama reviewer terjawab sebagian.
- **Jalur 2, relabel + retrain (P1–P7):** menjawab komentar itu sepenuhnya, dengan konsekuensi nomor 1 dan 2 di atas. Ini yang Anda minta; pekerjaan manual terbesarnya adalah menggambar dan memeriksa kotak.
