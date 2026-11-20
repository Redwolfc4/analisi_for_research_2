# RENCANA PENGUJIAN FINAL & KRITERIA PENERIMAAN APLIKASI TAHAP 5H (FASE 1)
## Master Test Readiness Audit, Functional E2E Matrix, Scientific Integrity Protocol, and Benchmarking Plan for Sushi AI Studio

> **Dokumen:** `docs/05_web_application_and_demonstration/13_rencana_final_testing_tahap5h.md`  
> **Status:** FASE 1 SELESAI (AUDIT & MASTER PLAN APPROVED-READY — MENUNGGU APPROVAL UNTUK FASE 2)  
> **Tanggal:** 19 November 2026  
> **Target Publikasi:** Jurnal JOUTICA (Akreditasi SINTA)  
> **Peran:** Senior QA Automation Engineer, Fullstack Engineer, ML Systems Engineer, Software Performance Engineer, Scientific Research Auditor (Rinna-chan)  
> **Penyelarasan Dasar:** `docs/05_web_application_and_demonstration/04_rencana_pengujian_aplikasi_tahap5h.md`

---

## 1. RINGKASAN EKSEKUTIF FASE 1

Tahap 5H Fase 1 merupakan tahapan audit kesiapan infrastruktur pengujian (*test readiness audit*), perancangan matriks pengujian end-to-end (E2E) deterministik, penyusunan protokol penjaminan integritas data ilmiah (JOUTICA), perancangan benchmark performa terukur, dan penetapan kriteria kelulusan (*acceptance criteria*) secara objektif untuk aplikasi **Sushi AI Studio**.

Sesuai arahan mandatori Tahap 5H:
- **JANGAN** mengubah kode produksi aplikasi (`apps/api` maupun `apps/web`).
- **JANGAN** melakukan instalasi dependensi baru sebelum mendapatkan persetujuan (*approval*) eksplisit.
- **JANGAN** memulai eksekusi pengujian otomatis Fase 2 sebelum matriks dan rencana ini diverifikasi.
- Pengujian ini memvalidasi **integritas perangkat lunak dan komputasi (*computational software integrity*)**, BUKAN pembuktian keakuratan nutrisi fisiologis terhadap manusia tanpa penimbangan laboratorium fisik (Tahap 5C).

```
====================================================================================================
                        KONDISI KESIAPAN INFRASTRUKTUR SISTEM TAHAP 5H
====================================================================================================
Komponen Sistem             Status Saat Ini                 Target Tahap 5H Fase 2          Kesiapan
----------------------------------------------------------------------------------------------------
Backend Framework           FastAPI 0.115+ (Python 3.14)     57 Unit/Contract Tests Active   READY
Frontend Framework          Next.js 16.4.6 + React 19       24 Vitest Tests Active          READY
Model Checkpoint            YOLOv8n E2 Stage 2 (best.pt)    SHA-256 Terverifikasi Eksak     READY
Basis Data Nutrisi          USDA FDC + MEXT 09004           11 Kelas Private11 Granular     READY
Automated E2E CLI Runner    Belum Terpasang (Baru MCP)      Perlu @playwright/test          PENDING APPROVAL
Browser Binaries Host       Brave Browser & Firefox Ada     Headless Chromium CLI Diperlukan PENDING SETUP
Fixture Citra Uji Nyata     137 Citra Test Set (61 Piring)  5 Skenario Representatif        READY
Layanan Aktif Runtime       FastAPI:8000 & Next.js:3000     Daemon Uptime Stabil (CUDA:0)   READY
====================================================================================================
```

---

## 2. AUDIT INFRASTRUKTUR PENGUJIAN (TEST INFRASTRUCTURE AUDIT)

Audit komprehensif terhadap infrastruktur pengujian yang ada di repositori `/run/media/salahudin/New Volume1/github/analisi_for_research_2/` menghasilkan temuan berikut:

### 2.1 Ketersediaan Test Runner & Framework
1. **Backend Test Suite (Python):**
   - **Runner:** `unittest` (Standard Library Python 3.14 via virtualenv `./Env/bin/python`).
   - **Status:** **Tersedia & Siap Pakai**. Sebanyak 57 pengujian (meliputi kontrak API, transfer bobot E1/E2/E3, logika anti-double counting, dan inferensi kalori B2) telah berjalan 100% lulus dalam durasi 11.4s.
   - **Framework `pytest`:** Belum terpasang di venv, namun modul `unittest` telah menyediakan fungsionalitas pengujian otomatis yang setara tanpa perlu dependensi tambahan.
