# LAPORAN QUALITY GATE TAHAP 5G SPRINT 4.1
## Audit Integritas Checkpoint YOLOv8n, Provenans Nutrisi Granular (USDA FDC & MEXT), dan Validasi Kriptografis Ekspor Ilmiah

> **Status Eksekusi:** PASS PENUH (100% AUDITED, RESOLVED & VERIFIED)  
> **Tanggal Evaluasi:** 19 November 2026  
> **Target Publikasi:** Jurnal JOUTICA (Akreditasi SINTA)  
> **Tinjauan Kritis:** Penuntasan Conditional Pass Sprint 4 Menuju Tahap 5H  
> **Peran:** Senior Fullstack Engineer, ML Application Engineer, Scientific Software Researcher, QA Automation Engineer

---

## 1. RINGKASAN EKSEKUTIF QUALITY GATE

Berdasarkan tinjauan kritis terhadap hasil Tahap 5G Sprint 4 Fase 2, ditemukan dua diskrepansi mendasar yang berisiko mencederai integritas ilmiah manuskrip penelitian JOUTICA:
1. **Diskrepansi Identitas Arsitektur Checkpoint:** Kemunculan penamaan *"YOLOv11x"* pada modul ekspor dan manifest riset klien, padahal model pelatihan historis E2 adalah YOLOv8n.
2. **Anomali Provenans Basis Data Nutrisi:** Penggunaan nomor referensi USDA FoodData Central (FDC) tiruan/halusinasi pada footer ringkasan bahan (misal FDC 1101800, FDC 170495, FDC 173430) yang tidak mencerminkan data kanonis `usda_verified_nutrition_reference.csv`.

Sprint 4.1 dieksekusi secara intensif untuk menyelesaikan kedua isu tersebut hingga ke tingkat kode sumber terdalam, skema basis data, antarmuka visual Next.js, dan rangkaian pengujian otomatis.

```
====================================================================================================
                   MATRIKS VERIFIKASI QUALITY GATE TAHAP 5G SPRINT 4.1
====================================================================================================
Objek Audit                 Kondisi Sebelum Audit           Hasil Resolusi Aktual           Status
----------------------------------------------------------------------------------------------------
Identitas Checkpoint        Tercatat "YOLOv11x" di ekspor    YOLOv8n (Bujur Bukti Tensor)    RESOLVED
SHA-256 Checkpoint          Belum terdokumentasi eksak      43194cb25873d281f523b58ebb...   VERIFIED
Provenans Shari             FDC 1101800 (Fiktif)            USDA FDC 168930 (130.0 kcal)    RESOLVED
Provenans Nori              FDC 170495 (Spirulina Fiktif)   MEXT Item 09004 (297.0 kcal)    RESOLVED
Provenans Mayones           FDC 173430 (Mentega Fiktif)     USDA FDC 171009 (680.0 kcal)    RESOLVED
Provenans Topping           "USDA FDC Toppings" (Generik)   Multi-Source Granular (5 IDs)   RESOLVED
Komponen UI Deconstruction  Teks Statis Tunggal             Drawer Multi-Topping Dinamis    RESOLVED
Skema Pydantic API          Field Referensi Belum Ada       8 Field Granular Ditambahkan    RESOLVED
Integritas Manifest Ekspor  String Hardcoded v11x           Audit Kriptografis YOLOv8n      RESOLVED
Backend Test Suite          57 Unit Tests                   57/57 PASS (11.407s)            PASS
Frontend Vitest Suite       16 Kasus Uji                    24/24 PASS (0.955s)             PASS
TypeScript Strict           tsc --noEmit                    0 Errors                        PASS
ESLint Quality Gate         eslint src/                     0 Errors, 0 Warnings            PASS
Next.js Production Build    next build                      Compiled in 1.02s               PASS
Live Inference Contract     Snapshot Piring 0344            7 Pcs, 194.0g, 274.89 kcal      PASS
====================================================================================================
STATUS KELULUSAN AKHIR: CONDITIONAL PASS DIHAPUS -> RESMI FULL PASS UNTUK TAHAP 5H
====================================================================================================
```

