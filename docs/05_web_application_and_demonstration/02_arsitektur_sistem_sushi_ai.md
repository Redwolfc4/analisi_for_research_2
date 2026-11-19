# 🏛️ ARSITEKTUR SISTEM APLIKASI WEB SUSHI AI — TAHAP 5G

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Dokumen:** Spesifikasi Arsitektur Sistem, Komunikasi REST API, & Desain Backend/Frontend  
**Tanggal:** 19 November 2026  
**Penulis:** Senior Fullstack Architect & Scientific ML Engineer (Rinna-chan)  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  

---

## 1. Diagram Arsitektur Menyeluruh

Arsitektur aplikasi Sushi AI dirancang menggunakan pola decoupled client-server (*Decoupled Scientific Fullstack Architecture*). Seluruh proses inferensi visi komputer dan komputasi nutrisi tetap berada di lingkungan Python (FastAPI) dengan memanfaatkan modul `sushi_ai` yang telah teruji, sementara antarmuka visual ditangani oleh Next.js 15 dengan TypeScript.

```mermaid
flowchart TD
    subgraph ClientLayer ["Client Layer (Browser)"]
        UI["Web Browser (Desktop / Mobile)"]
        CANVAS["Responsive SVG/Canvas BBox Overlay"]
        CONTROLS["Hyperparameter & Baseline Controls"]
    end

    subgraph FrontendApp ["Frontend Application (Next.js 15 + TypeScript)"]
        PAGES["App Router Pages (/studio, /methodology, /diagnostics)"]
        API_CLIENT["Type-Safe API Client (Fetch / TanStack Query)"]
        STATE["UI State Management (Image, Detections, Settings)"]
        EXPORT_UTIL["Client-Side Exporters (JSON, CSV, Canvas PNG)"]
    end

    subgraph BackendAPI ["Backend Service (FastAPI + Python 3.14)"]
        ROUTER["REST API Routers (/predict, /models/info, /nutrition)"]
        VALIDATOR["Pydantic v2 Request/Response Validation"]
        LIFESPAN["Lifespan Context Manager (Singleton Model Holder)"]
    end

    subgraph CoreResearchEngine ["Core Research Engine (sushi_ai Package)"]
        YOLO_SERVICE["YOLOv8n E2 Stage 2 Model (PyTorch / CUDA)"]
        BASELINE_ENGINE["BaselineCalorieEstimator (B0, B1, B2)"]
        MAPPING["Canonical Class Mapping (Private11)"]
        SCHEMA["USDA & MEXT Verified Nutrition Reference CSV"]
    end

    UI <--> PAGES
    PAGES <--> STATE
    STATE <--> CANVAS
    STATE <--> CONTROLS
    STATE <--> EXPORT_UTIL
    PAGES <--> API_CLIENT

    API_CLIENT <== "HTTP / JSON & Multipart (Port 8000)" ==> ROUTER
    ROUTER --> VALIDATOR
    VALIDATOR --> LIFESPAN
    LIFESPAN --> YOLO_SERVICE
    LIFESPAN --> BASELINE_ENGINE
    BASELINE_ENGINE --> MAPPING
    BASELINE_ENGINE --> SCHEMA
```

---

## 2. Desain Backend FastAPI (`apps/api`)

Backend FastAPI bertindak sebagai jembatan berkinerja tinggi antara antarmuka web dan model machine learning:

### 2.1 Struktur Direktori Backend
```
apps/api/
├── main.py                     # Inisialisasi FastAPI, CORS middleware, lifespan
├── core/
│   ├── config.py               # Pydantic Settings (MODEL_PATH, SCHEMA_PATH, PORT)
│   └── errors.py               # Custom Exception Handlers & HTTP error mapping
├── routers/
│   ├── inference.py            # POST /api/v1/predict (Core Image Inference)
│   ├── metadata.py             # GET /api/v1/models/info & /nutrition/classes
│   └── health.py               # GET /api/v1/health (Liveness & GPU status)
├── schemas/
│   ├── inference_request.py    # Skema validasi parameter query/form
│   └── inference_response.py   # Skema Pydantic v2 output prediksi & piring
└── services/
    ├── yolo_service.py         # Singleton wrapper model Ultralytics E2
    └── calorie_service.py      # Wrapper BaselineCalorieEstimator B0/B1/B2
```

