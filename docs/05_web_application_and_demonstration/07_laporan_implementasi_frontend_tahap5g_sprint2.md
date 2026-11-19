# LAPORAN IMPLEMENTASI FRONTEND TAHAP 5G SPRINT 2
## Sushi AI Visualizer Studio (Next.js 16 + TypeScript + Tailwind CSS)

**Tanggal:** 19 November 2026  
**Status Eksekusi:** PASS (100% Selesai & Teruji End-to-End)  
**Tujuan Penelitian:** "Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression" (Target: Jurnal JOUTICA)  
**Workspace:** `/run/media/salahudin/New Volume1/github/analisi_for_research_2/`

---

## 1. Ringkasan Eksekusi Sprint 2

Sprint 2 Tahap 5G berhasil membangun dan mengintegrasikan antarmuka visualisasi ilmiah **Sushi AI Visualizer Studio** secara *end-to-end* dengan backend FastAPI (`apps/api/`) dan model YOLOv8n E2 Stage 2 (`runs/sushi/E2_stage2_private11/weights/best.pt`).

Sistem frontend berhasil:
1. Menghubungkan antarmuka web modern berbasis **Next.js 16.4.6** dan **React 19.3.1** yang dijalankan di atas runtime **Bun 1.4.0**.
2. Mengimplementasikan **Image Analysis Studio** lengkap dengan fitur *drag-and-drop*, validasi format (JPG/PNG/WebP, maks. 15 MB), slider parameter inferensi (`conf_thresh`, `iou_thresh`, `containment_thresh`), dan pilihan baseline (`B0`, `B1`, `B2`).
3. Membangun **YOLO Bounding Box Visualizer** yang secara matematis memetakan koordinat asli ($x_1, y_1, x_2, y_2$) ke kanvas layar menggunakan geometri `object-fit: contain` dengan *aspect ratio preserving scale* ($S = \min(W_c/W_o, H_c/H_o)$) dan *centering offsets* ($O_x, O_y$).
4. Menyediakan **Plate Summary Card**, **Baseline Comparison Card (B0/B1/B2)**, dan **Plate Breakdown Table** dengan sinkronisasi interaktif hover/click bounding box.
5. Mematuhi secara ketat **Three-Dimensional Status Tracking**:
   - `actual_weight_g = null` ditampilkan secara jujur sebagai `null (Belum Diukur)`.
   - `estimated_kcal = null` ditampilkan sebagai referensi tidak tersedia (pada B0 jika cakupan belum lengkap).
   - Banner metodologi ilmiah permanen bertuliskan status `RECIPE_DERIVED_PROXY` dipasang di bagian atas antarmuka.
   - Komponen `gunkan_nori` yang disupresi ditampilkan dengan garis putus-putus (*dashed line*) sebagai informasi diagnostik tanpa menggandakan kalori piring.
6. Menjalankan pengujian otomatis: **9 unit test Vitest lulus (100%)**, **TypeScript typecheck 0 error**, **ESLint 0 warning**, **Next.js production build berhasil (0 error)**, dan **57 backend unit test tetap 100% green**.
7. Menjalankan pengujian integrasi browser nyata (Playwright headless) terhadap server FastAPI yang berjalan dengan CUDA:0, membuktikan deteksi 7 potong sushi, berat referensi 194.0g, dan energi 274.89 kcal pada sampel uji `private__WIN_20260701_13_58_36_Pro_0344_jpg`.

---

## 2. Versi Dependensi Aktual & Manajemen Paket

Sesuai preferensi arahan dan izin eksplisit Sprint 2, dependensi dipasang menggunakan **Bun 1.4.0** di lingkungan terisolasi `apps/web/`:

