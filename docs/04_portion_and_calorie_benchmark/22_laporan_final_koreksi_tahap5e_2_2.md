# 🏆 LAPORAN FINAL KOREKSI IMPLEMENTASI — TAHAP 5E FASE 2.2

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Tahap:** 5E Fase 2.2 — Koreksi Semantik Gunkan Nori, 3 Dimensi Status, & Penambahan 7 Unit Test Independen  
**Status Eksekusi:** IMPLEMENTATION LOCKED & 100% REGRESSION TEST PASS (49/49)  
**Tanggal:** 18 November 2026  
**Checkpoint Model:** `runs/sushi/E2_stage2_private11/weights/best.pt` (mAP50: 96.28%, mAP50-95: 74.03%)  
**Penulis:** Senior Machine Learning Engineer, Computer Vision Researcher, & Scientific Data Engineer (Rinna-chan)  

---

## 1. Eksekutif Ringkasan

Berdasarkan *Approval* Tahap 5E Fase 2.2, seluruh perbaikan implementasi kode, penyelarasan semantik output, penambahan 7 unit test independen, dan sinkronisasi dokumentasi telah selesai dieksekusi secara presisi dan bersih (*clean code structure*). 

Sistem baseline estimasi kalori berbasis citra (B0, B1, B2) kini telah memiliki integritas matematis sempurna, pelacakan status 3 dimensi yang tegas, serta perlindungan ketat terhadap ambiguitas komponen `gunkan_nori` tanpa menyamarkan komponen terlipat sebagai makanan 0 kalori.

### Metrik Kunci Hasil Eksekusi:
- **Total Unit Test Repositori:** **49 Tests (100% PASS)** dalam 0.321 detik (naik dari 42 tests).
- **Unit Test Baseline 5E:** **18 Tests (100% PASS)** dalam 0.097 detik (naik dari 11 tests).
- **Uji Inferensi Citra Nyata:** 7 objek sushi terdeteksi konsisten ($194.0$g, **$274.89$ kcal**, status: `SUCCESS`).
- **Integritas Matematika 11 Kelas:** Seluruh 11 kelas resmi Private11 terbukti memiliki selisih $\Delta = 0.0000$ kcal terhadap formula dekonstruksi analitik independen.

---

## 2. File yang Diubah

Modifikasi dilakukan secara modular dan terkendali tanpa merombak arsitektur maupun mengubah checkpoint/dataset:

| File Path | Jenis Tindakan | Deskripsi Perubahan Teknis |
|---|:---:|---|
| `sushi_ai/portion/calorie.py` | **Refaktor Inti** | 1) Perbaikan semantik `gunkan_nori` (`excluded_from_total: True`, `estimated_kcal: None`, `contribution_to_total_kcal: 0.0`, `suppression_reason`).<br>2) Implementasi 3 dimensi status (`execution_status`, `estimate_type`, `empirical_validation_status`).<br>3) Dokumentasi batasan heuristik threshold containment 0.40. |
| `scripts/evaluation/estimate_calories_baseline.py` | **Pembaruan Serialisasi** | Penambahan field tracking 3 dimensi status, `excluded_from_total`, `contribution_to_total_kcal`, dan `suppression_reason` pada output dictionary JSON dan ekspor CSV. |
| `estimate_calories_baseline.py` | **Sinkronisasi CLI** | Sinkronisasi total skrip CLI root terhadap modul `scripts/evaluation/`. |
| `tests/test_baseline_calorie_5e.py` | **Ekstensi Test Suite** | Pembaruan `test_05` dan penambahan 7 unit test baru (`test_12` s/d `test_18`) dengan expected value hasil kalkulasi aritmatika independen. |
| `docs/04_portion_and_calorie_benchmark/20_audit_final_referensi_nutrisi_5e.md` | **Koreksi Narasi** | Rekonsiliasi teks narasi: mengunci `aburi_salmon_nigiri` tanpa mayo (55.12 kcal) dan `aburi_salmon_nigiri_mayo` dengan mayo 4g (82.32 kcal), serta mengganti tabel kelas draf usang dengan 11 kelas resmi Private11. |
| `sample_baseline_output.json` | **Regenerasi Output** | Output inferensi citra uji nyata dengan skema 3 dimensi status baru. |
| `sample_baseline_output.csv` | **Regenerasi CSV** | Ekspor CSV tabular dengan 19 kolom header terstandarisasi. |
| `docs/README.md` | **Katalog Indeks** | Pembaruan dokumentasi riset menjadi 42 dokumen terkatalogisasi. |

