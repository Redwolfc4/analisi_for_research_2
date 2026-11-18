# RENCANA KERJA TAHAP 5E: BASELINE ESTIMASI KALORI SUSHI DARI GAMBAR
**Arsitektur Sistem, Desain Pipeline Visi-Nutrisi, Rencana Integrasi Kode, dan Pengujian Validasi**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Dokumen:** `RENCANA_BASELINE_KALORI_TAHAP5E.md`  
**Tanggal:** 18 November 2026  
**Status:** Fase 1 Selesai (Rencana Kerja & Desain Sistem Terverifikasi)  

---

## 1. Latar Belakang & Tujuan Tahap 5E

Tahap 5E mempersiapkan sistem inferensi menyeluruh (*end-to-end inference pipeline*) yang menerima citra sushi (piring tunggal atau multi-porsi), mendeteksi objek hidangan menggunakan checkpoint terbaik **YOLOv8n E2 Stage 2** (`runs/sushi/E2_stage2_private11/weights/best.pt`), dan menghitung estimasi kalori berbasis data referensi terverifikasi (tanpa memerlukan timbangan fisik atau model regresi empiris).

### Tujuan Utama:
1. Menghubungkan deteksi objek visi komputer dengan pustaka nutrisi terstandarisasi USDA FoodData Central.
2. Menyediakan **Baseline Standar Ilmiah** (pembanding awal) yang akan menjadi tolok ukur komparasi bagi model regresi porsi empiris (Tahap 6 mendatang).
3. Menerapkan mekanisme pencegahan dobel hitung (*anti-double counting*) dan mitigasi ambiguitas semantik `gunkan_nori`.
4. Menghasilkan output terstruktur dalam format JSON dan CSV yang siap dipakai oleh aplikasi maupun evaluasi riset.

---

## 2. Audit Implementasi Modul yang Tersedia

Berdasarkan pemeriksaan kode proyek Sushi AI:

| Modul / Komponen | Lokasi File | Status Saat Ini | Rencana Perubahan / Penambahan pada Fase 2 |
| :--- | :--- | :---: | :--- |
| **Model YOLO E2** | `runs/sushi/E2_stage2_private11/weights/best.pt` | **READY (SOTA)** | Digunakan langsung untuk inferensi deteksi (11 kelas Private11, mAP50 96.28%). Tidak diubah. |
| **Class Mapping** | `sushi_ai/core/class_mapping.py` | **READY** | Menyediakan nama dan ID 11 kelas resmi Private11 secara dinamis. |
| **Pustaka Nutrisi** | `nutrition_dataset_schema.csv` | **READY** | Menyediakan nilai $W_c^{\text{ref}}$, FDC ID, $\text{kcal}/100\text{g}$, dan rasio shari/neta untuk 11 kelas. |
| **Engine Kalori** | `sushi_ai/portion/calorie.py` | **PERLU PERLUASAN** | Saat ini hanya mendukung kalkulasi berbasis regresi DataFrame. **Akan ditambahkan class `BaselineCalorieEstimator` untuk mendukung metode B0, B1, dan B2.** |
| **Parser Nutrisi** | `sushi_ai/evaluation/nutrition.py` | **PERLU PENYESUAIAN** | Dictionary key saat ini menggunakan prefix `private_`. Akan disesuaikan agar menerima nama kanonis tanpa prefix. |
| **Modul Fusi/Anti-Overlap** | `sushi_ai/evaluation/fusion.py` | **READY** | Logika spatial containment dan suppression disadur untuk menyaring `gunkan_nori`. |
| **CLI / Runner** | *Belum ada script mandiri* | **AKAN DIBUAT** | Akan dibuat script `estimate_calories_baseline.py` dan subcommand CLI `sushi-ai estimate-baseline`. |

---

## 3. Desain Arsitektur Pipeline Sistem

Alur eksekusi data dirancang secara linier, deterministik, dan bebas kebocoran:

```mermaid
flowchart TD
    IMG["Citra Input (JPEG / PNG)"] --> YOLO["Deteksi Objek: YOLOv8n E2 Stage 2<br/>(conf >= 0.25, imgsz = 640)"]
    YOLO --> NMS["Filter Overlapping & Duplikasi BBox<br/>(IoU >= 0.50 Non-Max Suppression)"]
    NMS --> CMAP["Pemetaan Kelas Kanonis Private11<br/>(sushi_ai.core.class_mapping)"]
    CMAP --> GN_CHECK{"Apakah Terdeteksi<br/>gunkan_nori?"}
    
    GN_CHECK -- Ya, bertumpukan dengan Gunkan lain --> SUPPRESS["Subsume gunkan_nori<br/>(Jangan Dobel Kalori)"]
    GN_CHECK -- Mandiri / Tanpa Gunkan lain --> WARN_GN["Tandai: COMPONENT_ONLY_WARNING<br/>Hitung Kalori Wadah (31.9 kcal)"]
    GN_CHECK -- Tidak --> DISH["Porsi Hidangan Normal"]
    
    SUPPRESS --> PORTION["Hitung Jumlah Porsi per Kelas"]
    WARN_GN --> PORTION
    DISH --> PORTION
    
    PORTION --> METHOD{"Pilih Metode Baseline"}
    METHOD -- B0 --> B0_CALC["B0: Kalori Langsung per Pcs"]
    METHOD -- B1 (Utama) --> B1_CALC["B1: Berat Ref (g) x USDA kcal/100g"]
    METHOD -- B2 --> B2_CALC["B2: Dekomposisi Nasi + Neta + Saus"]
    
    B0_CALC --> OUT["Skema Output Terstruktur<br/>(JSON, CSV, Terminal Table)"]
    B1_CALC --> OUT
    B2_CALC --> OUT
```