| Paket | Versi Terpasang | Peran / Keterangan |
|---|---|---|
| **next** | `16.4.6` (latest stable) | Framework App Router, Turbopack, React Server Components |
| **react** | `19.3.1` (latest stable) | UI Library utama |
| **react-dom** | `19.3.1` | React DOM renderer |
| **typescript** | `5.9.3` | Type system ketat (`strict: true`) |
| **tailwindcss** | `3.4.19` (v3-LTS) | Utility styling dengan tema *Deep Slate* |
| **postcss** | `8.5.33` | PostCSS processor |
| **autoprefixer** | `10.6.2` | CSS vendor prefixer |
| **lucide-react** | `0.468.0` | Ikonografi minimalis ilmiah |
| **clsx** | `2.1.1` | Conditional className builder |
| **tailwind-merge**| `2.6.2` | Utility merge Tailwind classes |
| **vitest** | `2.1.9` | Unit & component test runner modern |
| **eslint** | `9.39.5` | Static analysis Linter |

Seluruh hash dan resolusi dependensi terkunci secara aman di `apps/web/bun.lock`.

---

## 3. Arsitektur dan Struktur File Frontend (`apps/web/`)

Struktur direktori dibangun dengan pemisahan tanggung jawab (*Separation of Concerns*) dan *Clean Code*:

```
apps/web/
├── bun.lock
├── eslint.config.mjs
├── next.config.mjs
├── package.json
├── postcss.config.mjs
├── tailwind.config.ts
├── tsconfig.json
├── vitest.config.ts
├── tests/
│   ├── api-client.test.ts          # 4 tests: validasi input, 15MB limit, offline error classification
│   └── coordinate-math.test.ts     # 5 tests: contain geometry, landscape/portrait scale, bounding box offset
└── src/
    ├── app/
    │   ├── globals.css             # Tema Deep Slate & kustomisasi scrollbar
    │   ├── layout.tsx              # Root Layout ilmiah, metadata JOUTICA
    │   └── page.tsx                # Studio Page utama (Visualizer, Controls, Summary)
    ├── components/
    │   ├── controls/
    │   │   ├── ImageDropzone.tsx           # Drag & drop upload, validasi berkas
    │   │   └── ParameterControlDrawer.tsx  # Slider conf_thresh, iou_thresh, containment_thresh, B0/B1/B2
    │   ├── plate/
    │   │   ├── BaselineComparisonCard.tsx  # Perbandingan B0 vs B1 vs B2
    │   │   ├── PlateBreakdownTable.tsx     # Tabel komposisi resep & deteksi interaktif
    │   │   └── PlateSummaryCard.tsx        # Ringkasan potong, berat referensi, energi
    │   ├── scientific/
    │   │   ├── MacroNutrientBar.tsx        # Visualisasi makronutrisi (protein, lemak, karbo)
    │   │   ├── ProvenanceBadge.tsx         # Badge status validasi empiris
    │   │   └── ScientificBanner.tsx        # Disclaimer permanen status RECIPE_DERIVED_PROXY
    │   ├── ui/
    │   │   ├── Badge.tsx                   # Reusable status badge
    │   │   ├── Button.tsx                  # Reusable button dengan loading state
    │   │   └── Card.tsx                    # Reusable card container
    │   └── visualizer/
    │       └── SushiCanvasVisualizer.tsx   # Kanvas interaktif responsif bounding box YOLO
    ├── hooks/
    │   └── useSushiInference.ts            # State management inferensi (AbortController, file lifecycle)
    ├── lib/
    │   ├── api-client.ts                   # Centralized HTTP client FastAPI
    │   └── coordinate-math.ts              # Transformasi matematis bounding box object-fit: contain
    └── types/
        └── api.ts                          # Kontrak data TypeScript strictly mirroring FastAPI OpenAPI
```

---

## 4. Transformasi Matematis Bounding Box Visualizer

Untuk mencegah pergeseran kotak (*bounding box drifting*) saat gambar ditampilkan secara responsif dengan `object-fit: contain`, modul `apps/web/src/lib/coordinate-math.ts` mengimplementasikan formula transformasi koordinat berikut:

### 4.1. Faktor Skala ($S$)
$$S = \min\left(\frac{W_{\text{container}}}{W_{\text{asli}}}, \frac{H_{\text{container}}}{H_{\text{asli}}}\right)$$