### 2.2 Pola Singleton & Lifespan Management
Untuk menghindari overhead pemuatan bobot model (8.4 MB tensor PyTorch) pada setiap request HTTP, model YOLO dan referensi nutrisi dimuat **sekali saja saat server startup**:

```python
# Ilustrasi Arsitektur Lifespan pada apps/api/main.py
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Load canonical class mapping
    app.state.class_mapping = load_canonical_private11_mapping()
    # 2. Load verified nutrition schema
    app.state.estimator = BaselineCalorieEstimator(schema_path=settings.SCHEMA_PATH)
    # 3. Load YOLO E2 weights into VRAM/RAM (Singleton)
    app.state.yolo_model = YOLO(settings.MODEL_PATH)
    logger.info("Sushi AI Model & Engine initialized successfully.")
    yield
    # Cleanup saat shutdown
    del app.state.yolo_model
```

---

## 3. Spesifikasi Kontrak REST API

### 3.1 Endpoint Utama: `POST /api/v1/predict`
Menerima berkas gambar sushi dan parameter penyapuan inferensi, mengembalikan deteksi objek beserta dekonstruksi kalori B0, B1, dan B2.

- **Content-Type:** `multipart/form-data`
- **Request Fields:**
  - `image` (File, binary, wajib): Citra sushi dalam format JPG, PNG, atau WebP (maksimal 10 MB).
  - `conf_thresh` (float, opsional, default: `0.25`, rentang: `0.05` - `0.95`): Ambang batas kepercayaan YOLO.
  - `iou_thresh` (float, opsional, default: `0.50`, rentang: `0.10` - `0.90`): Ambang batas NMS overlap.
  - `containment_thresh` (float, opsional, default: `0.40`, rentang: `0.10` - `0.90`): Ambang batas supresi `gunkan_nori`.
  - `baseline_method` (string, opsional, default: `"B2"`, opsi: `"B0"`, `"B1"`, `"B2"`): Metode baseline kalori aktif.

- **Response Payload (JSON Structure Conforming to Phase 5E/5F Standards):**
```json
{
  "status": "SUCCESS",
  "image_metadata": {
    "filename": "private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg",
    "width": 640,
    "height": 640,
    "channels": 3,
    "inference_time_ms": 14.2
  },
  "parameters": {
    "model_checkpoint": "runs/sushi/E2_stage2_private11/weights/best.pt",
    "baseline_method": "B2",
    "conf_thresh": 0.25,
    "iou_thresh": 0.50,
    "containment_thresh": 0.40
  },
  "summary": {
    "total_pieces_detected": 7,
    "total_estimated_weight_g": 194.0,
    "total_estimated_kcal": 274.89,
    "baseline_method": "B2",
    "execution_status": "SUCCESS",
    "estimate_type": "RECIPE_DERIVED_PROXY",
    "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
    "has_unverified_assumptions": true,
    "has_missing_references": false,
    "ground_truth_status": "proxy_baseline_heuristic_not_ground_truth"
  },
  "baseline_comparison": {
    "b0_direct_total_kcal": null,
    "b0_coverage_pieces": "5/7",
    "b0_status": "INCOMPLETE_PLATE_COVERAGE",
    "b1_composite_total_kcal": 274.89,
    "b1_status": "DERIVED_FROM_B2",
    "b2_deconstructed_total_kcal": 274.89,
    "b2_status": "RECIPE_DERIVED_PROXY"
  },
  "detections": [
    {
      "detection_id": 1,
      "detected_class": "aburi_salmon_nigiri",
      "class_id": 0,
      "detection_confidence": 0.9388,
      "bbox": [142.5, 210.0, 245.2, 330.4],
      "estimated_quantity": 1,
      "reference_weight_g": 34.0,
      "estimated_kcal": 55.12,
      "contribution_to_total_kcal": 55.12,
      "excluded_from_total": false,
      "suppression_reason": null,
      "components_breakdown": {
        "shari_weight_g": 20.0,
        "shari_kcal": 26.0,
        "topping_weight_g": 14.0,
        "topping_name": "Atlantic salmon raw/seared",
        "topping_kcal": 29.12,
        "nori_weight_g": 0.0,
        "nori_kcal": 0.0,
        "sauce_weight_g": 0.0,
        "sauce_kcal": 0.0
      },
      "nutrition_provenance": "RECIPE_DERIVED_PROXY",
      "weight_provenance": "UNVERIFIED_PORTION_ASSUMPTION",
      "validity_status": "RECIPE_DERIVED_PROXY"
    }
  ],
  "warnings": []
}
```

