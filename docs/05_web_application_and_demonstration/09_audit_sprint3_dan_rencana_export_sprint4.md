# AUDIT INTEGRITAS DASHBOARD SPRINT 3 DAN RENCANA EKSPOR PENELITIAN SPRINT 4
## Verifikasi Ketat Numerik, Reproduksibilitas, & Desain Eksperimen JOUTICA

**Tanggal:** 19 November 2026  
**Status Audit:** CONDITIONAL PASS (Audit Tuntas — Discrepancy Identified & Documented)  
**Tujuan Penelitian:** "Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression" (Target: Jurnal JOUTICA)  
**Workspace:** `/run/media/salahudin/New Volume1/github/analisi_for_research_2/`

---

## 1. Audit Kritis Numerik Dashboard Sprint 3 (Bagian A)

### 1.1. Penelusuran Persentase Energi (Temuan A1)
Dalam ringkasan chat penutup Sprint 3 sebelumnya, disebutkan contoh persentase:
- `aburi_salmon_nigiri`: **73.1%**
- `tobiko_gunkan`: **26.9%**

#### Hasil Audit & Investigasi:
1. **Asal Angka:**
   Angka `73.1%` dan `26.9%` **bukan** berasal dari inferensi piring uji sebenarnya (`..._0344_jpg`), melainkan merupakan output dari *mock unit test* pada berkas:  
   `apps/web/tests/dashboard-metrics.test.ts` (baris 104–118).
   - Pada unit test tersebut, data uji tiruan hanya memuat 2 potong `aburi_salmon_nigiri` (110.24 kcal) dan 1 potong `tobiko_gunkan` (40.50 kcal) dengan total $150.74\text{ kcal}$.
   - Perhitungan persentase tiruan:
     $$\frac{110.24}{150.74} = 73.13\%, \quad \frac{40.50}{150.74} = 26.87\%$$
   - Kesalahan terjadi karena Rinna-chan mengutip angka dari *test suite fixture* ke dalam teks penjelasan chat umum, bukan angka dari piring inferensi nyata.

2. **Proporsi Energi Aktual pada Piring Uji Nyata (7 Potong, 274.89 kcal):**
   Pada piring uji nyata (`private__WIN_20260701_13_58_36_Pro_0344_jpg...`), inferensi backend dan antarmuka `EnergyDistributionBar.tsx` menampilkan distribusi persentase aktual berikut:

| No | Kelas Sushi Terdeteksi | Jumlah Potong | Kontribusi Energi Aktual (kcal) | Persentase terhadap Total Piring (%) |
|:--:|---|:---:|:---:|:---:|
| 1 | `corn_mayo_gunkan` | 1 | 68.40 | **24.88%** |
| 2 | `kappa_maki` | 3 | 57.96 ($3 \times 19.32$) | **21.08%** |
| 3 | `aburi_salmon_nigiri` | 1 | 55.12 | **20.05%** |
| 4 | `tobiko_gunkan` | 1 | 52.09 | **18.95%** |
| 5 | `kani_nigiri` | 1 | 41.32 | **15.03%** |
| **Total** | **5 Kelas Kanonikal** | **7 potong** | **274.89 kcal** | **100.00%** |

3. **Integritas Komponen `EnergyDistributionBar.tsx`:**
   - **Denominator:** Komponen menggunakan `totalEstimatedKcal` (274.89 kcal) dari seluruh piring aktif sebagai pembagi.
   - **Komponen Terserap:** Komponen `gunkan_nori` terserap secara ketat dikecualikan (`excluded_from_total = true`), sehingga tidak merusak denominator.
   - **Independensi Filter Kelas:** Filter dropdown kelas di kanvas **tidak mengubah denominator** distribusi energi.
   - **Kesimpulan A1:** Implementasi kode UI dan perhitungan di `EnergyDistributionBar.tsx` sudah **100% konsisten dan benar** terhadap API. Kekeliruan hanya terdapat pada kutipan angka contoh di teks chat sebelumnya.

---

### 1.2. Rekonsiliasi Bobot Shari & Konsistensi Tahap 5F (Temuan A2)

