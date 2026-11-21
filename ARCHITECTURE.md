# 🍣 Sushi AI Visualizer Studio — Architecture & Technical Blueprint

Welcome to the **Sushi AI Visualizer Studio** codebase. This document outlines the system architecture, directory boundaries, machine learning pipeline, data separation layers, and scientific principles governing the application.

---

## 1. System Overview & The Option C Architecture

Sushi AI addresses the **Zero Co-occurrence Anomaly** between commercial multi-piece sushi plate photography and individual raw ingredient datasets through **Option C Architecture**:

```
                       ┌──────────────────────────────┐
                       │  Public10 (Ingredient Data)  │
                       │ 10 Classes: Salmon, Nori...  │
                       └──────────────┬───────────────┘
                                      │ Pre-training (Stage 1)
                                      ▼
┌─────────────────────────┐    ┌──────────────────────────────┐
│ Base Ultralytics YOLOv8n├────► YOLOv8n E2 Stage 1 (Weights) │
└─────────────────────────┘    └──────────────┬───────────────┘
                                              │ Fine-tuning (Stage 2)
                                              ▼
┌─────────────────────────┐    ┌──────────────────────────────┐
│ Private11 (Plate Photo) ├────► YOLOv8n E2 Stage 2 (Weights) │
│ 11 Recipe Dish Classes  │    │ mAP50: 96.28% | 6.94 ms      │
└─────────────────────────┘    └──────────────┬───────────────┘
                                              │ Inference Detections
                                              ▼
                               ┌──────────────────────────────┐
                               │ Hierarchical Suppression     │
                               │ (IoU / Containment Thresh)   │
                               └──────────────┬───────────────┘
                                              │ Non-subsumed Dishes
                                              ▼
                               ┌──────────────────────────────┐
                               │ Calorie Estimation Baselines │
                               │ B0 (Direct) | B1 (Composite) │
                               │ B2 (USDA & MEXT Deconstruct) │
                               └──────────────────────────────┘
```

1. **Stage 1 (Public10):** Pre-trains feature representations for sushi ingredients and seafood toppings.
2. **Stage 2 (Private11):** Fine-tunes on real plate photography of 11 restaurant sushi classes.
3. **Hierarchical Suppression:** Suppresses duplicate ingredient detections (such as `gunkan_nori` wrappers inside `tobiko_gunkan` and `corn_mayo_gunkan`) using a containment overlap threshold ($0.40$).
4. **Tri-Baseline Calorie Formulation:**
   - **B0 (Direct Survey):** Whole dish fixed energy survey values.
   - **B1 (Composite Density):** Average dish energy density ($\text{kcal}/100\text{g}$) scaled by reference portion weight.
   - **B2 (Deconstructed Proxy):** Component summation of shari vinegar rice, protein topping, nori wrapper, and sauce using official USDA FoodData Central and MEXT Japan reference tables.

---

## 2. Codebase Directory Map

```
analisi_for_research_2/
├── ARCHITECTURE.md                  # This technical blueprint
├── backend/                         # FastAPI Python service & ML engine
│   ├── api/
│   │   ├── core/config.py           # Zero-dependency Settings & .env loader
│   │   ├── routers/
│   │   │   ├── health.py            # GET /api/v1/health
│   │   │   ├── model.py             # GET /api/v1/model/info (dynamic metadata)
│   │   │   └── inference.py         # POST /api/v1/inference/analyze (non-blocking)
│   │   └── schemas/                 # Strict Pydantic schemas (v2)
│   ├── machine_learning/            # High-level singleton wrappers (YOLO & Calorie)
│   ├── sushi_ai/                    # Core scientific Python packages
│   │   ├── detection/               # YOLO inference & post-processing
│   │   ├── portion/                 # Calorie baselines & deconstruction logic
│   │   └── training/                # Reproducible ML training pipelines (seed=42)
│   └── tests/                       # 57 automated unit & integration tests
├── configs/                         # Centralized YAML experiment configurations
├── data/schemas/                    # Nutrition reference CSV tables (USDA & MEXT)
├── docs/                            # In-depth scientific & developer documentation
│   ├── 01_pendahuluan/
│   ├── 02_kajian_pustaka_dan_teori/
│   ├── 03_metodologi_penelitian/
│   ├── 04_hasil_dan_pembahasan/
│   └── 05_web_application_and_demonstration/
├── frontend/                        # Next.js 16 (React 19) Visualizer Studio
│   ├── src/
│   │   ├── app/                     # App router pages (/, /dashboard, /dataset-model)
│   │   ├── components/              # Modular UI components
│   │   │   ├── controls/            # ImageDropzone, ParameterControlDrawer
│   │   │   ├── editorial/           # HeroSection, InteractiveDetectionPreview
│   │   │   ├── layout/              # SiteHeader, SiteFooter
│   │   │   ├── plate/               # Table, summary & comparison cards
│   │   │   ├── visualizer/          # SushiCanvasVisualizer
│   │   │   └── ui/                  # Button, Badge, Card primitives
│   │   ├── constants/               # Single source of truth invariants
│   │   │   ├── classes.ts           # Canonical classes, Hex colors, Tailwind tokens
│   │   │   ├── limits.ts            # 15MB file size limits & MIME validators
│   │   │   └── parameters.ts        # Default hyperparameters & slider bounds
│   │   ├── data/                    # Static content decoupled from components
│   │   │   ├── goldenPlateSample.ts # Golden Plate #0344 sample inspection data
│   │   │   └── sushiRecipes.ts      # 11 Private11 recipes & 10 Public10 components
│   │   ├── hooks/                   # useSushiInference hook
│   │   ├── stores/                  # Zustand client UI stores (useStudioStore.ts)
│   │   ├── lib/                     # api-client, coordinate-math, canvas exports
│   │   └── views/                   # AnalysisView, TrainDataView, DashboardView
│   └── tests/                       # Vitest unit suites (36 tests passing)
└── runs/sushi/                      # Model checkpoints (best.pt) & training logs
```

