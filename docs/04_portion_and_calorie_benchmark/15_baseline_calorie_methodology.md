# METODOLOGI ESTIMASI KALORI BASELINE (TAHAP 5E)
**Formulasi Matematika Tiga Baseline (B0, B1, B2), Mitigasi Risiko Dobel Hitung, dan Skema Output Terstruktur**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Dokumen:** `BASELINE_CALORIE_METHODOLOGY.md`  
**Tanggal:** 18 November 2026  
**Status:** Metodologi Baseline Terkunci untuk Fase 1  

---

## 1. Perbandingan Tiga Pendekatan Baseline

Estimasi kalori sushi berbasis citra tanpa penimbangan fisik (Tahap 5E) dirancang melalui 3 pendekatan baseline dengan tingkat granularitas berbeda:

| Karakteristik | Baseline B0 (Direct Piece Calorie) | Baseline B1 (Reference Weight × USDA Density) | Baseline B2 (Component Mass Decomposition) |
| :--- | :--- | :--- | :--- |
| **Deskripsi Inti** | Kalori referensi langsung per potong hidangan. | Berat standar per potong dikalikan densitas energi USDA (kcal/100g). | Dekomposisi massa per bahan penyusun (nasi, neta, nori, saus) dikalikan energi masing-masing. |
| **Formulasi Utama** | $E_{\text{dish}} = K_c^{\text{ref}}$ | $E_{\text{dish}} = W_c^{\text{ref}} \times \left(\frac{\rho_c^{\text{kcal}}}{100}\right)$ | $E_{\text{dish}} = \sum_{k} W_{c, k} \times \left(\frac{\rho_k^{\text{kcal}}}{100}\right)$ |
| **Kebutuhan Data** | Tabel kalori per potong tunggal. | Berat referensi per kelas ($W_c^{\text{ref}}$) + Densitas USDA per 100g. | Resep dekonstruksi gramasi shari, neta, nori, saus + FDC ID tiap bahan. |
| **Asumsi Geometri** | Nol asumsi (murni pengenalan kelas dan jumlah). | Berat diasumsikan seragam per kelas sesuai porsi standar. | Rasio bahan diasumsikan tetap sesuai resep kuliner baku. |
| **Kelebihan** | Sangat sederhana, tidak rentan distorsi skala kamera. | Transparan, memisahkan massa fisik dari profil nutrisi USDA, mudah diaudit. | Paling granular, merefleksikan pengaruh kalori saus mayones dan variasi topping. |
| **Kelemahan** | Mengabaikan variabilitas porsi fisik sama sekali. | Belum menyesuaikan ukuran porsi individual jika ada porsi jumbo/kecil. | Sangat sensitif terhadap variasi resep antar restoran sushi. |
| **Tingkat Kelayakan** | **Layak (Cepat)** | **PALING LAYAK (Metodologi Utama JOUTICA)** | **Layak (Sebagai Analisis Komparatif)** |

> [!IMPORTANT]
> **Rekomendasi Pemilihan:** **Baseline B1** dipilih sebagai **Baseline Utama (Primary Baseline)** karena memberikan keseimbangan optimal antara transparansi nutrisi analitis USDA dan kesiapan data tanpa spekulasi resep mikroskopis. **Baseline B0** dan **B2** diimplementasikan sebagai komparator (*secondary baselines*).

---

## 2. Formulasi Matematika Rinci

Misalkan sebuah citra menghasilkan $N$ deteksi bounding box yang lolos ambang batas keyakinan ($\text{conf} \ge \tau$):
$$\mathcal{D} = \left\{ (b_i, c_i, s_i) \mid i = 1, \dots, N \right\}$$
di mana $b_i = (x_1, y_1, x_2, y_2)$ adalah koordinat bounding box, $c_i \in \{0, \dots, 10\}$ adalah kelas Private11, dan $s_i \in [0, 1]$ adalah skor keyakinan deteksi YOLO.

### A. Baseline B0: Direct Energy Lookup
$$E_{\text{total}}^{(B0)} = \sum_{i=1}^{N} K_{c_i}^{\text{ref}}$$
di mana $K_c^{\text{ref}}$ diambil langsung dari nilai kalori rata-rata per porsi menu.

### B. Baseline B1: Mass $\times$ USDA Composite Density (Primary Baseline)
$$W_{\text{total}}^{(B1)} = \sum_{i=1}^{N} W_{c_i}^{\text{ref}}$$
$$E_{\text{total}}^{(B1)} = \sum_{i=1}^{N} \left[ W_{c_i}^{\text{ref}} \times \frac{\rho_{c_i}^{\text{kcal}}}{100} \right]$$
di mana:
- $W_c^{\text{ref}}$ adalah berat standar kelas $c$ dalam gram (contoh: $34.0\text{ g}$ untuk `aburi_salmon_nigiri`, $38.0\text{ g}$ untuk `tamago_nigiri`).
- $\rho_c^{\text{kcal}}$ adalah densitas energi komposit dalam $\text{kcal}/100\text{g}$ dari USDA FoodData Central (contoh: $172.0\text{ kcal}/100\text{g}$ untuk `aburi_salmon_nigiri`).

