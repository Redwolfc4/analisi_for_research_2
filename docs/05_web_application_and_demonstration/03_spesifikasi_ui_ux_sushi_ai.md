# 🎨 SPESIFIKASI UI/UX APLIKASI WEB SUSHI AI — TAHAP 5G

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Dokumen:** Spesifikasi Desain Antarmuka, Pengalaman Pengguna (UI/UX), & Wireframe Ilmiah  
**Tanggal:** 19 November 2026  
**Penulis:** Senior UI/UX Designer & Frontend Engineer (Rinna-chan)  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  

---

## 1. Filosofi & Pendekatan Desain (Scientific Application UI)

Aplikasi web Sushi AI dirancang dengan pendekatan **Scientific Application Interface**:
- **Bersih & Fungsional (*Clean & Functional*):** Mengutamakan keterbacaan data, presisi koordinat visual, dan kecepatan inferensi.
- **Bebas AI-Slop (*Zero AI-Slop & Clutter*):** Tidak menggunakan gradien neon berlebihan, efek kartun norak, dekorasi kartu yang tidak berguna, atau ilustrasi generik yang membingungkan.
- **Informatif & Transparan:** Setiap angka kalori selalu disertai keterangan sumber nutrisi (USDA FDC / MEXT), bobot referensi gram, dan label status metodologis (`RECIPE_DERIVED_PROXY`).
- **Aksesibilitas Tinggi (WCAG 2.1 AA/AAA):** Kontras teks diuji ketat, elemen formulir ramah navigasi keyboard, dan kode warna bounding box ramah buta warna (*Colorblind-Friendly Palette*).
- **Responsif (*Mobile-First Responsive*):** Bounding box dan tabel data dapat diakses dengan nyaman baik pada layar smartphone peneliti di lapangan maupun pada monitor workstation desktop.

---

## 2. Sistem Desain & Token Visual (Design Tokens)

### 2.1 Palet Warna Ilmiah (Scientific Slate Palette)
```css
/* Netral & Latar Belakang */
--bg-primary: #090d16;        /* Deep Slate Dark (Latar Belakang Utama) */
--bg-surface: #111827;        /* Card & Panel Surface */
--bg-surface-elevated: #1f2937;/* Hover & Popover Surface */
--border-subtle: #374151;     /* Border Tipis */
--text-primary: #f9fafb;      /* Teks Utama (Tinggi Kontras) */
--text-secondary: #9ca3af;    /* Teks Keterangan & Metadata */

/* Aksen Status Ilmiah */
--accent-ruby: #ef4444;       /* Aksen Sushi Tuna/Salmon & Highlight BBox Utama */
--accent-amber: #f59e0b;      /* Status Warning / Unverified Assumptions */
--accent-emerald: #10b981;    /* Status Verified / Baseline Success */
--accent-cyan: #06b6d4;       /* Metrik Deteksi & Confidence BBox */
--accent-purple: #8b5cf6;     /* Dekonstruksi Komponen B2 */
```

### 2.2 Palet Bounding Box 11 Kelas Private11 (Colorblind-Safe)
Setiap kelas memiliki warna tepi (*stroke*) dan label badge yang khas dan konsisten:

| Class ID | Canonical Class Name | Kode Warna Hex | Warna Label Badge |
|:---:|---|:---:|---|
| 0 | `aburi_salmon_nigiri` | `#f97316` | Orange Coral |
| 1 | `aburi_salmon_nigiri_mayo` | `#fb923c` | Light Amber-Orange |
| 2 | `corn_mayo_gunkan` | `#eab308` | Corn Yellow |
| 3 | `gunkan_nori` (ambiguous) | `#6b7280` | Muted Gray (Dashed Border) |
| 4 | `kani_nigiri` | `#ef4444` | Ruby Red |
| 5 | `kani_salad_inari` | `#d97706` | Inari Brown/Ochre |
| 6 | `kappa_maki` | `#22c55e` | Cucumber Green |
| 7 | `tamago_kani_uramaki` | `#06b6d4` | Cyan Blue |
| 8 | `tamago_maki` | `#a855f7` | Purple Violet |
| 9 | `tamago_nigiri` | `#facc15` | Bright Egg Yellow |
| 10 | `tobiko_gunkan` | `#ec4899` | Tobiko Rose Pink |

---

## 3. Struktur Halaman & Wireframe Aplikasi