2. **Frontend Unit & Component Test Suite (TypeScript):**
   - **Runner:** `vitest v2.1.9` di `apps/web`.
   - **Status:** **Tersedia & Siap Pakai**. Sebanyak 24 kasus uji (matematika koordinat, kontrak API client, integrasi dashboard metrics, serialisasi JSON, pemformat CSV anti-DDE, kanvas asli, dan kalkulasi hash manifest Web Crypto SHA-256) berjalan 100% lulus dalam durasi 0.955s.
3. **End-to-End (E2E) Browser Runner:**
   - **Status Saat Ini:** **BELUM MEMILIKI AUTOMATED REGRESSION SUITE PERMANEN**.
   - **Temuan Kritis:** Pengujian E2E pada Sprint 2, 3, dan 4 sebelumnya dijalankan secara interaktif menggunakan MCP (*Model Context Protocol*) Browser Tool (`.playwright-mcp`). Paket `@playwright/test` belum terdaftar di `apps/web/package.json` dan belum ada berkas `playwright.config.ts`.
   - **Rekomendasi Fase 2:** Memerlukan instalasi `@playwright/test` sebagai devDependency di `apps/web` beserta pemasangan browser headless Chromium terkelola agar pengujian E2E dapat dijalankan via CLI secara headless, terisolasi, dan deterministik dalam CI/CD pipeline (`bun run test:e2e`).
4. **Ketersediaan Peramban Web di Sistem Operasi Host (Linux x86_64):**
   - `/home/salahudin/.local/bin/brave-browser` (Brave / Chromium engine) $\to$ Tersedia.
   - `/usr/bin/firefox` (Gecko engine) $\to$ Tersedia.
   - Google Chrome / Unbranded Chromium murni di `/usr/bin/` $\to$ Tidak ditemukan di PATH standar.
   - Playwright browser cache (`~/.cache/ms-playwright`) $\to$ Perlu diinisialisasi saat pemasangan runner Playwright CLI.

### 2.2 Integritas Checkpoint & Basis Data Nutrisi
- **Checkpoint Model:** `runs/sushi/E2_stage2_private11/weights/best.pt`
  - Ukuran: `6,513,130 byte` ($\approx 6.51\text{ MB}$).
  - SHA-256: `43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694`.
  - Arsitektur Terverifikasi: **YOLOv8n** (Ultralytics 8.4.215, modul `C2f`, `depth: 0.33`, `width: 0.25`, `nc: 11`).