### C. Baseline B2: Constituent Recipe Decomposition
$$W_{\text{total}}^{(B2)} = \sum_{i=1}^{N} \left( W_{c_i, \text{shari}} + W_{c_i, \text{neta}} + W_{c_i, \text{nori}} + W_{c_i, \text{sauce}} \right)$$
$$E_{\text{total}}^{(B2)} = \sum_{i=1}^{N} \left[ \sum_{k \in \mathcal{K}} W_{c_i, k} \times \frac{\rho_k^{\text{kcal}}}{100} \right]$$
di mana $\mathcal{K} = \{\text{shari}, \text{neta}, \text{nori}, \text{sauce}\}$ dengan nilai densitas spesifik per bahan murni:
- $\rho_{\text{shari}} = 145.0\text{ kcal}/100\text{g}$ (Nasi bumbu cuka, USDA #170495)
- $\rho_{\text{nori}} = 35.0\text{ kcal}/100\text{g}$ (Lembaran rumput laut kering)
- $\rho_{\text{mayo}} = 680.0\text{ kcal}/100\text{g}$ (Kewpie Japanese mayonnaise, USDA #174036)

---

## 3. Protokol Mitigasi Risiko Penghitungan

Untuk menjaga ketat validitas ilmiah, sistem mengimplementasikan lima filter proteksi:

### 1. Mitigasi Duplikasi Deteksi (Overlapping NMS Filter)
Jika dua bounding box $b_i$ dan $b_j$ mendeteksi objek yang sama dengan $\text{IoU}(b_i, b_j) \ge 0.50$:
- Bounding box dengan skor keyakinan lebih rendah dieliminasi.
- Mencegah penghitungan porsi ganda pada satu potong sushi yang sama.

### 2. Penanganan Khusus Kelas Ambigu `gunkan_nori`
- Kelas `gunkan_nori` (ID 3) **TIDAK BOLEH** dihitung otomatis sebagai hidangan tambahan jika terdeteksi tumpang-tindih atau bersinggungan dengan kelas gunkan lain (`corn_mayo_gunkan`, `tobiko_gunkan`).
- Jika sebuah bounding box `gunkan_nori` memiliki rasio penyerapan spatial (*spatial containment*) $\ge 0.40$ dengan porsi gunkan hidangan utuh, maka `gunkan_nori` diserap (*subsumed*) dan kalorinya **tidak ditambahkan**.
- Jika `gunkan_nori` terdeteksi mandiri tanpa gunkan lain, ia diberi penanda `status: "COMPONENT_ONLY_WARNING"` dengan nilai berat wadah $22\text{ g}$ ($31.9\text{ kcal}$).

### 3. Pemisahan Skor Keyakinan YOLO vs Akurasi Kalori
- **Larangan Metodologis:** Skor keyakinan YOLO ($s_i \in [0, 1]$) hanya menunjukkan keyakinan fitur visual detektor objek, **BUKAN** ketepatan atau kepastian estimasi kalori!
- Laporan output wajib memisahkan secara tegas:
  - `detection_confidence`: $0.94$ (Keyakinan visi)
  - `calorie_validity_status`: `"VERIFIED_REFERENCE"` (Status referensi gizi)
  - `estimation_uncertainty_note`: `"Dietary reference estimate without direct physical weighing"`

### 4. Pembedaan Tegas Terminologi Massa
Dalam seluruh visualisasi dan output data:
- `actual_weight_g`: Selalu bernilai `null` / `None` pada Tahap 5E (karena tanpa penimbangan fisik).
- `reference_weight_g`: Nilai berat standar literatur kuliner per potong.
- `predicted_weight_g`: Nilai berat jika menggunakan estimasi visual regresi (belum diterapkan pada baseline).
- `estimated_kcal`: Hasil perhitungan kalori baseline.

### 5. Pernyataan Non-Ground Truth
Seluruh artefak JSON, CSV, dan laporan menyertakan metadata:
```json
"ground_truth_status": "proxy_baseline_heuristic_not_ground_truth"
```

---

## 4. Spesifikasi Skema Output Terstruktur

Output sistem estimasi kalori baseline wajib mematuhi skema JSON standar berikut:

```json
{
  "image_path": "extracted/sushi_dua_tahap/private11/test/images/sample_01.jpg",
  "model_checkpoint": "runs/sushi/E2_stage2_private11/weights/best.pt",
  "baseline_method": "B1_REFERENCE_WEIGHT_X_USDA_DENSITY",
  "timestamp": "2026-11-18T13:14:19+07:00",
  "summary": {
    "total_pieces_detected": 4,
    "total_estimated_weight_g": 144.0,
    "total_estimated_kcal": 242.0,
    "unique_classes_count": 2,
    "contains_component_only_detections": false,
    "ground_truth_status": "proxy_baseline_heuristic_not_ground_truth"
  },
  "detections": [
    {
      "detection_id": 1,
      "class_id": 0,
      "class_name": "aburi_salmon_nigiri",
      "confidence": 0.932,
      "bbox_xyxy": [124.5, 210.0, 310.2, 450.8],
      "reference_weight_g": 34.0,
      "usda_fdc_id": "175167",
      "kcal_density_per_100g": 172.0,
      "estimated_kcal": 58.48,
      "validity_status": "VERIFIED_REFERENCE",
      "notes": "Standard torched salmon nigiri piece"
    }
  ]
}
```

---

## 5. Kriteria PASS / FAIL untuk Implementasi Fase 2

Implementasi kode pada Fase 2 dinyatakan **PASS** apabila memenuhi seluruh parameter berikut:

1. **Class Integrity:** 100% deteksi terpetakan ke 11 kelas resmi Private11 tanpa KeyError atau fallback tak terdefinisi.
2. **IoU Suppression:** Tidak ada bounding box duplikat yang lolos jika IoU $\ge 0.50$.
3. **Gunkan Nori Safety:** Tidak ada pembengkakan kalori ganda akibat anotasi `gunkan_nori` yang tumpang-tindih dengan gunkan utuh.
4. **Calculated Discrepancy:** Selisih antara perhitungan manual $W \times \rho / 100$ dan output modul adalah $0.00$ (toleransi rounding $< 0.01$).
5. **Format Validation:** Output JSON dan CSV tervalidasi skema dan dapat dibaca oleh modul evaluasi tanpa galat parsing.
