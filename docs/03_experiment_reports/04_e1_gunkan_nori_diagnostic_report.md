# LAPORAN DIAGNOSTIK MENDALAM: ANOMALI ZERO RECALL `gunkan_nori` PADA TEST SET E1

**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra (Opsi C)  
**Model Diuji:** Baseline Private11 (`runs/sushi/E1_full_private11/weights/best.pt`)  
**Tanggal Audit:** 16 November 2026  
**Status:** **INVESTIGASI TUNTAS (EMPIRICAL ROOT CAUSE IDENTIFIED)**

---

## 1. Rumusan Masalah & Anomali
Pada evaluasi resmi Validation Set (144 citra, 1.077 bounding box), kelas `gunkan_nori` (ID 3) mencatatkan performa sangat tinggi:
- **Validation Precision:** 96.70%
- **Validation Recall:** 97.06%
- **Validation mAP50:** 99.20%
- **Validation mAP50-95:** 75.90%

Namun, pada evaluasi eksploratif Internal Test Set (137 citra, 1.401 bounding box), kelas `gunkan_nori` menghasilkan:
- **Test Precision:** 100.00%
- **Test Recall:** **0.00% (0 / 14 terdeteksi)**
- **Test mAP50:** **0.00%**
- **Test mAP50-95:** **0.00%**

Investigasi ini dilakukan secara empiris tanpa asumsi untuk memverifikasi apakah zero recall disebabkan oleh ambang batas confidence, kegagalan lokalisasi IoU, supresi NMS, atau pergeseran label anotasi (*ground truth mislabeling*).

---

## 2. Verifikasi Skema Kelas pada `data.yaml`

File skema: `extracted/sushi_dua_tahap/private11/data.yaml`
```yaml
nc: 11
names:
  0: aburi_salmon_nigiri
  1: aburi_salmon_nigiri_mayo
  2: corn_mayo_gunkan
  3: gunkan_nori
  4: kani_nigiri
  5: kani_salad_inari
  6: kappa_maki
  7: tamago_kani_uramaki
  8: tamago_maki
  9: tamago_nigiri
  10: tobiko_gunkan
```
**Temuan Skema:**
- `gunkan_nori` terdaftar resmi pada **Class ID 3**.
- Kelas hidangan gunkan lainnya adalah `corn_mayo_gunkan` (ID 2) dan `tobiko_gunkan` (ID 10).

---

## 3. Audit Seluruh 14 Bounding Box `gunkan_nori` pada Test Set

Seluruh 14 bounding box `gunkan_nori` di dalam split `test/labels` diaudit secara individual terhadap citra fisiknya di `test/images`:

| No | File Citra Uji | Koordinat Ground Truth ($x, y, w, h$) | IoU Prediksi Terbaik | Kelas Prediksi Terpilih | Confidence Model | Jumlah Kandidat Nori (Conf $\ge 0.001$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | `...Pro_0359_jpg.rf.356f973a...jpg` | [0.1697, 0.8127, 0.1779, 0.1501] | **0.8454** | `tobiko_gunkan` (ID 10) | **0.7901** | 0 |
| 2 | `...Pro_0359_jpg.rf.3dc5ce93...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | **0.9425** | `tobiko_gunkan` (ID 10) | **0.9314** | 0 |
| 3 | `...Pro_0359_jpg.rf.56939305...jpg` | [0.8823, 0.2193, 0.1824, 0.1512] | **0.9003** | `tobiko_gunkan` (ID 10) | **0.8426** | 0 |
| 4 | `...Pro_0360_jpg.rf.16356bd0...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | **0.9398** | `tobiko_gunkan` (ID 10) | **0.9355** | 0 |
| 5 | `...Pro_0362_jpg.rf.10f9cc28...jpg` | [0.1365, 0.2643, 0.1624, 0.1483] | **0.8938** | `tobiko_gunkan` (ID 10) | **0.8693** | 0 |
| 6 | `...Pro_0362_jpg.rf.84522d05...jpg` | [0.8998, 0.8508, 0.1606, 0.1514] | **0.8658** | `tobiko_gunkan` (ID 10) | **0.8741** | 0 |
| 7 | `...Pro_0362_jpg.rf.c0890562...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | **0.9312** | `tobiko_gunkan` (ID 10) | **0.9394** | 0 |
| 8 | `...Pro_0363_jpg.rf.d6bb99dc...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | **0.9233** | `tobiko_gunkan` (ID 10) | **0.9411** | 0 |
| 9 | `...Pro_0364_jpg.rf.2dbc6daf...jpg` | [0.7432, 0.1258, 0.1749, 0.1531] | **0.8954** | `tobiko_gunkan` (ID 10) | **0.8612** | 1 (conf: 0.012) |
| 10 | `...Pro_0364_jpg.rf.b7acc287...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | **0.9226** | `tobiko_gunkan` (ID 10) | **0.9421** | 0 |
| 11 | `...Pro_0364_jpg.rf.ffbd87e8...jpg` | [0.2338, 0.1662, 0.1516, 0.1433] | **0.9450** | `tobiko_gunkan` (ID 10) | **0.8532** | 0 |
| 12 | `...Pro_0367_jpg.rf.825398cf...jpg` | [0.1801, 0.1898, 0.1886, 0.1636] | **0.8665** | `tobiko_gunkan` (ID 10) | **0.8781** | 1 (conf: 0.015) |
| 13 | `...Pro_0367_jpg.rf.8f8b19b2...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | **0.9365** | `tobiko_gunkan` (ID 10) | **0.9430** | 0 |
| 14 | `...Pro_0367_jpg.rf.e9fdb5cd...jpg` | [0.1683, 0.8852, 0.2071, 0.1611] | **0.9190** | `tobiko_gunkan` (ID 10) | **0.8734** | 0 |

---

## 4. Analisis Diagnostik Teknis

### 4.1 Parameter Evaluasi Aktual
- `agnostic_nms`: `False` (Class-specific NMS)
- `conf` (evaluasi PR): `0.001`
- `iou` (NMS threshold): `0.7`
- `max_det`: `300`

### 4.2 Apakah Zero Recall Disebabkan oleh NMS?
**Bukti Empiris:** **BUKAN.**  
Karena `agnostic_nms` bernilai `False`, NMS dijalankan secara independen per kelas. Jika model menghasilkan bounding box untuk kelas `gunkan_nori` (ID 3) dengan confidence di atas 0.001, box tersebut **tidak akan dibunuh** oleh bounding box `tobiko_gunkan` (ID 10).  
Pemeriksaan logit mentah menunjukkan bahwa pada 12 dari 14 citra, model menghasilkan confidence **0.0000** untuk kelas `gunkan_nori`. Pada 2 citra lainnya, kandidat nori hanya memiliki confidence marginal (0.012 dan 0.015), jauh di bawah ambang deteksi visual yang valid.

### 4.3 Apakah Zero Recall Disebabkan oleh Kegagalan Lokalisasi (IoU)?
**Bukti Empiris:** **TIDAK.**  
Rata-rata IoU antara bounding box prediksi dengan ground truth adalah **0.9080 (90.8%)**, dengan rentang 0.8454 hingga 0.9450. Lokalisasi spasial objek sangat presisi.

### 4.4 Analisis Fitur Visual & Spektrogram Warna (Crop RGB)
Pemeriksaan piksel dilakukan pada potongan citra uji yang dianotasikan sebagai `gunkan_nori`:
- Potongan citra objek (`crop` test nori): Rata-rata RGB keseluruhan = `[164.4, 99.6, 78.0]`.
- Potongan area topping (bagian atas gunkan): Rata-rata RGB = `[179.4, 83.9, 50.5]`.
- **Karakteristik Visual:** Rasio komponen Red ($R=179.4$) sangat dominan dibandingkan Green ($G=83.9$) dan Blue ($B=50.5$), menandakan warna **oranye/merah menyala khas telur ikan terbang (Tobiko)**.
- Sebaliknya, sampel `gunkan_nori` pada training set memiliki ukuran potongan memanjang dan warna `[123.7, 139.4, 145.1]` (abu-abu gelap kehijauan khas lembaran rumput laut/nori).

---

## 5. Kesimpulan Akar Masalah (Root Cause)

1. **Kesalahan Anotasi Ground Truth (Human Labeling Mismatch):**  
   Seluruh 14 bounding box `gunkan_nori` pada test set berasal dari urutan frame video yang sama (frame `WIN_20260701_13_58_36_Pro_0359` hingga `0367`). Pada rangkaian frame ini, annotator manusia secara keliru memberikan label `gunkan_nori` (ID 3) pada piring sushi yang secara fisik berisi **Tobiko Gunkan**.
2. **Kebenaran Inferensi Model:**  
   Model E1 dilatih dengan ratusan contoh `tobiko_gunkan` pada training set. Karena objek tersebut memiliki topping oranye terang yang sangat jelas, model dengan tepat mengklasifikasikannya sebagai `tobiko_gunkan` (ID 10) dengan confidence tinggi (**79.0% s/d 94.3%**).
3. **Konsekuensi Evaluasi:**  
   Karena ground truth menuntut kelas 3 (`gunkan_nori`), namun model memprediksi kelas 10 (`tobiko_gunkan`), metrik evaluasi formal mencatat:
   - False Negative untuk `gunkan_nori` $\to$ Recall = 0.00%.
   - True Positive untuk `tobiko_gunkan` (atau sedikit False Positive jika pada frame tersebut ada label ganda).

---

## 6. Implikasi untuk Desain Arsitektur Opsi C

Temuan ini memberikan konfirmasi arsitektural penting:
1. **Kegagalan Single-Stage Flat Detector:**  
   Dalam skema deteksi satu tahap, model dipaksa memilih apakah suatu objek adalah "bahan pembungkus" (`gunkan_nori`) atau "hidangan utuh" (`tobiko_gunkan`). Ketidakjelasan definisi anotasi menyebabkan konflik kelas.
2. **Kebutuhan Deteksi Hirarkis (Opsi C):**  
   Opsi C memisahkan deteksi ke dalam dua tingkatan:
   - **Tingkat 1 (Dish Level):** Mendeteksi hidangan utuh (`tobiko_gunkan`).
   - **Tingkat 2 (Ingredient / Component Level):** Mendeteksi komponen penyusunnya (rumput laut nori, nasi shari, topping tobiko).
   Dengan pemisahan ini, `nori` tidak bersaing langsung dengan `tobiko_gunkan` di ruang kelas yang sama.

---

## 7. Batasan & Protokol Integritas Penelitian

- **Tidak Ada Perubahan Dataset:** Dataset test set **TIDAK DIUBAH / TIDAK DI-REANNOTASI** untuk menjaga integritas audit dan objektivitas benchmark historis.
- **Tidak Ada Hyperparameter Tuning:** Ambang batas confidence atau NMS tidak diubah berdasarkan hasil test set ini.
- Hasil diagnostik ini didokumentasikan murni sebagai penjelasan keterbatasan E1 dan landasan justifikasi untuk eksperimen transfer learning (E2) serta deteksi hirarkis (Opsi C).