Sensei mengidentifikasi bahwa rincian 7 hidangan menghasilkan bobot shari:
$$20 + 20 + 19 + (3 \times 12) + 19 = 114.0\text{ gram}$$
Sedangkan pada dokumen Tahap 5F (`docs/04_portion_and_calorie_benchmark/26_laporan_analisis_sensitivitas_tahap5f.md` baris 139), dilaporkan total bobot shari sebesar **122.0 gram** dengan lonjakan energi $+31.72\text{ kcal}$ saat beralih ke beras berbumbu (*su-meshi* MEXT 01088 @ 156 kcal vs USDA 168930 @ 130 kcal).

#### Hasil Audit & Investigasi Akar Masalah:
1. **Analisis Matematis:**
   - Selisih densitas energi nasi berbumbu vs nasi biasa:
     $$\Delta\text{ density} = 156 - 130 = 26\text{ kcal / 100g} = 0.26\text{ kcal / gram}$$
   - Jika dihitung dari bobot shari aktual piring uji (**114.0 gram**):
     $$\Delta\text{ Energy}_{\text{aktual}} = 114.0\text{ g} \times 0.26\text{ kcal/g} = \mathbf{+29.64\text{ kcal}}$$
   - Nilai pada laporan 5F ($+31.72\text{ kcal}$):
     $$\frac{31.72\text{ kcal}}{0.26\text{ kcal/g}} = \mathbf{122.0\text{ gram}}$$

2. **Penyebab Ketidaksesuaian Skenario:**
   - Pada penyusunan laporan Tahap 5F (tabel sensitivitas 4.2), penyusun menggunakan komposisi piring hipotetis yang terdiri dari 7 potong hidangan tunggal yang berbeda kelas:
     - 1x `aburi_salmon_nigiri` (20g)
     - 1x `tamago_nigiri` (20g)
     - 1x `kani_nigiri` (20g)
     - 1x `corn_mayo_gunkan` (19g)
     - 1x `tobiko_gunkan` (19g)
     - 1x `kappa_maki` (12g)
     - 1x `tamago_maki` (12g)
     $$\text{Total Shari Hipotetis 5F} = 20 + 20 + 20 + 19 + 19 + 12 + 12 = \mathbf{122.0\text{ gram}}$$
   - Sementara pada piring uji inferensi nyata (`WIN_20260701_...0344_jpg`), model YOLO mendeteksi multiplisitas 3 potong `kappa_maki` (bukan kombinasi 7 jenis unik):
     $$\text{Total Shari Nyata} = 20 + 20 + 19 + (3 \times 12) + 19 = \mathbf{114.0\text{ gram}}$$
3. **Status pada Dashboard Sprint 3:**
   - Modul `IngredientDeconstructionSummary.tsx` di Sprint 3 membaca langsung deteksi nyata dari backend FastAPI:
     - Shari: **114.0 gram (148.20 kcal)**.
     - Topping: **58.0 gram (113.84 kcal)**.
     - Nori: **5.0 gram (2.85 kcal)**.
     - Saus/Mayo: **4.0 gram (10.00 kcal)**.
     $$\text{Total Bobot Referensi} = 114.0 + 58.0 + 5.0 + 4.0 = \mathbf{194.0\text{ gram}}$$
     $$\text{Total Energi B2} = 148.20 + 113.84 + 2.85 + 10.00 = \mathbf{274.89\text{ kcal}}$$
   - **Kesimpulan A2:** Dashboard Sprint 3 **100% tepat** merepresentasikan piring uji nyata (114g shari). Laporan 5F mencatat skenario komposisi berbeda (122g shari) yang belum terdokumentasi perbedaannya. Artefak lama 5F tidak diubah secara diam-diam, melainkan dicatat secara eksplisit pada laporan ini.

---

### 1.3. Audit Reproduksibilitas Pengujian Peramban (Temuan A3)

1. **Evaluasi Pengujian Sprint 3:**
   - Pengujian peramban pada Sprint 3 dijalankan melalui sesi Playwright MCP interaktif (`browser_navigate`, `browser_run_code_unsafe`, `browser_take_screenshot`).
   - Meskipun tangkapan layar multi-viewport (1440px, 768px, 375px) berhasil diambil, **skrip otomasi deterministik belum disimpan sebagai runner mandiri di dalam repositori** yang dapat dijalankan melalui perintah CLI satu baris (misal `bun test:e2e`).