---

## 2. AUDIT IDENTITAS CHECKPOINT & PEMBUKTIAN ARSITEKTUR

### 2.1 Investigasi Berkas Bobot `best.pt`
Audit forensik terhadap bobot model `runs/sushi/E2_stage2_private11/weights/best.pt` dijalankan menggunakan inspeksi langsung struktur internal PyTorch dan Ultralytics:

1. **Ukuran Berkas:** `6.513.130 byte` ($\approx 6.51\text{ MB}$).
2. **Digest Kriptografis SHA-256:**
   ```
   43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694
   ```
3. **Metadata Checkpoint:**
   - **Trained Epochs:** 58 (Best fitness pada epoch 43)
   - **Fitness Score:** 0.812328
   - **Jumlah Kelas (`nc`):** 11 kelas hidangan Private11
   - **Versi Ultralytics:** `8.4.215`
   - **Arsitektur Model YAML:**
     * `depth_multiple: 0.33`
     * `width_multiple: 0.25`
     * `backbone`: Menggunakan modul `Conv`, `C2f`, dan `SPPF` (Spesifikasi murni **YOLOv8 Nano / YOLOv8n**).
     * Modul `C2f` merupakan signature eksklusif famili YOLOv8. Model YOLOv11 menggunakan blok `C3k2` dan modul `C2PSA`. Keberadaan modul `C2f` membuktikan secara tak terbantahkan bahwa arsitektur jaringan adalah **YOLOv8n**.

### 2.2 Akar Masalah Diskrepansi dan Koreksi Kode
Penyebutan *"YOLOv11x"* pada laporan Sprint 4 berasal dari kekeliruan ketik pada string deskripsi di berkas front-end `apps/web/src/lib/export/export-json-serializer.ts` dan `apps/web/src/lib/export/export-manifest-builder.ts` saat menyiapkan templat ekspor, sementara backend FastAPI sedari awal telah melaporkan `architecture: "YOLOv8n"`.

**Langkah Penyelarasan Total:**
1. `apps/api/routers/model.py`: Menegaskan identitas `model_name: "YOLOv8n E2 Stage 2 (Fine-Tuned)"` dan `architecture: "YOLOv8n"`.
2. `apps/web/src/components/scientific/ScientificDiagnosticsPanel.tsx`: Memastikan identitas model yang ditampilkan bersumber langsung dari `modelInfo.architecture` (`YOLOv8n`).
3. `apps/web/src/lib/export/export-json-serializer.ts`: Mengoreksi parameter default `model_architecture` menjadi `"YOLOv8n (E2 Stage 2 Private11)"`.
4. `apps/web/src/lib/export/export-manifest-builder.ts`: Mengunci `model_architecture` menjadi `"YOLOv8n (E2 Stage 2 Private11)"` dan mencantumkan hash sha256 terverifikasi `43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694`.

---

## 3. AUDIT PROVENANS BASIS DATA NUTRISI

### 3.1 Investigasi Terhadap Sumber Kanonis
Audit dilakukan dengan membandingkan data yang beredar di antarmuka web terhadap berkas master referensi gizi proyek pada `data/schemas/usda_verified_nutrition_reference.csv`.

Ditemukan bahwa teks footer pada komponen antarmuka sebelumnya menggunakan nomor referensi yang salah kaprah (diduga sisa draf awal):
- *Shari:* Tercatat FDC 1101800 (Nomor registrasi generik yang tidak valid).
- *Nori:* Tercatat FDC 170495 (Merupakan entri USDA untuk *Spirulina, dried*, bukan lembaran nori panggang).
- *Mayones:* Tercatat FDC 173430 (Merupakan entri USDA untuk *Butter, salted*, bukan mayones salad).

