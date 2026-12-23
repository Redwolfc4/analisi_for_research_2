# Laporan audit dataset

**Kondisi awal.** Dataset v9 (3.231 / 549 / 484 gambar) dengan 21 kelas. `gunkan_nori` berisi 643 kotak: 362 privat bertopping krim dan 281 sintetis tanpa topping. Set test tidak memuat kelas ini.

| Masalah yang ditemukan | Jumlah | Tindakan | Setelah |
|---|---|---|---|
| Gunkan bertopping tersebar di empat kelas | 1.743 kotak di v11 | digabung ke `gunkan_nori` | satu kelas |
| Bukan gunkan, tetapi berlabel `gunkan_nori` (frame 38–40) | 28 gambar | tidak perlu dikoreksi; semuanya keluar karena aturan jarak 30 frame | 0 di v11 |
| Gunkan terlihat tanpa kotak | 102 kotak | kotak ditambahkan | lihat laporan relabeling |
| Gunkan berlabel ebi atau tilapia | 9 kotak | menjadi `gunkan_nori` | 0 yang diketahui |
| Ebi berlabel gunkan telur ikan | 3 kotak | menjadi `ebi_shrimp_nigiri` | 0 yang diketahui |
| Satu nigiri salmon bakar dengan dua label bergantian | 54 kotak | menjadi `aburi_salmon_nigiri_mayo` | konsisten |
| Hard negative sintetis berlabel kosong, padahal bentuknya gunkan | 210 gambar | dikeluarkan dari training | 0 di v11 |
| 27 foto "negatif" real | 22 ternyata memuat gunkan, 4 tidak, 1 tidak jelas | dijadikan set uji per topping | 41 gunkan beranotasi |

**Perubahan jumlah gambar.** Train turun dari 3.231 ke 2.664: 357 karena jarak 30 frame dan 210 hard negative. Valid (549) dan test (484) memakai gambar yang sama.

**Data tambahan yang tidak dipakai.** `data/sushi_v11_nogap_comparison` sudah dibuat (label v11 tanpa jarak 30 frame), tetapi tidak pernah dilatih. Tidak ada hasil yang berasal dari sana.

**Batas audit.** Usulan kotak berasal dari detektor lama lalu dilihat satu per satu dengan bantuan AI. Gunkan yang dilewatkan detektor sekaligus pemeriksa bisa saja masih ada. Belum ada pemeriksa kedua.

**Bukti visual**

![Contoh masalah](visual/examples.png)
![27 foto real](visual/real_negative_photos_27.png)
