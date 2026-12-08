# ⚙️ Sushi AI — Backend API, ML Inference Engine & Research Pipeline

Backend **Sushi AI** menyediakan REST API berbasis **FastAPI**, engine deteksi objek **YOLOv8n** (`E11_B_hard_negative_200`), engine kalkulasi kalori berbasis dekonstruksi resep **USDA FoodData Central & MEXT Japan**, serta paket Python modular [`sushi_ai`](sushi_ai/) untuk pelatihan, evaluasi, dan audit ilmiah.

---

## 🎯 Status Model & Dataset Latih Aktif

| Komponen | Nilai / Path Aktual | Keterangan |
|---|---|---|
| **Active Model ID** | `E11_B_hard_negative_200` | Terdaftar di [`api/core/model_registry.json`](api/core/model_registry.json) |
| **Checkpoint Path** | `backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt` | SHA-256: `95758a87106d2af633431b7e77e83540dc1d5c1849d4d013432f74ca80894583` |
| **Dataset Latih Utama** | [`data/sushi_v9_hard_negative_curated/`](data/sushi_v9_hard_negative_curated/data.yaml) | 21 kelas (`3,231` train, `549` valid, `484` `test_internal`, `6` dev HN, `15` hist HN, `6` fresh HN) |
| **Skema Nutrisi Aktif** | [`data/schemas/usda_verified_nutrition_reference_v4.csv`](data/schemas/usda_verified_nutrition_reference_v4.csv) | Referensi gramasi & densitas energi USDA FDC / MEXT Japan |
| **Performa `test_internal`** | **mAP50: 96.83%** • mAP50-95: 76.29% • P: 95.15% • R: 93.96% | Evaluasi 20 kelas aktif (`gunkan_nori` valid AP50: `96.82%`, dev HN FPR: `0/6`) |

> [!NOTE]
> Dataset latih versi lama (`sushi_v3_curated` s.d. `sushi_v8_gunkan_nori_expanded`, `extracted/combined21`, serta arsip `.zip` mentah) telah dibersihkan agar penyimpanan tetap ringkas. Dataset yang dipertahankan adalah dataset aktif terbaru (`sushi_v9_hard_negative_curated`) dan aset yang masih direferensikan oleh unit/integration test serta skrip analisis (`extracted/sushi_dua_tahap`, `datasets/gunkan_nori_*`, `datasets/expansion_phase01`, `data/sushiportion_bench_real`, `data/schemas`).

---

## 🗂️ Struktur Direktori `backend/`

```text
backend/
├── api/
│   ├── main.py                         # FastAPI entrypoint, lifespan lock, security headers, Developer Portal
│   ├── core/
│   │   ├── config.py                   # Settings dinamis, .env loader, & strict SHA-256 model lock
│   │   ├── model_registry.json         # Registry resmi & konfigurasi SHA-256 checkpoint aktif E11-B
│   │   ├── rate_limit.py               # Thread-safe SlidingWindowRateLimiter per IP
│   │   └── errors.py                   # Global HTTP & unhandled exception handlers (DEBUG-gated details)
│   ├── routers/
│   │   ├── health.py                   # GET /api/v1/health
│   │   ├── model.py                    # GET /api/v1/model/info
│   │   └── inference.py                # POST /api/v1/inference/analyze
│   ├── schemas/                        # Kontrak Pydantic v2 (common, inference, model_info)
│   ├── static/ & templates/            # Aset & template Developer Portal (GET /)
├── machine_learning/
│   ├── yolo_service.py                 # YoloInferenceService (singleton, Lanczos-4 scaling, TTA/tiled fallback)
│   └── calorie_service.py              # CalorieEstimationService (B0/B1/B2 & anti-double counting containment)
├── sushi_ai/                           # Core package: cli, core, evaluation, portion, training
├── configs/
│   └── experiment_config.yaml          # Konfigurasi master eksperimen
├── data/
│   ├── sushi_v9_hard_negative_curated/ # Dataset latih & evaluasi terbaru (E11-B)
│   ├── schemas/                        # Skema CSV nutrisi & porsi
│   ├── manifests/                      # Manifest verifikasi parts
│   ├── sushiportion_bench_real/        # Benchmark pengukuran fisik lab
│   └── curated_web_sushi/              # Sampel citra web terkurasi
├── datasets/                           # Dataset analisis ekspansi & hard-negative (E9–E11)
├── extracted/sushi_dua_tahap/          # Split Private11 & Public10 (dipakai test API, 5C.1, & baseline 5E/5F)
├── reports/e11b_app_evidence/          # Bukti artefak & screenshot uji E11-B
├── runs/                               # Checkpoint aktif E11-B, registry checkpoints, baseline_5e, & sensitivity_5f
├── scripts/                            # Skrip audit, preparasi dataset, training, & evaluasi
├── tests/                              # 11 berkas uji (71 automated tests)
├── pyproject.toml                      # Definisi paket Python & console script `sushi-ai`
├── requirements.txt & requirements.lock# Dependensi runtime & lockfile terverifikasi
```