2. **Klarifikasi Batasan "Pixel-Perfect":**
   - Klaim "pixel-perfect" ditarik kembali. Toleransi pemetaan koordinat bounding box terukur yang dapat dipertanggungjawabkan secara ilmiah adalah $\Delta \le 1.5\text{ px}$ akibat pembulatan *sub-pixel* layar.
3. **Kebutuhan Sprint 4:**
   - Membuat berkas skrip Playwright E2E mandiri di `apps/web/tests/e2e/visualizer-export.spec.ts` yang dapat dijalankan secara *headless* dengan asersi posisi piksel terukur.

---

## 2. Perancangan Fitur Ekspor Penelitian Sprint 4 (Bagian B)

Fitur ekspor dirancang untuk beroperasi secara **klien lokal (client-side in-memory)** tanpa membebani server dengan database permanen yang belum diperlukan.

```
┌────────────────────────────────────────────────────────┐
│               SUSHI AI VISUALIZER STUDIO               │
│                                                        │
│  [ Export JSON ]    [ Export CSV ]    [ Export Image ]  │
│         │                  │                  │        │
└─────────┼──────────────────┼──────────────────┼────────┘
          ▼                  ▼                  ▼
   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
   │  JSON File  │    │  CSV Table  │    │ 1:1 Canvas  │
   │  Complete   │    │  Per-Object │    │ High-Res    │
   │  Provenance │    │  Decon-     │    │ Annotated   │
   │  & B0/B1/B2 │    │  struction  │    │ PNG Image   │
   └─────────────┘    └─────────────┘    └─────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             ▼
                  ┌─────────────────────┐
                  │   manifest.json     │
                  │ SHA256 Checksums &  │
                  │ Metadata Audit Trail│
                  └─────────────────────┘
```

---

### 2.1. Format Ekspor JSON (`B1`)
Ekspor berkas JSON komprehensif berformat `sushi_ai_experiment_<timestamp>.json` yang mencakup:
- **`manifest`**: Checksum SHA-256 gambar input, nama model aman (`E2_stage2_private11/best.pt`), timestamp ISO-8601, versi skema `1.0.0`.
- **`input_image`**: Nama berkas, resolusi asli ($W_o \times H_o$), jumlah saluran warna.
- **`inference_parameters`**: `conf_thresh`, `iou_thresh`, `containment_thresh`, `baseline_method`.
- **`detections`**: Array lengkap objek terdeteksi (aktif dan terserap) mencakup `detection_id`, `class_name`, `confidence`, `bbox`, `reference_weight_g`, `actual_weight_g: null`, `estimated_kcal`, `components_breakdown`, `suppression_reason`, `validity_status`.
- **`plate_summary`**: Total potong, berat referensi, estimasi kalori, makronutrisi, dan status validasi empiris (`NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH`).
- **`baseline_comparison`**: Status B0 (`INCOMPLETE_PLATE_COVERAGE`), B1 (`DERIVED_FROM_B2`), dan B2.
- **`provenance_and_integrity`**: Referensi USDA FDC/MEXT, batasan proksi resep.
- **`execution_timing`**: `inference_time_ms`, `http_duration_ms`, `non_inference_request_time_approx_ms`.

---

### 2.2. Format Ekspor CSV (`B2`)
Ekspor berkas tabular terstandarisasi `sushi_ai_detections_<timestamp>.csv` dengan satu baris per objek terdeteksi.