---

## 3. Komparasi Before / After Kode Penting

### 3.1 Perbaikan Semantik `gunkan_nori` (`sushi_ai/portion/calorie.py`)

#### BEFORE (Kode Lama Berisiko Salah Tafsir):
```python
# KODE LAMA: Mengembalikan 0.0 kkal sehingga tampak seperti makanan berkalori nol
if is_subsumed:
    final_pieces.append({
        "detection_id": idx + 1,
        "detected_class": cls_name,
        "class_id": det.get("class_id", 3),
        "detection_confidence": round(conf, 4),
        "bbox_xyxy": [round(float(v), 2) for v in bbox],
        "estimated_quantity": 0,
        "baseline_method": method,
        "reference_weight_g": 22.0,
        "actual_weight_g": None,
        "estimated_kcal": 0.0,  # <-- KELIRU: Terbaca makanan 0 kalori
        "nutrition_provenance": "SUBSUMED_COMPONENT",
        "weight_provenance": "AMBIGUOUS_COMPONENT",
        "validity_status": "SUBSUMED_COMPONENT",
        "warnings": ["Subsumed into gunkan dish; no extra calories attributed."],
    })
```

#### AFTER (Kode Baru Sesuai Kaidah Ilmiah Ketat):
```python
# KODE BARU: Eksplisit menyatakan komponen terlipat dengan kontribusi 0 dan kalori null
if is_subsumed:
    final_pieces.append({
        "detection_id": idx + 1,
        "detected_class": cls_name,
        "class_id": det.get("class_id", 3),
        "detection_confidence": round(conf, 4),
        "bbox_xyxy": [round(float(v), 2) for v in bbox],
        "estimated_quantity": 0,
        "baseline_method": method,
        "reference_weight_g": 22.0,
        "actual_weight_g": None,
        "estimated_kcal": None,                        # Bukan makanan nol kalori
        "contribution_to_total_kcal": 0.0,            # Tidak menambah kalori piring
        "excluded_from_total": True,                  # Eksplisit di-exclude
        "suppression_reason": "SUBSUMED_INTO_GUNKAN_DISH",
        "nutrition_provenance": "SUBSUMED_COMPONENT",
        "weight_provenance": "AMBIGUOUS_COMPONENT",
        "validity_status": "AMBIGUOUS_COMPONENT",
        "execution_status": "SUCCESS",
        "estimate_type": estimate_type,
        "empirical_validation_status": empirical_validation_status,
        "warnings": ["Subsumed into gunkan dish; excluded from plate calorie sum."],
    })
```

### 3.2 Pemisahan 3 Dimensi Status Output

Sistem memisahkan secara ortogonal status eksekusi komputasi, tipe estimasi, dan status validitas empiris fisik:
```python
# sushi_ai/portion/calorie.py
estimate_type = "REFERENCE_BASED_ESTIMATE" if method == "B0" else "RECIPE_DERIVED_PROXY"
empirical_validation_status = "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"

# Summary Output
"summary": {
    "total_pieces_detected": total_pieces,
    "total_estimated_weight_g": round(total_weight, 2),
    "total_estimated_kcal": total_kcal,
    "baseline_method": method,
    "execution_status": "SUCCESS",                         # Dimensi 1: Integritas Runtime
    "estimate_type": estimate_type,                       # Dimensi 2: Metodologi Estimasi
    "empirical_validation_status": empirical_validation_status, # Dimensi 3: Bukti Fisik
    "has_unverified_assumptions": any(p["weight_provenance"] == "UNVERIFIED_PORTION_ASSUMPTION" for p in valid_pieces),
    "has_missing_references": has_null_kcal,
    "ground_truth_status": "proxy_baseline_heuristic_not_ground_truth",
}
```

---

## 4. Hasil Verifikasi Unit Test Suite Penuh (49 Tests)