### 3.2 Endpoint Metadata & Informasi Model
- `GET /api/v1/models/info`:
  Mengembalikan informasi versi checkpoint E2 Stage 2, arsitektur YOLOv8n, parameter pelatihan, metrik evaluasi (mAP50: 96.28%, mAP50-95: 74.03%), serta tanggal pelatihan.
- `GET /api/v1/nutrition/classes`:
  Mengembalikan daftar ke-11 kelas Private11 kanonis beserta dekonstruksi bahan gramasi standar, densitas energi per 100g, dan FDC/MEXT ID terkait.
- `GET /api/v1/health`:
  Mengembalikan status liveness probe, ketersediaan PyTorch CUDA GPU/CPU, VRAM terpakai, dan uptime server.

---

## 4. Desain Frontend Next.js 15 (`apps/web`)

### 4.1 Struktur Direktori Frontend
```
apps/web/
├── package.json                # Dependencies: react 19, next 15, lucide-react, tailwindcss
├── tsconfig.json               # Path alias @/* -> ./src/*
├── src/
│   ├── app/
│   │   ├── layout.tsx          # Scientific minimal header, nav, & methodology disclaimer
│   │   ├── page.tsx            # Main Studio: Upload & Analysis Workspace
│   │   ├── methodology/page.tsx # Dokumentasi USDA FDC, MEXT, & Formula B0/B1/B2
│   │   └── diagnostics/page.tsx # Panel Pengujian Sensitivitas & Parameter Sweeps
│   ├── components/
│   │   ├── common/             # Navbar, Footer, StatusBadge, ScientificBanner
│   │   ├── upload/             # Dropzone, ImagePreview, ValidationErrors
│   │   ├── visualizer/         # Canvas/SVG Bounding Box Renderer (Responsive)
│   │   ├── results/            # PlateSummaryCard, ItemBreakdownTable, BaselineComparisonCard
│   │   ├── controls/           # SensitivitySliders, BaselineSelector, ResetButton
│   │   └── export/             # ExportDropdown (JSON, CSV, Annotated Image)
│   ├── hooks/
│   │   ├── useSushiInference.ts # Custom hook untuk mutasi API & caching state
│   │   └── useResponsiveCanvas.ts # Sinkronisasi koordinat BBox terhadap resolusi layar
│   ├── types/
│   │   └── api.ts              # TypeScript interfaces identik dengan skema Pydantic
│   └── lib/
│       ├── api_client.ts       # HTTP fetch wrapper ke backend port 8000
│       └── export_helpers.ts   # Helper CSV download & JSON serializer
```

### 4.2 Presisi Transformasi Koordinat Bounding Box
Masalah umum pada antarmuka visi komputer berbasis web adalah pergeseran posisi bounding box ketika gambar beresolusi tinggi (misal $1920 \times 1080$ atau $640 \times 640$) ditampilkan secara responsif pada kontainer HTML dengan aspect ratio dinamis.

**Formulasi Pemetaan Skala Presisi:**
Misalkan citra asli memiliki dimensi lebar $W_{\text{orig}}$ dan tinggi $H_{\text{orig}}$.  
Elemen kontainer visualizer memiliki lebar render $W_{\text{rendered}}$ dan tinggi render $H_{\text{rendered}}$ dengan gaya `object-fit: contain`.

