# Laporan validasi dataset v11

Skrip: `validate_v11.py`. Keluaran: `v11_validation.txt`.

| Pemeriksaan | v9 | v11 |
|---|---|---|
| Gambar train / valid / test | 3.231 / 549 / 484 | 2.664 / 549 / 484 |
| Kotak train / valid / test | – | 8.382 / 1.531 / 2.092 |
| Berkas identik lintas split (SHA-256) | 0 | 0 |
| Jarak frame terdekat train–valid | 9 | 30 |
| Jarak frame terdekat train–test | 21 | 30 |
| Jarak frame terdekat valid–test | 109 | 109 |
| Gambar train berlabel kosong | – | 3 |
| Kelas tanpa kotak di valid | – | `aburi_salmon_nigiri` |
| Kelas tanpa kotak di test | `gunkan_nori` | tidak ada |

**Aturan yang dijaga.** Tidak ada data uji yang pindah ke training. Frame privat dibagi per blok nomor frame. Dataset v9 tidak diubah; checksum labelnya ada di `source_v9_label_sha256.txt`.

**Kebocoran data berkurang, tetapi tidak dapat dinyatakan hilang sepenuhnya.** Semua frame privat berasal dari satu rekaman. Nomor frame tidak bisa diubah menjadi detik. Foto publik tidak punya data waktu, dan dua pasang foto publik lintas split hampir sama.

![Kotak per kelas](figures/fig3_class_distribution.png)