---

## 4. Rencana Implementasi Teknis (Fase 2)

Setelah Fase 1 disetujui sensei, pengerjaan Fase 2 akan mencakup:

### 1. Perluasan Modul `sushi_ai/portion/calorie.py`
Menambahkan kelas `BaselineCalorieEstimator`:
```python
class BaselineCalorieEstimator:
    def __init__(self, schema_csv="nutrition_dataset_schema.csv"):
        ...
    def estimate_from_detections(
        self,
        detections: List[Dict],
        method: str = "B1",
        iou_suppression_thresh: float = 0.50,
    ) -> Dict[str, Any]:
        ...
```

### 2. Pembuatan Runner CLI & API `estimate_calories_baseline.py`
Argumen yang didukung:
- `--image`: Jalur ke file citra tunggal atau folder citra.
- `--model`: Path checkpoint YOLO (default: `runs/sushi/E2_stage2_private11/weights/best.pt`).
- `--baseline`: Pilihan metode (`B0`, `B1`, atau `B2`; default: `B1`).
- `--conf`: Ambang batas deteksi (default: `0.25`).
- `--output-json`: Menyimpan ringkasan detail ke format JSON.
- `--output-csv`: Menyimpan ringkasan deteksi ke format CSV.

### 3. Pembuatan Rangkaian Pengujian Unit (`tests/test_baseline_calorie_5e.py`)
Menguji secara terisolasi:
1. Pemuatan skema nutrisi dan berat referensi 11 kelas tanpa KeyError.
2. Akurasi kalkulasi aritmatika Baseline B0, B1, dan B2.
3. Penyerapan (*suppression*) `gunkan_nori` saat tumpang tindih.
4. Filter deteksi duplikat (*overlapping suppression*).
5. Validasi skema output JSON dan pencegahan klaim *ground truth*.

---

## 5. Keterbatasan Ilmiah & Batas Validitas (Scientific Limitations)

Peneliti wajib mencatat keterbatasan intrinsik dari metode baseline ini dalam naskah publikasi:
1. **Tidak Memperhitungkan Ketebalan Irisan:** Dua porsi `aburi_salmon_nigiri` dengan irisan salmon tebal ($18\text{ g}$) dan tipis ($10\text{ g}$) akan diestimasi memiliki kalori identik ($58.5\text{ kcal}$) karena mengandalkan berat referensi seragam ($34\text{ g}$).
2. **Ketiadaan Skala Metrik 3D:** Tanpa penanda skala (seperti ArUco) atau kamera kedalaman (*depth sensor*), variasi jarak kamera ke piring tidak mengubah estimasi berat potong.
3. **Variabilitas Formulasi Saus:** Kandungan kalori mayones torched diasumsikan tetap ($4\text{ g}$ per porsi, $680\text{ kcal}/100\text{g}$), padahal volume saus di restoran riil dapat bervariasi antara $2 - 8\text{ g}$.
4. **Peran Metodologis Baseline:** Baseline ini berfungsi sebagai **hipotesis nol (*null model*)** untuk membuktikan apakah regresi porsi berbasis fitur visual (Tahap 6) memberikan signifikansi peningkatan akurasi (*statistically significant improvement*) dibanding sekadar mengalikan jumlah potong dengan berat rata-rata.

---

## 6. Kesiapan Fase 1 & Prosedur Transisi ke Fase 2

Fase 1 (Audit & Perencanaan) telah **SELESAI LENGKAP**.

> [!CAUTION]
> **Pemberhentian Mandatori (MANDATORY STOP):**  
> Sesuai batasan instruksi kerja:
> - Tidak ada kode yang diubah pada Fase 1.
> - Tidak ada training model baru atau modifikasi checkpoint.
> - Tidak ada dependensi baru yang diinstal.
> 
> **Pengerjaan dihentikan di sini (STOP) untuk menunggu peninjauan dan persetujuan (APPROVAL) dari sensei sebelum melanjutkan ke implementasi kode Fase 2.**
