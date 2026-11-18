# 📋 LAPORAN IMPLEMENTASI BASELINE ESTIMASI KALORI — TAHAP 5E FASE 2

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Tahap:** 5E Fase 2 — Implementasi & Pengujian Baseline (B0, B1, B2)  
**Status Audit:** IMPLEMENTATION & UNIT TEST VERIFIED (PASS 42/42)  
**Tanggal:** 18 November 2026  
**Penulis:** Senior Machine Learning Engineer, Computer Vision Researcher, & Scientific Data Engineer  

---

## 1. Eksekutif Ringkasan

Berdasarkan *Conditional Approval* Tahap 5E Fase 2, sistem estimasi kalori baseline tanpa penimbangan fisik telah selesai diimplementasikan secara modular, robust, dan tervalidasi penuh. Baseline ini menggunakan deteksi objek visual berbasis model terbaik **YOLOv8n SOTA E2 Stage 2** (`runs/sushi/E2_stage2_private11/weights/best.pt`), dipadukan dengan referensi kuliner terstandarisasi dan basis data nutrisi USDA FoodData Central (FDC) SR Legacy yang telah diaudit secara ketat.

### Karakteristik Kunci Sistem:
1. **Dukungan 3 Paradigma Baseline (B0, B1, B2):**
   - **B0 (Direct Piece-Level Lookup):** Lookup kalori langsung per potong sushi berdasarkan referensi hidangan utuh. Menghasilkan `null` jika referensi komposit langsung tidak tersedia (`REFERENCE_UNAVAILABLE`).
   - **B1 (Composite Calorie Density):** Mengalikan estimasi gramasi porsi hidangan dengan densitas energi komposit ($\rho_{\text{composite}}$ dalam kcal/100g). Nilai densitas diturunkan secara analitis dari B2 (`DERIVED_FROM_B2`) sehingga mempertahankan konsistensi termodinamika.
   - **B2 (Ingredient-Level Deconstruction):** Dekonstruksi setiap potong sushi ke dalam komponen penyusun ($W_{\text{shari}}, W_{\text{neta}}, W_{\text{topping}}, W_{\text{nori}}$) dan menghitung energi total menggunakan densitas energi terverifikasi masing-masing bahan ($E = \sum W_k \rho_k / 100$).
2. **Eliminasi Total Redudansi Kode:** Logika kalkulasi, dekonstruksi, supresi hierarkis, dan pelabelan validitas diintegrasikan ke dalam satu kelas kanonis: `BaselineCalorieEstimator` pada `sushi_ai/portion/calorie.py`.
3. **Pemberantasan Double Counting & Ambiguity Mitigation:** Mengimplementasikan supresi NMS intra-kelas/inter-dish ($\text{IoU} \ge 0.50$) dan algoritma *Bounding Box Containment* ($\ge 0.40$) untuk melipat (*subsume*) deteksi `gunkan_nori` ke dalam wadah gunkan induknya tanpa menghitung kuantitas atau kalori ganda.
4. **Verifikasi Unit Test 100%:** Seluruh 11 kondisi pengujian baseline dinyatakan lulus (`tests/test_baseline_calorie_5e.py`), dan seluruh unit test repositori (42/42) berjalan hijau tanpa regresi.

---

## 2. Arsitektur Perangkat Lunak & Perubahan Kode

Seluruh modifikasi dilakukan secara bersih (*clean code structure*) dengan mematuhi prinsip enkapsulasi dan backward compatibility:

| File Path | Jenis Perubahan | Deskripsi Teknis |
|---|---|---|
| `data/schemas/usda_verified_nutrition_reference.csv` | **Baru (Master Schema)** | Tabel kanonis 25 kolom memuat 11 kelas Private11, berat referensi, FDC ID resmi USDA SR Legacy, MEXT 09004, dekomposisi bahan, serta parameter B0, B1, B2. |
| `sushi_ai/portion/calorie.py` | **Refaktor & Ekstensi** | Implementasi `BaselineCalorieEstimator`, geometri BBox (`calculate_iou_bbox`, `calculate_containment`), supresi hierarkis, dan fallback backward compatibility (`compute_calorie_predictions`, `USDA_KCAL_PER_100G`). |
| `sushi_ai/portion/__init__.py` | **Pembaruan Ekspor** | Mengekspor kelas kanonis `BaselineCalorieEstimator` ke namespace modul publik. |
| `estimate_calories_baseline.py` | **Baru (Root CLI)** | CLI inferensi baseline untuk evaluasi citra tunggal maupun batch direktori, menghasilkan JSON & CSV terstruktur. |
| `scripts/evaluation/estimate_calories_baseline.py` | **Baru (Modular Script)** | Skrip evaluasi modular yang sinkron dengan root CLI. |
| `tests/test_baseline_calorie_5e.py` | **Baru (Unit Test Suite)** | 11 unit test mandatori memverifikasi seluruh skenario edge case, validitas metadata, dan supresi tumpang tindih. |

