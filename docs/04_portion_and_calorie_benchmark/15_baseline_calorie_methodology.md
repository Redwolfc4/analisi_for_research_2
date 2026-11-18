# METODOLOGI ESTIMASI KALORI BASELINE (TAHAP 5E FASE 1.1)
**Formulasi Matematika, Koreksi Dependensi B1 Terhadap B2, Mitigasi Dobel Hitung `gunkan_nori`, dan 6 Status Validitas**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Dokumen:** `BASELINE_CALORIE_METHODOLOGY.md`  
**Tanggal:** 18 November 2026  
**Status:** Metodologi Baseline Fase 1.1 Terkunci  

---

## 1. Hubungan Metodologis Antara B0, B1, dan B2

Pada audit Tahap 5E Fase 1.1, hubungan konseptual dan dependensi antar ketiga metode diperjelas secara transparan:

```
[Bahan Dasar USDA FDC] + [Resep Dekomposisi Komponen]
                         │
                         ▼
           ┌───────────────────────────────┐
           │   Baseline B2 (Core Engine)   │
           │  Dekomposisi Massa Komponen   │
           │   E = Σ (W_k * rho_k / 100)   │
           └──────────────┬────────────────┘
                          │
            (Menghitung Rata-rata Tertimbang)
            rho_komposit = E_B2 / W_total * 100
                          │
                          ▼
           ┌───────────────────────────────┐
           │     Baseline B1 (Turunan)     │
           │      Recipe-Derived Proxy     │
           │    E = W_total * rho_komp     │
           └───────────────────────────────┘

           ┌───────────────────────────────┐
           │     Baseline B0 (Terpisah)    │
           │   Direct Whole-Dish Lookup    │
           │     (FNDDS / Survei Gizi)     │
           └───────────────────────────────┘
```