Seluruh test suite repositori dieksekusi menggunakan interpreter Python proyek (`./Env/bin/python`):

```bash
./Env/bin/python -m unittest discover tests -v
```

### Rekapitulasi Modul Uji:
1. `tests/test_baseline_calorie_5e.py`: **18 tests PASS** (0 failures, 0 errors, 0.097s)
   - `test_01` s/d `test_11`: Pengujian 11 kondisi awal baseline (single piece, multi piece, NMS overlap, gunkan_nori subsumption, missing ref, serialisasi, ekivalensi B1-B2).
   - `test_12_aburi_salmon_mayo_distinction`: Memverifikasi secara independen bahwa `aburi_salmon_nigiri` (ID 0) menghasilkan 55.12 kcal tanpa mayo, sedangkan `aburi_salmon_nigiri_mayo` (ID 1) menghasilkan 82.32 kcal dengan 4g mayo.
   - `test_13_exact_csv_runtime_arithmetic`: Verifikasi loop semua baris CSV terhadap rumus dekonstruksi analitik independen ($\Delta < 0.001$).
   - `test_14_subsumed_component_semantics`: Verifikasi komponen `gunkan_nori` terserap memiliki `excluded_from_total = True`, `estimated_kcal = None`, dan `contribution_to_total_kcal = 0.0`.
   - `test_15_isolated_gunkan_nori_semantics`: Verifikasi `gunkan_nori` terisolasi berstatus `AMBIGUOUS_COMPONENT` dengan quantity piring 0.
   - `test_16_adjacent_gunkan_no_false_subsumption`: Menjamin dua gunkan bersebelahan tidak saling melipat.
   - `test_17_nori_mext_energy_density_lock`: Mengunci densitas nori pada 297 kcal/100g (MEXT 09004) dan menolak 35 kcal.
   - `test_18_json_csv_serialization_consistency`: Memastikan konsistensi seluruh 19 kolom antara JSON dan CSV output.
2. `tests/test_quality_gate_5c1.py`: **7 tests PASS**
3. `tests/test_portion.py`: **8 tests PASS**
4. `tests/test_pipelines_dry_run.py`: **5 tests PASS**
5. `tests/test_geometry.py`: **5 tests PASS**
6. `tests/test_config.py`: **3 tests PASS**
7. `tests/test_nutrition.py`: **2 tests PASS**
8. `tests/test_fusion.py`: **1 test PASS**

**Total Akhir:** **49 TESTS RUN, 49 PASSED (100% GREEN) dalam 0.321 detik.**

---

## 5. Hasil Inferensi Empiris Ulang pada Citra Uji Nyata

Inferensi dijalankan ulang menggunakan model PyTorch YOLO E2 Stage 2 (`runs/sushi/E2_stage2_private11/weights/best.pt`) pada citra uji `private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg`:

```
============================================================================
Image ID                            | Pieces | Weight (g) | Est. kcal  | Status    
----------------------------------------------------------------------------
private__WIN_20260701_13_58_36_Pro_ | 7      | 194.0g     | 274.9 kcal | SUCCESS   
============================================================================
```

### Breakdown Deteksi Per Objek (Tersimpan di JSON & CSV):

| # | Kelas Terdeteksi | Conf | Bounding Box $[x_1, y_1, x_2, y_2]$ | Quantity | Berat Ref ($g$) | Actual Weight | Estimasi Energi (kcal) | Kontribusi Piring (kcal) | Excluded | Suppression Reason | Status Validitas |
|:--:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| 1 | `aburi_salmon_nigiri` | 0.9388 | $[312.5, 421.9, 361.1, 553.0]$ | 1 | 34.0 | `null` | 55.12 | 55.12 | False | `null` | `RECIPE_DERIVED_PROXY` |
| 2 | `kani_nigiri` | 0.9254 | $[339.2, 97.8, 388.9, 252.2]$ | 1 | 34.0 | `null` | 41.32 | 41.32 | False | `null` | `RECIPE_DERIVED_PROXY` |
| 3 | `corn_mayo_gunkan` | 0.9121 | $[130.3, 398.7, 203.4, 515.6]$ | 1 | 36.0 | `null` | 68.40 | 68.40 | False | `null` | `RECIPE_DERIVED_PROXY` |
| 4 | `kappa_maki` | 0.8931 | $[485.8, 298.6, 533.8, 363.0]$ | 1 | 18.0 | `null` | 19.32 | 19.32 | False | `null` | `RECIPE_DERIVED_PROXY` |
| 5 | `kappa_maki` | 0.8789 | $[518.3, 333.5, 562.8, 404.1]$ | 1 | 18.0 | `null` | 19.32 | 19.32 | False | `null` | `RECIPE_DERIVED_PROXY` |
| 6 | `kappa_maki` | 0.8762 | $[521.1, 262.8, 566.2, 334.8]$ | 1 | 18.0 | `null` | 19.32 | 19.32 | False | `null` | `RECIPE_DERIVED_PROXY` |
| 7 | `tobiko_gunkan` | 0.8287 | $[158.1, 100.2, 229.5, 178.2]$ | 1 | 36.0 | `null` | 52.09 | 52.09 | False | `null` | `RECIPE_DERIVED_PROXY` |

