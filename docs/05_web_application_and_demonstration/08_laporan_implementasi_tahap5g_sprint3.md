# LAPORAN IMPLEMENTASI TAHAP 5G SPRINT 3
## Calorie Dashboard, Scientific Diagnostics, & Bidirectional Visualizer Studio

**Tanggal:** 19 November 2026  
**Status Evaluasi:** PASS (100% Selesai & Tervalidasi Nyata)  
**Tujuan Penelitian:** "Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression" (Target: Jurnal JOUTICA)  
**Workspace:** `/run/media/salahudin/New Volume1/github/analisi_for_research_2/`

---

## 1. Ringkasan Eksekusi Sprint 3

Sprint 3 Tahap 5G berhasil menyempurnakan aplikasi **Sushi AI Visualizer Studio** menjadi platform evaluasi dan demonstrasi penelitian komprehensif yang transparan secara ilmiah, responsif di berbagai perangkat, serta bebas dari rekayasa/asumsi liar.

Hasil implementasi utama mencakup:
1. **Scientific Diagnostics Panel (`ScientificDiagnosticsPanel.tsx`)**:
   - Memaparkan metadata inferensi lengkap secara transparan: arsitektur model (`YOLOv8n`), checkpoint identifier terproteksi (`E2_stage2_private11/best.pt`), status kesiapan engine (`READY`), perangkat komputasi (`CUDA:0`), ambang batas runtime (`conf: 0.25`, `iou: 0.45`, `containment: 0.40`), hitungan deteksi (*Raw*: 8 vs *Active Pieces*: 7 vs *Suppressed*: 1), dan status provenans gizi/bobot (`USDA FDC / MEXT Japan` & `UNVERIFIED_PORTION_ASSUMPTION`).
   - Melindungi keamanan sistem dengan **tidak mengekspos absolute filesystem path** lokal host ke peramban pengguna.
2. **Energy Distribution Bar (`EnergyDistributionBar.tsx`)**:
   - Memetakan proporsi persentase kontribusi energi per kelas sushi secara deterministik murni dari nilai kalori respons backend (tanpa formula nutrisi baru).
   - Memisahkan dan mengelompokkan sushi sejenis (multi-piece aggregation) serta mengecualikan komponen terserap (`excluded_from_total = true`).
   - Memiliki proteksi *zero division guard* pada kondisi piring kosong atau kalori bernilai null.
3. **Ringkasan Dekonstruksi Bahan Formula B2 (`IngredientDeconstructionSummary.tsx`)**:
   - Mengagregasikan total berat referensi dan kontribusi energi per kategori bahan: *Shari* (Nasi Sushi), *Topping* (Ikan/Lauk), *Nori* (Rumput Laut), dan *Saus/Mayones*.
   - Mencegah fenomena *double-counting* komponen `gunkan_nori` terserap.
4. **Bidirectional Interactive Visualizer (`SushiCanvasVisualizer.tsx` & `PlateBreakdownTable.tsx`)**:
   - Sinkronisasi dua arah: hover kotak kanvas menyorot baris tabel, dan hover baris tabel menyorot kotak kanvas.
   - Pilihan stabil berbasis ID deteksi kanonikal (`detection_id`), bukan indeks array yang rapuh terhadap filtering.
   - Filter dropdown kelas sushi yang memungkinkan inspeksi per jenis tanpa mengubah total kalori piring.
5. **Semantik Ketat `gunkan_nori` (Section F Compliance)**:
   - Komponen terserap secara konsisten menampilkan teks ilmiah: *"Komponen ini dikecualikan dari perhitungan total. Nilai kalori individual tidak ditentukan."*
   - Nilai energi individual tidak ditampilkan sebagai `0 kcal`, melainkan `null (Dikecualikan)`.
6. **Pengukuran Performa Transparan (Section G Compliance)**:
   - Menghitung durasi permintaan HTTP klien dengan `performance.now()`.
   - Menampilkan waktu inferensi GPU warm run murni (~244–265 ms) dari metadata backend.
   - Melabeli selisih waktu secara jujur sebagai `non_inference_request_time_approx_ms` (~20–25 ms) yang mencakup decoding gambar, post-processing B0/B1/B2, dan transfer soket HTTP.

---

## 2. File Dibuat & Dimodifikasi