### 3.1 Banner Metodologi Ilmiah Permanen (*Scientific Disclaimer Banner*)
Terletak di bagian paling atas seluruh halaman aplikasi:
```
+-------------------------------------------------------------------------------------------------------+
| ℹ️ SCIENTIFIC RESEARCH PROTOTYPE: Kalori diestimasi via dekonstruksi resep baseline (RECIPE_DERIVED_PROXY)|
| dan standar USDA FoodData Central / MEXT. Belum divalidasi terhadap penimbangan fisik laboratorium nyata. |
+-------------------------------------------------------------------------------------------------------+
```

### 3.2 Wireframe Layout Utama: Studio Analisis Citra (Desktop 2-Kolom)

```
+-------------------------------------------------------------------------------------------------------+
| [🍣 SUSHI AI]   [Studio Analisis]   [Metodologi & Data]   [Diagnostik Sensitivitas]      [Status: E2 Ready]|
+-------------------------------------------------------------------------------------------------------+
|                                                                                                       |
|  KOLOM KIRI: VISUALISASI CITRA & DETEKSI               KOLOM KANAN: ESTIMASI KALORI & DEKONSTRUKSI    |
|  +--------------------------------------------------+  +--------------------------------------------+ |
|  | [ Area Dropzone / Preview Citra Responsif ]       |  | RINGKASAN PIRING (PLATE SUMMARY)           | |
|  |                                                  |  | Total Estimasi Energi : 274.89 kcal        | |
|  |      [ Citra Sushi dengan Overlay BBox Canvas ]  |  | Total Berat Referensi : 194.0 gram         | |
|  |                                                  |  | Total Potong Terdeteksi: 7 Pieces          | |
|  |      * aburi_salmon_nigiri (93.9%) [BBox 1]      |  | Status Metodologis    : RECIPE_DERIVED_PROXY|
|  |      * kani_nigiri (92.5%)         [BBox 2]      |  +--------------------------------------------+ |
|  |      * corn_mayo_gunkan (91.2%)    [BBox 3]      |  | PERBANDINGAN BASELINE (B0 vs B1 vs B2)     | |
|  |      * kappa_maki x3 (88.3%)       [BBox 4,5,6]  |  | B0 (Direct Survey)    : Incomplete (5/7)   | |
|  |      * tobiko_gunkan (82.9%)       [BBox 7]      |  | B1 (Composite Density): 274.89 kcal        | |
|  |                                                  |  | B2 (Deconstructed)    : 274.89 kcal (Base) | |
|  |                                                  |  +--------------------------------------------+ |
|  +--------------------------------------------------+  | TABEL RINCIAN PER POTONG SUSHI             | |
|  | Opsi Tampilan: [X] Label Kelas  [X] Confidence   |  | # | Kelas | Conf | Gram | Kcal | Driver   | |
|  |                [ ] Koordinat    [X] Highlight    |  | 1 | Aburi | 93%  | 34g  | 55.1 | Salmon   | |
|  +--------------------------------------------------+  | 2 | Kani  | 92%  | 34g  | 41.3 | Shari    | |
|  | [ Unggah Gambar Baru ]   [ Reset Kanvas ]        |  | 3 | Corn  | 91%  | 36g  | 68.4 | Mayo     | |
|  +--------------------------------------------------+  | 4 | Kappa | 89%  | 18g  | 19.3 | Shari    | |
|                                                        | ...                                        | |
|                                                        +--------------------------------------------+ |
|                                                        | [ Unduh Hasil CSV ]   [ Unduh Hasil JSON ] | |
|                                                        +--------------------------------------------+ |
+-------------------------------------------------------------------------------------------------------+
| PANEL KONTROL PARAMETER & DIAGNOSTIK (EXPANDABLE)                                                     |
| Ambang Kepercayaan (tau_conf): [ 0.25 ] ---o---         Ambang NMS (tau_iou): [ 0.50 ] ---o---        |
| Ambang Containment Nori       : [ 0.40 ] ---o---         Metode Baseline     : (*) B2  ( ) B1  ( ) B0 |
| Waktu Inferensi: 14.2 ms | Device: NVIDIA RTX 3080 CUDA | Checkpoint: E2_stage2_private11/best.pt    |
+-------------------------------------------------------------------------------------------------------+
```

---

## 4. Rincian Komponen Antarmuka Utama

