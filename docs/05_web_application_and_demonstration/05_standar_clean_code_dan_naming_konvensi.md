# 📐 STANDAR CLEAN CODE, STRUKTUR PENAMAAN, & KOMPONEN REUSABLE SUSHI AI

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Dokumen:** Spesifikasi Arsitektur Clean Code, Konvensi Penamaan (Naming Conventions), & Dekomposisi Komponen Reusable  
**Tanggal:** 19 November 2026  
**Penulis:** Senior Fullstack Architect, UI/UX Designer, & Lead Software Engineer (Rinna-chan)  
**Target:** Aplikasi Web Demonstrasi & Evaluasi Ilmiah (Jurnal JOUTICA)  

---

## 1. Prinsip Dasar & Paradigma Clean Architecture

Aplikasi web Sushi AI dirancang dengan prinsip **Clean Code, Separation of Concerns (SoC), dan Single Responsibility Principle (SRP)**:
1. **Zero Logic Duplication:** Logika deteksi YOLO, anti-double counting, dan formula baseline kalori B0/B1/B2 **hanya ada satu sumber kebenaran (*single source of truth*)**, yaitu pada library inti Python `sushi_ai`. Frontend Next.js **tidak boleh menulis ulang formula kalori secara terpisah**.
2. **Keterbacaan & Keterprediksian (*Predictability*):** Struktur nama berkas, fungsi, dan variabel harus langsung mencerminkan makna semantik dan domain risetnya tanpa singkatan ambigu.
3. **Komponibilitas Tinggi (*High Composability*):** Komponen frontend dipecah menjadi unit-unit atomik dan molekular yang reusable, bebas efek samping, dan mudah diuji secara independen.
4. **Type-Safety Mutlak:** Seluruh komunikasi antarmuka dan backend terikat pada kontrak data bertipe ketat (Pydantic v2 di Python dan TypeScript interfaces di Next.js).

---

## 2. Standar Konvensi Penamaan (Strict Naming Conventions)

### 2.1 Backend Python (FastAPI & `sushi_ai`)

| Entitas Kode | Konvensi | Pola Format | Contoh Sah (Compliant) | Contoh Terlarang (Anti-pattern) |
|---|---|---|---|---|
| **Nama Berkas (*Files*)** | `snake_case.py` | `[domain]_[peran].py` | `inference_router.py`, `yolo_service.py`, `calorie_schemas.py` | `InferenceRouter.py`, `infer.py`, `stuff.py` |
| **Nama Kelas (*Classes*)** | `PascalCase` | Noun phrase deskriptif | `BaselineCalorieEstimator`, `PlatePredictionResponse`, `InferenceService` | `calorie_calc`, `YoloEngine`, `PlateRes` |
| **Nama Fungsi & Metode** | `snake_case` | Verb-first phrase | `estimate_plate_calories()`, `calculate_containment_ratio()`, `decode_image()` | `CalcCal()`, `do_pred()`, `process()` |
| **Nama Variabel** | `snake_case` | Jelas, spesifik unit | `total_estimated_kcal`, `reference_weight_g`, `conf_thresh`, `iou_thresh` | `k`, `w`, `res`, `data1`, `temp` |
| **Konstanta & Enum** | `UPPER_SNAKE_CASE` | Statis & terkunci | `CANONICAL_CLASSES`, `DEFAULT_IOU_THRESHOLD`, `MAX_IMAGE_SIZE_BYTES` | `defaultThreshold`, `classes`, `maxSize` |
| **Skema Pydantic** | `PascalCase` | Akhiran `Request` / `Response` | `PlateInferenceRequest`, `DishDetectionItem`, `NutritionSummaryResponse` | `ReqData`, `Output`, `JsonModel` |

### 2.2 Frontend TypeScript (Next.js 15 + React 19)