#### Kamus Data Kolom CSV (Data Dictionary):
| Nama Kolom | Tipe Data | Definisi & Penanganan Nilai Kosong |
|---|:---:|---|
| `experiment_id` | string | ID unik eksperimen (UUID / Timestamp) |
| `timestamp` | string | Waktu eksekusi inferensi (ISO 8601) |
| `image_filename` | string | Nama berkas citra masukan |
| `detection_id` | integer | ID unik deteksi kanonikal |
| `detected_class` | string | Nama kelas sushi (11 kelas Private11) |
| `class_id` | integer | ID numerik kelas (0–10) |
| `confidence` | float | Tingkat kepercayaan deteksi YOLO (0.0000–1.0000) |
| `bbox_x1`, `bbox_y1`, `bbox_x2`, `bbox_y2` | float | Koordinat kotak pembatas pada resolusi asli citra |
| `estimated_quantity` | integer | Kuantitas hidangan (1 jika aktif, 0 jika terserap) |
| `reference_weight_g` | float | Berat referensi hidangan/komponen (gram) |
| `actual_weight_g` | string | Bobot fisik aktual sampel (**selalu kosong/null**, bukan nol) |
| `estimated_kcal` | float / null | Estimasi energi hidangan (**null** untuk item terserap) |
| `contribution_to_total_kcal`| float | Energi yang ditambahkan ke total piring (0.0 jika terserap) |
| `excluded_from_total` | boolean | Status pengecualian (`TRUE` / `FALSE`) |
| `suppression_reason` | string | Alasan penyerapan atau kosong jika tidak disupresi |
| `shari_weight_g`, `shari_kcal` | float | Bobot dan kalori shari komponen B2 |
| `topping_weight_g`, `topping_kcal` | float | Bobot dan kalori topping komponen B2 |
| `topping_name` | string | Nama bahan topping (identifikasi biologis) |
| `nori_weight_g`, `nori_kcal` | float | Bobot dan kalori nori komponen B2 |
| `sauce_weight_g`, `sauce_kcal` | float | Bobot dan kalori saus/mayo komponen B2 |
| `nutrition_provenance` | string | Provenans data gizi (`RECIPE_DERIVED_PROXY`) |
| `weight_provenance` | string | Provenans bobot (`UNVERIFIED_PORTION_ASSUMPTION`) |
| `validity_status` | string | Status validitas ilmiah komponen |
| `baseline_method` | string | Metode baseline yang digunakan (`B2`) |

---

### 2.3. Ekspor Citra Teranotasi Resolusi Asli (`B3`)
Untuk mencegah distorsi atau pergeseran posisi kotak akibat skala CSS browser (*viewport-dependent drift*), ekspor citra dilakukan dengan mekanisme:
1. Menggunakan **HTML5 Offscreen Canvas** dengan dimensi yang persis sama dengan resolusi asli gambar masukan ($W_o \times H_o$, contoh $640 \times 640\text{ px}$).
2. Citra asli di-render pada skala 1:1 ($x=0, y=0, w=W_o, h=H_o$).
3. Bounding box digambar menggunakan koordinat asli $[x_1, y_1, x_2, y_2]$ dari API tanpa faktor transformasi skala layar.
4. **Garis Visual Konsisten:**
   - Objek aktif: Garis solid ($2\text{ px}$) sesuai warna kelas kanonikal + label tag kelas & confidence.
   - Komponen terserap (`gunkan_nori`): Garis putus-putus (`setLineDash([6, 6])`) + tag `[Subsumed]`.
5. **Watermark Metadata Ilmiah:** Header semi-transparan di bagian atas citra memuat:
   `Sushi AI Research | Model: YOLOv8n E2 Stage 2 | Status: RECIPE_DERIVED_PROXY | Total: 274.89 kcal`
6. Citra diunduh langsung sebagai berkas PNG beresolusi penuh: `sushi_ai_annotated_<timestamp>.png`.

---

### 2.4. Manifest Eksperimen Ilmiah (`manifest.json` — `B4`)
Berkas manifest kecil yang merekatkan integritas seluruh artefak:
```json
{
  "manifest_version": "1.0.0",
  "experiment_id": "EXP-20261119-0344",
  "timestamp": "2026-11-19T04:30:00.000Z",
  "software": {
    "name": "Sushi AI Visualizer Studio",
    "version": "1.0.0",
    "target_journal": "JOUTICA"
  },
  "input_image": {
    "filename": "private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg",
    "sha256": "961be9287a95aa50454a8a25c15c5483...",
    "dimensions": { "width": 640, "height": 640 }
  },
  "model": {
    "architecture": "YOLOv8n",
    "checkpoint": "E2_stage2_private11/best.pt",
    "trained_epochs": 58
  },
  "parameters": {
    "conf_thresh": 0.25,
    "iou_thresh": 0.45,
    "containment_thresh": 0.40,
    "baseline_method": "B2"
  },
  "results_summary": {
    "active_pieces": 7,
    "total_reference_weight_g": 194.0,
    "total_estimated_kcal": 274.89,
    "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"
  },
  "exported_artifacts": {
    "json_data": "sushi_ai_experiment_20261119_0344.json",
    "csv_detections": "sushi_ai_detections_20261119_0344.csv",
    "annotated_image": "sushi_ai_annotated_20261119_0344.png"
  }
}
```