- **Master Referensi Nutrisi:** `data/schemas/usda_verified_nutrition_reference.csv`
  - Status: Terkunci (Tahap 5E Dokumen #20 & Sprint 4.1 Dokumen #12).
  - Standar: USDA FoodData Central SR Legacy & MEXT Japan Standard Tables of Food Composition (Item 09004 untuk nori lembaran).
- **Status Git Repositori:**
  - Branch: `main` (Up to date with origin/main).
  - Working tree bersih dan siap untuk penambahan suite pengujian otomatis tanpa konflik.

---

## 3. MATRIKS PENGUJIAN END-TO-END FUNGSIONAL (FUNCTIONAL E2E TEST MATRIX)

Matriks pengujian E2E dirancang mencakup 20 skenario deterministik yang menguji seluruh perjalanan pengguna (*user journey*), mulai dari inisialisasi aplikasi hingga verifikasi artefak unduhan. Pengujian dipisahkan secara tegas ke dalam tiga lapisan:
1. **Mock Test (`[MOCK]`):** Menguji responsivitas antarmuka dan error boundary menggunakan intercept payload HTTP.
2. **Integration Test (`[INT]`):** Menguji kontrak komunikasi HTTP antara frontend Next.js dan backend FastAPI.
3. **Real-Model E2E Test (`[REAL]`):** Menguji inferensi inferensial penuh dengan checkpoint PyTorch `best.pt` pada akselerasi GPU.

| ID Skenario | Kategori | Alur & Tindakan Pengujian | Kondisi Masukan (*Input*) | Ekspektasi Luaran (*Expected Output*) | Kriteria Verifikasi |
|:---:|:---:|---|---|---|---|
| `E2E_01` | `[REAL]` | Membuka Sushi AI Studio | Akses `http://localhost:3000/` | Halaman termuat sempurna; Header, Dropzone, Parameter Drawer, dan Banner Disclaimer Ilmiah terlihat. | DOM selector `[data-testid="studio-header"]` tampak, HTTP 200 OK. |
| `E2E_02` | `[INT]` | Unggah Berkas Citra Valid | Drag & drop berkas JPG, PNG, atau WebP valid | Preview citra muncul di kanvas, tombol `"Mulai Analisis"` aktif. | Elemen `<img>` preview memuat blob URL valid; ukuran berkas ditampilkan. |
| `E2E_03` | `[INT]` | Tolak Berkas Tidak Valid | Unggah berkas `.pdf`, `.txt`, atau berkas corrupt | Muncul modal / pesan error; unggahan dibatalkan; state tidak freeze. | Teks peringatan format tidak didukung; status input kembali ke reset. |
| `E2E_04` | `[INT]` | Pembatasan Ukuran Berkas | Unggah berkas berukuran $> 10\text{ MB}$ | Sistem menolak berkas sebelum / saat kirim ke backend (HTTP 413). | Pesan error `"File size exceeds maximum allowed limit (10MB)"`. |
| `E2E_05` | `[REAL]` | Eksekusi Inferensi YOLO Asli | Klik tombol `"Mulai Analisis"` pada Piring 0344 | Loading spinner/skelton aktif; panggilan POST `/api/v1/inference/analyze` sukses. | Spinner berhenti; waktu inferensi backend tercatat ($< 500\text{ms}$). |
| `E2E_06` | `[REAL]` | Render Bounding Box Kanvas | Selesai inferensi Piring 0344 | 7 Bounding Box aktif bergaris warna kanonis digambar pada kanvas overlay. | Jumlah elemen BBox SVG/Kanvas $= 7$; koordinat proporsional terhadap kontainer. |
| `E2E_07` | `[REAL]` | Label Kelas & Confidence | Inspeksi badge BBox kanvas | Setiap kotak menampilkan label kelas (misal `aburi_salmon_nigiri`) dan angka keyakinan ($0.80 - 0.95$). | Teks badge terbaca kontras tinggi; angka sesuai respons JSON API. |
| `E2E_08` | `[REAL]` | Hitung Jumlah Sushi Aktif | Inspeksi `PlateSummaryCard` | Kartu menampilkan ringkasan `"7 Pieces Detected"`. | Selector `[data-testid="total-pieces"]` berisi teks `"7"`. |
| `E2E_09` | `[REAL]` | Tampilan Berat Referensi | Inspeksi `PlateSummaryCard` | Kartu menampilkan `"194.0 g"` berlabel `"Reference Proxy Weight"`. | Nilai berat eksak $194.0\text{ g}$; badge status amber terlihat. |
| `E2E_10` | `[REAL]` | Tampilan Estimasi Kalori | Inspeksi `PlateSummaryCard` | Kartu menampilkan `"274.89 kcal"` (metode B2). | Nilai energi eksak $274.89\text{ kcal}$; status `RECIPE_DERIVED_PROXY`. |
| `E2E_11` | `[REAL]` | Tampilan Rincian Bahan | Inspeksi `IngredientDeconstruction` | Shari ($114\text{g}, 148.2\text{k}$), Topping ($68\text{g}, 75.73\text{k}$), Nori ($8\text{g}, 23.76\text{k}$), Saus ($4\text{g}, 27.2\text{k}$). | Bar agregasi proporsional; drawer rincian multi-topping 5 item aktif. |
| `E2E_12` | `[REAL]` | Modifikasi Parameter Inferensi | Ubah slider $\tau_{\text{conf}}$ dari $0.25 \to 0.50$ | Panggilan inferensi ulang terpicu; hasil deteksi diperbarui reaktif. | Output tetap stabil pada 7 potong (plateau stabilitas E2). |
| `E2E_13` | `[MOCK]` | Filter Tampilan Kelas | Klik checkbox filter kelas `kappa_maki` | Kanvas dan tabel menyembunyikan hidangan lain; total terfilter menyesuaikan. | Hanya 3 BBox `kappa_maki` yang terlihat di viewport. |
| `E2E_14` | `[MOCK]` | Sinkronisasi Dua Arah (Highlight) | Hover baris tabel deteksi #1 (`aburi_salmon`) | BBox #1 pada kanvas membesar / berpendar; BBox lain meredup (*dimmed*). | Atribut visual `opacity: 1.0` vs `opacity: 0.35` aktif seketika. |
| `E2E_15` | `[REAL]` | Supresi Komponen `gunkan_nori` | Deteksi objek nori di bawah piring gunkan | BBox nori disupresi dari total potong (`excluded_from_total: true`). | Nori berstatus `SUBSUMED`; total piring tetap 7 potong (bukan 8). |
| `E2E_16` | `[INT]` | Penanganan Zero-Detection | Unggah citra meja kosong / threshold $0.99$ | Sistem menampilkan *empty state card* yang informatif dan ramah. | Teks `"Tidak ada sushi terdeteksi"`; total kalori $0.0\text{ kcal}$; no crash. |
| `E2E_17` | `[MOCK]` | Penanganan Server Backend Offline | Matikan FastAPI / mock network failure | UI menampilkan toast / alert error koneksi yang jelas dengan opsi retry. | Alert `"Gagal terhubung ke backend FastAPI (Port 8000)"`; no white-screen. |
| `E2E_18` | `[MOCK]` | Reset Analisis Piring | Klik tombol `"Reset / Ganti Citra"` | Seluruh state piring, tabel, kanvas, dan parameter kembali ke kondisi awal. | Dropzone aktif kembali; memori kanvas dibebaskan. |
| `E2E_19` | `[INT]` | Membuka Modal Dialog Ekspor | Klik tombol `"Ekspor Riset (JOUTICA)"` | Modal `ExportExperimentDialog` muncul; menampilkan 4 artefak dan hash SHA-256. | Dialog interaktif terbuka; ringkasan metadata riset ditampilkan lengkap. |
| `E2E_20` | `[REAL]` | Unduh Artefak Penelitian | Klik tombol `"Unduh Bundel Riset"` | Peramban menerima 4 berkas: `.json`, `.csv`, `.png`, dan `manifest.json`. | Event unduhan terpicu; berkas tersimpan di direktori unduhan peramban. |

---

## 4. PROTOKOL PENJAMINAN INTEGRITAS DATA ILMIAH (SCIENTIFIC INTEGRITY)

Validasi ilmiah aplikasi Sushi AI Studio berpusat pada kepatuhan ketat terhadap standar manuskrip JOUTICA:

### 4.1 Verifikasi Kontrak Data Ilmiah
1. **Identitas Model:**
   Wajib menampilkan dan mengekspor model sebagai `YOLOv8n (E2 Stage 2 Private11)` dengan hash SHA-256 `43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694`. Dilarang keras menampilkan YOLOv11x.
2. **11 Kelas Kanonis Private11:**
   `tamago_kani_uramaki`, `tamago_nigiri`, `tobiko_gunkan`, `tamago_maki`, `aburi_salmon_nigiri_mayo`, `aburi_salmon_nigiri`, `gunkan_nori`, `kappa_maki`, `corn_mayo_gunkan`, `kani_nigiri`, `kani_salad_inari`.
3. **Provenans Basis Data Nutrisi Resmi:**
   - Shari: `USDA FDC 168930` ($130.0\text{ kcal/100g}$).
   - Nori Lembaran: `MEXT Japan Item 09004` ($297.0\text{ kcal/100g}$).
   - Mayones: `USDA FDC 171009` ($680.0\text{ kcal/100g}$).
   - Topping: Menggunakan FDC ID individual terverifikasi (Salmon: 175167, Kani: 174203, Corn: 169999, Kyuri: 168409, Tobiko: 175132).
4. **Prinsip Validitas Bobot Sebenarnya (*Actual Weight*):**
   Nilai `actual_weight_g` pada seluruh keluaran API, tabel antarmuka, dan ekspor riset **WAJIB bernilai `null`** (atau string kosong pada CSV). Dilarang mengasumsikan nilai berat referensi resep sebagai berat aktual fisik tanpa penimbangan skala laboratorium.
5. **Hierarki Komparasi Baseline:**
   - Baseline B0 wajib berstatus `INCOMPLETE_PLATE_COVERAGE` untuk piring yang memuat hidangan tanpa survei langsung.
   - Baseline B1 wajib berstatus `DERIVED_FROM_B2`.
   - Baseline B2 wajib berstatus `RECIPE_DERIVED_PROXY`.

### 4.2 Penguncian Golden Plate 0344
Pengujian *Golden Plate 0344* (`private__WIN_20260701_13_58_36_Pro_0344_jpg...`) digunakan sebagai tolok ukur regresi deterministik (*deterministic regression quality gate*):
- **Jumlah Hidangan Aktif:** Tepat 7 hidangan (1 aburi salmon, 1 kani nigiri, 1 corn mayo gunkan, 3 kappa maki, 1 tobiko gunkan).
- **Jumlah Komponen Tersupresi:** Tepat 1 `gunkan_nori` tersupresi ke dalam piring gunkan.
- **Total Berat Referensi:** Tepat $194.00\text{ gram}$.
- **Total Kalori Baseline B2:** Tepat $274.89\text{ kcal}$.
- **Rincian Bahan:**
  * Shari: $114.0\text{g} \to 148.20\text{ kcal}$
  * Topping: $68.0\text{g} \to 75.73\text{ kcal}$
  * Nori: $8.0\text{g} \to 23.76\text{ kcal}$
  * Saus/Mayones: $4.0\text{g} \to 27.20\text{ kcal}$

> [!CAUTION]
> **Pernyataan Batasan Metodologi Ilmiah:**  
> Lulusnya pengujian *Golden Plate 0344* membuktikan **konsistensi logika komputasi perangkat lunak (software repeatability)**, BUKAN akurasi prediksi model terhadap berat sushi fisik yang sebenarnya di dunia nyata. Hal ini wajib tercantum pada seluruh laporan dan manifest ekspor.

---

## 5. PROTOKOL PENJAMINAN INTEGRITAS EKSPOR (EXPORT INTEGRITY PROTOCOL)

Pengujian ekspor pada Fase 2 tidak hanya memeriksa tampilan modal di layar, melainkan memvalidasi berkas fisik hasil unduhan secara programatis di lingkungan peramban nyata:

1. **Kelengkapan 4 Artefak Riset:**
   - `sushi_ai_inference_export.json` (Payload JSON berlekuk).
   - `sushi_ai_detections_research.csv` (Tabel deteksi RFC 4180).
   - `sushi_ai_visual_annotated.png` (Citra kanvas beranotasi resolusi asli).
   - `manifest.json` (Manifes kriptografis SHA-256).
2. **Konsistensi Snapshot & Kunci Unik:**
   Seluruh berkas harus memiliki `export_id` yang identik (format `EXP-YYYYMMDDHHMMSS-XXXX`) dan stempel waktu ISO 8601 yang selaras.
3. **Validasi 31 Kolom Kanonis CSV & Proteksi Anti-DDE:**
   - Memastikan berkas CSV memuat tepat 31 header kolom kanonis (termasuk `shari_ref_id`, `topping_ref_id`, `nori_ref_id`, `sauce_ref_id`).
   - Nilai `null` numerik (misal `actual_weight_g`) wajib dirender sebagai string kosong `""`.
   - String yang diawali karakter formula (`=`, `+`, `-`, `@`, `\t`, `\r`) wajib diawali tanda petik tunggal (`'`) untuk mencegah eksploitasi formula injection (*CSV / Excel Formula Injection Protection*).
4. **Verifikasi Hash Kriptografis Berbasis Berkas (File-Based SHA-256 Audit):**
   Test runner akan membaca byte mentah berkas yang berhasil diunduh ke disk, menghitung digest SHA-256 independen via `crypto.createHash('sha256')`, dan mencocokkannya secara ketat dengan nilai hash yang tertulis di dalam `manifest.json`.
5. **Verifikasi Kanvas Anotasi PNG:**
   - Dimensi citra PNG anotasi wajib persis sama dengan dimensi citra input mentah ($640 \times 640$ piksel atau resolusi asli).
   - Koordinat bounding box pada PNG berada pada skala piksel absolut asli.
6. **Pembersihan Data Sensitif Host (*Privacy Sanitization*):**
   Tidak boleh ada path mutlak direktori host lokal (misal `/run/media/salahudin/...` atau `/home/...`) di dalam metadata JSON atau manifest publik.

---

## 6. PROTOKOL PENGUJIAN RESPONSIF & AKSESIBILITAS (A11Y)

Pengujian visual dan aksesibilitas dirancang menggunakan batas toleransi geometris yang terukur (*measurable geometric tolerance*):

### 6.1 Matriks Uji Resolusi Tampilan (Viewports)
| Perangkat Target | Dimensi Viewport | Fokus Pengujian Tata Letak | Batas Toleransi / Kriteria |
|---|:---:|---|---|
| **Mobile** | $375 \times 812\text{ px}$ | Layout 1-kolom bertumpuk (*stacked*), Parameter Drawer mengambang dari bawah (*bottom sheet*), Kanvas responsif proporsional. | Lebar halaman $\le 375\text{px}$ (*zero horizontal scrollbar*), target sentuh tombol $\ge 44 \times 44\text{px}$. |
| **Tablet** | $768 \times 1024\text{ px}$ | Layout grid adaptif, Drawer parameter dapat ditutup-buka tanpa menutupi ringkasan penting. | Kontainer kanvas mempertahankan rasio aspek $1:1$ tanpa distorsi elips. |
| **Desktop Standar** | $1440 \times 900\text{ px}$ | Layout 2-kolom berdampingan (*split view*): Kanvas Visualizer di kiri, Panel Metrik & Rincian di kanan. | Margin layout simetris, kanvas mengisi viewport optimal tanpa clipping. |
| **Desktop Luas (FHD)** | $1920 \times 1080\text{ px}$ | Tampilan dashboard maksimal dengan grafik dekonstruksi dan tabel deteksi terlihat penuh tanpa scroll berlebih. | Resolusi visual tajam (*crisp vector overlay*), teks terbaca nyaman. |

### 6.2 Aksesibilitas & Navigasi Keyboard (WCAG 2.1 AA)
1. **Focus Rings:** Seluruh kontrol interaktif (tombol unggah, slider threshold, tombol ekspor, tombol filter) menampilkan cincin fokus kontras tinggi (`focus-visible:ring-2 focus-visible:ring-emerald-500`).
2. **Navigasi Keyboard Penuh:** Seluruh alur kerja (unggah via tombol, ubah parameter, navigasi baris tabel, buka dialog ekspor, unduh berkas, tutup modal via tombol `Escape`) dapat dioperasikan penuh hanya menggunakan tombol `Tab`, `Enter`, `Space`, dan `Escape`.
3. **Kontras Warna Teks:** Seluruh label teks memiliki rasio kontras warna terhadap latar belakang minimal $4.5:1$ (standar WCAG AA). Label warna kelas bounding box menggunakan palet aman untuk buta warna (*colorblind-safe palette*).

---

## 7. PROTOKOL BENCHMARKING PERFORMA SISTEM (PERFORMANCE BENCHMARKING PROTOCOL)

Pengujian performa dirancang dengan metodologi statistik ilmiah, memisahkan *cold start* dan *warm inference* serta menghindari klaim klaim tanpa pengukuran nyata:

### 7.1 Spesifikasi Lingkungan Pengujian
- **Platform OS:** Linux 6.x x86_64
- **Unit Pemroses Grafis (GPU):** NVIDIA GeForce RTX 3080 Laptop GPU (8192 MiB VRAM, Driver 580.178.04, CUDA 12.x)
- **Unit Pemroses Sentral (CPU):** AMD Ryzen 7 5800H with Radeon Graphics (8 Cores, 16 Threads @ 3.2 GHz)
- **Memori Sistem:** 14 GiB DDR4 RAM + 30 GiB ZRAM/Swap
- **Runtime Stack:** Python 3.14.7, FastAPI 0.115, Ultralytics 8.4.215, PyTorch 2.x, Next.js 16.4.6, Bun 1.4.0
- **Model Target:** YOLOv8n E2 Stage 2 (`best.pt`, 6.51 MB, FP32/FP16)
- **Batch Size:** 1 (Single image per request)
- **Resolusi Masukan:** $640 \times 640 \times 3$ (RGB)

### 7.2 Protokol Pengujian Terukur
1. **Pemisahan Fase Cold-Start vs Warm-Up:**
   - **Cold Start (1 Request):** Diukur saat inisialisasi pertama kali model dimuat dari disk ke memori GPU VRAM.
   - **Warm-Up (5 Requests):** Menjalankan 5 permintaan inferensi awal untuk menstabilkan alokator memori PyTorch dan CUDA context cache (data warm-up dibuang dari metrik statistik akhir).
2. **Pengujian Statistik Repetitif (30 Permintaan Berurutan):**
   - Melakukan $\ge 30$ permintaan POST `/api/v1/inference/analyze` berturut-turut pada piring uji standar `..._0344.jpg` dengan konkurensi $N = 1$.
   - Mencatat durasi setiap tahap:
     * $T_{\text{yolo}}$: Durasi inferensi model murni YOLO (forward pass).
     * $T_{\text{backend}}$: Durasi backend total (dekode OpenCV + inferensi YOLO + kalkulasi B2 + serialisasi Pydantic).
     * $T_{\text{e2e}}$: Durasi jaringan HTTP penuh (pengiriman multipart dari peramban $\to$ pemrosesan backend $\to$ penerimaan JSON di frontend).
3. **Pelaporan Metrik Statistik Deskriptif:**
   Hasil wajib dilaporkan dalam bentuk:
   - Nilai Minimum ($\text{Min}$)
   - Median ($P_{50}$)
   - Persentil 95 ($P_{95}$)
   - Nilai Maksimum ($\text{Max}$)
   - Rerata ($\mu$) dan Deviasi Standar ($\sigma$)

> [!NOTE]
> Pengukuran performa ini berlaku secara spesifik untuk konfigurasi perangkat keras di atas. Laporan penelitian dilarang menggeneralisasi hasil ini sebagai performa universal pada server komputasi awan atau perangkat seluler lain.

---

## 8. AUDIT DATASET UJI & KETERBATASAN (TEST DATASET & LIMITATIONS)

### 8.1 Audit Ketersediaan Fixture Citra Nyata
Berdasarkan audit repositori, dataset uji `extracted/sushi_dua_tahap/private11/test/images/` memuat **137 citra beresolusi $640 \times 640$ yang berasal dari 61 piring sushi unik**. Dari kumpulan tersebut, dipilih 5 kelompok fixture representatif untuk pengujian otomatis:

| Kode Fixture | Berkas Citra Representatif | Karakteristik Visual & Skenario Uji | Jumlah Kelas | Potong Aktif |
|:---:|---|---|:---:|:---:|
| `FIX_GOLDEN_01` | `private__WIN_..._0344_jpg.rf.08ad30a796...` | **Golden Plate:** Kehadiran hidangan berulang (3 kappa maki), topping beragam, dan 1 `gunkan_nori` tersupresi. | 5 Kelas + 1 Nori | 7 Potong |
| `FIX_DIVERSE_02` | `private__WIN_..._0408_jpg.rf....` | **Keanekaragaman Tinggi:** Memuat 7 kelas hidangan berbeda secara simultan dalam satu piring. | 7 Kelas | 7–8 Potong |
| `FIX_REPEAT_03` | `private__WIN_..._0346_jpg.rf....` | **Hidangan Monoton / Berulang:** Memuat dominasi kelas maki atau nigiri sejenis untuk menguji resolusi NMS. | 3–4 Kelas | Multi-Pieces |
| `FIX_EMPTY_04` | *Citra Buatan (Blank Background / Meja Bersih)* | **Zero-Detection Test:** Citra tanpa hidangan sushi untuk memverifikasi penanganan antarmuka kosong (*graceful empty state*). | 0 Kelas | 0 Potong |
| `FIX_CORRUPT_05` | *Berkas Citra Rusak / Truncated Byte Stream* | **Corrupted Stream Test:** Berkas berakhiran `.jpg` dengan struktur biner cacat untuk menguji penanganan error OpenCV backend. | N/A | HTTP 422 |

### 8.2 Dokumentasi Keterbatasan Ilmiah (Scientific Coverage Gaps)
1. **Korelasi Temporal & Perekaman Tunggal:**
   Seluruh citra pada dataset Private11 direkam dalam rentang sesi pemotretan yang terkontrol dengan latar belakang piring dan pencahayaan studio yang relatif homogen. Hal ini menimbulkan potensi *temporal correlation bias*. Model belum diuji terhadap variasi pencahayaan restoran ekstrem atau latar belakang taplak meja berpola ramai.
2. **Batas Resolusi Masukan:**
   Seluruh citra pada test split telah dinormalisasi ke $640 \times 640$ piksel oleh proses ekspor Roboflow. Pengujian terhadap citra resolusi sangat tinggi ($> 4\text{K}$) akan menguji logika letterboxing OpenCV, bukan deteksi langsung pada resolusi native tersebut.
3. **Ketiadaan Ground Truth Fisik Laboratorium:**
   Tidak ada penimbangan destruktif fisik yang dilakukan terhadap piring-piring pada dataset sintetis ini. Semua angka kalori dan berat yang dihasilkan sistem bersifat **estimasi baseline turunan resep kuliner (*RECIPE_DERIVED_PROXY*)**, bukan fakta biometrik empiris.

---

## 9. KRITERIA PENERIMAAN FINAL (ACCEPTANCE CRITERIA PASS / WARNING / FAIL)

Kriteria penerimaan pengujian aplikasi disusun secara berjenjang dan deterministik:

```
====================================================================================================
                        KRITERIA PENERIMAAN SISTEM APLIKASI TAHAP 5H
====================================================================================================
Tingkat Status          Kondisi Sistem                                      Tindakan Mandatori
----------------------------------------------------------------------------------------------------
CRITICAL FAIL           Terjadi kegagalan kritis pada salah satu item:      Sistem DITOLAK (REJECT).
(BLOCKER)               - Crash / 500 Internal Server Error saat inferensi. Wajib dilakukan perbaikan
                        - Salah kalkulasi kalori (Mismatch formula B2).     kode dan pengujian ulang
                        - Terjadi penggandaan kalori (Double Counting).     secara menyeluruh.
                        - Nilai null berubah menjadi nol (0.0).
                        - Mismatch hash SHA-256 pada manifest ekspor.
                        - Berkas ekspor CSV/JSON/PNG korup / gagal unduh.
                        - Bounding box tergeser secara signifikan (> 5%).
                        - Muncul penamaan model non-kanonis (YOLOv11x).
----------------------------------------------------------------------------------------------------
WARNING                 Terjadi anomali non-kritis yang tidak merusak data: Sistem BERSYARAT (PASS
(NON-BLOCKER)           - Latensi inferensi E2E melampaui $1000\text{ms}$.  DENGAN CATATAN).
                        - Font atau padding minor bergeser pada mobile 375px.Dicatat dalam dokumen erratum
                        - Peringatan Starlette deprecation pada log backend. tanpa menahan demonstrasi.
----------------------------------------------------------------------------------------------------
FULL PASS               Seluruh 20 skenario E2E lulus 100%, integritas data Sistem DITERIMA (APPROVED).
(READY)                 terverifikasi eksak, benchmark performa tercatat,   Aplikasi dinyatakan siap
                        dan seluruh unit/contract test hijau 100%.          untuk demonstrasi JOUTICA.
====================================================================================================
```

---

## 10. ANALISIS DEPENDENSI & RENCANA MINIMAL PERUBAHAN KODE TEST (FASE 2)

### 10.1 Analisis Dependensi Pengujian E2E
Untuk mengeksekusi pengujian otomatis berbasis peramban pada Fase 2 secara mandiri (*headless automated regression*), sistem memerlukan dependensi pengujian berikut di lingkungan frontend (`apps/web`):

1. **Paket yang Diusulkan untuk Diinstal pada Fase 2:**
   - `@playwright/test`: Runner pengujian E2E berstandar industri.
   - Pemasangan binary browser headless Chromium via Playwright (`bunx playwright install chromium`).
2. **Estimasi Penambahan Ukuran Disk:** $\approx 150 - 280\text{ MB}$ (hanya pada direktori cache peramban).
3. **Pemberitahuan Mandatori:** Sesuai batasan Fase 1, instalasi paket di atas **BELUM DILAKUKAN** dan baru akan dieksekusi setelah mendapatkan persetujuan eksplisit dari sensei.

### 10.2 Rencana Berkas Pengujian Baru (Test Code Additions Only)
Perubahan pada Fase 2 **TIDAK AKAN** menyentuh kode produksi aplikasi. Seluruh penambahan kode murni berfokus pada suite pengujian:
1. `apps/web/playwright.config.ts` (Konfigurasi viewport, baseURL `http://localhost:3000`, direktori artefak unduhan).
2. `apps/web/tests/e2e/studio-flow.spec.ts` (Implementasi 20 skenario E2E, interaksi dropzone, penyesuaian parameter, dan validasi visual kanvas).
3. `apps/web/tests/e2e/export-download.spec.ts` (Validasi unduhan fisik berkas, parsing biner, dan verifikasi checksum SHA-256).
4. `apps/web/tests/e2e/responsive-a11y.spec.ts` (Pengujian multi-viewport 375px, 768px, 1440px dan navigasi keyboard).
5. `scripts/benchmark_performance.py` (Skrip Python untuk menjalankan 30 permintaan HTTP repetitif terukur, mencatat $T_{\text{yolo}}$, $T_{\text{backend}}$, $T_{\text{e2e}}$, serta kalkulasi statistik deskriptif).

---

## 11. URUTAN PELAKSANAAN FASE 2 & ESTIMASI SUMBER DAYA

Setelah rencana pengujian Fase 1 disetujui, Fase 2 akan dieksekusi dengan urutan kerja sistematis:

```mermaid
flowchart TD
    GATE["Approval Gate Tahap 5H Fase 1"] --> STEP1["Langkah 1: Setup Playwright Runner & Browsers di apps/web"]
    STEP1 --> STEP2["Langkah 2: Implementasi Test Scripts E2E (studio-flow, export, responsive)"]
    STEP2 --> STEP3["Langkah 3: Eksekusi Otomasi E2E Headless & Verifikasi 20 Skenario"]
    STEP3 --> STEP4["Langkah 4: Eksekusi Benchmark Performa Terukur (30 Repetisi di GPU)"]
    STEP4 --> STEP5["Langkah 5: Audit Hasil Unduhan Ekspor & Verifikasi Checksum SHA-256"]
    STEP5 --> STEP6["Langkah 6: Penyusunan Dokumen Laporan Akhir (14_laporan_final_testing_tahap5h.md)"]
    STEP6 --> DONE["SISTEM SIAP DEMONSTRASI & PUBLIKASI JOUTICA"]
```

### 11.1 Estimasi Kebutuhan Sumber Daya Komputasi
- **Waktu Eksekusi Uji E2E Otomatis:** $\approx 45 - 90\text{ detik}$.
- **Waktu Eksekusi Benchmark Performa (30 Siklus):** $\approx 15 - 30\text{ detik}$.
- **Beban Memori GPU (VRAM):** $\approx 1.8 - 2.2\text{ GB}$ (Aman di bawah kapasitas 8 GB RTX 3080).
- **Beban Memori Host (RAM):** $\approx 2.5 - 3.5\text{ GB}$ saat peramban headless Chromium berjalan simultan dengan server FastAPI dan Next.js.
- **Risiko Kegagalan / Destruktif:** **0% (Zero Destructive Risk)** — seluruh pengujian beroperasi secara *read-only* terhadap endpoint dan model inference.

---

## 12. KESIMPULAN FASE 1 & STOP MANDATORI

Fase 1 perencanaan dan audit kesiapan pengujian Tahap 5H telah diselesaikan secara tuntas dan terdokumentasi lengkap.

> **Status Saat Ini:** **FASE 1 SELESAI (APPROVED-READY).**  
> **Mandatori Tahap 5H:** **AGENT STOPPING POINT.**  
> Seluruh pekerjaan Fase 1 selesai. Rinna-chan menghentikan tindakan dan menunggu persetujuan (*explicit approval*) dari sensei sebelum melanjutkan ke instalasi dependensi pengujian dan eksekusi Tahap 5H Fase 2.

