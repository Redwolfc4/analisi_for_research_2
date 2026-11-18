# IMPLEMENTASI SUSHIPORTION-BENCH: STRUKTUR DATASET & PROTOKOL REKONSILIASI MASSA
**Spesifikasi Teknis Basis Data Ground Truth Fisik untuk Regresi Porsi dan Estimasi Kalori**

**Peran:** Senior Machine Learning Engineer & Scientific Data Engineer  
**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra (Opsi C)  
**Dokumen:** Spesifikasi Implementasi Struktur Data & Skema Metadata  
**Tanggal:** 17 November 2026  
**Status:** **IMPLEMENTED & STRUCTURED (READY FOR FIELD ACQUISITION)**

---

## 1. Desain Struktur Direktori Dataset Terisolasi

Untuk menjamin integritas data dan mencegah konflik dengan dataset deteksi yang telah ada (`private11` dan `public10`), `SushiPortion-Bench` ditempatkan pada direktori mandiri:

```
data/sushiportion_bench/
├── metadata/
│   ├── sushi_portion_schema.csv         # Skema relasional & catatan ground truth
│   ├── usda_nutrition_reference.csv     # Basis data nutrisi FDC terverifikasi
│   └── sessions_manifest.json          # Metadata sesi, pencahayaan, dan perangkat
├── images/
│   ├── session_01/
│   │   ├── portion_001_90deg.jpg        # Pandangan orthogonal (nadir)
│   │   ├── portion_001_45deg.jpg        # Pandangan oblique (profil ketinggian)
│   │   └── portion_001_15deg.jpg        # Pandangan samping (ketebalan)
│   └── session_02/
│       └── ...
└── splits/
    ├── group_kfold_splits.json          # Partisi fold berbasis portion_id & session_id
    └── loso_splits.json                 # Partisi Leave-One-Session-Out
```

---

## 2. Relasi Entitas Data (Entity-Relationship Model)

Dataset menghubungkan 4 tingkatan hierarki entitas:

```
┌────────────────────────────────────────────────────────┐
│ SESSION_ID (Sesi Akuisisi: Hari, Lokasi, Pencahayaan)   │
└───────────────────────────┬────────────────────────────┘
                            │ 1 : N
                            ▼
┌────────────────────────────────────────────────────────┐
│ PORTION_ID (Satu Porsi Fisik Nyata di Atas Piring)     │
│ Atribut: Kelas, Total Berat Tertimbang, Komponen Massa │
└───────────────────────────┬────────────────────────────┘
                            │ 1 : N
                            ▼
┌────────────────────────────────────────────────────────┐
│ IMAGE_ID (Foto Spesifik: View Angle 90°, 45°, 15°)     │
│ Atribut: Resolusi, Eksposur, Penanda Skala ArUco       │
└────────────────────────────────────────────────────────┘
```

> [!IMPORTANT]
> **Aturan Partisi Bebas Kebocoran (Data Leakage Constraint):**  
> Seluruh foto (`image_id`) yang berasal dari porsi fisik yang sama (`portion_id`) **wajib berada di dalam split yang sama** (100% train atau 100% test). Dilarang keras menempatkan foto sudut $90^\circ$ di train fold dan foto sudut $45^\circ$ dari porsi yang sama di test fold.

---

## 3. Protokol Rekonsiliasi Massa & Penanganan Missing Value

### 3.1 Hukum Kekekalan Massa Pengukuran
Untuk setiap porsi yang diukur secara dekonstruktif, toleransi galat pengukuran ($\delta$) ditetapkan sebesar **$\pm 0.5\text{ gram}$** (memperhitungkan residu saus/nasi yang tertinggal di permukaan alat pemotong):

$$\Delta = \left| W_{\text{measured}} - \left( W_{\text{rice}} + W_{\text{topping}} + W_{\text{sauce}} \right) \right|$$

- Jika $\Delta \le 0.5\text{ g}$: Data dianggap **VALID** dan memenuhi hukum kekekalan massa.
- Jika $\Delta > 0.5\text{ g}$: Data ditandai `FLAG_MASS_DISCREPANCY` untuk penimbangan ulang atau koreksi tare.

### 3.2 Penanganan Komponen yang Tidak Terpisahkan (Strict Missing Value Policy)
- Pada beberapa jenis sushi (misal: *tamago_kani_uramaki* di mana mayones diaduk di dalam nasi gulung), massa saus tidak dapat dipisahkan secara fisik dari nasi.
- **Kebijakan Ilmiah:** Atribut `sauce_weight_g` wajib dicatat sebagai **`NaN` / kosong (*missing value*)**.
- **Dilarang keras menebak (*imputasi fiktif*)** persentase saus jika tidak ada bukti timbangan aktual. Berat total $W_{\text{measured}}$ tetap valid digunakan untuk supervisi regresi total.

---

## 4. Kebijakan Deskripsi Alat Timbang (Metrological Honesty Policy)

Sesuai standar kejujuran ilmiah:
1. **Verifikasi Alat Timbang:**  
   Perangkat penimbang digital konsumen/dapur ($\pm 0.1\text{g}$) **dilarang disebut sebagai "timbangan analitik laboratorium" (*laboratory analytical balance*)** kecuali perangkat tersebut memiliki sertifikat kalibrasi metrologi resmi dari badan akreditasi (seperti KAN/BSN).
2. **Deskripsi yang Sah dalam Naskah Publikasi:**  
   *"Digital precision scale with 0.1g resolution, tared prior to each measurement, and verified against calibrated standard test weights (50g and 100g). Investigated under ambient room temperature (24±2°C)."*

---

## 5. Integrasi Penanda Skala Metrik (ArUco Marker)

1. **Spesifikasi Marker:**  
   ArUco Dictionary: `DICT_4X4_50`, Marker ID: `0`, Ukuran Fisik Nyata: $50.0 \times 50.0\text{ mm}$.
2. **Posisi Penempatan:**  
   Diletakkan pada bidang datar yang sejajar dengan dasar piring sushi, berjarak 5–10 cm dari bibir piring tanpa menutupi hidangan.
3. **Faktor Skala Piksel ke Milimeter:**
   $$s = \frac{\text{Panjang Sisi Marker (Piksel)}}{50.0\text{ mm}} \quad (\text{px}/\text{mm})$$
   Faktor skala ini digunakan oleh Metode Regresi 2 (Geometri) untuk mengonversi bounding box ke dimensi metrik nyata ($L_{\text{mm}}, W_{\text{mm}}$).