---

## 3. Data Separation & Invariant Constants

To prevent hardcoded data and color divergence across the visualizer and export engines, constants are centralized in `frontend/src/constants/`:

- **`constants/classes.ts`:** Single authoritative mapping for all 11 Private11 sushi classes. Unifies Hex color codes (used by `OffscreenCanvas` PNG export) and Tailwind CSS classes (used by live DOM overlays).
- **`constants/limits.ts`:** Centralized limits ($15\text{ MB}$, valid MIME types, valid extensions).
- **`constants/parameters.ts`:** Default inference hyperparameters (`confThresh: 0.25`, `iouThresh: 0.45`, `containmentThresh: 0.40`).
- **`data/sushiRecipes.ts`:** Deconstructed nutritional weights and references decoupled from view rendering components.
- **`data/goldenPlateSample.ts`:** Canonical Golden Plate #0344 ground truth ($194.0\text{ g}$, $274.89\text{ kcal}$).

### 3.1 Global Client UI State (Zustand)

Client-only UI state is decoupled from server responses using Zustand in `frontend/src/stores/useStudioStore.ts`:
- **Navigation & Layout:** Active tab (`dashboard`, `analysis`, `train-data`), responsive mobile/desktop sidebar collapse, and export dialog open/close states.
- **Interactive Inspection:** Synchronized `selectedDetectionId`, `hoveredDetectionId`, and `selectedClassFilter` across the canvas overlay, data breakdown table, and energy charts.
- **Strict Separation Principle:** Server response payloads remain encapsulated within the inference hook and native fetch abstraction; only UI view coordinates and user filters reside in Zustand.

---

## 4. Backend Concurrency & Worker Threadpool

FastAPI endpoints are defined as `async def`. Heavy CPU/GPU bound tasks—such as OpenCV buffer decoding, Ultralytics YOLO tensor operations, and nutrient deconstruction loops—are dispatched to FastAPI's background threadpool via:

```python
from fastapi.concurrency import run_in_threadpool

raw_detections, dur = await run_in_threadpool(
    yolo_service.predict,
    image_bgr=img_bgr,
    conf_thresh=conf_thresh,
)

plate_results = await run_in_threadpool(
    calorie_service.process_plate,
    raw_detections=raw_detections,
    method=baseline_method.value,
    iou_thresh=iou_thresh,
    containment_thresh=containment_thresh,
)
```

This ensures the `asyncio` event loop is never starved, allowing concurrent health checks, static asset serving, and cancellation signals to process immediately.

---

## 5. Nutrition Provenance & Scientific Integrity

> [!IMPORTANT]
> **Recipe-Derived Proxy (B2 Baseline):**  
> All calorie estimates calculated by this platform are deterministic proxies based on verified recipe deconstruction matched against official food composition databases:
> - **USDA FoodData Central (FDC SR Legacy)**
> - **MEXT Japan Standard Tables of Food Composition (8th Edition, 2020)**  
> This system does not claim to measure physical calories via direct bomb calorimetry. The `validityStatus: RECIPE_DERIVED_PROXY` flag is preserved across the entire stack.

---

## 6. Testing & Quality Gates

The repository is guarded by four regression gates:

1. **Frontend Unit Tests:** `cd frontend && bun run test` (36 Vitest unit tests passing).
2. **Frontend Static Typing:** `cd frontend && bun run typecheck` (`tsc --noEmit`, 0 errors).
3. **Frontend Production Build:** `cd frontend && bun run build` (Turbopack static compilation).
4. **Backend Test Suite:** `PYTHONPATH=.:backend backend/Env/bin/python -m unittest discover -s backend/tests` (57 unit & integration tests passing).