### 4.2. Dimensi Gambar Ter-render ($W_r, H_r$)
$$W_r = W_{\text{asli}} \times S, \quad H_r = H_{\text{asli}} \times S$$

### 4.3. Centering Offsets ($O_x, O_y$)
$$O_x = \frac{W_{\text{container}} - W_r}{2}, \quad O_y = \frac{H_{\text{container}} - H_r}{2}$$

### 4.4. Pemetaan Koordinat Layar ($x_{\text{layar}}, y_{\text{layar}}, w_{\text{layar}}, h_{\text{layar}}$)
$$x_{\text{layar}} = O_x + x_1 \times S$$
$$y_{\text{layar}} = O_y + y_1 \times S$$
$$w_{\text{layar}} = (x_2 - x_1) \times S$$
$$h_{\text{layar}} = (y_2 - y_1) \times S$$

Formula ini menjamin koordinat bounding box presisi 100% pada berbagai resolusi layar, orientasi *portrait* maupun *landscape*, dan saat jendela peramban di-*resize*.

---

## 5. Bukti Pengujian & Validasi

### 5.1. Pengujian Unit Frontend (`bun test` / Vitest)
```
 ✓ tests/api-client.test.ts (4 tests passed)
   - should reject unsupported file extensions with 400 Bad Request
   - should reject files exceeding 15MB with 413 Payload Too Large
   - should classify fetch network failure as network error
   - should parse HTTP error response properly from backend

 ✓ tests/coordinate-math.test.ts (5 tests passed)
   - should calculate correct scale and centering offsets for landscape image in square container
   - should calculate correct scale and centering offsets for portrait image in landscape container
   - should transform bounding box coordinates accurately onto screen
   - should handle zero dimensions gracefully without crashing
   - should assign distinct color styling for all 11 Private11 classes

Test Files  2 passed (2)
Tests       9 passed (9)
Duration    979ms
```

### 5.2. Typecheck & Linting
- `bun run typecheck` (`tsc --noEmit`): **0 errors**.
- `bun run lint` (`eslint src/`): **0 errors, 0 warnings**.

### 5.3. Production Build Next.js
- `bun run build` (`next build`): **Compiled successfully in 803ms (Turbopack)**.
- Static generation: 3 halaman berhasil dioptimasi.

### 5.4. Backend Regresi Test
- `./Env/bin/python -m unittest discover tests -v`: **57 tests passed dalam 4.699s (100% OK)**.

### 5.5. Pengujian Integrasi End-to-End Nyata (Live Backend + Live Frontend)
- Server backend dijalankan pada `http://127.0.0.1:8000` (FastAPI Lifespan singleton CUDA:0).
- Server frontend dijalankan pada `http://127.0.0.1:3000` (Next.js 16).
- Pengujian menggunakan sampel nyata:
  `extracted/sushi_dua_tahap/private11/test/images/private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg`
- Hasil Eksekusi Nyata:
  - Total Deteksi Objek: **8 objek** (7 hidangan aktif + 1 komponen `gunkan_nori` terserap).
  - Jumlah Potong Aktif: **7 pcs**.
  - Total Berat Referensi: **194.00 gram**.
  - Total Bobot Fisik Aktual: **null (Belum Diukur)**.
  - Total Energi Estimasi (B2): **274.89 kcal**.
  - Waktu Inferensi: **3151.36 ms** (Inference awal GPU initialization).
  - Status B0: `INCOMPLETE_PLATE_COVERAGE` (Cakupan 5/7, energi `null`).
  - Status B1: `DERIVED_FROM_B2` (274.89 kcal).
  - Status B2: `RECIPE_DERIVED_PROXY` (274.89 kcal).

