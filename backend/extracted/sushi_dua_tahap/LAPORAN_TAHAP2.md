# Laporan Akhir Tahap Normalisasi dan Penggabungan Dataset Sushi

**Tanggal**: 13 November 2026 (WIB)  
**Status**: Tahap pemrosesan dataset selesai. **Training dan regresi kalori belum dilakukan.**

## Dataset sumber dan hasil

| Dataset | File awal | Gambar | Kelas | Anotasi awal | Format akhir |
|---|---|---:|---:|---|---|
| Sushi pribadi v1 (bersih) | `sushi_v1_clean_11kelas_yolov8.zip` | 1.148 | 11 | YOLO bounding box | YOLO bounding box |
| Sushi-4 publik v6 | `sushi-4.v6i.yolov8.zip` | 2.527 | 10 | YOLO polygon segmentation | YOLO bounding box |
| Gabungan | **21 kelas terpisah** | **3.675** | **21** | Standar sama | YOLOv8 detection |

Seluruh **4.870** anotasi poligon Sushi-4 dikonversi menjadi bounding box dengan pengambilan nilai minimum/maksimum koordinat. Seluruh **8.237** anotasi pribadi dipertahankan sebagai bounding box. **Tidak ada kelas piring** di dataset pribadi versi bersih.

## Pembagian dataset hasil revisi

| Split | Gambar publik | Gambar pribadi | Total gambar | Objek gabungan |
|---|---:|---:|---:|---:|
| Train | 1,636 | 731 | 2,367 | 7,837 |
| Validation | 433 | 144 | 577 | 1,869 |
| Test internal | 347 | 137 | 484 | 2,083 |
| Excluded (tetap disimpan) | 111 | 136 | 247 | 1,318 |
| **TOTAL** | **2.527** | **1.148** | **3.675** | **13.107** |

**478** frame sumber dari privat dan **1.072** gambar sumber publik diketahui melalui nama gambar sebelum varian augmentasi. Semua varian dari frame yang sama ditempatkan dalam split yang sama. Pemisahan kelompok berdasar blok nomor frame (20 untuk pribadi, 50 untuk publik), ditambah mengeluarkan foto di sekitar batas yang memiliki jarak ≤4 nomor frame dari frame pada split lain.

## Hasil verifikasi teknis

- Kelas gabungan: **21 kelas**, tiap ID unik **0–20**; 10 kelas publik dan 11 kelas pribadi tetap dibedakan.
- Semua split train/valid/test mengandung label dari seluruh 21 kelas. **Namun**, jumlah sampel per kelas tidak seimbang sehingga belum cukup untuk klaim performa stabil.
- Jumlah gambar/label cocok, file anotasi menggunakan 5 nilai tiap objek, koordinat 0–1 sah; tiga gambar pribadi tanpa objek sushi dibiarkan sebagai negatif.
- Verifikasi checksum SHA-256 terhadap **3.675 gambar** telah lulus. Tidak ada file identik secara byte antarsplit train/valid/test.
- Pemeriksaan dHash citra 64-bit pada satu varian per frame sumber tidak menemukan pasangan lintas split pada ambang jarak ≤4, **tetapi ini tidak membuktikan sesi pengambilan independen**.
- Ada **247 gambar di folder `excluded/`**, bukan dipakai untuk training atau mengukur test.

## Pemetaan semantik: mengapa tidak 10+11 menjadi 11 kelas?

Kelas publik `salmon` adalah kategori bahan/topping. Kelas pribadi `aburi_salmon_nigiri` dan `aburi_salmon_nigiri_mayo` merupakan nama jenis sushi/resep. Label-label tersebut bukan identik, sehingga tidak digabung hanya berdasar bahan. Kelas `gunkan_nori` dipertahankan dengan penanda bahwa relevansinya untuk satu porsi sushi perlu verifikasi manual.

Output pertama berupa **gabungan 21 kelas** untuk riset eksploratori, tetapi **jalur penelitian utama yang direkomendasikan adalah transfer learning dua tahap**: latih model dasar dari 10 kelas publik, lanjut fine-tuning pada 11 kelas pribadi. Data penilaian tidak dipakai saat pelatihan.

## Batasan penelitian Opsi C

- Persiapan ini **tidak menciptakan label berat gram maupun total energi kcal**. Tidak boleh mengklaim regresi berat/kalori siap dilatih.
- Test set hasil pemisahan frame masih berasal dari rekaman/kondisi visual berkorelasi. Validasi publikasi membutuhkan sesi/objek baru yang dicatat independen.
- Hasil YOLO dapat dipakai untuk mengenali/menghitung jenis sushi. Langkah berikutnya perlu **foto yang ditimbang**, rincian gram nasi, topping, saus, dan database energi/kcal per 100 gram.
- Pemetaan kalori per jenis dari tabel standar hanya baseline, **bukan ground truth** bagi objek dalam foto.
- Dataset privat **tidak untuk diterbitkan ulang**, dan dataset publik (CC BY 4.0) memerlukan atribusi sumber.

## Paket dan penggunaannya

**1) Paket siap training dua tahap**: `sushi_dua_tahap_yolov8_siap_training.zip` berisi `public10/` dan `private11/`, masing-masing data.yaml serta split train/valid/test. **Tidak perlu menjalankan konversi tambahan.**

**2) Paket gabungan eksploratori**: `sushi_gabungan_21kelas_yolov8_tahap2.zip` berisi seluruh 3.675 gambar, termasuk 247 file excluded, `data.yaml`, `manifest_all_images.csv`, peta kelas, contoh anotasi, dan script untuk memproduksi kembali paket dua tahap.

Contoh perintah sesudah extract kedua dataset dan install Ultralytics ada di `contoh_perintah_training.txt`. **Tidak ada pelatihan model dilakukan dalam pekerjaan ini.**
