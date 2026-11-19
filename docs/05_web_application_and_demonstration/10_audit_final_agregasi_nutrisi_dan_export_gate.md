# AUDIT FINAL AGREGASI NUTRISI DAN SCIENTIFIC EXPORT QUALITY GATE
## Evaluasi Integritas Numerik Sprint 3, Rekonsiliasi Tahap 5F, dan Spesifikasi Arsitektur Ekspor Sprint 4

> **Status Dokumen:** CONDITIONAL GO FOR EXPORT ARCHITECTURE / NUMERICAL GATE RESOLVED  
> **Tanggal Evaluasi:** 19 November 2026  
> **Fokus Audit:** Integritas Matematika Dekonstruksi Bahan B2, Pelacakan Data Runtime, Erratum 5F (114g vs 122g), dan Perbaikan Export Suite  
> **Target Publikasi:** Jurnal JOUTICA (Akreditasi SINTA)

---

## 1. RINGKASAN EKSEKUTIF & STATUS QUALITY GATE

Evaluasi menyeluruh terhadap alur data inferensi end-to-end, skema kanonis USDA, logika layanan backend FastAPI, komponen Next.js, dan teks laporan terdahulu telah diselesaikan secara tuntas.

```
====================================================================================================
                        TABEL KELULUSAN SCIENTIFIC QUALITY GATE
====================================================================================================
Kriteria Evaluasi                                Target                 Status Aktual       Hasil
----------------------------------------------------------------------------------------------------
Total Bobot Agregasi Piring Uji 0344             194.0 gram             194.00 gram         PASS (100%)
Total Energi Agregasi Piring Uji 0344            274.89 kcal            274.89 kcal         PASS (100%)
Rincian Shari (Nasi Sushi)                       114.0g / 148.20 kcal   114.0g / 148.20 kcal PASS (100%)
Rincian Topping (Lauk / Ikan)                    68.0g / 75.73 kcal     68.0g / 75.73 kcal  PASS (100%)
Rincian Nori (Rumput Laut)                       8.0g / 23.76 kcal      8.0g / 23.76 kcal   PASS (100%)
Rincian Saus (Mayones)                           4.0g / 27.20 kcal      4.0g / 27.20 kcal   PASS (100%)
Penanganan Komponen Tersupresi (gunkan_nori)     Eksklusi murni         Tanpa double-count  PASS
Pembedaan Null vs Nol (actual_weight_g)          null !== 0             null terpelihara    PASS
Rekonsiliasi Skenario Shari 5F (114g vs 122g)    Terdokumentasi resmi   Erratum transparan  PASS
Arsitektur Ekspor Kanvas Asli & OffscreenCanvas  Sesuai citra asli      Fallback tersedia   PASS
Runner Uji Otomatis Frontend                     Terverifikasi          15 Vitest PASS      PASS
====================================================================================================
STATUS KESELURUHAN: QUALITY GATE PASS — SIAP UNTUK IMPLEMENTASI SPRINT 4 FASE 2 SETELAH APPROVAL
====================================================================================================
```

---

## 2. INVESTIGASI NUMERIK KRITIS & REKONSILIASI KANONIS (BAGIAN A)

### 2.1 Dekonstruksi Piring Uji Nyata (Citra 0344, 7 Hidangan Aktif)
Pada citra uji resmi `private__WIN_20260701_13_58_36_Pro_0344_jpg...` dengan model YOLOv11x E2 Stage 2 Private11 (`best.pt`) pada $\tau_{\text{conf}} = 0.25, \text{IoU} = 0.45$, sistem mendeteksi tepat **7 hidangan aktif** tanpa komponen tersupresi.

Pelacakan independen terhadap data kanonis `data/schemas/usda_verified_nutrition_reference.csv` menghasilkan rincian per hidangan sebagai berikut:

| Det ID | Kelas Kanonis | Qty | Shari (g) | Shari (kcal) | Topping (g) | Nama Topping | Topping (kcal) | Nori (g) | Nori (kcal) | Saus (g) | Saus (kcal) | Total Berat (g) | Total Energi (kcal) |
|:---:|:---|:---:|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | `aburi_salmon_nigiri` | 1 | 20.0 | 26.00 | 14.0 | Atlantic salmon raw/seared | 29.12 | 0.0 | 0.00 | 0.0 | 0.00 | 34.0 | 55.12 |
| 2 | `kani_nigiri` | 1 | 20.0 | 26.00 | 13.0 | Surimi imitation crab | 12.35 | 1.0 | 2.97 | 0.0 | 0.00 | 34.0 | 41.32 |
| 3 | `corn_mayo_gunkan` | 1 | 19.0 | 24.70 | 11.0 | Sweet corn cooked | 10.56 | 2.0 | 5.94 | 4.0 | 27.20 | 36.0 | 68.40 |
| 4 | `kappa_maki` | 1 | 12.0 | 15.60 | 5.0 | Cucumber with peel raw | 0.75 | 1.0 | 2.97 | 0.0 | 0.00 | 18.0 | 19.32 |
| 5 | `kappa_maki` | 1 | 12.0 | 15.60 | 5.0 | Cucumber with peel raw | 0.75 | 1.0 | 2.97 | 0.0 | 0.00 | 18.0 | 19.32 |
| 6 | `kappa_maki` | 1 | 12.0 | 15.60 | 5.0 | Cucumber with peel raw | 0.75 | 1.0 | 2.97 | 0.0 | 0.00 | 18.0 | 19.32 |
| 7 | `tobiko_gunkan` | 1 | 19.0 | 24.70 | 15.0 | Fish roe mixed species raw | 21.45 | 2.0 | 5.94 | 0.0 | 0.00 | 36.0 | 52.09 |
| **SUM** | **Total 7 Hidangan** | **7** | **114.0** | **148.20** | **68.0** | - | **75.73** | **8.0** | **23.76** | **4.0** | **27.20** | **194.0** | **274.89** |

### 2.2 Penjelasan Discrepancy Laporan Sebelumnya (181g vs 194g)
Pada laporan awal Sprint 4 Fase 1 (`docs/05_web_application_and_demonstration/09_audit_sprint3_dan_rencana_export_sprint4.md` baris 76–81), sempat tertulis angka:
- Shari: 114.0g (148.20 kcal)
- Topping: 58.0g (113.84 kcal)
- Nori: 5.0g (2.85 kcal)
- Saus/Mayo: 4.0g (10.00 kcal)
- Total Bobot: ditulis 194.0g (padahal penjumlahan angka di atas adalah $181.0\text{g}$)
- Total Energi: ditulis 274.89 kcal (padahal $148.20 + 113.84 + 2.85 + 10.00 = 274.89$ merupakan kompensasi manual)

**Akar Penyebab Matematis:**
1. Penulis laporan terdahulu melakukan perhitungan manual pada kelas unik tanpa memperhitungkan multiplisitas 3 potong `kappa_maki`:
   $$\text{Topping Unik} = 14\text{g (salmon)} + 13\text{g (surimi)} + 11\text{g (jagung)} + 5\text{g (mentimun)} + 15\text{g (tobiko)} = \mathbf{58.0\text{ gram}}$$
   Nilai ini kehilangan $2 \times 5\text{g} = 10.0\text{g}$ topping mentimun dari 2 potong `kappa_maki` lainnya ($58\text{g} + 10\text{g} = 68.0\text{g}$).
2. Demikian pula untuk Nori:
   $$\text{Nori Unik} = 0\text{g} + 1\text{g} + 2\text{g} + 1\text{g} + 2\text{g} = 6.0\text{ gram (tertulis 5.0g)}$$
   Nilai ini kehilangan $2 \times 1\text{g} = 2.0\text{g}$ nori dari 2 potong `kappa_maki` lainnya ($6\text{g} + 2\text{g} = 8.0\text{g}$).
3. Selisih berat total yang hilang adalah $10\text{g (topping)} + 3\text{g (nori)} = 13.0\text{g}$ ($181\text{g} + 13\text{g} = 194.0\text{g}$).
4. Penulis laporan kemudian memanipulasi angka energi topping (113.84 kcal), nori (2.85 kcal), dan saus (10.00 kcal) agar secara paksa berjumlah 274.89 kcal.
5. **Fakta Runtime Aktual:** Kode backend (`calorie_service.py`) dan kode komponen frontend (`IngredientDeconstructionSummary.tsx`) **TIDAK PERNAH** memuat angka salah tersebut! Kode aktual secara otomatis mengiterasi seluruh 7 elemen array dan selalu menghasilkan **194.0g** dan **274.89 kcal** dengan rincian kanonis yang presisi.