| Entitas Kode | Konvensi | Pola Format | Contoh Sah (Compliant) | Contoh Terlarang (Anti-pattern) |
|---|---|---|---|---|
| **Komponen React** | `PascalCase.tsx` | Noun phrase deskriptif | `SushiCanvasVisualizer.tsx`, `PlateSummaryCard.tsx`, `ImageDropzone.tsx` | `visualizer.tsx`, `drop_zone.tsx`, `Box.tsx` |
| **Custom Hooks** | `camelCase.ts` | Awalan `use` | `useSushiInference.ts`, `useResponsiveCanvas.ts`, `usePlateExport.ts` | `inferenceHook.ts`, `use_calc.ts`, `getDets.ts` |
| **Helper & Utility** | `kebab-case.ts` | Fungsi spesifik domain | `coordinate-math.ts`, `formatters.ts`, `export-helpers.ts` | `utils.ts`, `helpers.ts`, `misc.ts` |
| **Tipe & Interface** | `PascalCase` | Representasi data | `SushiDetection`, `PlateSummary`, `InferenceParameters`, `NutritionClass` | `IDetection`, `data_type`, `ResponseProps` |
| **Props Interface** | `PascalCase` | Nama komponen + `Props` | `SushiCanvasVisualizerProps`, `PlateSummaryCardProps` | `Props`, `VisualizerParams`, `DataProps` |
| **Event Handlers** | `camelCase` | Awalan `handle` / `on` | `handleImageUpload()`, `handleThresholdChange()`, `onDetectionSelect()` | `upload()`, `change()`, `click_btn()` |

### 2.3 Kontrak REST API & Payload JSON
- **URL Path:** `kebab-case` jamak atau aksi hierarkis:
  - `POST /api/v1/predict` (Inferensi gambar)
  - `GET /api/v1/models/info` (Metadata model E2)
  - `GET /api/v1/nutrition/classes` (Daftar kelas Private11)
  - `GET /api/v1/health` (Liveness probe)
- **JSON Keys:** `snake_case` (seragam dengan konvensi Python dan skema dataset riset):
  - `detection_id`, `detected_class`, `detection_confidence`, `reference_weight_g`, `estimated_kcal`, `estimate_type`.

---

## 3. Dekomposisi Komponen Reusable Frontend (`apps/web`)

Struktur komponen dirancang modular ke dalam 5 lapisan hierarki:

```
apps/web/src/components/
├── ui/                         # 🧱 Lapisan 1: Primitif UI Atomik (Headless / Accessible)
│   ├── Button.tsx              # Tombol standar dengan varian primary, secondary, ghost, danger
│   ├── Badge.tsx               # Badge status (success, warning, neutral, ruby, cyan)
│   ├── Slider.tsx              # Slider threshold numerik dengan tooltip nilai aktif
│   ├── Card.tsx                # Kontainer kartu slate dengan border halus
│   ├── Table.tsx               # Komponen tabel responsif dengan sortable header
│   └── Tooltip.tsx             # Pop-over tooltip penjelas istilah teknis
│
├── scientific/                 # 🔬 Lapisan 2: Komponen Domain Ilmiah (Research Specific)
│   ├── ScientificBanner.tsx    # Banner metodologi permanen (RECIPE_DERIVED_PROXY warning)
│   ├── StatusProvenancePill.tsx# Pill indikator status validitas (VERIFIED vs UNVERIFIED)
│   ├── MacroNutrientBar.tsx    # Visualisasi bar rasio kalori per komponen (Shari/Neta/Sauce)
│   └── MethodologyCard.tsx     # Kartu penjelasan FDC ID USDA dan standar MEXT
│
├── visualizer/                 # 🖼️ Lapisan 3: Mesin Visualisasi Citra & Bounding Box
│   ├── SushiCanvasVisualizer.tsx# Visualizer kanvas utama (menangani scaling matematis)
│   ├── BoundingBoxOverlay.tsx  # Layer SVG/Canvas yang menggambar box & label responsif
│   └── VisualizerToolbar.tsx   # Toolbar kontrol toggle label, confidence, dan grid
│
├── plate/                      # 🍣 Lapisan 4: Analisis Piring & Dekonstruksi Nutrisi
│   ├── PlateSummaryCard.tsx    # Kartu ringkasan total kalori, berat, dan jumlah potong
│   ├── PlateBreakdownTable.tsx # Tabel rincian interaktif dengan dekonstruksi per potong
│   ├── ItemDetailModal.tsx     # Modal pop-up rincian bahan (Shari 20g, Neta 14g, Mayo 4g)
│   └── BaselineComparisonCard.tsx# Kartu komparasi berdampingan B0 vs B1 vs B2
│
└── controls/                   # 🎛️ Lapisan 5: Panel Kontrol & Ekspor
    ├── ParameterControlDrawer.tsx# Drawer slider tau_conf, tau_iou, dan tau_containment
    ├── BaselineSelector.tsx    # Radio group pemilihan metode B0, B1, atau B2
    ├── ImageDropzone.tsx       # Area seret-dan-lepas berkas gambar dengan validasi
    └── ExportButtonGroup.tsx   # Tombol unduh CSV, JSON, dan citra beranotasi
```

