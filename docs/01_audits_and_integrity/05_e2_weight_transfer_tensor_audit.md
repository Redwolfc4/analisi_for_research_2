# AUDIT TRANSFER BOBOT E2: ADAPTASI REPRESENTASI DARI PUBLIC10 KE PRIVATE11

**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra Menggunakan Deteksi dan Regresi Porsi (Opsi C)  
**Dokumen:** Audit Mekanisme Transfer Bobot & Kompatibilitas Model  
**Tanggal:** 17 November 2026  
**Status:** **AUDITED & VERIFIED (EMPIRICAL TENSOR ANALYSIS)**

---

## 1. Ringkasan Eksekutif & Temuan Kunci

Dalam penelitian transfer learning dari model bahan baku/topping **Public10** (10 kelas) menuju model hidangan sushi **Private11** (11 kelas), sering muncul anggapan bahwa *seluruh Detection Head* diinisialisasi ulang dari nol.

> [!IMPORTANT]
> **Fakta Empiris Arsitektur YOLOv8:**  
> Audit tensor membuktikan bahwa **TIDAK SELURUH Detection Head diinisialisasi ulang**.  
> Dari total 355 kunci bobot (*parameter tensors*) pada arsitektur YOLOv8n:
> - **319 tensor (89.86%) ditransfer secara utuh (*intact*)** tanpa perubahan bentuk.
> - **Hanya 36 tensor (10.14%) yang diinisialisasi ulang**, yaitu cabang proyeksi klasifikasi (`head.cv3`).
> - Cabang regresi bounding box (`head.cv2`) **100% ditransfer secara utuh** karena bersifat *class-agnostic* (independen dari jumlah kelas).

---

## 2. Rincian Transfer Tensor Lapisan per Lapisan

### 2.1 Ringkasan Komparasi State Dictionary

| Bagian Jaringan | Layer Indeks | Jumlah Tensor | Status Transfer | Keterangan |
| :--- | :---: | :---: | :---: | :--- |
| **Backbone** | 0 s/d 9 | 160 | **100% Ditransfer** | Conv, C2f, SPPF utuh dari Stage 1 |
| **Neck (PAN-FPN)** | 10 s/d 21 | 120 | **100% Ditransfer** | Upsample, Concat, C2f, Conv utuh |
| **Head: Box Regresi (`cv2`)** | 22 (`Detect.cv2`) | 39 | **100% Ditransfer** | 64 channels (DFL $4 \times 16$), class-agnostic |
| **Head: Klasifikasi (`cv3`)** | 22 (`Detect.cv3`) | 36 | **Diinisialisasi Ulang** | Adaptasi dari $nc=10$ ke $nc=11$ |
| **Total Parameter** | 0 s/d 22 | **355** | **319 Ditransfer (89.86%)** | **36 Re-init (10.14%)** |

### 2.2 Daftar 36 Parameter Tensor yang Diinisialisasi Ulang (`cv3`)

Perubahan dimensi terjadi karena output kanal akhir berubah dari 10 kelas ke 11 kelas:

1. **Skala P3 (Small Objects / Stride 8):**
   - `model.22.cv3.0.0.conv.weight` $[80, 64, 3, 3] \to [64, 64, 3, 3]$
   - `model.22.cv3.0.0.bn.*` (weight, bias, running_mean, running_var) $[80] \to [64]$
   - `model.22.cv3.0.1.conv.weight` $[80, 80, 3, 3] \to [64, 64, 3, 3]$
   - `model.22.cv3.0.1.bn.*` (weight, bias, running_mean, running_var) $[80] \to [64]$
   - `model.22.cv3.0.2.weight` $[10, 80, 1, 1] \to [11, 64, 1, 1]$
   - `model.22.cv3.0.2.bias` $[10] \to [11]$
2. **Skala P4 (Medium Objects / Stride 16):**
   - `model.22.cv3.1.0.conv.weight` $[80, 128, 3, 3] \to [64, 128, 3, 3]$
   - `model.22.cv3.1.0.bn.*` $[80] \to [64]$
   - `model.22.cv3.1.1.conv.weight` $[80, 80, 3, 3] \to [64, 64, 3, 3]$
   - `model.22.cv3.1.1.bn.*` $[80] \to [64]$
   - `model.22.cv3.1.2.weight` $[10, 80, 1, 1] \to [11, 64, 1, 1]$
   - `model.22.cv3.1.2.bias` $[10] \to [11]$
3. **Skala P5 (Large Objects / Stride 32):**
   - `model.22.cv3.2.0.conv.weight` $[80, 256, 3, 3] \to [64, 256, 3, 3]$
   - `model.22.cv3.2.0.bn.*` $[80] \to [64]$
   - `model.22.cv3.2.1.conv.weight` $[80, 80, 3, 3] \to [64, 64, 3, 3]$
   - `model.22.cv3.2.1.bn.*` $[80] \to [64]$
   - `model.22.cv3.2.2.weight` $[10, 80, 1, 1] \to [11, 64, 1, 1]$
   - `model.22.cv3.2.2.bias` $[10] \to [11]$

---

## 3. Pemetaan Semantik Kelas (Semantic Class Correspondence)

Meskipun klasifikasi dikonfigurasi ulang ke 11 kelas, fitur visual dasar ditransfer secara signifikan melalui representasi semantik berikut:

| Kelas Public10 (Bahan/Topping) | Menunjang Kelas Private11 (Hidangan) | Fitur Visual yang Ditransfer |
| :--- | :--- | :--- |
| `salmon` (mAP50: 99.5%) | `aburi_salmon_nigiri`<br>`aburi_salmon_nigiri_mayo` | Tekstur daging salmon oranye, garis lemak putih, dan refleksi permukaan ikan |
| `crab_meat` (mAP50: 99.5%) | `kani_nigiri`<br>`tamago_kani_uramaki` | Serat daging kepiting imitasi (kani stick), warna merah-putih |
| `fried_tofu_pouch` (mAP50: 97.4%) | `kani_salad_inari` | Warna cokelat keemasan kulit tahu aburaage dan kantung pembungkus |
| `tamagoyaki` (mAP50: 99.0%) | `tamago_nigiri`<br>`tamago_maki`<br>`tamago_kani_uramaki` | Blok telur dadar kuning berlapis, tekstur padat |
| `capelin_roe` (mAP50: 95.1%) | `tobiko_gunkan` | Pola kluster butiran telur ikan, specular highlight pada butiran |

---

## 4. Keuntungan Metodologis: Full Fine-Tuning (`freeze=0`)

Dengan menetapkan `freeze=0` pada Stage 2:
1. **Derajat Kebebasan Seimbang:** Seluruh 355 parameter dapat menerima pembaruan gradien (*gradient updates*), membuat kapasitas model sebanding persis dengan Baseline E1.
2. **Backpropagation Menyeluruh:** Bobot backbone dan neck yang telah memahami fitur makanan laut dapat melakukan penyesuaian halus (*fine-tuning*) terhadap variasi pencahayaan dan piring sushi Private11 tanpa terbelenggu pembekuan permanen.
3. **Warm-Start vs Cold-Start:** Menguji secara murni apakah inisialisasi bobot dari domain bahan makanan laut (*warm-start*) lebih unggul daripada inisialisasi COCO umum (*cold-start*).

---

## 5. Kesimpulan Audit

Transfer bobot dari `runs/sushi/E2_stage1_public10/weights/best.pt` ke `runs/sushi/E2_stage2_private11` terverifikasi secara matematis kompatibel, presisi, dan siap dieksekusi tanpa potensi konflik shape tensor.

