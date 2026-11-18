# AUDIT QUALITY GATE & PROTOKOL INGESTI DATA EMPIRIS (TAHAP 5C.1)
**Pemisahan Hard Failure vs Warning, Siklus Status Ground Truth, dan Perlindungan Data Fisik Laboratorium**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Dokumen:** `AUDIT_QUALITY_GATE_5C1.md`  
**Tanggal:** 18 November 2026  
**Status:** Quality Gate Software Verification Passed (31/31 Unit Tests OK)  

---

## 1. Latar Belakang & Filosofi Quality Gate

Sistem *Quality Gate* dirancang untuk melindungi integritas dataset empiris SushiPortion-Bench sebelum data hasil penimbangan fisik masuk ke pipeline regresi dan estimasi kalori.
Pada audit Tahap 5C, ditemukan kelemahan potensial di mana kegagalan visual deteksi objek berisiko menggugurkan data fisik yang sah.

### Prinsip Ilmiah Utama (The Core Scientific Principle):
> **"Data penimbangan fisik laboratorium yang sah tidak boleh digugurkan hanya karena model visi komputer (YOLO) gagal mendeteksinya!"**
> 
> *Deteksi objek yang gagal adalah indikasi kegagalan model (false negative / misalignment), bukan kegagalan sampel fisik. Membuang data fisik karena YOLO gagal akan menimbulkan survivorship bias yang merusak validitas penelitian.*

---

## 2. Partisi Logika: Hard Failures vs Warnings

Modul `sushi_ai/portion/ingestion.py` membagi kriteria pemeriksaan ke dalam dua kategori tegas:

### A. HARD FAILURES (Status: `BLOCKED`, Exit Code: `1`)
Pelanggaran yang mengancam integritas relasional, identitas data, atau kebocoran data (*data leakage*). Menyebabkan sampel ditolak dari pemrosesan:

1. **Ketiadaan Identitas Primer:** Kolom `session_id`, `portion_id`, atau `image_id` kosong.
2. **Kelas Tidak Dikenal:** Kolom `sushi_class` tidak termasuk dalam 11 kelas resmi Private11 (`validate_private11_class_name(s_cls) == False`).
3. **Kontaminasi Data Sintetis:** Kolom `ground_truth_status == 'synthetic_software_test_only'` terdeteksi dalam form akuisisi fisik produksi.
4. **Sampel Tertolak:** Sampel secara eksplisit berstatus `'rejected'`.
5. **Duplikasi Citra:** File `image_id` yang sama digunakan pada baris lain.
6. **Berat Fisik Invalid:** `measured_weight_g` bernilai kosong, `None`, atau $\le 0.0\text{ g}$.
7. **Integritas Citra Rusak:** File citra tidak ditemukan di `images_dir` atau gagal didekode oleh OpenCV (`cv2.imread() is None`).
8. **Inkonsistensi Relasional Multi-Sudut:** Satu `portion_id` terpecah ke lebih dari satu `session_id`, memiliki kelas sushi berbeda, atau memiliki nilai `measured_weight_g` berbeda antar sudut foto.

---

### B. WARNINGS & REVIEW REQUIRED (Status: `WARNING` atau `READY`, Exit Code: `0`)
Kondisi anomali atau data parsial yang **TIDAK MENGGUGURKAN** data fisik. Data tetap disimpan dan diikutsertakan dalam analisis:

1. **YOLO Detection Failure (0 Deteksi / Keyakinan Rendah):**
   - Bila model YOLO mendeteksi 0 objek atau confidence $< 0.40$, sistem mencatat pesan `[REVIEW REQUIRED]`.
   - **Tindakan:** Data fisik dipertahankan secara utuh. Operator/peneliti meninjau pencahayaan atau sudut kamera tanpa menghapus penimbangan.
2. **Ketiadaan Nilai Kalori (`reference_kcal` kosong):**
   - Bila kalori belum dihitung, sistem mencatat `[NUTRITION INCOMPLETE]`.
   - **Tindakan:** Berat fisik porsi tetap valid $100\%$ untuk melatih dan mengevaluasi model regresi berat (`PortionWeightRegressor`).
3. **Marker ArUco Terlewat:**
   - Bila deteksi ArUco 50mm gagal pada sudut $90^\circ$ atau $45^\circ$.
   - **Tindakan:** Data tetap diproses menggunakan fitur piksel 2D standar (*bounding box pixel area*).