### A. Baseline B2 (Core Component Engine - Metodologi Inti)
Setiap hidangan sushi $c$ didekomposisi ke dalam 4 komponen fisik: nasi (*shari*), lauk (*neta*), rumput laut (*nori*), dan saus (*mayo/dressing*):
$$E_{\text{dish}}^{(B2)} = \sum_{k \in \{\text{shari}, \text{neta}, \text{nori}, \text{sauce}\}} \left[ W_{c, k} \times \frac{\rho_k^{\text{USDA}}}{100} \right]$$
di mana $\rho_k^{\text{USDA}}$ adalah densitas energi analitis resmi per 100 gram dari USDA SR Legacy:
- $\rho_{\text{shari}} = 130.0\text{ kcal}/100\text{g}$ (USDA #168930)
- $\rho_{\text{salmon}} = 208.0\text{ kcal}/100\text{g}$ (USDA #175167)
- $\rho_{\text{mayo}} = 680.0\text{ kcal}/100\text{g}$ (USDA #171009)
- $\rho_{\text{nori}} = 35.0\text{ kcal}/100\text{g}$ (USDA #168458)
- $\rho_{\text{surimi}} = 95.0\text{ kcal}/100\text{g}$ (USDA #174203)
- $\rho_{\text{tamago}} = 154.0\text{ kcal}/100\text{g}$ (USDA #172185)
- $\rho_{\text{inari}} = 270.0\text{ kcal}/100\text{g}$ (USDA #172451)
- $\rho_{\text{corn}} = 96.0\text{ kcal}/100\text{g}$ (USDA #169999)
- $\rho_{\text{cucumber}} = 15.0\text{ kcal}/100\text{g}$ (USDA #168409)
- $\rho_{\text{tobiko}} = 143.0\text{ kcal}/100\text{g}$ (USDA #175132)

---

### B. Baseline B1 (Recipe-Derived Proxy - Dependen pada B2)
$$E_{\text{dish}}^{(B1)} = W_c^{\text{ref}} \times \left( \frac{\rho_c^{\text{komposit}}}{100} \right)$$
> [!WARNING]
> **Deklarasi Keterikatan Matematis:** Nilai $\rho_c^{\text{komposit}}$ diturunkan langsung dari formula B2:
> $$\rho_c^{\text{komposit}} = \frac{E_{\text{dish}}^{(B2)}}{W_c^{\text{ref}}} \times 100$$
> Kita secara terbuka menyatakan bahwa **B1 BUKAN model independen dari B2**, melainkan representasi kompak dari B2 yang diabstraksikan ke tingkat hidangan lengkap berstatus `RECIPE_DERIVED_PROXY`. Kita **TIDAK MENGALIKAN** berat total sushi dengan densitas satu bahan mentah!

---

### C. Baseline B0 (Direct Complete Dish Lookup)
$$E_{\text{dish}}^{(B0)} = K_c^{\text{survey}}$$
Hanya digunakan bila terdapat survei gizi hidangan utuh resmi (misal USDA FNDDS atau menu resmi kaitenzushi Jepang). Bila hidangan tertentu belum memiliki entri survei utuh, statusnya ditandai:
$$\text{Status}_{B0} = \text{"REFERENCE_UNAVAILABLE"}$$

---

## 2. Protokol Khusus Penanganan `gunkan_nori`

Kelas `gunkan_nori` (ID 3) pada Private11 memiliki 14 anotasi yang secara visual melingkari mangkok rumput laut, bukan porsi hidangan makanan konsumen.

### Aturan Eksekusi:
1. **Kasus Tumpang Tindih (Spatial Containment):**
   Jika terdeteksi objek `gunkan_nori` ($B_{\text{gn}}$) dan objek gunkan isi ($B_{\text{dish}}$) dengan rasio penyerapan:
   $$\text{Containment}(B_{\text{gn}}, B_{\text{dish}}) = \frac{\text{Area}(B_{\text{gn}} \cap B_{\text{dish}})}{\text{Area}(B_{\text{gn}})} \ge 0.40$$
   Maka objek `gunkan_nori` **wajib diserap (*subsumed*)**. Bounding box `gunkan_nori` dieliminasi dari daftar porsi piring dan energinya bernilai $0.0\text{ kcal}$ agar tidak mendobelkan kalori nori yang sudah dihitung dalam hidangan gunkan isi.
2. **Kasus Mandiri (Isolated Detection):**
   Jika `gunkan_nori` terdeteksi sendiri tanpa gunkan isi di dekatnya:
   - Sistem **TIDAK MENAMBAHKANNYA** ke total porsi hidangan (`total_portions`).
   - Sistem menandai status `AMBIGUOUS_COMPONENT` dengan peringatan: `[COMPONENT_ONLY_WARNING] Isolated nori cup detected; excluded from main dish count`.
   - Estimasi wadah kosong ($25.75\text{ kcal}$) hanya dicatat pada log diagnostik.

---

## 3. Pembedaan Objek: Duplikat vs Komponen vs Porsi Berdekatan

Pipeline inferensi membedakan tiga jenis interaksi spasial:

1. **Objek Duplikat (Duplicate Predictions):**
   - Bounding box dari kelas yang sama atau berbeda yang melingkupi objek fisik yang sama persis ($\text{IoU} \ge 0.50$).
   - *Tindakan:* Bounding box dengan keyakinan lebih rendah dibuang melalui Non-Maximum Suppression (NMS).
2. **Objek Komponen (Component-Dish Hierarchy):**
   - Bounding box komponen (`gunkan_nori`) berada di dalam batas hidangan gunkan utama ($\text{Containment} \ge 0.40$).
   - *Tindakan:* Komponen diserap (*subsumed*) ke dalam hidangan utama.
3. **Porsi Sushi Berdekatan (Adjacent Pieces):**
   - Dua potong sushi nigiri atau maki yang bersentuhan di piring saji ($\text{IoU} < 0.35$ dan rasio area sebanding).
   - *Tindakan:* Keduanya dipertahankan sebagai dua porsi terpisah yang masing-masing menyumbang kalori.

---

## 4. Enam Tingkatan Status Validitas Ilmiah

Untuk menjamin kejujuran publikasi ilmiah, setiap parameter dan hasil estimasi diberi label dari 6 status resmi:

1. **`VERIFIED_EXACT_MATCH`**: Bahan USDA FoodData Central 100% cocok nama, bentuk, dan keadaan pangan (misal: raw Atlantic salmon, cooked yellow sweet corn, raw laver nori).
2. **`VERIFIED_COMPARABLE_REFERENCE`**: Rujukan pangan yang sangat mirip dan setara (misal: cooked medium-grain white rice untuk nasi sushi, regular mayonnaise untuk mayo jepang, cooked omelet untuk tamagoyaki).
3. **`RECIPE_DERIVED_PROXY`**: Nilai komposit hidangan yang diturunkan dari asumsi resep komponen B2.
4. **`UNVERIFIED_PORTION_ASSUMPTION`**: Berat porsi (gram) yang masih berbasis aturan praktis kuliner (*rule of thumb*) dan belum ditimbang secara empiris di laboratorium.
5. **`REFERENCE_UNAVAILABLE`**: Tidak tersedianya rujukan resmi yang setara (misal pada Baseline B0 untuk hidangan tertentu).
6. **`AMBIGUOUS_COMPONENT`**: Label yang mewakili anatomi komponen atau anotasi ambigu (`gunkan_nori`).

---

## 5. Kriteria PASS / WARNING / FAIL untuk Implementasi Fase 2

Implementasi kode pada Fase 2 wajib memenuhi tolok ukur:

- **PASS (Lolos Sempurna):**
  - 100% deteksi YOLO E2 terpetakan ke 11 kelas Private11 tanpa KeyError.
  - Perhitungan B2 sesuai eksak dengan formula $\sum [W_k \times \rho_k / 100]$ (selisih $< 0.01\text{ kcal}$).
  - `gunkan_nori` yang tumpang tindih berhasil diserap tanpa menambah kalori ganda.
  - Status validitas tersemat jelas pada setiap entri output JSON/CSV.
- **WARNING (Tinjauan Diperlukan):**
  - Deteksi terisolasi `gunkan_nori` memicu peringatan `AMBIGUOUS_COMPONENT`.
  - Confidence YOLO $< 0.40$ dicatat sebagai low confidence tanpa menggugurkan perhitungan.
- **FAIL (Gagal & Wajib Perbaikan):**
  - Mengalikan berat total sushi dengan densitas satu topping mentah murni.
  - Mengklaim Baseline B1 independen dari B2.
  - Klaim output baseline sebagai "ground truth".
