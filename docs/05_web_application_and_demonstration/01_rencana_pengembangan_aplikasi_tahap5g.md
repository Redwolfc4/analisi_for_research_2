# 📱 RENCANA PENGEMBANGAN APLIKASI WEB SUSHI AI — TAHAP 5G (FASE 1)

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Tahap:** 5G Fase 1 — Perencanaan Arsitektur, Desain UI/UX, & Protokol Aplikasi Demonstrasi Ilmiah  
**Status Dokumen:** RESEARCH DESIGN & ARCHITECTURE COMPLETE (AWAITING SENSEI'S APPROVAL)  
**Tanggal:** 19 November 2026  
**Penulis:** Senior Fullstack Engineer, ML Engineer, UI/UX Designer, & Scientific Researcher (Rinna-chan)  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  
**Workspace:** `/run/media/salahudin/New Volume1/github/analisi_for_research_2/`

---

## 1. Audit Kesiapan Repositori & Baseline Penelitian

Sebelum merancang aplikasi web, dilakukan audit komprehensif terhadap repositori:

### 1.1 Status Git & Integritas File
- **Git Branch:** `main` (bersih, up-to-date dengan remote).
- **Hasil Tahap 5F Terverifikasi Utuh:**
  - `data/sensitivity_analysis_results.json` (178 KB, 4 modul eksperimen).
  - `data/sensitivity_analysis_results.csv` (59 KB, 300 baris rekaman perturbasi).
  - Salinan arsip: `runs/sensitivity_5f/sensitivity_analysis_results.json` & `.csv`.
  - Dokumen 5F lengkap: `23_rencana_analisis_sensitivitas_tahap5f.md`, `24_audit_ketidakpastian_baseline_kalori.md`, `25_gap_validasi_regresi_porsi.md`, dan `26_laporan_analisis_sensitivitas_tahap5f.md`.
- **Checkpoint Model & Skema Nutrisi:**
  - YOLOv8n E2 Stage 2 SOTA: `runs/sushi/E2_stage2_private11/weights/best.pt` (mAP50: 96.28%, mAP50-95: 74.03%).
  - Basis Data Nutrisi Master: `data/schemas/usda_verified_nutrition_reference.csv` (11 kelas kanonis Private11).
- **Engine Estimasi Kalori:**
  - `sushi_ai/portion/calorie.py` (`BaselineCalorieEstimator` mendukung metode B0, B1, B2).
  - Skrip inferensi CLI: `scripts/evaluation/estimate_calories_baseline.py` dan `run_sensitivity_analysis.py`.
- **Status Unit Test:**
  - 49/49 unit tests repositori lulus 100% (0.465 detik).
- **Audit Web App Sebelumnya:**
  - Tidak ditemukan aplikasi frontend maupun backend web sebelumnya dalam repositori. Repositori saat ini murni berupa library Python ML (`sushi_ai`), skrip CLI, dataset, dan dokumentasi.
  - Runtime yang terpasang di sistem: Bun v1.4.0, Node.js v24.19.0, Python 3.14.7 (Virtual Environment `./Env`).

---

## 2. Visi & Tujuan Sistem Aplikasi Sushi AI

Aplikasi Sushi AI dibangun bukan sekadar sebagai aplikasi konsumen generik, melainkan sebagai **Instrumen Demonstrasi & Evaluasi Ilmiah (Scientific Research Application)** yang mendukung publikasi jurnal JOUTICA:

1. **Prototipe Sistem Penelitian End-to-End:** Mengintegrasikan pipa deteksi visi komputer dengan inferensi nutrisi komposit secara interaktif.
2. **Media Demonstrasi Model YOLO SOTA:** Memvisualisasikan bounding box objek, skor confidence, dan dekomposisi semantik secara langsung pada citra sushi beresolusi tinggi.
3. **Sarana Uji Integrasi Baseline Kalori:** Menunjukkan perbedaan komputasi B0 (direct piece lookup), B1 (composite density), dan B2 (dekonstruksi bahan) pada satu piring.
4. **Instrumen Evaluasi Fungsional & Diagnostik:** Mengizinkan peneliti menyapu threshold deteksi ($\tau_{\text{conf}}, \tau_{\text{IoU}}, \tau_{\text{containment}}$) dan melihat respons langsung sistem.
5. **Bukti Eksperimen & Transparansi Ilmiah:** Menyediakan fasilitas ekspor data terstruktur (JSON, CSV, dan citra dianotasi) dengan pelacakan status validitas (*three-dimensional status tracking*).

---

## 3. Struktur Monorepo yang Direncanakan

Untuk menjaga struktur kode tetap bersih (*Clean Code Architecture*), aplikasi web akan diorganisasikan ke dalam direktori `apps/` tanpa mengotori inti library ML `sushi_ai`:

```
/run/media/salahudin/New Volume1/github/analisi_for_research_2/
├── apps/
│   ├── api/                           # 🐍 Backend FastAPI Service (Python)
│   │   ├── main.py                    # Entrypoint server FastAPI
│   │   ├── core/                      # Konfigurasi, CORS, & runtime settings
│   │   ├── routers/                   # Endpoint routers (predict, info, health)
│   │   ├── schemas/                   # Pydantic v2 validation contracts
│   │   └── services/                  # Wrappers untuk YOLO & BaselineCalorieEstimator
│   └── web/                           # ⚛️ Frontend Next.js 15 / React 19 (TypeScript)
│       ├── package.json               # Bun-managed dependencies
│       ├── tsconfig.json              # Strict TypeScript config
│       ├── tailwind.config.ts         # TailwindCSS styling tokens
│       ├── src/
│       │   ├── app/                   # Next.js App Router pages
│       │   │   ├── layout.tsx         # Root layout dengan scientific dark/light theme
│       │   │   ├── page.tsx           # Dashboard / Studio Interaktif
│       │   │   ├── methodology/       # Halaman dokumentasi nutrisi & model
│       │   │   └── diagnostics/       # Halaman investigasi sensitivitas
│       │   ├── components/            # Reusable UI components
│       │   │   ├── upload/            # Drag-and-drop image uploader
│       │   │   ├── visualizer/        # Responsive canvas BBox renderer
│       │   │   ├── calorie/           # Nutrisi & breakdown cards/tables
│       │   │   ├── controls/          # Slider threshold & baseline selector
│       │   │   └── export/            # Export JSON/CSV/Image buttons
│       │   ├── hooks/                 # Custom React hooks (useInference, useBBox)
│       │   ├── types/                 # TypeScript interfaces mirroring backend schema
│       │   └── lib/                   # Utility functions & API client
├── sushi_ai/                          # 🧠 Core Python Research Package (Reused Direct)
├── scripts/                           # 📜 Training & evaluation scripts
├── data/                              # 📊 Datasets & canonical schemas
├── docs/                              # 📚 Modular documentation
└── tests/
    ├── e2e/                           # 🎭 Playwright End-to-End tests
    └── ...                            # 49 unit tests Python yang sudah ada
```

---

## 4. Prioritas Implementasi MVP (Minimum Viable Product)

Pengembangan Fase 2 dibagi ke dalam 4 Sprint terukur:

### Sprint 1: Backend API Service (`apps/api`)
- Menginisialisasi FastAPI dengan Pydantic v2 schemas.
- Mengintegrasikan `runs/sushi/E2_stage2_private11/weights/best.pt` dan `sushi_ai.portion.calorie.BaselineCalorieEstimator`.
- Menyediakan endpoint `POST /api/v1/predict` (multipart upload image, parameters $\tau_{\text{conf}}, \tau_{\text{IoU}}, \tau_{\text{containment}}$, baseline method).
- Menyediakan endpoint `GET /api/v1/models/info` dan `GET /api/v1/nutrition/classes`.
- Memastikan zero duplicate logic (logika inferensi kalori 100% memanggil `sushi_ai`).

### Sprint 2: Frontend Studio & BBox Visualizer (`apps/web`)
- Inisialisasi Next.js 15 dengan Bun runtime dan TailwindCSS.
- Membuat komponen Drag-and-Drop Image Uploader dengan validasi tipe (JPG/PNG/WebP, max 10MB) dan image preview.
- Membangun **Responsive Coordinate-Preserving Canvas Visualizer**: memetakan koordinat asli ($X_{\text{orig}}, Y_{\text{orig}}$) ke ukuran kontainer layar ($X_{\text{screen}}, Y_{\text{screen}}$) secara presisi tanpa distorsi pada desktop maupun mobile.

### Sprint 3: Panel Estimasi Kalori & Dekonstruksi Bahan
- Menampilkan ringkasan energi piring: Total Kcal, Total Berat Referensi, Jumlah Potong Sushi.
- Menampilkan tabel rincian per objek sushi dengan dekonstruksi bahan (Shari, Topping, Nori, Saus).
- Menampilkan perbandingan B0, B1, dan B2 secara berdampingan.
- Menampilkan badge status validitas resmi (`RECIPE_DERIVED_PROXY`, `NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH`, `REFERENCE_UNAVAILABLE`).

### Sprint 4: Diagnostik Sensitivitas, Ekspor Data, & Pengujian E2E
- Parameter control bar: Slider interaktif untuk $\tau_{\text{conf}}$ (0.10 - 0.90), $\tau_{\text{IoU}}$ (0.30 - 0.70), $\tau_{\text{containment}}$ (0.20 - 0.80), dan radio button B0/B1/B2.
- Tombol ekspor hasil: JSON terstruktur, CSV 19 kolom (format kanonis 5E/5F), dan citra kanvas ber-bounding box.
- Implementasi pengujian Pytest untuk API dan Playwright untuk E2E browser testing.

---

## 5. Kriteria Acceptance (Acceptance Criteria)

1. **Integritas Fungsional:**
   - Unggah citra sushi menghasilkan bounding box akurat sesuai model E2.
   - Piring uji kanonis (`private__WIN_..._0344`) menghasilkan tepat 7 objek terdeteksi dan 274.89 kcal pada parameter default ($\tau_{\text{conf}}=0.25, \tau_{\text{IoU}}=0.50, \tau_{\text{containment}}=0.40$).
   - Komponen `gunkan_nori` yang tumpang tindih diserap (*subsumed*) ke dalam gunkan induk dengan status transparan.
2. **Presisi Visualisasi:**
   - Bounding box menempel tepat pada tepi objek sushi pada berbagai resolusi layar (responsif 320px hingga 4K).
   - Label menampilkan nama kelas resmi dan skor confidence (persentase).
3. **Integritas Ilmiah:**
   - Tidak ada angka estimasi kalori yang ditampilkan sebagai "kalori aktual".
   - Status `RECIPE_DERIVED_PROXY` dan peringatan `NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH` selalu terlihat jelas pada antarmuka.
   - Kelas yang tidak memiliki referensi langsung B0 menampilkan `REFERENCE_UNAVAILABLE`, bukan 0 kcal.
4. **Performa & Kestabilan:**
   - Latensi total API $< 800\text{ ms}$ pada GPU RTX 3080 atau $< 2.5\text{ detik}$ pada CPU.
   - Penanganan error yang anggun (*graceful error handling*) saat pengguna mengunggah berkas rusak atau non-gambar.
5. **Pengujian:**
   - Seluruh unit test backend dan integration test lulus 100%.
   - Seluruh 49 unit test repositori eksisting tetap hijau.

---

## 6. Risiko Teknis & Rencana Mitigasi

| Risiko Teknis | Dampak | Strategi Mitigasi |
|---|---|---|
| **Distorsi Koordinat BBox pada Layar Responsif** | Bounding box bergeser dari posisi sushi saat ukuran jendela browser diubah. | Gunakan rasio skala natural ($W_{\text{natural}} / W_{\text{rendered}}$) berbasis elemen `<canvas>` atau SVG overlay yang mengunci aspect ratio asli citra (`object-fit: contain`). |
| **Duplikasi Logika Nutrisi di Frontend** | Perbedaan angka kalori antara backend CLI dan UI web. | **Zero Logic in Frontend.** Frontend murni bertindak sebagai antarmuka presentasi; seluruh formula B0/B1/B2 dihitung langsung oleh `sushi_ai.portion.calorie`. |
| **Beban Memori PyTorch pada Server API** | Penggunaan VRAM berlebih jika model dimuat ulang pada setiap request. | Model YOLO dimuat sekali saja (*singleton pattern*) pada saat startup aplikasi FastAPI menggunakan lifespan context manager. |
| **Salah Tafsir Akurasi oleh Pengguna/Reviewer** | Dianggap sebagai alat ukur medis atau kalori aktual terkalibrasi. | Cantumkan *Scientific Methodology Disclaimer Banner* permanen di bagian atas antarmuka dan pada footer ekspor data. |

---

## 7. Status & Tahapan Menuju Fase 2

Perencanaan ini telah memetakan kebutuhan sistem secara presisi. Sesuai instruksi mandatori:
- **Rinna-chan berhenti di sini untuk Fase 1.**
- **Tidak ada implementasi kode frontend/backend yang dimulai sebelum sensei memberikan persetujuan eksplisit.**