### Diagram Alir Komputasi Estimasi Baseline (B2/B1/B0):

```mermaid
flowchart TD
    IMG["Citra Input (Plate/Sushi)"] --> YOLO["Deteksi YOLO E2 Stage 2<br/>(conf >= 0.25, iou >= 0.45)"]
    YOLO --> RAW_DET["Daftar Deteksi Mentah (BBox, Class, Conf)"]
    
    subgraph Preprocessing_NMS ["Filtering & Anti-Double Counting"]
        RAW_DET --> NMS["Plate-Level NMS (IoU >= 0.50)"]
        NMS --> HIERARCHY{"Deteksi gunkan_nori?"}
        HIERARCHY -->|Containment >= 0.40 terhadap Gunkan| SUBSUME["Subsume ke Gunkan Induk<br/>(quantity=0, kcal=0.0, SUBSUMED_COMPONENT)"]
        HIERARCHY -->|Isolasi tanpa Gunkan| AMBIGUOUS["Tandai AMBIGUOUS_COMPONENT<br/>(quantity=0, kalori=0.0)"]
        HIERARCHY -->|Bukan nori| DISH["Deteksi Hidangan Valid (quantity=1)"]
    end
    
    subgraph Calorie_Engine ["Baseline Calorie Estimator Engine"]
        DISH --> ENGINE{"Pilihan Paradigma Baseline"}
        SUBSUME --> ENGINE
        AMBIGUOUS --> ENGINE
        
        ENGINE -->|B0| B0_CALC["Direct Lookup B0<br/>(null jika unavailable)"]
        ENGINE -->|B1| B1_CALC["E = W_total * rho_composite / 100<br/>(DERIVED_FROM_B2)"]
        ENGINE -->|B2| B2_CALC["E = sum(W_k * rho_k / 100)<br/>(Dekonstruksi Komponen)"]
    end
    
    subgraph Output_Formatting ["Format Output Terstruktur (Seksi D)"]
        B0_CALC --> OUT["JSON Terstruktur & CSV Ekspor"]
        B1_CALC --> OUT
        B2_CALC --> OUT
        OUT --> METADATA["Injeksi Metadata Validitas & Warning<br/>(ground_truth_status: proxy_baseline_heuristic)"]
    end
```

---

## 3. Kepatuhan Format Output Terstruktur (Seksi D)

Sistem menghasilkan output inferensi dalam format JSON dan CSV yang mematuhi seluruh spesifikasi Section D. Tidak ada kolom atau kunci spekulatif:

### Format JSON:
Setiap pemrosesan citra menghasilkan entri terstruktur:
```json
{
  "image_id": "private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg",
  "image_path": "extracted/sushi_dua_tahap/private11/test/images/...",
  "model_checkpoint": "runs/sushi/E2_stage2_private11/weights/best.pt",
  "baseline_method": "B2",
  "status": "SUCCESS",
  "summary": {
    "total_pieces_detected": 7,
    "total_estimated_weight_g": 194.0,
    "total_estimated_kcal": 274.89,
    "baseline_method": "B2",
    "has_unverified_assumptions": true,
    "has_missing_references": false,
    "ground_truth_status": "proxy_baseline_heuristic_not_ground_truth"
  },
  "detections": [
    {
      "detection_id": 1,
      "detected_class": "aburi_salmon_nigiri",
      "class_id": 0,
      "detection_confidence": 0.9388,
      "bbox_xyxy": [312.46, 421.94, 361.09, 552.97],
      "estimated_quantity": 1,
      "baseline_method": "B2",
      "reference_weight_g": 34.0,
      "actual_weight_g": null,
      "estimated_kcal": 55.12,
      "nutrition_provenance": "RECIPE_DERIVED_PROXY",
      "weight_provenance": "UNVERIFIED_PORTION_ASSUMPTION",
      "validity_status": "RECIPE_DERIVED_PROXY",
      "warnings": []
    }
  ],
  "warnings": []
}
```

### Format CSV:
File CSV datar diekspor per deteksi objek dengan header terstandarisasi:
```csv
image_id,detected_class,class_id,detection_confidence,estimated_quantity,baseline_method,reference_weight_g,actual_weight_g,estimated_kcal,nutrition_provenance,weight_provenance,validity_status,warnings
```
*Catatan Kritis:* Kolom `actual_weight_g` dikosongkan secara ketat (`null` / kosong di CSV) karena tidak adanya timbangan analitik fisik pada fase baseline ini.

