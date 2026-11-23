# 🍣 SUSHI AI: ESTIMASI KALORI BERBASIS CITRA & ARSITEKTUR MULTI-TAHAP (OPSI C)

[![Python 3.14 / PyTorch CUDA](https://img.shields.io/badge/PyTorch-2.15%2Bcu132-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Ultralytics YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8-blue?logo=yolo)](https://github.com/ultralytics/ultralytics)
[![Hardware: NVIDIA RTX 3080](https://img.shields.io/badge/Hardware-RTX%203080%20(8GB)-76B900?logo=nvidia)](https://nvidia.com)
[![Architecture: Clean & Modular](https://img.shields.io/badge/Architecture-Clean%20Code%20%26%20Modular-success)]()
[![Tests: 49 Passing](https://img.shields.io/badge/Tests-49%20Passed%20(100%25)-brightgreen)]()
[![SOTA mAP50: 96.28%](https://img.shields.io/badge/SOTA%20mAP50-96.28%25%20(E2%20Stage%202)-brightgreen)]()
[![Portion Bench: Modular Ready](https://img.shields.io/badge/Portion%20Bench-Modular%20%26%20Clean-success)]()
[![Antigravity Swarm](https://img.shields.io/badge/Multi--Agent%20Swarm-Active%20Plugin-FFD700?logo=buffer&logoColor=black)]()

---

## 📌 Ringkasan Eksekutif & Metodologi Riset

Proyek **Sushi AI** mengembangkan sistem visi komputer untuk estimasi kalori dan makronutrisi sushi dari citra piring konveyor restoran. Berdasarkan audit mendalam terhadap dataset Combined21, ditemukan bahwa pendekatan *single flat multi-class detector* 21 kelas secara naif menghasilkan degradasi performa (*false penalty*) akibat **Zero Co-occurrence** (dataset privat tidak melabeli komponen bahan terpisah, dan dataset publik tidak melabeli hidangan utuh).

Oleh karena itu, sistem diimplementasikan menggunakan **Arsitektur Opsi C (Pipeline Hierarkis & Moduler Dua Tahap)**:
1. **Detektor Hidangan (Dish Level - Private11):** Mengenali 11 kelas hidangan resep lengkap (`aburi_salmon_nigiri`, `tamago_nigiri`, dll.). Model terbaik saat ini adalah **E2 Stage 2 (Transfer Learning)** dengan $\text{mAP}_{50}$ **96.28%** dan $\text{mAP}_{50-95}$ **74.03%**.
2. **Detektor Bahan (Ingredient Level - Public10):** Mengenali 10 kelas topping dan bahan baku seafood (`salmon`, `tamagoyaki`, `crab_meat`, dll.) dengan $\text{mAP}_{50}$ **95.09%**.
3. **Asosiasi Spasial & Anti-Double Counting (E4 Dual Fusion):** Menghitung rasio *containment* geometris dan mencocokkan dengan basis pengetahuan resep semantik (`RECIPE_COMPATIBILITY_MAP`). Topping yang terbukti merupakan bagian dari hidangan diserap (*subsumed*) sehingga kalorinya **tidak digandakan**.
4. **Regresi Porsi & Estimasi Kalori:** Mengestimasi volume fisik sushi berbasis quasi-elipsoid 3D dan proksi massa jenis nutrisi USDA FoodData Central, serta protokol benchmarking berat nyata via **SushiPortion-Bench**.

---

## 🏗️ Diagram Alur Arsitektur Sistem (Opsi C)

```mermaid
flowchart TD
    INPUT["Citra Piring Sushi (Input 640x640)"] --> DISH_MODEL["Detektor Hidangan (E2 Stage 2 SOTA)<br/>11 Kelas Private11 (mAP50: 96.28%)"]
    INPUT --> TOPPING_MODEL["Detektor Bahan (E2 Stage 1)<br/>10 Kelas Public10 (mAP50: 95.09%)"]

    DISH_MODEL -->|Bounding Box Dish & Confidence| FUSION["Modul Dual Fusion & Validasi Resep<br/>(sushi_ai.evaluation.fusion)"]
    TOPPING_MODEL -->|Bounding Box Topping & Confidence| FUSION

    FUSION --> SPATIAL{"Uji Geometri Spasial<br/>Containment Ratio >= 0.65?"}
    SPATIAL -- "Tidak (Di Luar Dish)" --> STANDALONE["Topping Mandiri (Standalone)<br/>Kalori Ditambahkan Terpisah"]
    SPATIAL -- "Ya (Di Dalam Dish)" --> RECIPE{"Validasi Resep Semantik<br/>Kompatibel dengan Menu?"}

    RECIPE -- "Ya (Sah)" --> SUBSUMED["Topping Diserap (Subsumed)<br/>Anti-Double Counting: Kalori Ditekan"]
    RECIPE -- "Tidak (Anomali)" --> ANOMALY["Anomali Overlap Terdeteksi<br/>Flag: incompatible_recipe_overlap"]

    DISH_MODEL --> PORTION["Estimasi Volume & Berat (gram)<br/>V = alpha * (pi/4) * w * h * d"]
    STANDALONE --> PORTION
    PORTION --> CALORIE["Estimasi Energi (kcal)<br/>Skema Nutrisi USDA FDC"]
    SUBSUMED -.->|Komponen Telah Dihitung| CALORIE

    CALORIE --> OUTPUT["Ringkasan Nutrisi Piring Terpadu<br/>Total Gram, Kalori, Makronutrisi"]
```

---

## 🗂️ Struktur Repositori Modular & Clean Code

Kode program, konfigurasi, skema data, bobot pretrained, dan seluruh **48 laporan riset** ditata modular sesuai prinsip **Clean Architecture & Separation of Concerns**:

```text
analisi_for_research_2/
├── README.md                               # Master Dashboard & Indeks Proyek
├── pyproject.toml                          # Modern Python Packaging Standard (PEP 621)
├── .gitignore                              # Aturan isolasi cache, venv, & artefak sementara
├── configs/
│   └── experiment_config.yaml              # Konfigurasi Master Eksperimen E1–E4
├── weights/
│   └── yolov8n.pt                          # Bobot Pretrained Dasar YOLOv8n
├── data/
│   ├── manifests/                          # Manifest Checksum SHA-256 Arsip Dataset
│   ├── schemas/                            # Skema CSV Resmi (sushi_portion, nutrition, usda_5e, form)
│   └── sushiportion_bench_real/            # Repositori Data Pengukuran Fisik Lab & Foto
├── docs/                                   # Dokumentasi Riset Modular (48 Dokumen)
│   ├── README.md                           # Indeks Navigasi & Matriks Pemetaan Lengkap
│   ├── 01_audits_and_integrity/            # 6 Dokumen Audit Sistem, Hardware, & Integritas Data
│   ├── 02_architecture_and_plans/          # 9 Dokumen Desain Arsitektur, Protokol, & Dataset Baru
│   ├── 03_experiment_reports/              # 7 Dokumen Laporan Eksekusi & Benchmark Model
│   └── 04_portion_and_calorie_benchmark/   # 26 Dokumen SushiPortion-Bench, Validasi Gizi, & Tahap 5E-5F
├── runs/
│   ├── baseline_5e/                        # Output Evaluasi Baseline Kalori Tahap 5E (JSON/CSV)
│   ├── detect/                             # Output Kurva & Confusion Matrix Validasi YOLO
│   ├── sensitivity_5f/                     # Output Analisis Sensitivitas & Ketidakpastian Tahap 5F (JSON/CSV)
│   ├── sushi/                              # Checkpoints E1 Full, E2 Stage 1, & E2 Stage 2 SOTA
│   └── synthetic_software_bench/           # Artefak Terisolasi Uji Software Sintetis
├── scripts/                                # Runner Scripts Terkategorisasi
│   ├── data/                               # Validasi Skema & Sample Ingestion Gate
│   ├── features/                           # Ekstraksi Fitur Geometri & ArUco 50mm
│   ├── training/                           # Training E1, E2, E3, & Portion Regression
│   ├── evaluation/                         # Evaluasi Deteksi E4, Kalori, & Baseline 5E
│   └── utils/                              # Verifikasi Hardware & Runtime
├── sushi_ai/                               # Core Python Package (Reusable Modular Code)
│   ├── cli/                                # Unified CLI Entry Points (python -m sushi_ai)
│   ├── core/                               # Konfigurasi, Class Mapping, & Runtime Diagnostics
│   ├── evaluation/                         # Geometri, Fusi E4, Resep, & Nutrisi USDA
│   ├── portion/                            # Skema, ArUco, Fitur, Regresi, Kalori 5E, & Ingestion
│   └── training/                           # Trainer YOLOv8 & Experiment Pipelines
└── tests/                                  # Unit Test Suite (49 Automated Tests, 100% PASS)
```

---

## 📑 Katalog & Matriks Pemetaan Laporan Riset (`docs/`)

Seluruh **54 dokumen riset** terkatalogisasi rapi berdasarkan peruntukan dan fungsinya (indeks lengkap dan detail tersedia di [docs/README.md](docs/README.md)):

| Kelompok | Ruang Lingkup & Fokus Utama | Jumlah Dokumen | Status |
|---|---|:---:|:---:|
| **01. Audits & Integrity** | Audit sistem, runtime RTX 3080, dataset Combined21, tensor bobot transfer E2, dan perbandingan E1 vs E2 | 6 Dokumen | **LOCKED & VERIFIED** |
| **02. Architecture & Plans** | Desain pipeline Opsi C, transfer learning E2, benchmark SushiPortion-Bench, protokol multi-seed, dan regresi | 9 Dokumen | **APPROVED & PLANNED** |
| **03. Experiment Reports** | Laporan eksekusi pelatihan E1, E2 Stage 1, E2 Stage 2 SOTA (mAP50 96.28%), dan diagnostik gunkan_nori | 7 Dokumen | **COMPLETED & SOTA** |
| **04. Portion & Calorie Benchmark** | Validasi nutrisi USDA FDC/MEXT, SOP lapangan, quality gate 5C.1, baseline B0/B1/B2 (Tahap 5E), dan uji sensitivitas (Tahap 5F) | 26 Dokumen | **COMPLETED (49/49 TESTS)** |
| **05. Web App & Demonstration** | Arsitektur decoupled FastAPI + Next.js 15, spesifikasi UI/UX ilmiah, standar clean code, hierarki komponen, & implementasi Sprint 1 API | 6 Dokumen | **SPRINT 1 COMPLETED (57/57 TESTS)** |

> [!NOTE]
> Seluruh rincian nomor, tautan langsung ke masing-masing dokumen, matriks konvergensi, dan status kesiapan per dokumen dapat dilihat langsung pada master katalog: **[docs/README.md](docs/README.md)**.

---

## 📊 Rangkuman Hasil Eksperimen Model

Evaluasi resmi diukur pada split `valid` Private11 (144 citra, 1.077 bounding box) dan Public10 (433 citra):

| Eksperimen | Arsitektur / Bobot Awal | Target Dataset | Epochs | Batch | Precision | Recall | $\text{mAP}_{50}$ | $\text{mAP}_{50-95}$ | Status |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **E1 Baseline** | Pretrained COCO (`yolov8n.pt`) | Private11 | 60 | 8 | 89.23% | 91.46% | 94.85% | 72.43% | **Selesai** |
| **E2 Stage 1** | Pretrained COCO (`yolov8n.pt`) | Public10 | 60 | 8 | 89.51% | 90.72% | 95.09% | 72.88% | **Selesai** |
| **E2 Stage 2 (SOTA)** | Pretrained Public10 (`best.pt`) | Private11 | 58 (Early Stop) | 8 | 87.02% | **96.92%** | **96.28%** | **74.03%** | **SOTA MODEL** |
| **E3 Standalone** | Pretrained COCO (`yolov8n.pt`) | Public10 | 60 | 8 | — | — | — | — | *Siap Pakai* |
| **E4 Dual Fusion** | E2 Stage 2 (Dish) + E2 Stage 1 (Topping) | Dual Split | Evaluasi | — | — | — | — | — | *Anti-Double Counting Active* |

---

## 🚀 Panduan Penggunaan & Antarmuka CLI

Seluruh dependensi dieksekusi melalui isolated virtual environment `Env/bin/python`.

### 1. Verifikasi Runtime & Hardware
```bash
# Menggunakan Unified CLI
Env/bin/python -m sushi_ai verify

# Atau via scripts/
Env/bin/python scripts/utils/verify_runtime.py
```

### 2. Menjalankan Unit Tests (49 Tests Automated)
```bash
Env/bin/python -m unittest discover tests -v
```

### 3. Dry-Run Audit Eksperimen (Tanpa Mengonsumsi Beban Komputasi)
```bash
# E1 Baseline (Private11)
Env/bin/python -m sushi_ai train-e1 --dry-run --pilot

# E2 Transfer Learning (Stage 1)
Env/bin/python -m sushi_ai train-e2 --dry-run --stage 1 --pilot

# E2 Transfer Learning (Stage 2)
Env/bin/python -m sushi_ai train-e2 --dry-run --stage 2 --pilot

# E3 Standalone (Public10)
Env/bin/python -m sushi_ai train-e3 --dry-run --pilot

# E4 Evaluasi Terpadu & Anti-Double Counting
Env/bin/python -m sushi_ai evaluate --dry-run
```

### 4. Menjalankan Pelatihan Sebenarnya
```bash
# Pelatihan E2 Stage 2 (Fine-tuning ke Private11)
Env/bin/python -m sushi_ai train-e2 --stage 2 --epochs 60 --batch-size 8

# Pelatihan Multi-Seed (misal seed=100)
Env/bin/python -m sushi_ai train-e2 --stage 2 --epochs 60 --batch-size 8 --name seeds/E2_S2_seed100 --seed 100
```

### 5. Validasi Skema & Quality Gate SushiPortion-Bench
```bash
# Validasi Skema Relasional SushiPortion-Bench
Env/bin/python -m sushi_ai validate-portion --schema data/schemas/sushi_portion_schema.csv

# Quality Gate Penerimaan Data Pengukuran Fisik Laboratorium
Env/bin/python -m sushi_ai check-ingestion --csv data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv

# Ekstraksi Fitur Geometri, Fotometrik, & Marker ArUco 50mm
Env/bin/python scripts/features/extract_portion_features.py --dry-run

# Pelatihan Model Regresi Bobot (Mode Produksi Wajib Tolak Data Sintetis)
Env/bin/python scripts/training/train_portion_regression.py --mode production

# Evaluasi Prediksi Kalori End-to-End Berbasis USDA FDC
Env/bin/python scripts/evaluation/evaluate_calorie_estimation.py --mode production

# Inferensi Baseline Estimasi Kalori Tahap 5E (B0/B1/B2)
Env/bin/python scripts/evaluation/estimate_calories_baseline.py --images-dir extracted/sushi_dua_tahap/private11/test/images --baseline B2 --output-json runs/baseline_5e/output.json

# Analisis Sensitivitas & Ketidakpastian Kalori Tahap 5F
Env/bin/python scripts/evaluation/run_sensitivity_analysis.py --output-json runs/sensitivity_5f/sensitivity_analysis_results.json --output-csv runs/sensitivity_5f/sensitivity_analysis_results.csv
```

### 6. Visualizer Studio & Quality Gates (Fullstack Web App)
Proyek ini dilengkapi antarmuka web interaktif modern berbasis Next.js 15, Bun, Tailwind CSS, dan FastAPI backend dengan pemrosesan asynchronous:

```bash
# Menjalankan Backend API (FastAPI async dengan worker threadpool)
cd backend && ../backend/Env/bin/uvicorn api.main:app --reload --port 8000

# Menjalankan Frontend Visualizer Studio (Next.js 15 & Bun)
cd frontend && bun install && bun run dev

# Menjalankan 4 Quality Gates Regresi
# 1. Frontend Unit Tests (36 tests via Vitest)
cd frontend && bun run test

# 2. Frontend Static Typecheck (tsc --noEmit)
cd frontend && bun run typecheck

# 3. Frontend Production Build (Turbopack static compilation)
cd frontend && bun run build

# 4. Backend Unit & Integration Tests (57 tests)
PYTHONPATH=.:backend backend/Env/bin/python -m unittest discover -s backend/tests -v
```

---

## 🐝 Integrasi Multi-Agent Swarm (Plugin: Swarm & Orkestrasi Kolaboratif)

Proyek **Sushi AI** terintegrasi secara *native* dengan **Plugin Swarm Antigravity** (`builtin/plugins/swarm`). Integrasi ini memberdayakan kolaborasi multi-agen otonom untuk menyelesaikan siklus riset dan rekayasa secara paralel—mulai dari eksplorasi arsitektur, pelatihan model visi komputer, kalibrasi nutrisi USDA, hingga penulisan naskah publikasi ilmiah.

### 1. Arsitektur Kolaborasi Tim Agen (Roster Peran Riset)

```mermaid
graph TD
    COORD["Coordinator Agent<br/>(Master Planner & Lead)"] -->|Briefing & Slice Tasks| ML_ENG["Vision / ML Engineer<br/>(YOLOv8 Training & Audit Tensor)"]
    COORD -->|Validasi Gizi & Skema| NUTR_ENG["Nutritional Benchmark Specialist<br/>(USDA FDC, Volume 3D & SOP Lab)"]
    COORD -->|Review Kualitas & Naskah| ACAD_REV["Scientific Writer & Auditor<br/>(JOUTICA Compliance & IEEE Verifier)"]

    ML_ENG <-->|Shared Message Board| NUTR_ENG
    NUTR_ENG <-->|Shared Message Board| ACAD_REV
    ACAD_REV <-->|Shared Message Board| ML_ENG

    subgraph SWARM_BOARD["Swarm Message Board & Realtime Sidecar UI"]
        FEED["Realtime Feed<br/>(board.jsonl & @mentions)"]
        GRAPH["Interaction Graph<br/>(Timeline & Dynamic Replay)"]
        ROSTER["Agent Roster<br/>(State: Working / Waiting)"]
    end

    ML_ENG -.-> SWARM_BOARD
    NUTR_ENG -.-> SWARM_BOARD
    ACAD_REV -.-> SWARM_BOARD
```

| Peran Agen | Tanggung Jawab Utama | Tooling & Cakupan Workspace |
|---|---|---|
| **`coordinator`** | Mengorkestrasi roadmap riset, membagi tugas mikro, memantau *workstreams*, dan menyajikan *overview timeline*. | Antigravity Swarm CLI, `/swarm`, `swarm_pane` |
| **`vision-engineer`** | Pelatihan model YOLOv8 (E1–E4), tuning hyperparameter, evaluasi metrik $\text{mAP}_{50}$, dan analisis anomali *Zero Co-occurrence*. | PyTorch CUDA, Ultralytics, `sushi_ai train-*` |
| **`nutrition-auditor`** | Menghitung regresi porsi kuasi-elipsoid 3D, validasi marker ArUco 50mm, dan verifikasi proksi energi USDA FoodData Central. | Python NumPy/SciPy, `validate-portion`, OpenCV |
| **`academic-reviewer`** | Mengaudit integritas klaim ilmiah, memverifikasi 28 referensi IEEE, serta memastikan kepatuhan tata letak template jurnal JOUTICA 2026. | lxml, pandoc, weasyprint, IEEE & JOUTICA Linter |

### 2. Antarmuka Swarm Board (Realtime UI Sidecar)

Plugin Swarm menyediakan antarmuka terintegrasi yang berjalan langsung pada **Auxiliary Pane** IDE melalui sidecar `swarm_board`:
* **Overview Tab:** Menampilkan matriks status komprehensif, narasi progres *milestones*, perhatian khusus (*attention items*), dan mitigasi risiko eksperimen.
* **Feed Tab:** Papan obrolan tersinkronisasi (*append-only* `board.jsonl`) dengan dukungan filter @mention, penanda pesan belum dibaca (*unread divider*), dan *status chips*.
* **Members Tab (Roster):** Memantau status setiap agen secara visual (`working` hijau, `waiting` kuning, `killed` merah), model yang ditugaskan (e.g. Gemini / Claude), dan aktivitas turn terkini.
* **Graph Tab & Export GIF:** Visualisasi topologi interaksi agen berbasis grafik terarah dengan kemampuan memutar ulang (*replay*) riwayat komunikasi serta mengekspornya ke format GIF animasi (`gif.js`).
* **Raw Tab:** Akses inspeksi transparan terhadap artefak *state machine* swarm (`members.json`, `board.jsonl`, `view.json`).

### 3. Protokol Eksekusi & Perintah Swarm

```bash
# 1. Memulai sesi Swarm baru di antarmuka chat
/swarm

# 2. Mengaktifkan antarmuka visual Swarm Board
# Buka menu header percakapan (+) -> pilih 'Swarm' untuk menampilkan sidecar pada Aux Pane.

# 3. Operasi Swarm Multi-Agent:
# - Briefing agen dilakukan secara publik di papan pesan dengan mention (@agent-name).
# - Agen memasuki mode hemat token (swarm_wait) saat menunggu giliran dan terbangun reaktif saat di-mention.
# - Pemisahan ruang kerja aman menggunakan Git Worktree ('share' workspace) untuk mencegah konflik file.
```

