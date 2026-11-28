# Paket siap training dua tahap

Publik (`public10/`) berisi 10 label topping/bahan; Privat (`private11/`) berisi 11 jenis sushi/elemen sushi.
Kedua format sudah YOLOv8 bounding box, dengan group/frame-blocked split dan embargo.

- Lihat `contoh_perintah_training.txt` pada root ZIP ini untuk baseline dan pembelajaran dua tahap.
- Jumlah gambar: publik 1.636 train/433 valid/347 test; privat 731 train/144 valid/137 test.
- Excluded 247 gambar tersimpan di **paket gabungan**, bukan paket dua tahap.
- Test dari rekaman serupa hanya untuk pemeriksaan internal, bukan test independen untuk jurnal.
- Tidak berisi berat gram atau label energi kcal.