---

## 🔒 Fitur Keamanan & Integritas Ilmiah

1. **Strict Model Lock (`validate_model_lock`):** Pada mode `strict` (wajib saat `SUSHI_ENV != development`), server memverifikasi `ACTIVE_MODEL_ID` di `model_registry.json`, keberadaan `best.pt`, kecocokan hash SHA-256 checkpoint, dan ketersediaan `SCHEMA_PATH` sebelum API aktif.
2. **Proteksi Upload & Image Bomb:**
   - Validasi ekstensi dan *magic bytes* (`JPG`, `PNG`, `WebP`) via header file.
   - Pembacaan ukuran file bertahap (*chunked* 1 MB) dengan batas `10 MB`.
   - Pemeriksaan dimensi header sebelum decode penuh (`MAX_IMAGE_DIMENSION=8192`, `MAX_IMAGE_PIXELS=25,000,000`) untuk mencegah *decompression bomb*.
3. **Rate Limiting, Concurrency & Auth:**
   - `SlidingWindowRateLimiter` default `30 requests / 60s` per client IP pada endpoint inferensi.
   - `asyncio.Semaphore` (`INFERENCE_MAX_CONCURRENCY=2`) untuk melindungi VRAM GPU/CPU.
   - Opsional header `X-API-Key` bila `SUSHI_API_KEY` disetel.
   - Swagger `/docs` dan `/redoc` otomatis dinonaktifkan saat `SUSHI_ENV != development`, serta respons HTTP dilengkapi header keamanan (`X-Content-Type-Options`, `X-Frame-Options`, `Content-Security-Policy`, `Cache-Control: no-store`).

---

## 🔌 Daftar Endpoint API

| Method | Endpoint | Deskripsi |
|---|---|---|
| `GET` | `/` | Developer Portal HTML (browser) atau ringkasan status JSON (`Accept: application/json`) |
| `GET` | `/api/v1/health` | Status liveness server, status model YOLO di memori, dan device (`cuda:0` / `cpu`) |
| `GET` | `/api/v1/model/info` | Metadata model aktif, SHA-256 checkpoint, 21 kelas kanonis, metrik evaluasi, dan batasan ilmiah |
| `POST` | `/api/v1/inference/analyze` | Inferensi multipart (`image`, `conf_thresh`, `iou_thresh`, `containment_thresh`, `baseline_method`, `auto_mode`) dengan hasil deteksi, `category_summary`, perbandingan B0/B1/B2, dan provenans nutrisi |

---

## ⚙️ Variabel Lingkungan (`backend/.env`)

Lihat contoh konfigurasi pada [`backend/.env.example`](.env.example):

```env
SUSHI_HOST=127.0.0.1
SUSHI_PORT=8008
SUSHI_ENV=development
SUSHI_DEBUG=false

# Scientific Model Lock
SUSHI_MODEL_LOCK_MODE=strict
SUSHI_ACTIVE_MODEL_ID=E11_B_hard_negative_200

# Opsional Keamanan Tambahan
# SUSHI_API_KEY=your-secret-key
# SUSHI_RATE_LIMIT_ENABLED=true
# SUSHI_RATE_LIMIT_REQUESTS=30
# SUSHI_RATE_LIMIT_WINDOW_SECONDS=60
```

---

## 🚀 Menjalankan Server, CLI & Pengujian

### 1. Instalasi Dependensi (Virtual Environment `backend/Env`)
```bash
backend/Env/bin/python -m pip install -r backend/requirements.lock
```

### 2. Menjalankan Server FastAPI (Port `8008`)
```bash
# Dari root repositori
backend/Env/bin/python run_backend.py

# Atau dari direktori backend/
cd backend && Env/bin/uvicorn api.main:app --reload --host 127.0.0.1 --port 8008
```

### 3. Unified CLI (`sushi_ai`)
```bash
PYTHONPATH=.:backend backend/Env/bin/python -m sushi_ai verify
PYTHONPATH=.:backend backend/Env/bin/python -m sushi_ai validate-portion --schema backend/data/schemas/sushi_portion_schema.csv
PYTHONPATH=.:backend backend/Env/bin/python -m sushi_ai evaluate --dry-run
```

### 4. Menjalankan Unit, Integration & Security Tests (71 Tests)
```bash
PYTHONPATH=.:backend backend/Env/bin/python -m unittest discover -s backend/tests -v
```