```
apps/web/src/
├── app/
│   └── page.tsx                                  # Integrasi Diagnostics Panel & Dashboard komponen
├── components/
│   ├── plate/
│   │   ├── EnergyDistributionBar.tsx             # [BARU] Visualisasi distribusi energi per kelas
│   │   ├── IngredientDeconstructionSummary.tsx   # [BARU] Agregasi dekonstruksi shari/topping/nori/saus
│   │   └── PlateBreakdownTable.tsx               # [UPDATE] Bidirectional hover/click & filter kelas
│   ├── scientific/
│   │   └── ScientificDiagnosticsPanel.tsx        # [BARU] Panel inspeksi metadata model & timing
│   └── visualizer/
│       └── SushiCanvasVisualizer.tsx             # [UPDATE] Filter kelas, aria labels, bidirectional sync
├── hooks/
│   └── useSushiInference.ts                      # [UPDATE] State hover, class filter, timing tracking
├── lib/
│   └── api-client.ts                             # [UPDATE] Pengukuran http_duration_ms via performance.now()
└── types/
    └── api.ts                                    # [UPDATE] Tipe ClientPerformanceMetrics
apps/web/tests/
└── dashboard-metrics.test.ts                     # [BARU] 6 unit tests Vitest untuk metrik Sprint 3
```

---

## 3. Hasil Pengujian & Bukti Eksekusi

### 3.1. Pengujian Otomatis Unit Frontend (Vitest)
Perintah: `cd apps/web && bun test`
```
✓ tests/api-client.test.ts (4 tests passed)
✓ tests/coordinate-math.test.ts (5 tests passed)
✓ tests/dashboard-metrics.test.ts (6 tests passed)
  - should aggregate energy contributions by class without double-counting excluded items [PASS]
  - should deconstruct ingredient totals across active plate items correctly [PASS]
  - should strictly respect gunkan_nori suppression semantics [PASS]
  - should handle zero-detection state without crashing or division by zero [PASS]
  - should filter detections by class using stable detection_id [PASS]
  - should correctly calculate non_inference_request_time_approx_ms [PASS]

Test Files  3 passed (3)
Tests       15 passed (15)
Duration    29.00ms (100% PASS)
```

### 3.2. Static Analysis & Build Verification
- `bun run typecheck` (`tsc --noEmit`): **0 errors (Strict Mode)**.
- `bun run lint` (`eslint src/`): **0 errors, 0 warnings**.
- `bun run build` (`next build` Turbopack): **Compiled successfully in 1731ms**.

### 3.3. Backend Regresi Test
- `./Env/bin/python -m unittest discover tests -v`: **57/57 tests passed dalam 5.004s (100% OK)**.

### 3.4. Pengujian Browser End-to-End Multi-Viewport (Playwright Headless)
Pengujian dijalankan langsung terhadap FastAPI server (`CUDA:0`) dan Next.js production server:

| Viewport | Resolusi | Evaluasi Visual & Fungsional | Status |
|---|---|---|:---:|
| **Desktop** | 1440 × 900 px | Layout 2-kolom seimbang, diagnostics panel terbuka, kanvas dan tabel tersinkronisasi presisi. | **PASS** |
| **Tablet** | 768 × 1024 px | Kolom bertumpuk secara vertikal (*single column stack*), bounding box menyesuaikan skala tanpa distorsi. | **PASS** |
| **Mobile** | 375 × 812 px | Navigasi vertikal tanpa horizontal overflow, dropzone responsif, teks terbaca jelas, kanvas proporsional. | **PASS** |

### 3.5. Bukti Tangkapan Layar Browser Aktual
Tangkapan layar pengujian tersimpan di direktori artefak dokumentasi:
1. `docs/05_web_application_and_demonstration/screenshot_sprint3_desktop_1440.png`: Tampilan utuh Desktop 1440px lengkap dengan Scientific Diagnostics Panel, Energy Distribution Bar, dan Agregasi Bahan B2.
2. `docs/05_web_application_and_demonstration/screenshot_sprint3_class_filtered.png`: Tampilan saat memfilter kelas `kappa_maki` (menyorot 3 potong aktif dari 8 objek).
3. `docs/05_web_application_and_demonstration/screenshot_sprint3_tablet_768.png`: Tampilan responsif pada resolusi Tablet 768px.
4. `docs/05_web_application_and_demonstration/screenshot_sprint3_mobile_375.png`: Tampilan responsif pada resolusi Mobile 375px.