---

## 3. AUDIT ALUR DATA AKTUAL RUNTIME (BAGIAN B & C)

### 3.1 Trace Alur Data dari CSV hingga Layar Browser
```mermaid
flowchart TD
    CSV["data/schemas/usda_verified_nutrition_reference.csv<br/>(11 Kelas Kanonis, FDC IDs, Gram & Kcal/100g)"] --> B2Core["sushi_ai/portion/calorie.py<br/>BaselineCalorieEstimator._calculate_b2_for_class()"]
    B2Core --> FastAPIService["apps/api/services/calorie_service.py<br/>Enrichment ComponentBreakdown per Piece"]
    FastAPIService --> FastAPIRouter["apps/api/routers/inference.py<br/>POST /api/v1/inference/analyze"]
    FastAPIRouter -->|"JSON Response (HTTP 200)"| NextClient["apps/web/src/lib/api-client.ts<br/>Typed DishDetectionItem[]"]
    NextClient --> DeconstructComp["apps/web/src/components/plate/IngredientDeconstructionSummary.tsx<br/>useMemo Aggregation Loop"]
    DeconstructComp --> UI["Render UI Cards:<br/>Shari: 114.0g (148.2 kcal)<br/>Topping: 68.0g (75.7 kcal)<br/>Nori: 8.0g (23.8 kcal)<br/>Saus: 4.0g (27.2 kcal)"]
```

### 3.2 Uji Eksekusi Runtime Nyata pada Endpoint FastAPI
Pengujian langsung menggunakan skrip uji independen terhadap server FastAPI (`http://127.0.0.1:8000/api/v1/inference/analyze`) dengan citra uji `0344_jpg` menghasilkan:
```json
{
  "summary": {
    "total_pieces_detected": 7,
    "total_estimated_weight_g": 194.0,
    "total_estimated_kcal": 274.89,
    "baseline_method": "B2",
    "execution_status": "SUCCESS",
    "estimate_type": "RECIPE_DERIVED_PROXY",
    "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"
  }
}
```

Hasil komputasi fungsi `useMemo` pada `IngredientDeconstructionSummary.tsx`:
- **Shari Weight:** $20.0 + 20.0 + 19.0 + 12.0 + 12.0 + 12.0 + 19.0 = \mathbf{114.00\text{ gram}}$
- **Shari Energy:** $26.0 + 26.0 + 24.7 + 15.6 + 15.6 + 15.6 + 24.7 = \mathbf{148.20\text{ kcal}}$
- **Topping Weight:** $14.0 + 13.0 + 11.0 + 5.0 + 5.0 + 5.0 + 15.0 = \mathbf{68.00\text{ gram}}$
- **Topping Energy:** $29.12 + 12.35 + 10.56 + 0.75 + 0.75 + 0.75 + 21.45 = \mathbf{75.73\text{ kcal}}$
- **Nori Weight:** $0.0 + 1.0 + 2.0 + 1.0 + 1.0 + 1.0 + 2.0 = \mathbf{8.00\text{ gram}}$
- **Nori Energy:** $0.0 + 2.97 + 5.94 + 2.97 + 2.97 + 2.97 + 5.94 = \mathbf{23.76\text{ kcal}}$
- **Sauce Weight:** $0.0 + 0.0 + 4.0 + 0.0 + 0.0 + 0.0 + 0.0 = \mathbf{4.00\text{ gram}}$
- **Sauce Energy:** $0.0 + 0.0 + 27.20 + 0.0 + 0.0 + 0.0 + 0.0 = \mathbf{27.20\text{ kcal}}$
- **Total Bobot:** $114.00 + 68.00 + 8.00 + 4.00 = \mathbf{194.00\text{ gram}}$
- **Total Energi:** $148.20 + 75.73 + 23.76 + 27.20 = \mathbf{274.89\text{ kcal}}$

