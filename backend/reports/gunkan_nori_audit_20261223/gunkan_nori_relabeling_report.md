# Laporan relabeling `gunkan_nori`

**Definisi baru.** `gunkan_nori` adalah semua gunkan (nasi yang dibungkus pita nori), dengan atau tanpa topping. ID kelas tidak berubah: tetap 13. ID 1, 12, dan 20 dikosongkan sebagai `reserved_*`, sehingga ada 18 kelas aktif.

| Perubahan | Train | Valid | Test | Total |
|---|---|---|---|---|
| Gabung `capelin_roe_gunkan` | 501 | 105 | 72 | 678 |
| Gabung `tobiko_gunkan` | 384 | 97 | 180 | 661 |
| Gabung `corn_mayo_gunkan` | 190 | 78 | 136 | 404 |
| Kotak baru | 82 | 11 | 9 | 102 |
| Salmon bakar → mayo | 31 | 23 | 0 | 54 |
| Ebi/tilapia → `gunkan_nori` | 0 | 9 | 0 | 9 |
| Gunkan telur ikan → ebi | 3 | 0 | 0 | 3 |
| Salinan augmentasi dibuat ulang (gambar) | 131 | – | – | 131 |
| **Gambar yang tersentuh** | **950** | **211** | **204** | **1.365** |

Dari 102 kotak baru, 80 berasal dari usulan detektor yang diperiksa satu per satu dan 22 digambar tangan. Tidak ada label yang diubah otomatis berdasarkan warna atau tekstur. Kotak lain tidak diubah.

**Setelah koreksi.** `gunkan_nori` berisi 1.735 / 334 / 397 kotak (train / valid / test).

**Log.** `data/sushi_v11_gunkan_unified/change_log.csv` berisi 2.042 baris: gambar, kelas lama, kelas baru, posisi kotak, dan alasannya.

**Perlu diketahui**
- Koreksi test dilakukan setelah model lama pernah dinilai pada gambar itu. Naskah menyebutkannya.
- Penulis pertama menyatakan pada 24 Desember 2026 bahwa ia sudah memeriksa kotak yang dikoreksi. Orang kedua belum memeriksanya.

**Bukti sebelum dan sesudah** (oranye = kotak yang berubah)

![Sebelum dan sesudah](figures/before_after_labels.png)
![Kotak yang ditambahkan](visual/v11_added_boxes.png)
![Label salmon bakar](visual/aburi_label_noise.png)