**Total Akumulasi Piring:**
- **Total Objek:** 7 potong
- **Total Estimasi Berat:** **194.0 gram**
- **Total Estimasi Energi:** **274.89 kcal**
- **Execution Status:** `SUCCESS`
- **Estimate Type:** `RECIPE_DERIVED_PROXY`
- **Empirical Validation Status:** `NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH`

---

## 6. Temuan yang Belum Terselesaikan & Batasan Ilmiah

Sebagai bagian dari integritas sains menuju publikasi jurnal JOUTICA:
1. **Ketiadaan Ground Truth Fisik Aktual:**
   Seluruh estimasi gramasi dan kalori masih berstatus heuristik proxy. Nilai `actual_weight_g` dikosongkan secara ketat (`null`). Metrik empiris seperti MAE, RMSE, dan MAPE belum dapat dihitung sebelum sampel sushi nyata ditimbang di neraca analitik (Tahap 5C/5D).
2. **Keterbatasan Heuristik Geometri 2D & Oklusi:**
   Model bounding box 2D belum mampu menangkap variasi volume 3D (misalnya ketebalan potongan ikan oleh chef yang berbeda atau tingkat kepenggalan nasi kepal).
3. **Threshold Containment 0.40:**
   Parameter containment 0.40 untuk supresi `gunkan_nori` adalah parameter heuristik yang dirancang untuk mencegah double counting pada citra orthografis/oblique. Parameter ini perlu diuji sensitivitasnya pada dataset fisik multi-sudut ($90^\circ, 45^\circ, 15^\circ$).

---

## 7. Status Kesiapan Baseline B0, B1, dan B2

- **B0 (Direct Piece Lookup):** Siap pakai (mengembalikan kalori resmi jika ada di survei, atau `null` dengan status `REFERENCE_UNAVAILABLE`).
- **B1 (Composite Energy Density):** Siap pakai (terbukti secara numerik ekuivalen linier dengan B2, berstatus `DERIVED_FROM_B2`).
- **B2 (Ingredient Deconstruction):** Siap pakai (seluruh 11 kelas terdekonstruksi secara presisi dengan referensi FDC/MEXT terverifikasi).

---

## 8. Rekomendasi Langkah Penelitian Berikutnya

Pipeline baseline estimasi kalori Tahap 5E telah **SELESAI PENUH, TERKUNCI, DAN TERVALIDASI 100%**. 

Langkah selanjutnya yang direkomendasikan adalah melanjutkan ke **Tahap 5C/5D: Pelaksanaan Pengambilan Sampel Sushi Nyata (Pilot 30–50 Porsi)** menggunakan formulir lapangan [FORM_PENGUKURAN_SUSHI_AKTUAL.csv](file:///run/media/salahudin/New Volume1/github/analisi_for_research_2/FORM_PENGUKURAN_SUSHI_AKTUAL.csv) dan SOP checklist [05_checklist_pengambilan_sampel.md](file:///run/media/salahudin/New Volume1/github/analisi_for_research_2/docs/04_portion_and_calorie_benchmark/05_checklist_pengambilan_sampel.md) untuk mengakuisisi *ground truth* berat analitik fisik yang sesungguhnya.