---

## 4. Spesifikasi Kontrak Tipe TypeScript (`src/types/api.ts`)

Seluruh tipe data frontend didefinisikan secara eksplisit untuk menjamin integritas data:

```typescript
/**
 * Kontrak tipe TypeScript untuk hasil inferensi Sushi AI (Tahap 5G).
 * Merefleksikan skema Pydantic v2 backend secara 100% presisi.
 */

export type BaselineMethod = "B0" | "B1" | "B2";

export type ExecutionStatus = "SUCCESS" | "FAILED";
export type EstimateType = "RECIPE_DERIVED_PROXY" | "REFERENCE_BASED_ESTIMATE" | "HYPOTHETICAL_STRESS_TEST";
export type EmpiricalValidationStatus = "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH";
export type ValidityStatus = "RECIPE_DERIVED_PROXY" | "VERIFIED_COMPARABLE_REFERENCE" | "AMBIGUOUS_COMPONENT" | "REFERENCE_UNAVAILABLE";

export interface ComponentBreakdown {
  shari_weight_g: number;
  shari_kcal: number;
  topping_weight_g: number;
  topping_name: string;
  topping_kcal: number;
  nori_weight_g: number;
  nori_kcal: number;
  sauce_weight_g: number;
  sauce_kcal: number;
}

export interface SushiDetection {
  detection_id: number;
  detected_class: string;
  class_id: number;
  detection_confidence: number;
  bbox: [number, number, number, number]; // [x1, y1, x2, y2] pada koordinat asli
  estimated_quantity: number;
  reference_weight_g: number;
  estimated_kcal: number | null;
  contribution_to_total_kcal: number;
  excluded_from_total: boolean;
  suppression_reason: string | null;
  components_breakdown: ComponentBreakdown | null;
  nutrition_provenance: string;
  weight_provenance: string;
  validity_status: ValidityStatus;
}

export interface PlateSummary {
  total_pieces_detected: number;
  total_estimated_weight_g: number;
  total_estimated_kcal: number | null;
  baseline_method: BaselineMethod;
  execution_status: ExecutionStatus;
  estimate_type: EstimateType;
  empirical_validation_status: EmpiricalValidationStatus;
  has_unverified_assumptions: boolean;
  has_missing_references: boolean;
  ground_truth_status: string;
}

export interface BaselineComparison {
  b0_direct_total_kcal: number | null;
  b0_coverage_pieces: string;
  b0_status: string;
  b1_composite_total_kcal: number | null;
  b1_status: string;
  b2_deconstructed_total_kcal: number;
  b2_status: string;
}

export interface PlateInferenceResponse {
  status: ExecutionStatus;
  image_metadata: {
    filename: string;
    width: number;
    height: number;
    channels: number;
    inference_time_ms: number;
  };
  parameters: {
    model_checkpoint: string;
    baseline_method: BaselineMethod;
    conf_thresh: number;
    iou_thresh: number;
    containment_thresh: number;
  };
  summary: PlateSummary;
  baseline_comparison: BaselineComparison;
  detections: SushiDetection[];
  warnings: string[];
}
```

---

## 5. Daftar Aturan & Anti-Pattern yang Wajib Dihindari

1. **Dilarang Menulis Ulang Formula Kalori di Frontend:**
   - ❌ *Salah:* `const kcal = piece.weight * 1.45;` di file React.
   - ✅ *Benar:* Menampilkan `detection.estimated_kcal` yang dihitung langsung oleh `sushi_ai.portion.calorie`.
2. **Dilarang Menggunakan Angka Ajaib (*Magic Numbers*):**
   - ❌ *Salah:* `if (iou > 0.5) ...`
   - ✅ *Benar:* `const DEFAULT_IOU_THRESHOLD = 0.50;`
3. **Dilarang Mengabaikan Nilai Kosong (*Null Handling*):**
   - ❌ *Salah:* Menampilkan `0 kcal` jika nilai `estimated_kcal` adalah `null`.
   - ✅ *Benar:* Menampilkan `REFERENCE_UNAVAILABLE` atau badge `Incomplete`.
4. **Dilarang Menggunakan Komponen Raksasa Serba Bisa (*God Components*):**
   - ❌ *Salah:* Menyatukan dropzone, canvas rendering, kalkulasi nutrisi, dan ekspor CSV dalam satu file `App.tsx` 1.000 baris.
   - ✅ *Benar:* Memisahkan ke dalam struktur atomik `apps/web/src/components/` sesuai lapisan di Bab 3.

