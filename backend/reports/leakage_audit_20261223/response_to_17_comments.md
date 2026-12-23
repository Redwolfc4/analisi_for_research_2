# Tanggapan atas 17 komentar (naskah v2)

| No | Komentar | Status | Yang dilakukan |
|---|---|---|---|
| 1 | Konsistensi anotasi, resep, dan gambar `gunkan_nori` | **Belum selesai** | Diaudit. Ketidakkonsistenan dinyatakan di 3.2.9. Perbaikan label dan training menunggu persetujuan plan |
| 2 | Istilah "calorie accuracy" | Selesai | Diganti "energy agreement (100% minus MAPE)" di abstrak, tujuan, 2.7, 3.1.7, Tabel 14, 3.2.7, kesimpulan |
| 3 | Pembanding sebelum hard negative | Selesai | E11-control (v8, resep sama) masuk Tabel 6 dan 9. Hard negative tidak menaikkan metrik kotak: F1 test 95,03 vs 94,55 |
| 4 | Sumber gizi kerang, kepiting, gurita, udang | Selesai | ID dan nilai dicek ke USDA. Tabel 5 sudah memakai nilai yang benar, jadi tidak ada angka yang berubah. Kalimat keterbatasan yang usang dihapus |
| 5 | Recall aburi 0,087 vs 22 dari 23 | Selesai | 0,043 = 1 dari 23 pada confusion matrix; 0,087 = 2 dari 23 pada validator. Keduanya dijelaskan di 3.1.2 |
| 6 | F1 90,54 vs 0,89 | Selesai | Dua cara merata-rata; dijelaskan di 3.1.2 |
| 7 | Batas 10 MB vs 15 MB | Selesai | Backend 10 MB. Frontend diubah dari 15 ke 10 MB; Gambar 9 disesuaikan |
| 8 | Definisi B0, B1, containment, fallback | Selesai | Ditambahkan di 2.6. Dua parameter terakhir ternyata tidak memengaruhi hasil dan ditulis apa adanya |
| 9 | Dua sel kosong | Selesai | Tabel 10: 72,55 dan 54,10 |
| 10 | 134,44 kcal pada conf 0,25 vs 0,30 | Selesai | Diuji ulang pada 0,30: nilainya sama. Ditulis di abstrak dan 3.1.3 |
| 11 | Tilapia 12% jadi `gunkan_nori` | Selesai | 8 dari 67; dugaan penyebab dan dampak (5,83 kcal per potong) di 3.1.2 dan 3.2 |
| 12 | Validasi lebih rendah dari test | Selesai | Terutama dua kelas aburi; `gunkan_nori` satu-satunya kelas yang tidak ada di test |
| 13 | Kesimpulan satu paragraf | Selesai | 217 kata |
| 14 | Pengulangan | Selesai | 3.2.7 dipersingkat; baris ganda di Tabel 14 dihapus |
| 15 | Tanggal dan DOI | Sebagian | DOI menjadi v9i1. Tanggal ditulis "To be set by the editor" karena tanggal sebenarnya tidak diketahui |
| 16 | Referensi [21] dan [22] | Selesai | Diganti Fukagawa dkk. (2022) dan Watanabe & Kawai (2018); metadata dicek di Crossref. Versi basis data tetap disebut di teks |
| 17 | Gambar 9 dan 10 | Selesai | Gambar 9 berbahasa Inggris; Gambar 10 dengan label yang tidak bertumpuk |

Bila relabeling dan training ulang disetujui, sebagian besar angka pada butir 3, 5, 6, 10, 11, dan 12 akan berubah lagi.
