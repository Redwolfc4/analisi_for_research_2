# Laporan konsistensi data sintetis

| Kelompok | Sebelum (v9) | Masalah | Tindakan | Setelah (v11) |
|---|---|---|---|---|
| `syn_gn`, gunkan tanpa topping | 220 | bertentangan dengan anotasi krim di kelas yang sama | dipertahankan, karena definisi baru mencakup bentuk tanpa topping | 220 |
| `syn_hn`, hard negative | 210 | tampak seperti gunkan bertopping tetapi labelnya kosong; berasal dari 12 potongan satu foto | dikeluarkan dari training | 0 |
| Sintetis pilot lain | 18 | – | tidak diubah | 18 |

Porsi gambar sintetis di training v11: 238 dari 2.664 (8,9%). Tidak ada gambar sintetis di valid atau test.

**Yang tidak dilakukan.** Tidak ada gambar sintetis baru dengan topping. Rencana awal menyebut hingga 60 per topping. Setelah tiga kelas digabung, training sudah punya gunkan real dengan krim dan telur ikan. Tuna tetap tidak ada di training.

**Resep.** 33,61 kcal (19 g nasi dan 3 g nori) sekarang disebut energi dasar tanpa topping di naskah, aplikasi, dan berkas ekspor (`BASE_WITHOUT_TOPPING`).

**Batas.** Ke-220 gambar berasal dari empat gambar acuan, jadi ragamnya kecil. Tidak ada foto uji tanpa topping, sehingga manfaatnya tidak bisa diukur.

**Bukti visual**

![syn_gn, dipertahankan](visual/synthetic_syn_gn_sample.png)
![syn_hn, dikeluarkan](visual/synthetic_syn_hn_sample.png)