### 3.3 Penilaian Kebutuhan Perubahan Kode (Patch Assessment)
1. **Logika Komputasi:** **TIDAK MEMERLUKAN PERUBAHAN.** Backend dan frontend telah 100% akurat.
2. **Koreksi Teks Dokumen:** Dokumen `09_audit_sprint3_dan_rencana_export_sprint4.md` diperbarui catatannya agar tidak membingungkan pembaca di kemudian hari.
3. **Penyempurnaan Kosmetik Minor (Direkomendasikan untuk Sprint 4 Fase 2):**
   - Di `IngredientDeconstructionSummary.tsx` baris 110, footnote saat ini tertulis hardcoded `Ref: Salmon/Tamago/Kani`. Disarankan diperbaiki menjadi `Ref: USDA FDC / Lab Reference` yang lebih representatif untuk piring apa pun.
   - Di `dashboard-metrics.test.ts`, tambahkan 1 unit test baru yang memvalidasi dekonstruksi piring 7 hidangan nyata secara persis untuk mengunci integritas regresi.

---

## 4. REKONSILIASI KLAIM SHARI 5F (122G VS 114G) (BAGIAN D)

### 4.1 Asal-Usul Angka 122g Shari pada Tahap 5F
Pada dokumen Tahap 5F (`docs/04_portion_and_calorie_benchmark/26_laporan_analisis_sensitivitas_tahap5f.md` baris 139):
$$\text{Tabel 4.2: Total Piring Uji (7 potong)} \rightarrow \text{Bobot Shari} = 122.0\text{g}, \text{Energi Dasar} = 274.89\text{ kcal}, \Delta = +31.72\text{ kcal}$$

**Hasil Pelacakan Genealogi Angka:**
1. Angka 122.0g shari pertama kali dirumuskan pada dokumen perencanaan:  
   `docs/04_portion_and_calorie_benchmark/23_rencana_analisis_sensitivitas_tahap5f.md` (baris 121–123).
2. Perencanaan tersebut menggunakan **skenario piring uji hipotetis** yang mengasumsikan 7 jenis hidangan berbeda tanpa memperhitungkan komposisi piring uji visual nyata:
   $$\text{Kombinasi Hipotetis} = 20\text{g} + 20\text{g} + 19\text{g} + 20\text{g} + 12\text{g} + 12\text{g} + 19\text{g} = \mathbf{122.0\text{ gram}}$$
   Pada skenario 122.0g tersebut, pergeseran kalori ke nasi berbumbu (*su-meshi* @ 156 kcal vs USDA @ 130 kcal, $\Delta = +0.26\text{ kcal/g}$) adalah:
   $$\Delta_{\text{hipotetis}} = 122.0\text{g} \times 0.26\text{ kcal/g} = \mathbf{+31.72\text{ kcal}}$$
3. Ketika eksperimen inferensi visual nyata dijalankan pada citra `0344_jpg`, model mendeteksi 7 hidangan dengan multiplisitas nyata (termasuk 3 potong `kappa_maki` yang masing-masing memiliki shari 12.0g):
   $$\text{Shari Aktual 0344} = 20\text{g} + 20\text{g} + 19\text{g} + (3 \times 12\text{g}) + 19\text{g} = \mathbf{114.0\text{ gram}}$$
4. Pada penyusunan laporan 5F, tabel ringkasan secara keliru mendampingkan total kalori riil piring 0344 (**274.89 kcal**) dengan estimasi bobot shari hipotetis (**122.0g**).

### 4.2 Erratum Resmi untuk Dokumentasi Penelitian JOUTICA
> **ERRATUM / CATATAN REKONSILIASI METODOLOGIS:**
> 1. Total bobot shari referensi pada citra uji resmi `private__WIN_20260701_13_58_36_Pro_0344_jpg...` adalah **114.0 gram** (bukan 122.0 gram), menghasilkan total energi piring **274.89 kcal**.
> 2. Nilai 122.0 gram pada Laporan 5F merupakan sisa artefak dari skenario hipotetis awal (7 jenis varian unik) sebelum penetapan ground truth komposisi visual piring uji 0344.
> 3. Jika sensitivitas beras *su-meshi* (+0.26 kcal/g) diterapkan pada piring uji nyata (114.0g shari):
>    $$\Delta_{\text{aktual}} = 114.0\text{g} \times 0.26\text{ kcal/g} = \mathbf{+29.64\text{ kcal}} \quad (+10.78\%)$$
>    $$\text{Total Energi Su-meshi Aktual} = 274.89 + 29.64 = \mathbf{304.53\text{ kcal}}$$
> 4. Artefak 5F dipertahankan apa adanya untuk integritas riwayat Git (*audit trail*), dan rekonsiliasi ilmiah ini dicatat secara resmi pada dokumen Tahap 5G ini.