4. **Deviasi Rekonsiliasi Komponen ($|\Delta| > 0.5\text{ g}$):**
   - Selisih antara berat total porsi utuh dengan jumlah komponen (nasi + neta + saus) melebihi batas toleransi $0.5\text{ g}$.
   - **Tindakan:** Ditandai `[REVIEW REQUIRED]` untuk meninjau kehilangan massa akibat penguapan atau sisa bahan pada alat diseksi.
5. **Berat di Luar Rentang Lazim ($< 10\text{ g}$ atau $> 250\text{ g}$):**
   - Dicatat sebagai peringatan untuk verifikasi ulang pembacaan timbangan.

---

## 3. Siklus Hidup Status Ground Truth Empiris

Untuk menjaga provenance yang ketat, dataset menggunakan 4 status data empiris terstandarisasi:

```
                  [Akuisisi Lapangan]
                           ↓
                'measurement_recorded'
               (Pencatatan awal operator)
                           ↓
                [Audit Quality Gate]
               ↙                    ↘
     [Semua Kriteria Lolos]      [Kalori Belum Ada]
               ↓                            ↓
 'physical_measurement_verified'   'nutrition_incomplete'
   (Valid Berat & Kalori)            (Valid Berat Porsi Saja)
               ↓                            ↓
       [Pipeline Regresi]            [Pipeline Regresi]
```

1. `measurement_recorded`: Status *default* saat operator lab selesai menimbang dan memotret porsi sushi.
2. `physical_measurement_verified`: Status pasca-audit setelah foto diverifikasi tidak korup, rekonsiliasi massa $\le 0.5\text{ g}$, dan nilai kalori referensi telah tervalidasi.
3. `nutrition_incomplete`: Status untuk sampel dengan penimbangan fisik terverifikasi, namun nilai kalori USDA masih dalam telaah laboratorium.
4. `rejected`: Status penolakan final bila porsi mengalami kerusakan fisik fatal atau melanggar kriteria Hard Failure.

*Catatan: Status `synthetic_software_test_only` diisolasi khusus untuk pengujian unit software dan dilarang keras masuk ke CSV produksi.*

---

## 4. Verifikasi Uji Software (7 Skenario Uji)

Seluruh 7 kondisi uji wajib telah diimplementasikan dalam [`tests/test_quality_gate_5c1.py`](../../tests/test_quality_gate_5c1.py) menggunakan *isolated synthetic fixtures*:

| No | Nama Skenario Uji | Kondisi Input | Hasil yang Diharapkan | Status Hasil |
| :-: | :--- | :--- | :--- | :---: |
| **1** | `test_1_class_mapping_matches_private11_yaml_directly` | Baca langsung `private11/data.yaml` | Tepat 11 kelas kanonis selaras | **PASS** |
| **2** | `test_2_unknown_class_rejected_hard_failure` | Masukkan kelas fiktif `salmon_nigiri` | Status `BLOCKED`, Hard Failure terpicu | **PASS** |
| **3** | `test_3_synthetic_data_rejected_in_production_mode` | Masukkan status `synthetic_software_test_only`| Status `BLOCKED`, Hard Failure terpicu | **PASS** |
| **4** | `test_4_yolo_detection_failure_treated_as_warning_not_discarded`| Citra polos tanpa deteksi YOLO | Status `WARNING`/`READY`, Data fisik tersimpan | **PASS** |
| **5** | `test_5_corrupt_or_missing_image_triggers_hard_failure`| File citra tidak ada / byte korup | Status `BLOCKED`, Hard Failure terpicu | **PASS** |
| **6** | `test_6_missing_nutrition_does_not_block_physical_weight`| Kolom `reference_kcal` kosong | Status `WARNING`, Data fisik tersimpan 100% | **PASS** |
| **7** | `test_7_model_and_dataset_provenance_metadata_tested_together`| Validasi siklus 4 status empiris | Status validasi provenance terisolasi | **PASS** |

**Hasil Eksekusi:** 7 dari 7 uji lulus ($100\%$) dalam waktu $0.092$ detik. Total uji keseluruhan proyek: 31 dari 31 uji lulus ($100\%$).

---

## 5. Kesimpulan Audit

Sistem *Quality Gate* Tahap 5C.1 telah siap beroperasi. Sistem memberikan perlindungan maksimal terhadap integritas dataset tanpa mengorbankan data fisik laboratorium yang sah.
