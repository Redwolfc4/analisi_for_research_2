# RENCANA KERJA TAHAP 5E: BASELINE ESTIMASI KALORI SUSHI DARI GAMBAR (FASE 1.1)
**Arsitektur Sistem, Desain Pipeline Visi-Nutrisi, Rekonsiliasi FDC ID USDA, dan Kesiapan Implementasi**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Dokumen:** `RENCANA_BASELINE_KALORI_TAHAP5E.md`  
**Tanggal:** 18 November 2026  
**Status:** Fase 1.1 Selesai (Audit Koreksi Nutrisi Selesai — Menunggu Persetujuan Implementasi Fase 2)  

---

## 1. Latar Belakang & Penyelarasan Metodologis

Tahap 5E bertujuan membangun sistem inferensi yang menerima citra sushi, mendeteksi objek hidangan menggunakan checkpoint terbaik **YOLOv8n E2 Stage 2** (`runs/sushi/E2_stage2_private11/weights/best.pt`), dan menghitung estimasi kalori berbasis data nutrisi **USDA FoodData Central** yang telah dikoreksi secara analitis pada Fase 1.1.

### Koreksi Utama Fase 1.1:
1. **Penggantian FDC ID yang Salah:** Menghapus FDC ID lama yang keliru (seperti daging sapi giling mentah untuk mayo, kacang babi untuk surimi, dll) dan menggantinya dengan entri resmi USDA SR Legacy.
2. **Penghapusan Asumsi Perkalian Tunggal:** Menghentikan perkalian berat total sushi dengan densitas satu topping mentah.
3. **Penerapan B2 sebagai Engine Inti:** Menghitung kalori hidangan berbasis dekomposisi massa nasi, topping, nori, dan saus. Baseline B1 dinyatakan secara transparan sebagai turunan tertimbang (*recipe-derived proxy*) dari B2.
4. **Isolasi Semantik `gunkan_nori`:** Menjamin `gunkan_nori` tidak dihitung sebagai hidangan porsi mandiri dan diserap saat tumpang-tindih.

---

## 2. Arsitektur Pipeline Sistem Terkoreksi

```mermaid
flowchart TD
    IMG["Citra Input (JPEG / PNG)"] --> YOLO["Deteksi Objek: YOLOv8n E2 Stage 2<br/>(conf >= 0.25, imgsz = 640)"]
    YOLO --> NMS["Filter Overlapping & Duplikasi BBox<br/>(IoU >= 0.50 Non-Max Suppression)"]
    NMS --> CMAP["Pemetaan Kelas Kanonis Private11<br/>(sushi_ai.core.class_mapping)"]
    
    CMAP --> GN_CHECK{"Apakah Terdeteksi<br/>gunkan_nori?"}
    GN_CHECK -- Ya, Containment >= 0.40 dengan Gunkan lain --> SUPPRESS["Subsume gunkan_nori<br/>(Eliminasi Dobel Kalori)"]
    GN_CHECK -- Mandiri / Tanpa Gunkan lain --> WARN_GN["Tandai: AMBIGUOUS_COMPONENT<br/>Keluarkan dari Total Porsi"]
    GN_CHECK -- Bukan gunkan_nori --> DISH["Porsi Hidangan Sah"]
    
    SUPPRESS --> PORTION["Rekap Jumlah Porsi Hidangan"]
    WARN_GN --> PORTION
    DISH --> PORTION
    
    PORTION --> B2_CORE["Engine Inti B2: Dekomposisi Komponen USDA<br/>E = Σ (W_k * rho_k_USDA / 100)"]
    B2_CORE --> B1_PROXY["Baseline B1: Recipe-Derived Proxy<br/>E = W_total * rho_komposit"]
    B2_CORE --> B0_SURVEY["Baseline B0: Survey Foods FNDDS<br/>(Jika Tersedia)"]
    
    B1_PROXY --> OUT["Output Terstruktur (JSON & CSV)<br/>dengan 6 Tingkatan Status Validitas"]
    B2_CORE --> OUT
    B0_SURVEY --> OUT
```

---

## 3. Rencana Perubahan Kode untuk Fase 2

Setelah persetujuan Fase 1.1 diberikan oleh sensei, pengerjaan implementasi kode Fase 2 akan mencakup:

### 1. Pembaharuan Skema Nutrisi Master
Membuat file skema nutrisi baru yang bersih: [`data/schemas/usda_verified_nutrition_reference.csv`](../../data/schemas/usda_verified_nutrition_reference.csv) yang memuat 10 bahan dasar USDA SR Legacy resmi beserta FDC ID, densitas energi analitis, dan rasio dekonstruksi 11 kelas Private11.

### 2. Penambahan `BaselineCalorieEstimator` pada `sushi_ai/portion/calorie.py`
Membangun modul estimasi baseline dengan dukungan:
- `method="B2"` (Default and Core Engine)
- `method="B1"` (Recipe-Derived Proxy)
- `method="B0"` (Direct Survey Lookup)
- Logika supresi spasial untuk `gunkan_nori` dan NMS filter antar deteksi.

### 3. Pembuatan Runner CLI `estimate_calories_baseline.py`
CLI mandiri untuk menguji citra sushi riil:
```bash
./Env/bin/python estimate_calories_baseline.py --image extracted/sushi_dua_tahap/private11/test/images/sample.jpg --baseline B2 --output-json output.json
```

### 4. Rangkaian Pengujian Unit (`tests/test_baseline_calorie_5e.py`)
Mencakup pengujian otomatis:
- Integritas FDC ID dan densitas USDA (memastikan tidak ada lagi FDC salah seperti 174036 untuk mayo).
- Verifikasi formula matematika B2 vs B1.
- Supresi `gunkan_nori` saat tumpang tindih dengan gunkan isi.
- Validasi skema output JSON/CSV dengan 6 tingkatan status validitas.

---

## 4. Keterbatasan Ilmiah (Scientific Caveats)

1. **Estimasi Resep Statis:** Nilai kalori B2 bergantung pada asumsi gramasi nasi $20\text{g}$, topping $14\text{g}$, dan mayo $4\text{g}$ yang berstatus `UNVERIFIED_PORTION_ASSUMPTION`.
2. **Ketiadaan Pengukuran Tebal Neta:** Deteksi 2D belum mampu membedakan irisan tebal vs tipis tanpa penimbangan laboratorium.
3. **Fungsi Hipotesis Nol:** Baseline ini diposisikan sebagai batas bawah perbandingan (*lower baseline*) untuk menguji apakah model regresi porsi berbasis fitur visual (Tahap 6) memberikan signifikansi perbaikan akurasi.

---

## 5. Pernyataan Mandatori STOP

> [!CAUTION]
> **Pemberhentian Mandatori (MANDATORY STOP):**  
> Sesuai batasan instruksi kerja riset:
> - Tidak ada training model atau modifikasi dataset/checkpoint asli.
> - Tidak ada kode Fase 2 yang dieksekusi sebelum persetujuan ini.
> 
> **Pengerjaan dihentikan di sini (STOP) untuk menunggu peninjauan dan persetujuan (APPROVAL) dari sensei atas dokumen perencanaan Fase 1.1 ini sebelum melanjutkan ke implementasi kode Fase 2.**