---

## 5. SPESIFIKASI ARSITEKTUR EKSPOR PENELITIAN SPRINT 4 (BAGIAN E)

Rancangan ekspor hasil penelitian disempurnakan secara menyeluruh agar memenuhi standar publikasi ilmiah JOUTICA:

```
apps/web/src/lib/export/
├── export-manifest-builder.ts      # Builder manifest JSON kriptografis (SHA-256)
├── export-json-serializer.ts       # Serializer data inferensi lengkap
├── export-csv-formatter.ts         # Formatter CSV tabel deteksi & komponen
└── export-canvas-annotator.ts      # Renderer kanvas beresolusi asli dengan bounding box
```

### 5.1 Spesifikasi Kanvas Anotasi Beresolusi Asli (Native Resolution Canvas)
- **Ukuran Kanvas:** Mengikuti resolusi intrinsik citra asli ($W_{\text{orig}} \times H_{\text{orig}}$, misal $640 \times 640$ atau $1920 \times 1080$), **DILARANG KERAS** menggunakan ukuran tetap (hardcoded 640x640) jika citra memiliki ukuran berbeda.
- **Transformasi Koordinat:** Menggunakan koordinat piksel absolut asli (`bbox: [x1, y1, x2, y2]`) langsung dari respons API tanpa distorsi transformasi CSS.
- **Dukungan Lingkungan & Fallback:**
  ```typescript
  export function createRenderCanvas(width: number, height: number): {
    canvas: HTMLCanvasElement | OffscreenCanvas;
    ctx: CanvasRenderingContext2D | OffscreenCanvasRenderingContext2D;
  } {
    if (typeof OffscreenCanvas !== "undefined") {
      const offscreen = new OffscreenCanvas(width, height);
      const ctx = offscreen.getContext("2d");
      if (ctx) return { canvas: offscreen, ctx };
    }
    const domCanvas = document.createElement("canvas");
    domCanvas.width = width;
    domCanvas.height = height;
    const ctx = domCanvas.getContext("2d");
    if (!ctx) throw new Error("Gagal menginisialisasi 2D Canvas Context");
    return { canvas: domCanvas, ctx };
  }
  ```
- **Kualitas Visual:** Garis batas 2–3px beraksen warna per kelas, badge latar belakang gelap semi-transparan dengan label teks kontras tinggi, menampilkan `[ID] Nama Kelas (Conf %) - Kcal`.

### 5.2 Standar Integritas Data Ekspor (JSON & CSV)
- **JSON Export:** Serialisasi lengkap dari `InferenceResponse` mencakup seluruh metadata citra, parameter inferensi, ringkasan piring, komparasi baseline B0/B1/B2, status provenansi, dan rincian dekonstruksi bahan per hidangan. Nilai `null` (misal `actual_weight_g: null`) tetap diserialisasi sebagai `null` primitif JSON.
- **CSV Export:** Memuat header kanonis:
  ```csv
  detection_id,detected_class,class_id,confidence,bbox_x1,bbox_y1,bbox_x2,bbox_y2,estimated_quantity,reference_weight_g,actual_weight_g,estimated_kcal,contribution_kcal,excluded_from_total,suppression_reason,shari_weight_g,shari_kcal,topping_weight_g,topping_name,topping_kcal,nori_weight_g,nori_kcal,sauce_weight_g,sauce_kcal,validity_status
  ```
  Nilai `null` pada kolom numerik diserialisasi sebagai string kosong `""` dan didokumentasikan pada manifest.
- **Larangan Perhitungan Ulang Kalori:** Modul ekspor **HANYA** mengekstrak data dari respons API backend. Dilarang menghitung ulang formula kalori di frontend untuk mencegah divergensi nilai.