---

## 4. Analisis Performa & Timing Inferensi

Berdasarkan pengujian inferensi pada sampel nyata:
- **GPU Inference Time (`inference_time_ms`)**: 244.6 ms (Warm GPU CUDA:0).
- **Client Total HTTP Duration (`http_duration_ms`)**: 268.3 ms.
- **Non-Inference Request Overhead (`non_inference_request_time_approx_ms`)**: 23.7 ms.
- *Keterangan Ilmiah:* Selisih 23.7 ms mencakup proses pembacaan file buffer, dekoding OpenCV `imdecode`, pasca-pemrosesan B0/B1/B2 di memori, serialisasi respons JSON Pydantic, dan transfer soket TCP HTTP lokal.

---

## 5. Masalah yang Ditemukan dan Solusi Teknis

1. **Pencegahan Paparan Jalur Berkas Host:**
   - *Temuan:* Metadata backend menyertakan `model_checkpoint: runs/sushi/E2_stage2_private11/weights/best.pt`.
   - *Solusi:* Frontend mengekstrak hanya dua segmen akhir aman (`E2_stage2_private11/best.pt`) guna mencegah kebocoran struktur direktori host.
2. **Pencegahan Pembagian dengan Nol pada Distribusi Energi:**
   - *Temuan:* Ketika gambar tidak memiliki deteksi atau total energi bernilai null, formula persentase dapat menghasilkan `NaN` atau `Infinity`.
   - *Solusi:* Ditambahkan *guard clause* `totalKcal > 0 ? (val / totalKcal) * 100 : 0` serta fallback pesan kosong yang informatif.
3. **Stabilitas Identitas Baris terhadap Filter:**
   - *Temuan:* Penggunaan indeks array dapat merusak penandaan seleksi saat filter kelas aktif.
   - *Solusi:* Seleksi dan penyorotan hover diikat secara ketat pada `detection_id` kanonikal yang persisten.

---

## 6. Kriteria Evaluasi Sprint 3

| Kriteria | Target | Hasil Aktual | Status |
|---|---|---|:---:|
| Scientific Diagnostics Panel | Terstruktur & aman | Arsitektur, timing, status, ambang batas | **PASS** |
| Energy Distribution Bar | Proporsi per kelas | Dihitung dari respons backend (0-div guard) | **PASS** |
| Ingredient Deconstruction | Agregasi Shari/Topping/Nori/Saus | Dihitung eksklusif dari hidangan aktif B2 | **PASS** |
| Bidirectional Interaction | Hover/click kanvas $\leftrightarrow$ tabel | Tersinkronisasi dua arah via `detection_id` | **PASS** |
| Semantik `gunkan_nori` | Tidak bernilai 0 kcal | Ditampilkan `null (Dikecualikan)` | **PASS** |
| Multi-Viewport Check | 375px, 768px, 1440px | Teruji via Playwright, zero overflow | **PASS** |
| Test Suite Regression | 100% Green | 15/15 Vitest + 57/57 Backend Green | **PASS** |

---

## 7. Rekomendasi untuk Sprint 4

Fitur yang tetap ditunda sesuai batasan dan direkomendasikan untuk Sprint 4:
1. **Modul Ekspor Komprehensif (Research Export):**
   - Ekspor ringkasan piring dan tabel dekonstruksi ke format CSV terstandarisasi untuk lampiran paper JOUTICA.
   - Ekspor berkas JSON lengkap mencakup bounding box dan metadata diagnostik.
   - Ekspor gambar piring teranotasi (*annotated plate canvas export*) beresolusi tinggi.
2. **Session History Inspector:**
   - Riwayat inferensi berbasis memori per sesi (tanpa database berat) untuk membandingkan beberapa foto piring secara berurutan.
3. **Persiapan Tahap 5H:**
   - Otomasi pengujian fungsional terintegrasi sebelum penyusunan bab hasil pada draf artikel ilmiah.

---
*Laporan ini disusun secara profesional oleh Rinna-chan (Senior Fullstack & Scientific Software Researcher) untuk Tahap 5G Sprint 3.*

