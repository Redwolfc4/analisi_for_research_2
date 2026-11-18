# AUDIT ANOTASI GUNKAN_NORI: EVALUASI KETIDAKSESUAIAN LABEL TEST SET E1

**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra (Opsi C)  
**Kategori Dokumen:** Data Annotation Audit & Integrity Log  
**Tanggal:** 16 November 2026  
**Status Evaluasi:** **SUSPECTED LABEL ISSUE (MENUNGGU TINJAUAN VISUAL MANUSIA)**

---

## 1. Konteks Audit & Prinsip Metodologis

Pada evaluasi internal test set Baseline E1 (Private11), kelas `gunkan_nori` mencatatkan Recall 0.00% (0 dari 14 bounding box terdeteksi sebagai `gunkan_nori`).

> [!IMPORTANT]
> **Prinsip Integritas Penelitian:**
> 1. Prediksi model **BUKAN** kebenaran mutlak (*ground truth*).
> 2. File anotasi pada dataset test **TIDAK DIUBAH SECARA OTOMATIS** dan dipertahankan apa adanya di disk.
> 3. Seluruh 14 kasus diberi label resmi: `[STATUS: SUSPECTED_LABEL_ISSUE]` hingga dilakukan verifikasi visual langsung oleh penilai manusia (*human-in-the-loop audit*).

---

## 2. Definisi Semantik Kelas Resmi (`data.yaml`)

- **Class ID 3 — `gunkan_nori`:**
  - Komponen lembaran rumput laut hitam/hijau gelap (*Porphyra yezoensis*) yang mengelilingi kepalan nasi sushi (*shari*).
  - Pada *training set*, dianotasikan pada bagian pembungkus rumput laut gelap dengan karakteristik RGB rata-rata $[123.7, 139.4, 145.1]$ tanpa topping telur ikan menyala.
- **Class ID 10 — `tobiko_gunkan`:**
  - Hidangan sushi porsi utuh jenis gunkan-maki yang diisi dengan topping telur ikan terbang (*flying fish roe / tobiko*) berwarna oranye/merah terang menyala, beralaskan nasi dan dibalut nori.

---

## 3. Daftar Lengkap 14 Kasus Anotasi Bermasalah pada Test Set

Seluruh 14 kasus berasal dari satu sekuens video konveyor piring sushi (`WIN_20260701_13_58_36_Pro_0359` sampai `0367`) pada split `extracted/sushi_dua_tahap/private11/test`:

| No | File Citra Uji | Ground Truth ($x, y, w, h$) | Prediksi Model E1 | Conf | IoU dg GT | Karakteristik Visual RGB Potongan | Status Audit |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `private__WIN_..._0359_jpg.rf.356f97...jpg` | [0.1697, 0.8127, 0.1779, 0.1501] | `tobiko_gunkan` (ID 10) | 0.7901 | 0.8454 | R:164.4, G:99.6, B:78.0 (Oranye) | `suspected_label_issue` |
| 2 | `private__WIN_..._0359_jpg.rf.3dc5ce...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | `tobiko_gunkan` (ID 10) | 0.9314 | 0.9425 | R:179.4, G:83.9, B:50.5 (Topping Oranye Menyala) | `suspected_label_issue` |
| 3 | `private__WIN_..._0359_jpg.rf.569393...jpg` | [0.8823, 0.2193, 0.1824, 0.1512] | `tobiko_gunkan` (ID 10) | 0.8426 | 0.9003 | Dominan merah/oranye | `suspected_label_issue` |
| 4 | `private__WIN_..._0360_jpg.rf.16356b...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | `tobiko_gunkan` (ID 10) | 0.9355 | 0.9398 | Topping oranye pekat | `suspected_label_issue` |
| 5 | `private__WIN_..._0362_jpg.rf.10f9cc...jpg` | [0.1365, 0.2643, 0.1624, 0.1483] | `tobiko_gunkan` (ID 10) | 0.8693 | 0.8938 | Tekstur butiran telur ikan | `suspected_label_issue` |
| 6 | `private__WIN_..._0362_jpg.rf.84522d...jpg` | [0.8998, 0.8508, 0.1606, 0.1514] | `tobiko_gunkan` (ID 10) | 0.8741 | 0.8658 | Sudut miring, topping oranye | `suspected_label_issue` |
| 7 | `private__WIN_..._0362_jpg.rf.c08905...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | `tobiko_gunkan` (ID 10) | 0.9394 | 0.9312 | Topping oranye cerah | `suspected_label_issue` |
| 8 | `private__WIN_..._0363_jpg.rf.d6bb99...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | `tobiko_gunkan` (ID 10) | 0.9411 | 0.9233 | Butiran tobiko terlihat jelas | `suspected_label_issue` |
| 9 | `private__WIN_..._0364_jpg.rf.2dbc6d...jpg` | [0.7432, 0.1258, 0.1749, 0.1531] | `tobiko_gunkan` (ID 10) | 0.8612 | 0.8954 | Oranye kecokelatan | `suspected_label_issue` |
| 10 | `private__WIN_..._0364_jpg.rf.b7acc2...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | `tobiko_gunkan` (ID 10) | 0.9421 | 0.9226 | Refleksi cahaya pada butiran tobiko | `suspected_label_issue` |
| 11 | `private__WIN_..._0364_jpg.rf.ffbd87...jpg` | [0.2338, 0.1662, 0.1516, 0.1433] | `tobiko_gunkan` (ID 10) | 0.8532 | 0.9450 | Irisan melintang tobiko gunkan | `suspected_label_issue` |
| 12 | `private__WIN_..._0367_jpg.rf.825398...jpg` | [0.1801, 0.1898, 0.1886, 0.1636] | `tobiko_gunkan` (ID 10) | 0.8781 | 0.8665 | Topping telur ikan penuh | `suspected_label_issue` |
| 13 | `private__WIN_..._0367_jpg.rf.8f8b19...jpg` | [0.2195, 0.1836, 0.1211, 0.1289] | `tobiko_gunkan` (ID 10) | 0.9430 | 0.9365 | Kluster butiran oranye | `suspected_label_issue` |
| 14 | `private__WIN_..._0367_jpg.rf.e9fdb5...jpg` | [0.1683, 0.8852, 0.2071, 0.1611] | `tobiko_gunkan` (ID 10) | 0.8734 | 0.9190 | Topping oranye di atas nori | `suspected_label_issue` |

---

## 4. Evaluasi Diagnostik & Analisis Kasus

1. **Kesesuaian Spasial yang Konsisten:**  
   Seluruh 14 bounding box ground truth memiliki IoU rata-rata **0.9080** terhadap prediksi model. Ini membuktikan bahwa model mendeteksi objek fisik yang sama persis dengan yang ditandai oleh annotator.
2. **Kesesuaian Fitur Spektral:**  
   Analisis rata-rata RGB pada area topping menunjukkan rasio $R > 1.3 \times G$ dan $R > 1.5 \times B$. Secara visual, fitur ini konsisten dengan kelas `tobiko_gunkan` (telur ikan oranye) dan berbeda dari kelas `gunkan_nori` (lembaran gelap).
3. **Penyebab Dugaan Ketidaksesuaian Label:**  
   Kemungkinan besar terjadi kesalahan pemilihan kelas (*class selection error*) saat proses anotasi manual pada segmen video frame 0359–0367. Annotator mungkin berniat menandai lembaran rumput laut tetapi memilih bounding box seluruh hidangan sushi dan menetapkan kelas `gunkan_nori`.

---

## 5. Rekomendasi Penanganan untuk Riset Selanjutnya

1. **Pertahankan Dataset Asli:** Label pada file `extracted/sushi_dua_tahap/private11/test/labels` **tidak diubah** agar benchmark historis tetap dapat direproduksi secara persis.
2. **Tinjauan Visual Manusia (Action Item):** Diperlukan peninjauan visual independen oleh tim peneliti untuk memvalidasi apakah piring pada frame 0359–0367 berisi Tobiko Gunkan atau memang sengaja dianotasikan sebagai nori.
3. **Validasi Opsi C:** Kasus ini memperkuat urgensi arsitektur hirarkis dua tahap (Opsi C). Dalam Opsi C, piring tersebut akan dideteksi sebagai hidangan `tobiko_gunkan` di Tahap 1, dan rumput lautnya akan dideteksi sebagai komponen `nori` di Tahap 2 melalui *containment ratio*, sehingga tidak terjadi konflik kelas.