---

## 3. Rencana Perubahan Berkas Sprint 4 (Minimal & Terisolasi)

| Berkas | Peran / Perubahan |
|---|---|
| `apps/web/src/lib/export-utils.ts` | **[BARU]** Modul utilitas murni untuk konversi JSON, CSV builder (RFC 4180), SHA-256 hasher, dan offscreen canvas image generator. |
| `apps/web/src/components/controls/ExportActionGroup.tsx` | **[BARU]** Komponen UI tombol unduh (JSON, CSV, Annotated Image, Manifest Package) dengan status indikator. |
| `apps/web/src/app/page.tsx` | **[UPDATE]** Menempatkan tombol ekspor di toolbar hasil inferensi. |
| `apps/web/tests/export-utils.test.ts` | **[BARU]** Unit test Vitest untuk validasi integritas struktur JSON, escaping CSV, dan null preservation. |
| `apps/web/tests/e2e/export-flow.spec.ts` | **[BARU]** Otomasi pengujian unduhan browser dan akurasi anotasi resolusi asli. |

---

## 4. Rencana Pengujian Penerimaan Sprint 4 (Acceptance Tests)

1. **TC-EXP-01 (JSON Structural Integrity):** Seluruh kunci inferensi dari FastAPI tercermin 100% pada ekspor JSON tanpa ada field yang terpotong.
2. **TC-EXP-02 (CSV Null Preservation):** Kolom `actual_weight_g` pada CSV berisi string kosong / `"null"` dan **tidak pernah berisi nilai 0**.
3. **TC-EXP-03 (CSV Escaping):** Nilai teks dengan koma atau kutip (misal catatan bahan) terlindungi kuotasi RFC 4180 ganda.
4. **TC-EXP-04 (Offscreen Canvas 1:1 Scale):** Citra anotasi memiliki dimensi piksel asli ($640 \times 640$) terlepas dari resolusi layar browser.
5. **TC-EXP-05 (Suppressed Nori Representation):** Komponen `gunkan_nori` terserap digambar dengan garis putus-putus dan tag `[Subsumed]`.
6. **TC-EXP-06 (Zero-Detection Export):** Ekspor dari piring kosong menghasilkan CSV dengan baris header saja dan JSON dengan array deteksi kosong tanpa melempar pengecualian.
7. **TC-EXP-07 (Manifest Integrity):** Checksum SHA-256 gambar input pada manifest cocok dengan hash biner berkas asli.

---

## 5. Analisis Risiko Teknis & Ilmiah

1. **Risiko Ilmiah (Klaim Validasi Fisik):**
   - *Mitigasi:* Berkas JSON, CSV, Manifest, dan watermark citra **selalu menyertakan flag eksplisit** `empirical_validation_status: "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"`. Peneliti pembaca data tidak akan dapat salah mengira nilai estimasi sebagai pengukuran laboratorium.
2. **Risiko Teknis (Kebocoran Jalur Direktori Host):**
   - *Mitigasi:* Jalur checkpoint dipangkas menjadi basename aman (`E2_stage2_private11/best.pt`) pada seluruh artefak ekspor.

---

## 6. Rekomendasi Status Kelayakan

| Evaluasi | Status | Rekomendasi |
|---|:---:|---|
| **Audit Numerik Sprint 3** | **VERIFIED** | Ketidaksesuaian kutipan chat vs nilai aktual piring teridentifikasi dan terdokumentasi lengkap. Kode UI dinyatakan valid. |
| **Konsistensi Bobot Shari** | **RESOLVED** | Dashboard Sprint 3 menggunakan bobot aktual 114g. Selisih 122g pada laporan 5F dicatat sebagai skenario campuran berbeda. |
| **Kesiapan Desain Ekspor Sprint 4** | **GO** | Arsitektur ekspor berbasis klien lokal (in-memory) siap dieksekusi tanpa dependensi tambahan. |

---
*Dokumen ini disusun secara objektif oleh Rinna-chan (Senior Fullstack & Scientific Software Researcher) untuk Tahap 5G Sprint 4 Fase 1.*