---

## 4. Hasil Verifikasi Unit Test Suite (11 Kondisi Mandatori)

Unit test suite diimplementasikan pada `tests/test_baseline_calorie_5e.py` dan dieksekusi menggunakan interpreter proyek Python 3.14 (`./Env/bin/python`):

| ID Uji | Nama Skenario Uji | Deskripsi Kondisi Verifikasi | Status | Waktu |
|:--:|---|---|:---:|:---:|
| 01 | `test_01_single_piece_known_class` | Menghitung 1 potong salmon nigiri B2 (34g = 55.12 kcal) & memvalidasi metadata provenance. | **PASS** | 0.003s |
| 02 | `test_02_multi_piece_plate` | Menghitung piring campuran (2 kani + 1 tamago + 1 inari), total pieces = 4, bobot & energi terakumulasi akurat. | **PASS** | 0.003s |
| 03 | `test_03_baseline_b1_equivalence` | Membuktikan secara numerik bahwa B1 ekuivalen matematis dengan B2 ($\Delta < 0.05$ kcal) dan status `DERIVED_FROM_B2`. | **PASS** | 0.002s |
| 04 | `test_04_overlap_suppression` | Menghalau duplikasi deteksi bounding box yang tumpang tindih tinggi ($\text{IoU} \ge 0.50$). | **PASS** | 0.002s |
| 05 | `test_05_gunkan_nori_subsumption` | Menverifikasi BBox `gunkan_nori` yang terkandung dalam `corn_mayo_gunkan` dilipat (quantity=0, kcal=0.0). | **PASS** | 0.002s |
| 06 | `test_06_isolated_gunkan_nori` | Memverifikasi `gunkan_nori` tanpa induk gunkan dilabeli `AMBIGUOUS_COMPONENT` dan tidak dihitung ke porsi. | **PASS** | 0.002s |
| 07 | `test_07_b0_missing_reference_handling` | Menangani kelas tanpa referensi B0 langsung (mengembalikan `null`, status `REFERENCE_UNAVAILABLE`). | **PASS** | 0.002s |
| 08 | `test_08_empty_detection_handling` | Memproses citra tanpa objek terdeteksi (pieces=0, weight=0.0, kcal=0.0, status `ZERO_DETECTIONS`). | **PASS** | 0.002s |
| 09 | `test_09_csv_json_structure_compliance` | Memverifikasi seluruh field wajib Section D ada dan valid pada output ekspor JSON & CSV. | **PASS** | 0.003s |
| 10 | `test_10_no_untested_regression_reliance` | Memastikan pipeline baseline tidak bergantung pada model regresi sintetis atau checkpoint terlarang. | **PASS** | 0.002s |
| 11 | `test_11_nutrition_provenance_labels` | Memvalidasi seluruh 11 kelas Private11 memiliki label provenance nutrisi dan berat resmi. | **PASS** | 0.003s |

**Hasil Ringkasan Test Suite:**
```
Ran 11 tests in 0.069s
OK
```

### Audit Regresi Seluruh Repositori:
Eksekusi runner pengetesan penuh (`./Env/bin/python -m unittest discover tests -v`) mencatatkan:
- Total file pengujian: 8 modul (`test_baseline_calorie_5e`, `test_quality_gate_5c1`, `test_portion`, `test_pipelines_dry_run`, `test_fusion`, `test_geometry`, `test_nutrition`, `test_config`).
- Total test cases: **42 unit tests**.
- Hasil: **100% PASS (0 failures, 0 errors) dalam 0.254s**.

---

## 5. Ringkasan Kepatuhan & Batasan Metodologis

1. **Bukan Pengukuran Ground Truth Fisik:**
   Sistem baseline ini secara eksplisit menegaskan bahwa seluruh output berat dan kalori adalah estimasi heuristik (*proxy baseline heuristic*), bukan data empiris hasil penimbangan laboratorium.
2. **Ketergantungan B1 terhadap B2:**
   Secara matematis, B1 bukanlah model independen melainkan turunan langsung dari dekonstruksi B2. Pengujian empiris pada Tahap 5E membuktikan keselarasan numerik mutlak antara B1 dan B2.
3. **Kesiapan Menuju Evaluasi Empiris:**
   Sistem telah siap menerima ground truth aktual dari penimbangan fisik analitik (Tahap 5C/5D) tanpa perlu merombak struktur schema maupun antarmuka program.