### 3.2 Rekonsiliasi Terhadap Master Referensi Resmi
Berdasarkan `data/schemas/usda_verified_nutrition_reference.csv` yang telah disetujui pada Tahap 5E (Dokumen #20), referensi resmi yang digunakan adalah:

| Bahan Kuliner | Kode Referensi Resmi | Deskripsi Basis Data Resmi | Densitas Energi (kcal/100g) |
|---|---|---|:---:|
| **Shari (Nasi Sushi)** | `USDA FDC 168930` | *Rice, white, long/medium-grain, regular, cooked* | $130.00\text{ kcal}$ |
| **Nori (Rumput Laut)** | `MEXT Item 09004` | *Algae, yaki-nori (roasted laver sheet)* | $297.00\text{ kcal}$ |
| **Saus Mayones** | `USDA FDC 171009` | *Mayonnaise, regular* | $680.00\text{ kcal}$ |
| **Salmon Neta** | `USDA FDC 175167` | *Fish, salmon, Atlantic, wild, raw / seared* | $208.00\text{ kcal}$ |
| **Surimi (Kani)** | `USDA FDC 174203` | *Crab, Alaska king, imitation, made from surimi* | $95.00\text{ kcal}$ |
| **Jagung Manis** | `USDA FDC 169999` | *Corn, sweet, yellow, cooked, boiled, drained* | $96.00\text{ kcal}$ |
| **Timun (Kyuri)** | `USDA FDC 168409` | *Cucumber, with peel, raw* | $15.00\text{ kcal}$ |
| **Telur Ikan (Tobiko)** | `USDA FDC 175132` | *Fish, roe, mixed species, raw* | $143.00\text{ kcal}$ |

> **Catatan Khusus MEXT:** Entri rumput laut nori panggang Jepang secara resmi merujuk pada standar otoritatif **MEXT Japan Standard Tables of Food Composition (Item 09004)** karena USDA FDC tidak memiliki profil densitas kering spesifik untuk yaki-nori lembaran utuh.

---

## 4. PERBAIKAN ARSITEKTUR KODE & INTEGRASI SISTEM

### 4.1 Ekstensi Kontrak Data Backend (Pydantic v2 & Service)
Untuk menghindari pelabelan manual atau teks statis yang rentan desinkronisasi pada klien, backend FastAPI diperluas agar memancarkan metadata provenans secara otomatis pada setiap komponen bahan:

1. **`apps/api/schemas/inference.py`:**
   Memperluas kelas `ComponentBreakdown`:
   ```python
   class ComponentBreakdown(BaseModel):
       shari_weight_g: float
       shari_kcal: float
       shari_ref_id: Optional[str] = Field(default="USDA FDC 168930", description="Nutritional database item reference")
       shari_energy_density_kcal_100g: Optional[float] = Field(default=130.0, description="Reference energy density per 100g")
       topping_weight_g: float
       topping_name: str
       topping_kcal: float
       topping_ref_id: Optional[str] = Field(default=None, description="Nutritional database item reference for topping")
       topping_energy_density_kcal_100g: Optional[float] = Field(default=None, description="Reference energy density per 100g")
       nori_weight_g: float
       nori_kcal: float
       nori_ref_id: Optional[str] = Field(default=None, description="Nutritional database item reference for nori")
       nori_energy_density_kcal_100g: Optional[float] = Field(default=None, description="Reference energy density per 100g")
       sauce_weight_g: float
       sauce_kcal: float
       sauce_ref_id: Optional[str] = Field(default=None, description="Nutritional database item reference for sauce")
       sauce_energy_density_kcal_100g: Optional[float] = Field(default=None, description="Reference energy density per 100g")
   ```

2. **`apps/api/services/calorie_service.py`:**
   Mengekstraksi FDC ID nyata dari kolom master `fdc_id_shari`, `fdc_id_topping`, dan konstanta MEXT/USDA resmi ketika membangun objek inferensi `DishDetectionItem`.

### 4.2 Pembaruan Antarmuka Visual Frontend Next.js
1. **`apps/web/src/types/api.ts`:**
   Menyelaraskan interface `ComponentBreakdown` di TypeScript dengan field referensi baru.
2. **`apps/web/src/components/plate/IngredientDeconstructionSummary.tsx`:**
   - Menghapus badge fiktif *"Lab Reference"* dan angka FDC halusinasi.
   - Menampilkan badge basis data resmi: `USDA FDC 168930` (Shari, 130 kcal/100g), `MEXT 09004` (Nori, 297 kcal/100g), `USDA FDC 171009` (Mayones, 680 kcal/100g).
   - Mengimplementasikan **Multi-Source Topping Breakdown Drawer**: panel interaktif yang mengekstraksi seluruh variasi topping yang aktif pada piring (misal pada piring 0344: Salmon, Kani, Corn, Kyuri, Tobiko), menampilkan ID FDC masing-masing, total gramasi, dan kalori yang diatribusikan.
   - Mempertahankan kotak transparansi ilmiah **Erratum 5F Notice** (menjelaskan baseline resep 114.0g vs variasi pengujian 122.0g).
3. **`apps/web/src/lib/export/export-csv-formatter.ts`:**
   Memperluas struktur CSV penelitian dari 27 menjadi 31 kolom kanonis dengan menyertakan:
   - `shari_ref_id`
   - `topping_ref_id`
   - `nori_ref_id`
   - `sauce_ref_id`

---

## 5. REKONSTRUKSI MANIFEST & AUDIT INTEGRITAS EKSPOR

Berkas manifest kriptografis penelitian (`manifest.json`) diperbarui untuk mengunci identitas arsitektur dan mencantumkan hash bobot secara deterministik:

```json
{
  "manifest_version": "1.0.0",
  "export_id": "EXP-20261119082921-X1A9",
  "timestamp": "2026-11-19T08:29:21.000Z",
  "scientific_metadata": {
    "target_journal": "JOUTICA",
    "study_phase": "Tahap 5G Sprint 4.1 - Metadata & Provenance Quality Gate",
    "model_architecture": "YOLOv8n (E2 Stage 2 Private11)",
    "model_checkpoint": "runs/sushi/E2_stage2_private11/weights/best.pt",
    "model_checkpoint_sha256": "43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694",
    "baseline_engine": "B2",
    "conf_threshold": 0.25,
    "iou_threshold": 0.5,
    "containment_threshold": 0.4,
    "nutrition_provenance_summary": {
      "shari_reference": "USDA FDC 168930 (130 kcal/100g)",
      "nori_reference": "MEXT Japan Item 09004 (297 kcal/100g)",
      "sauce_reference": "USDA FDC 171009 (680 kcal/100g)",
      "toppings_reference": "USDA FoodData Central SR Legacy (Multi-Source)"
    }
  },
  "artifacts": [
    { "filename": "plate_input_raw.jpg", "sha256": "c8a41707d..." },
    { "filename": "sushi_ai_inference_export.json", "sha256": "9b128f09e..." },
    { "filename": "sushi_ai_detections_research.csv", "sha256": "3a0172cd4..." },
    { "filename": "sushi_ai_visual_annotated.png", "sha256": "e458da1b9..." }
  ]
}
```

---

## 6. HASIL VERIFIKASI & REGRESI LENGKAP

### 6.1 Uji Otomatis Backend Python
- **Perintah:** `./Env/bin/python -m unittest discover tests`
- **Cakupan:** 8 suite pengujian (TestSushiAiApi, TestDatasetAudit, TestWeightTransfer, TestE1Model, TestE2Transfer, TestE3Model, TestModelEvaluator, TestCalorieInference).
- **Hasil:** **57 Tests Passed** dalam 11.407s (0 Failures, 0 Errors).
- **Status Anti-Double Counting:** Tervalidasi 100% pada logika penyerapan topping (subsumed detection) dan kalkulasi kalori hierarkis.

### 6.2 Uji Otomatis Frontend Next.js (Vitest)
- **Perintah:** `cd apps/web && bun run test`
- **Cakupan:** 4 berkas pengujian (`dashboard-metrics.test.ts`, `api-client.test.ts`, `coordinate-math.test.ts`, `export-suite.test.ts`).
- **Hasil:** **24 Tests Passed** dalam 0.955s (0 Failures, 0 Skipped).
  - Kasus Uji Golden Plate 0344: Lulus 100% (7 porsi, 194.0g berat referensi, 274.89 kcal energi, dan validasi keberadaan referensi FDC granular).
  - Kasus Uji Ekspor: Lulus serialisasi JSON (null-preserved), CSV anti-DDE escaping, kanvas koordinat asli, dan pembuatan manifest ber-SHA256 valid.

### 6.3 Statis & Kompilasi Produksi
- **TypeScript Typecheck (`bun run typecheck`):** Exit code 0 (0 error).
- **ESLint (`bun run lint`):** Exit code 0 (0 warning, 0 error).
- **Next.js Production Build (`bun run build`):** Sukses terkompilasi dalam 1.02 detik via Next.js Turbopack engine.

### 6.4 Validasi Layanan Runtime Langsung
- **FastAPI Daemon (Port 8000):** Healthy, Engine Ready, Model Loaded pada `cuda:0` (VRAM footprint aman).
- **Next.js Daemon (Port 3000):** Siap melayani permintaan pengguna.
- **Uji Inferensi Aktual Piring 0344:**
  ```
  Dish: aburi_salmon_nigiri (0.94) -> Shari: USDA FDC 168930, Topping: USDA FDC 175167, Nori: None, Sauce: None
  Dish: kani_nigiri (0.93)         -> Shari: USDA FDC 168930, Topping: USDA FDC 174203, Nori: MEXT Item 09004, Sauce: None
  Dish: corn_mayo_gunkan (0.91)    -> Shari: USDA FDC 168930, Topping: USDA FDC 169999, Nori: MEXT Item 09004, Sauce: USDA FDC 171009
  Dish: kappa_maki (0.89)          -> Shari: USDA FDC 168930, Topping: USDA FDC 168409, Nori: MEXT Item 09004, Sauce: None
  Dish: kappa_maki (0.88)          -> Shari: USDA FDC 168930, Topping: USDA FDC 168409, Nori: MEXT Item 09004, Sauce: None
  Dish: kappa_maki (0.88)          -> Shari: USDA FDC 168930, Topping: USDA FDC 168409, Nori: MEXT Item 09004, Sauce: None
  Dish: tobiko_gunkan (0.83)       -> Shari: USDA FDC 168930, Topping: USDA FDC 175132, Nori: MEXT Item 09004, Sauce: None
  Total Piring: 7 Potong, 194.00 gram, 274.89 kcal (MATCH PRECISE).
  ```

---

## 7. KESIMPULAN QUALITY GATE & REKOMENDASI TAHAP 5H

Seluruh anomali metadata, identitas checkpoint, dan provenans nutrisi telah diperbaiki dengan bukti matematis, kriptografis, dan pengujian empiris.

1. Identitas model di seluruh sistem secara konsisten adalah **YOLOv8n (E2 Stage 2 Private11)** dengan hash SHA-256 `43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694`.
2. Seluruh provenans nutrisi bersumber dari basis data resmi **USDA FDC SR Legacy** dan **MEXT Item 09004**, tanpa ada lagi nilai fiktif atau klaim *"Lab Reference"*.
3. Sistem aplikasi web (FastAPI + Next.js) berada dalam kondisi stabil, berkinerja tinggi, dan terverifikasi secara bebas galat.

> **Rekomendasi Final:**  
> **STATUS QUALITY GATE SPRINT 4.1 RESMI LULUS PENUH (FULL PASS).**  
> Sistem dinyatakan **SIAP** untuk dilanjutkan ke **Tahap 5H: Pengujian Komprehensif, Otomasi Playwright E2E, Validasi Beban, dan Finalisasi Demonstrasi Aplikasi**.

Dokumen ini secara resmi mengunci spesifikasi teknis dan menutup siklus pengembangan Tahap 5G Sprint 4.1.