### 5.6. Tangkapan Layar (Screenshots)
Tangkapan layar pengujian browser nyata disimpan di:
1. `docs/05_web_application_and_demonstration/screenshot_studio_initial.png`: Tampilan awal studio saat backend terhubung (Online).
2. `docs/05_web_application_and_demonstration/screenshot_studio_analyzed_success.png`: Tampilan kanvas setelah inferensi berhasil dengan bounding box aktif, status `RECIPE_DERIVED_PROXY`, rincian komponen resep, dan perbandingan baseline B0/B1/B2.
3. `docs/05_web_application_and_demonstration/screenshot_studio_item_selected.png`: Tampilan saat objek `#1 aburi_salmon_nigiri` dipilih secara interaktif.
4. `docs/05_web_application_and_demonstration/screenshot_studio_reset.png`: Tampilan setelah tombol *Reset Semua* dieksekusi.

---

## 6. Cara Menjalankan Sistem Secara End-to-End

### Langkah 1: Jalankan Backend FastAPI
```bash
# Dari root proyek
./Env/bin/python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8000
```
Verifikasi status: `curl http://127.0.0.1:8000/api/v1/health`

### Langkah 2: Jalankan Frontend Next.js
```bash
# Masuk ke direktori web
cd apps/web

# Mode Pengembangan
bun run dev

# ATAU Mode Produksi
bun run build
bun run start
```
Buka peramban pada: `http://localhost:3000`

---

## 7. Temuan & Batasan Metodologis

1. **Komponen Terserap (Subsumed Nori):** Komponen `gunkan_nori` berhasil disupresi secara semantik dan visual (`excluded_from_total = true`, energi `0.0 kcal`), namun data bounding box tetap dipertahankan pada kanvas dengan garis putus-putus (*dashed border*) untuk keperluan audit visual peneliti.
2. **Ketiadaan Ground Truth Fisik:** Nilai `actual_weight_g` dipertahankan sebagai `null` di seluruh lapisan antarmuka. Tidak ada fabrikasi atau aproksimasi semu yang ditampilkan ke pengguna.
3. **Ketergantungan CORS:** Frontend dikonfigurasi untuk berkomunikasi secara aman dengan origin `http://localhost:3000` dan `http://127.0.0.1:3000`.

---

## 8. Kriteria Evaluasi Sprint 2

| Kriteria | Target | Hasil Aktual | Status |
|---|---|---|---|
| Inisialisasi `apps/web/` | Next.js 16 + Bun + TS | Next.js 16.4.6 + Bun 1.4.0 + TS 5.9.3 | **PASS** |
| Integrasi FastAPI | Non-mock POST `/analyze` | Terhubung langsung ke port 8000 | **PASS** |
| Bounding Box Precision | `object-fit: contain` scale | Teruji dengan 5 unit test matematika | **PASS** |
| Scientific Guardrails | `actual_weight_g = null` | Ditampilkan `null` (tanpa pemalsuan) | **PASS** |
| Unit & Integration Tests | 100% Green | 9/9 Frontend + 57/57 Backend Green | **PASS** |
| Clean Root Workspace | Tidak ada file liar | Root bersih, dokumen di `docs/05_...` | **PASS** |

---

## 9. Rekomendasi untuk Sprint 3

Setelah disetujui, Sprint 3 dapat difokuskan pada:
1. **Fitur Ekspor Ilmiah:** Ekspor hasil analisis piring dalam format JSON resmi, CSV agregat, dan gambar anotasi resolusi penuh (annotated plate image export) untuk keperluan lampiran artikel ilmiah.
2. **Modul Perbandingan Multi-Gambar (Multi-Plate Comparison):** Kemampuan membandingkan dua piring sushi secara berdampingan (*side-by-side comparison*).
3. **Advanced Diagnostics Inspector:** Inspektur matriks IoU dan visualisasi grafik sensitivitas berat $\pm 10\%$ langsung di antarmuka web.
4. **Persiapan Pengujian Tahap 5H:** Validasi fungsional menyeluruh sebelum finalisasi naskah jurnal JOUTICA.

---
*Laporan ini disusun oleh Rinna-chan (Senior Fullstack & Scientific Software Researcher) untuk Tahap 5G Sprint 2.*

