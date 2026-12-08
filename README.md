# 🍣 SUSHI AI: ESTIMASI KALORI BERBASIS CITRA & DETEKSI TERPADU 21 KELAS (E11-B)

[![Python 3.14 / PyTorch CUDA](https://img.shields.io/badge/PyTorch-2.15%2Bcu132-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Ultralytics YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8n-blue?logo=yolo)](https://github.com/ultralytics/ultralytics)
[![Active Model: E11-B](https://img.shields.io/badge/Active%20Model-E11--B%20(21--Class)-success)]()
[![Dataset: sushi_v9](https://img.shields.io/badge/Dataset-sushi__v9__hard__negative__curated-informational)]()
[![Test mAP50: 96.83%](https://img.shields.io/badge/Test%20mAP50-96.83%25%20(E11--B%20Internal)-brightgreen)]()
[![Nutrition: USDA & MEXT](https://img.shields.io/badge/Nutrition-USDA%20FDC%20%26%20MEXT%20Japan-success)]()
[![Frontend: Next.js 16 + Bun](https://img.shields.io/badge/Frontend-Next.js%2016%20%2B%20Bun-black?logo=next.js)](frontend/README.md)
[![Backend: FastAPI](https://img.shields.io/badge/Backend-FastAPI%20Async-009688?logo=fastapi)](backend/README.md)

---

## 📌 Ringkasan Eksekutif & Arsitektur Runtime Aktif

**Sushi AI** adalah aplikasi fullstack (**FastAPI** + **Next.js 16 / Bun**) untuk deteksi multi-objek 21 kelas hidangan sushi dan estimasi kalori berbasis dekonstruksi resep (*recipe-derived nutritional intelligence*).

Rilis aktif saat ini berfokus penuh pada model terkunci **`E11_B_hard_negative_200` (Phase 1.1 Hard Negative Remediation)** dan dataset terbaru **`backend/data/sushi_v9_hard_negative_curated/`**:
1. **Detektor Tunggal Terpadu Terkunci (`E11-B`):** Backend menjalankan satu checkpoint YOLOv8n (`backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt`) yang dilatih pada dataset terbaru `sushi_v9_hard_negative_curated` (**21 kelas**, mencakup `3,231` citra latih termasuk `210` *synthetic hard negative* untuk menekan *false positive* pada gunkan bertopping).
2. **Strict Scientific Model Lock & SHA-256 Provenance:** Saat startup, FastAPI memverifikasi keberadaan checkpoint, kecocokan hash SHA-256 terhadap `backend/api/core/model_registry.json`, dan skema nutrisi sebelum melayani request, serta menyematkan `checkpoint_sha256` di setiap metadata respons dan paket ekspor ilmiah.
3. **Autonomous Adaptive Inference & Anti-Double Counting:** `YoloInferenceService` menerapkan *Lanczos-4 resolution scaling* untuk citra kecil, fallback TTA/tiled slicing adaptif, serta *hierarchical containment filtering* untuk menekan komponen `gunkan_nori` yang berada di dalam gunkan utuh agar kalori tidak terhitung ganda.
4. **Kalkulasi Kalori Deterministik (B0 / B1 / B2):** Mengestimasi berat kanonis, energi (`kcal`), dan makronutrisi berdasarkan `backend/data/schemas/usda_verified_nutrition_reference_v4.csv` yang mengacu pada **USDA FoodData Central** dan **MEXT Japan Standard Tables of Food Composition**.

> [!NOTE]
> **Penyediaan Bobot Model (`.pt`):** Pastikan checkpoint aktif berada di `backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt` (SHA-256: `95758a87106d2af633431b7e77e83540dc1d5c1849d4d013432f74ca80894583`) atau atur `SUSHI_ACTIVE_MODEL_ID` / `SUSHI_MODEL_PATH` pada `backend/.env`. Panduan detail tersedia di [backend/README.md](backend/README.md) dan [frontend/README.md](frontend/README.md).

---

## 🏗️ Diagram Alur Arsitektur Sistem (Runtime Aktif E11-B)

```mermaid
flowchart TD
    UI["Next.js 16 + Bun Visualizer Studio<br/>(frontend/ • Port 3002)"] -->|POST /api/v1/inference/analyze| API["FastAPI Security & Validation Gate<br/>(Rate Limit, Magic Bytes, Image Bomb Guard)"]
    API -->|Strict SHA-256 Model Lock| YOLO["YOLOv8n E11-B Unified 21-Class<br/>(sushi_v9_hard_negative_curated • Port 8008)"]

    YOLO --> ADAPT{"Autonomous Adaptive Mode<br/>min(H,W) < 480 atau 0 Deteksi?"}
    ADAPT -- "Ya" --> TTA["Lanczos-4 Scale / TTA / Tiled Slicing"]
    ADAPT -- "Tidak (Direct)" --> CONTAIN["Hierarchical Containment Filter<br/>(C >= 0.40 Default Runtime)"]
    TTA --> CONTAIN

    CONTAIN -->|"gunkan_nori di dalam Gunkan"| SUBSUMED["Subsumed (Anti-Double Counting)<br/>Kalori Komponen Ditekan"]
    CONTAIN -->|"Hidangan Utuh / Standalone"| CAL["CalorieEstimationService (B0 / B1 / B2)<br/>USDA FDC & MEXT Japan Reference v4"]

    SUBSUMED -.-> CAL
    CAL --> RESP["JSON Response + Category Summary<br/>+ Checkpoint SHA-256 Provenance"]
    RESP --> EXPORT["Studio Canvas, Tabel Dekonstruksi,<br/>& Ekspor JSON / CSV / PNG / Manifest"]
```

---

## 🗂️ Struktur Repositori Bersih (Fokus Rilis Aktif)

Seluruh dataset latih versi lama (`sushi_v3`–`sushi_v8`, `combined21`, arsip `.zip`) serta artefak run lama (`E1`–`E7`, dump `runs/detect/`) telah dibersihkan agar repositori fokus pada sistem terbaru dan tidak membebani penyimpanan:

```text
analisi_for_research_2/
├── README.md                               # Dokumentasi Master Root (Proyek, Dataset v9, BE, & FE)
├── SECURITY_AUDIT_REPORT.md                # Laporan Audit Keamanan Dependensi & Kode Sumber
├── run_backend.py                          # Launcher langsung FastAPI Backend (port 8008)
├── .gitignore                              # Aturan isolasi cache, venv, .env, & arsip
├── backend/                                # Python FastAPI Backend, ML Engine, & Paket sushi_ai
│   ├── README.md                           # Dokumentasi Khusus Backend & Pipeline ML
│   ├── api/                                # FastAPI App, Config, Rate Limiter, Errors, Routers, Schemas
│   ├── machine_learning/                   # YoloInferenceService & CalorieEstimationService
│   ├── sushi_ai/                           # Core Python Package (cli, core, evaluation, portion, training)
│   ├── configs/                            # experiment_config.yaml
│   ├── data/
│   │   ├── sushi_v9_hard_negative_curated/ # Dataset Latih & Uji Aktif E11-B (21 Kelas, 4.291 Citra)
│   │   ├── schemas/                        # Skema CSV Nutrisi USDA FDC/MEXT (v4) & SushiPortion-Bench
│   │   ├── manifests/                      # Manifest Checksum SHA-256
│   │   ├── sushiportion_bench_real/        # Data Pengukuran Fisik Lab (Dipakai Unit Tests)
│   │   └── curated_web_sushi/              # Citra sampel web terkurasi
│   ├── datasets/                           # Aset Hard-Negative & Ekspansi Aktif (E10/E11)
│   ├── extracted/sushi_dua_tahap/          # Aset Referensi Test & Evaluasi Baseline 5E/5F
│   ├── reports/e11b_app_evidence/          # Bukti inferensi & screenshot E11-B end-to-end
│   ├── runs/                               # Checkpoint model terdaftar (E8..E11-B), baseline_5e, sensitivity_5f
│   ├── scripts/                            # Skrip audit, preparasi dataset, training, & evaluasi
│   ├── tests/                              # Backend Test Suite (71 Automated Tests, 100% PASS)
│   ├── weights/yolov8n.pt                  # Bobot Pretrained Dasar YOLOv8n
│   ├── pyproject.toml & requirements.lock  # Packaging & Lockfile Dependensi Python
├── frontend/                               # Next.js 16 + React 19 + Bun Visualizer Studio
│   ├── README.md                           # Dokumentasi Khusus Frontend & Studio UI
│   ├── src/app/                            # App Router Pages (/, /dashboard, /dataset-model, /evaluation, /docs, /privacy, /terms)
│   ├── src/views/                          # Studio Views (DashboardView, AnalysisView, TrainDataView, SettingsView)
│   ├── src/components/                     # Komponen UI Modular (visualizer, plate, recipe, export, scientific, layout)
│   ├── src/hooks/ & src/stores/            # useSushiInference, useBackendMetadata, Zustand useStudioStore
│   ├── src/lib/                            # API Client, Coordinate Math, Export Builder (JSON/CSV/PNG/Manifest)
│   ├── tests/                              # Frontend Vitest Suite (48 Tests) & Playwright E2E Specs
│   ├── next.config.mjs                     # Security Headers & Next.js Config
│   └── package.json & bun.lock             # Manajemen paket Bun
└── docs/                                   # Dokumentasi Riset & Laporan Validasi Ilmiah (136 Dokumen)
```

---

## 📦 Dataset Latih Terbaru (`sushi_v9_hard_negative_curated`)

Dataset utama untuk model aktif **E11-B** adalah [`backend/data/sushi_v9_hard_negative_curated/`](backend/data/sushi_v9_hard_negative_curated/data.yaml) (**21 kelas**, total **4.291 citra**, 225 MB):

| Split | Jumlah Citra | Keterangan |
|---|---:|---|
| `train` | **3,231** | `3,021` citra dasar terkurasi + `210` *synthetic hard negative* (6 kategori gunkan bertopping) |
| `valid` | **549** | Split validasi real (termasuk `34` instance `gunkan_nori` teranotasi) |
| `test_internal` | **484** | Split uji internal real (20 kelas aktif terukur; `gunkan_nori` support = 0) |
| `hard_negative_dev` | **6** | Foto riil CC gunkan bertopping luar-taksonomi untuk kalibrasi *false positive* |
| `test_hard_negative_historical` | **15** | Benchmark diagnostik foto riil gunkan bertopping (terproteksi) |
| `test_hard_negative_fresh` | **6** | Benchmark foto riil baru gunkan bertopping (terkunci sebelum training) |

> [!NOTE]
> Split `test_external_gunkan_nori` bernilai `0` (`BLOCKED`) karena belum ada foto riil eksternal *empty `gunkan_nori`* tanpa topping yang berlisensi terbuka di API publik (Openverse/Wikimedia), dan data sintetis dilarang masuk ke split uji. Sementara pada `valid` (`34` instance) dan `5` *canonical anchors*, `E11-B` tetap mendeteksi `gunkan_nori` (`AP50: 96.82%`, anchor `5/5`).

---

## 📊 Hasil Evaluasi Model Aktif (`E11-B` vs Pembanding Fase 1.1)

Metrik resmi pada dataset `sushi_v9_hard_negative_curated` (lihat [`E11_FINAL_REPORT.md`](docs/07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation/E11_FINAL_REPORT.md) dan `manifests/evaluation_summary.json`):

| Model | `test_internal` mAP50 | Precision | Recall | F1 | `valid` mAP50 | `gunkan_nori` Valid AP50 | Dev Hard-Neg FPR | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `E9-D` | 97.00% | 91.99% | 94.39% | 93.18% | 93.63% | 99.16% | 0/6 *(anchor 0/5)* | Pembanding |
| `E10` | 96.95% | 94.79% | 94.72% | 94.76% | 93.58% | 98.27% | 1/6 (16.67%) | Pembanding |
| `E11-Control` | 97.12% | 95.61% | 94.46% | 95.03% | 92.76% | 98.06% | 1/6 (16.67%) | Kontrol |
| **`E11-B (Aktif)`** | **96.83%** | **95.15%** | **93.96%** | **94.55%** | **92.68%** | **96.82%** | **0/6 (0% FPR)** *(anchor 5/5)* | **MODEL AKTIF** |

---

## 🖥️ Ringkasan Backend & Frontend

### Backend (`backend/` — FastAPI + YOLOv8n + `sushi_ai`)
Dokumentasi lengkap tersedia di **[backend/README.md](backend/README.md)**.
- **Runtime Server:** FastAPI (`127.0.0.1:8008`), singleton `YoloInferenceService` (`E11_B_hard_negative_200`) + `CalorieEstimationService` dengan strict SHA-256 lock.
- **Keamanan & Hardening:** Sliding-window rate limiter (`30 req / 60s`), validasi magic bytes (`JPG/PNG/WebP`), *decompression bomb guard* (`8192px` max edge / `25M` pixels), batas upload `10 MB`, `asyncio.Semaphore` konkurensi, opsional `X-API-Key`, nonaktifkan Swagger di mode produksi, dan `requirements.lock`.
- **Endpoint Utama:** `GET /`, `GET /api/v1/health`, `GET /api/v1/model/info`, `POST /api/v1/inference/analyze`.

### Frontend (`frontend/` — Next.js 16 + React 19 + Bun)
Dokumentasi lengkap tersedia di **[frontend/README.md](frontend/README.md)**.
- **Tech Stack:** Next.js `16.4.6`, React `19.3.1`, TypeScript `5.7`, Tailwind CSS `3.4`, Zustand `5.1`, Lucide Icons, dijalankan dengan **Bun**.
- **Halaman & Studio:** Landing editorial (`/`), Studio Interaktif (`/dashboard`: *Dashboard*, *Analysis*, *Train Data*, *Pengaturan*), eksplorasi dataset & model (`/dataset-model`), benchmark evaluasi (`/evaluation`), dokumentasi & FAQ (`/docs`), `/privacy`, dan `/terms`.
- **Visualizer & Ekspor Ilmiah:** Kanvas bounding box interaktif dengan sinkronisasi dua arah ke tabel dekonstruksi porsi, `category_summary`, serta ekspor JSON, CSV, PNG anotasi, dan `manifest.json` dengan checksum SHA-256.

---

## 🚀 Quick Start & Quality Gates

### 1. Menjalankan Backend API (Port `8008`)
```bash
backend/Env/bin/python run_backend.py
```

### 2. Menjalankan Frontend Studio (Port `3002`)
```bash
cd frontend && bun install && bun run dev
```

### 3. Quality Gates & Automated Tests
```bash
# Backend: 71 unit, integration, model-lock, & security tests
PYTHONPATH=.:backend backend/Env/bin/python -m unittest discover -s backend/tests -v

# Frontend: 48 Vitest unit tests, TypeScript check, & production build
cd frontend && bun run test && bun run typecheck && bun run build

# Frontend E2E (Playwright)
cd frontend && bun run test:e2e
```