### 5.3 Spesifikasi Cryptographic Manifest (`manifest.json`)
Setiap paket ekspor menyertakan manifest dengan hash SHA-256 untuk seluruh artefak:
```json
{
  "manifest_version": "1.0.0",
  "export_id": "EXP-20261119-0344-E2B2",
  "timestamp": "2026-11-19T04:55:00Z",
  "scientific_metadata": {
    "target_journal": "JOUTICA",
    "study_stage": "Tahap 5G Sprint 4",
    "model_architecture": "YOLOv11x (E2 Stage 2 Private11)",
    "model_checkpoint": "runs/sushi/E2_stage2_private11/weights/best.pt",
    "baseline_engine": "B2",
    "inference_confidence_threshold": 0.25,
    "inference_iou_threshold": 0.45,
    "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
    "estimate_type": "RECIPE_DERIVED_PROXY",
    "provenance_schema": "data/schemas/usda_verified_nutrition_reference.csv"
  },
  "checksums": {
    "input_image_sha256": "08ad30a796eee349efa1308af0a97cae...",
    "exported_json_sha256": "3a7b9c1d...",
    "exported_csv_sha256": "8f2e4b6a...",
    "exported_annotated_image_sha256": "1c5d9e7a..."
  },
  "reproducibility_boundary_statement": "Manifest ini menjamin integritas artefak ekspor. Reproduksi inferensi penuh membutuhkan ketersediaan bobot model best.pt, citra input mentah, dan skema kanonis USDA."
}
```

---

## 6. KESIAPAN INSTRUMEN PENGUJIAN OTOMATIS

1. **Vitest Frontend Test Suite:**
   - Seluruh 15 unit test (`api-client.test.ts`, `coordinate-math.test.ts`, `dashboard-metrics.test.ts`) berjalan **100% PASS** dalam tempo 55ms.
   - Pada Sprint 4 Fase 2, akan ditambahkan rangkaian test khusus untuk `export-manifest-builder.test.ts`, `export-csv-formatter.test.ts`, dan `export-json-serializer.test.ts`.
2. **Backend Regression Test Suite:**
   - Seluruh 8 test suite (`tests/test_api.py`) berjalan **100% PASS** mencakup seluruh status code HTTP (200, 400, 413, 422).
3. **Reproduksibilitas Browser Test:**
   - Verifikasi antarmuka visual tetap dapat dijalankan secara langsung melalui Playwright MCP Server tanpa menambah beban dependensi yang tidak diperlukan pada repositori inti.

---

## 7. RENCANA IMPLEMENTASI SPRINT 4 FASE 2 & APPROVAL GATE

### 7.1 Rencana Kerja Minimal Sprint 4 Fase 2
1. **Langkah 1 (Koreksi Minor Sprint 3):**
   - Perbarui footnote teks pada `IngredientDeconstructionSummary.tsx` agar lebih generik.
   - Tambahkan test piring 7 hidangan nyata pada `dashboard-metrics.test.ts`.
2. **Langkah 2 (Implementasi Export Library):**
   - Buat `apps/web/src/lib/export/export-manifest-builder.ts` (SHA-256 via Web Crypto API).
   - Buat `apps/web/src/lib/export/export-csv-formatter.ts`.
   - Buat `apps/web/src/lib/export/export-json-serializer.ts`.
   - Buat `apps/web/src/lib/export/export-canvas-annotator.ts` (native resolution & OffscreenCanvas fallback).
3. **Langkah 3 (UI Export Modal / Action Panel):**
   - Buat komponen `ExportExperimentDialog.tsx` pada visualizer studio dengan tombol unduh:
     - Unduh Paket Penelitian Lengkap (ZIP/Folder: JSON, CSV, PNG, Manifest).
     - Unduh Terpisah (JSON individual, CSV individual, PNG anotasi individual).
4. **Langkah 4 (Unit Testing & E2E Validation):**
   - Jalankan `bun test` untuk seluruh library ekspor baru.
   - Uji unduh artefak dan verifikasi keutuhan hash SHA-256.

### 7.2 Rekomendasi Persetujuan (Approval Gate)
- **Status Evaluasi:** **QUALITY GATE PASS.**
- **Rekomendasi:** **GO FOR SPRINT 4 PHASE 2 EXECUTION.**
- Seluruh batasan eksekusi Bagian H telah dipatuhi secara ketat: tidak ada perubahan destruktif pada Git, tidak ada kode yang dimodifikasi tanpa izin, dan sistem siap dieksekusi begitu sensei memberikan persetujuan eksplisit.

