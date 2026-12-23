# Audit awal kebocoran data (STEP 1-5, read-only)

> **Correction, 23 December 2026 (v2).** Visual inspection found that two public cross-split pairs at pHash 8 or below are near duplicates of the same scene, and local-feature matching linked 75 of 153 public test photographs to a training or validation photograph. The deployed model E11-B has also been retrained on v10 (F1 92.24, mAP50 96.58, mAP50-95 74.92). See `response_to_reviewer.md`.

Tanggal: 2026-12-23. Target: `backend/data/sushi_v9_hard_negative_curated` (dataset training E11-B).
Tidak ada dataset, checkpoint, atau hasil lama yang diubah. Semua angka berasal dari skrip di folder ini
(`frames.py`, `hashes.py`, `leak.py`, `decay.py`), dijalankan dengan `python -I`.

## 1. Temuan utama

1. **Split privat saat ini sudah berupa blok temporal, bukan acak.** Frame sumber privat: 277 train, 48 valid,
   61 test (386 frame, nomor 0-490). Tidak ada nomor frame yang muncul di dua split.
   Blok: valid 0-15, train 24-195, valid 204-235, train 244-323, **test 344-435**, train 456-490.
2. **Jarak terdekat lintas split:** train-valid 9 frame, train-test 21 frame, valid-test 109 frame.
   Ini sesuai klaim naskah ("at least nine frames"). Dokumen `LAPORAN_TAHAP2.md` menyebut embargo <= 4 frame
   dan blok 20 frame; angka 9 adalah kondisi aktual v9 dan harus dipakai di naskah.
3. **Tidak ada duplikat byte.** SHA-256 pada 4.291 gambar: 0 grup identik lintas split, 0 dalam satu split.
4. **pHash 64-bit (jarak Hamming) lintas split, tanpa salinan augmentasi:**

   | Pasangan | Keluarga | Jarak minimum | pasangan terdekat <= 8 | median jarak terdekat |
   |---|---|---|---|---|
   | train -> valid | privat | 10 | 0 | 20 |
   | train -> test | privat | 10 | 0 | 20 |
   | valid -> test | privat | 12 | 0 | 20 |
   | train -> valid | publik | 8 | 1 | 18 |
   | train -> test | publik | 8 | 2 | 18 |
   | valid -> test | publik | 6 | 1 | 18 |

   Pasangan publik dengan jarak 6-8 belum diperiksa secara visual. Kemiripan visual belum berarti kebocoran.
5. **pHash lemah untuk domain ini.** Frame privat berurutan (97% selisih nomor frame = 1) hanya punya median jarak
   pHash 28, dan hanya 6% pasangan berjarak 1-5 frame yang berjarak <= 10. Jadi "tidak ada pasangan <= 10" tidak
   membuktikan tidak ada kemiripan scene. Perlu SSIM, embedding, dan pengelompokan per piring/objek.
6. **Salinan augmentasi tidak melintas split.** Salinan Roboflow (`.rf.`) dan `aug_*` untuk frame yang sama
   berada di split yang sama (tidak ada frame beririsan).
7. **Anotasi:** 0 baris format salah, 0 ID kelas di luar 0-20, 0 kotak berukuran nol, 0 kotak keluar gambar.
8. **Jumlah gambar v9:** train 3.231, valid 549, test_internal 484, hard-negative dev 6, fresh 6, historical 15.
   Train berisi 463 gambar bukan-`WIN_`/bukan-`IMG_` (210 `syn_hn_`, 220 `syn_gn_`, 33 `user_platter_`,
   `tight_kani_`, `syn_plain_inari_` dan salinannya; status sintetis vs nyata untuk 33 gambar ini belum diverifikasi),
   dan 3 gambar lain. Valid dan test_internal tidak memuat gambar jenis ini.

## 2. Risiko yang tersisa

| # | Risiko | Bukti | Tingkat |
|---|---|---|---|
| R1 | Seluruh privat dari satu rekaman. Test = satu blok kontigu (344-435), berkorelasi dengan train secara kondisi visual | 3 blok train, 1 blok test | Tinggi (keterbatasan, bukan bug) |
| R2 | `gunkan_nori` punya **0** anotasi di test_internal | tabel kelas | Tinggi |
| R3 | Kelas jarang di test: crab 8 box, tamago_cl 8, tilapia 16 | tabel kelas | Sedang |
| R4 | Kelas privat bergantung pada blok waktu: valid hanya 11-34 box untuk aburi_mayo, gunkan_nori, tamago_nigiri | tabel kelas | Sedang |
| R5 | Pasangan publik pHash 6-8 lintas split, belum divalidasi visual | leak.py | Sedang |
| R6 | Metadata publik (sumber/sequence asli) tidak ada, hanya nama `IMG_*` | inventaris | Sedang |
| R7 | Video sumber WIN_20260701 tidak ada di repo, timestamp dan fps = **UNKNOWN**. Jarak "9 frame" belum bisa dikonversi ke detik | pencarian *.mp4 | Sedang |
| R8 | Dokumentasi (embargo <= 4, blok 20) tidak sama dengan kondisi aktual v9 (>= 9) | LAPORAN_TAHAP2.md vs frames.py | Rendah, tapi harus diseragamkan di naskah |
| R9 | Nomor frame = indeks ekstraksi, bukan timestamp. Klaim "temporal" perlu disebut "frame-index block split" | - | Rendah |

## 3. Distribusi kelas v9 (kotak / gambar)

Lihat `dataset_inventory.csv` untuk provenance per gambar. Ringkasan jumlah kotak: train 9.974, valid 1.520, test 2.083.
`public_tamagoyaki` (kelas 7, `tamago_nigiri_classic`): 72 kotak di train, 13 valid, 8 test. Angka "sekitar 39 kotak"
dari catatan sebelumnya **tidak cocok** dengan v9 dan perlu diklarifikasi (kemungkinan hitungan dari paket lain).

## 4. Pemeriksaan yang belum selesai

SSIM, embedding (mis. DINOv2/CLIP) untuk pasangan kandidat, pemeriksaan visual sampel, hubungan pHash dengan
jarak temporal per pasangan, dan verifikasi checksum terhadap `artifact_checksums.json`.