1. Rasio skala efektif ($S$) dan pergeseran offset ($O_x, O_y$):
   $$S = \min\left(\frac{W_{\text{rendered}}}{W_{\text{orig}}}, \frac{H_{\text{rendered}}}{H_{\text{orig}}}\right)$$
   $$O_x = \frac{W_{\text{rendered}} - (W_{\text{orig}} \cdot S)}{2}, \quad O_y = \frac{H_{\text{rendered}} - (H_{\text{orig}} \cdot S)}{2}$$

2. Pemetaan koordinat bounding box $[x_1, y_1, x_2, y_2]$ ke koordinat layar:
   $$x_{\text{screen}} = O_x + (x_1 \cdot S), \quad y_{\text{screen}} = O_y + (y_1 \cdot S)$$
   $$\text{width}_{\text{screen}} = (x_2 - x_1) \cdot S, \quad \text{height}_{\text{screen}} = (y_2 - y_1) \cdot S$$

Dengan rumus deterministik ini, bounding box dijamin menempel secara matematis 100% presisi pada objek sushi di layar smartphone, tablet, maupun layar monitor 4K.

---

## 5. Alur Data & Siklus Hidup Permintaan (Request Lifecycle)

```mermaid
sequenceDiagram
    autonumber
    actor User as Peneliti / Penguji
    participant UI as Next.js Web UI
    participant Canvas as Canvas BBox Engine
    participant API as FastAPI Backend
    participant YOLO as YOLOv8n E2 Service
    participant Cal as BaselineCalorieEstimator

    User->>UI: Drag-and-drop berkas gambar sushi (.jpg)
    UI->>UI: Validasi client-side (MIME type, max size 10MB)
    UI->>Canvas: Render preview gambar lokal
    User->>UI: Klik "Jalankan Inferensi" (atau auto-infer)
    UI->>API: POST /api/v1/predict (multipart/form-data: image, conf, iou, method)
    API->>API: Decode image via OpenCV BGR matrix
    API->>YOLO: model.predict(image, conf=tau_conf, verbose=False)
    YOLO-->>API: Raw BBoxes, Classes, Confidences
    API->>Cal: estimate_plate(detections, method="B2", iou_thresh, cont_thresh)
    Cal->>Cal: Hierarchical anti-double counting & component deconstruction
    Cal-->>API: Plate summary, item breakdown, 3D status flags
    API-->>UI: 200 OK (Structured JSON response)
    UI->>Canvas: Gambar BBox, label kelas, dan skor confidence di atas citra
    UI->>UI: Render tabel nutrisi, dekonstruksi gramasi, dan perbandingan B0/B1/B2
    User->>UI: Unduh Hasil (Export JSON / CSV)
    UI-->>User: File .json / .csv terunduh dengan metadata lengkap
```

---

## 6. Pengamanan Ilmiah & Status Tracking

Sesuai etika riset jurnal JOUTICA, sistem backend dan antarmuka web mengunci tiga dimensi status (*three-dimensional status tracking*) pada seluruh keluaran:
1. **Dimension 1 — Execution Status:** `SUCCESS` atau `FAILED` (ketercapaian proses teknis).
2. **Dimension 2 — Estimate Type:** `RECIPE_DERIVED_PROXY` (untuk B1/B2) atau `REFERENCE_BASED_ESTIMATE` (untuk B0). Tidak pernah disebut sebagai `PHYSICAL_MEASUREMENT`.
3. **Dimension 3 — Empirical Validation Status:** Terkunci permanen pada `NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH`.
4. **Missing References:** Kelas tanpa survei langsung pada B0 menghasilkan `null` dan berlabel `REFERENCE_UNAVAILABLE`, tidak pernah dipaksa menjadi 0.
5. **Component Subsumption:** Komponen `gunkan_nori` yang tumpang tindih diserap (*subsumed*) dengan status transparan `excluded_from_total = true` dan alasan `SUBSUMED_INTO_GUNKAN_DISH`.