### 4.1 Komponen Uploader & Drag-and-Drop (`ImageDropzone`)
- **State Kosong (*Idle*):** Menampilkan ikon upload minimalis, teks instruksi *"Tarik berkas foto sushi atau klik untuk memilih"*, dan badge format yang didukung (`.jpg, .png, .webp` hingga 10MB).
- **State Drag-Over:** Border berubah menjadi garis aktif bercahaya halus (`border-cyan-500 bg-cyan-950/20`), teks berubah menjadi *"Lepaskan berkas di sini"*.
- **State Memuat (*Processing Skeleton*):** Menampilkan animasi progress bar halus bertuliskan *"Menjalankan deteksi YOLO E2 dan kalkulasi baseline..."*.

### 4.2 Komponen Visualizer Kanvas Responsif (`SushiCanvasVisualizer`)
- Menampilkan citra sushi secara responsif dengan gaya `max-h-[600px] w-full object-contain`.
- Menggambar layer bounding box transparan di atas citra menggunakan koordinat yang diskalakan secara matematis.
- **Interaksi Hover/Click:** Ketika kursor diarahkan ke salah satu bounding box di gambar, baris terkait pada Tabel Rincian di sebelah kanan otomatis tersorot (*highlight synching*), dan sebaliknya.
- **Badge Bounding Box:** Berisi nama kelas dan skor kepercayaan:
  `[aburi_salmon_nigiri | 93.9%]`.

### 4.3 Komponen Tabel Dekonstruksi Nutrisi (`PlateBreakdownTable`)
Setiap baris menampilkan:
1. Nomor objek terdeteksi.
2. Badge warna kelas hidangan.
3. Nilai confidence deteksi.
4. Estimasi berat referensi porsi (gram).
5. Estimasi kalori total (kcal).
6. **Pop-up Rincian Dekonstruksi B2 (Hoverable Detail Card):**
   - Shari: 20g ($26.0\text{ kcal}$) @ FDC 168930
   - Topping: 14g ($29.12\text{ kcal}$) @ FDC 175167
   - Nori: 0g ($0.0\text{ kcal}$)
   - Saus: 0g ($0.0\text{ kcal}$)

### 4.4 Komponen Perbandingan Baseline (`BaselineComparisonCard`)
Menampilkan kartu perbandingan 3 baseline:
- **B0 (Direct Piece):** Menampilkan kalori survei langsung (misal FNDDS salmon nigiri = 52.0 kcal). Jika pada piring terdapat kelas tanpa survei (seperti `corn_mayo_gunkan`), kartu menampilkan status jelas: *"Cakupan Tidak Lengkap (5/7 potong)"* dengan peringatan kuning `REFERENCE_UNAVAILABLE`.
- **B1 (Composite Density):** Menampilkan kalori berbasis densitas komposit $\rho_{\text{composite}}$ dengan catatan dependensi resmi: `DERIVED_FROM_B2`.
- **B2 (Ingredient Deconstruction):** Menampilkan kalori dekonstruksi bahan resmi sebagai acuan utama piring.

### 4.5 Komponen Ekspor Data Terstruktur (`ExportButtonGroup`)
Menyediakan dropdown ekspor satu klik:
- **Ekspor CSV:** Mengunduh file `.csv` 19 kolom yang identik dengan standar output Tahap 5E/5F (`sample_baseline_output.csv`).
- **Ekspor JSON:** Mengunduh berkas `.json` lengkap dengan metadata inferensi, resolusi citra, konfigurasi threshold, dan dekonstruksi bahan.
- **Ekspor Citra Beranotasi:** Menghasilkan file gambar `.png` beresolusi tinggi dengan bounding box dan label ter-render langsung dari kanvas browser.

---

## 5. Tata Letak Responsif Mobile & Tablet

Pada layar berukuran sempit (lebar viewport $< 1024\text{px}$):
- Antarmuka bertransformasi dari layout 2-kolom menjadi **Single-Column Stacked Flow**:
  1. Banner Metodologi Ilmiah (ringkas).
  2. Kanvas Visualisasi Citra (lebar penuh, pinch-to-zoom diaktifkan).
  3. Ringkasan Piring & Kartu Baseline.
  4. Tabel Rincian Sushi (dengan horizontal scrolling mulus).
  5. Panel Slider Parameter (diletakkan di drawer bawah / modal sheet).
  6. Tombol Ekspor Data melayang (*sticky action bar*).

