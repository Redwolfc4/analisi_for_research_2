# CHECKLIST OPERASIONAL PENGAMBILAN DATA SUSHI (PILOT 30–50 PORSI)
**Panduan Lapangan Pengambilan Sampel Fisik, Fotografi Tiga Sudut, dan Penimbangan Dekonstruktif (SushiPortion-Bench)**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Target:** 30–50 Porsi Fisik Unik (90–150 Citra Multi-Sudut Terkalibrasi)  
**Dokumen:** CHECKLIST_PENGAMBILAN_SAMPEL.md  
**Tanggal:** 17 November 2026  
**Versi:** 1.0 (Pilot Readiness Approved)  

---

## 1. Fase Persiapan H-1 (T-24 Jam Sebelum Sesi)

Pastikan seluruh item berikut telah dicentang sebelum hari pengambilan data:

- [ ] **Marker ArUco 50mm:** Telah dicetak menggunakan printer laser resolusi tinggi (1200 DPI) pada kertas matte karton tebal, berukuran tepat $50.0\text{ mm} \times 50.0\text{ mm}$ (Kamus `DICT_4X4_50`, ID 0). Diukur menggunakan jangka sorong (*caliper*) untuk konfirmasi ukuran tepat.
- [ ] **Anak Timbangan Standar 100.0g:** Tersedia anak timbangan standar kelas M1/F2 ($100.0\text{ g} \pm 0.05\text{ g}$) dalam kotak pelindung.
- [ ] **Timbangan Digital Presisi 0.1g:** Baterai terisi penuh atau kabel adaptor daya terpasang stabil.
- [ ] **Kamera / Smartphone:**
  - [ ] Memori internal/SD Card memiliki ruang kosong minimal $15\text{ GB}$.
  - [ ] Lensa kamera telah dibersihkan menggunakan cairan pembersih lensa dan kain mikrofiber.
  - [ ] Baterai terisi $100\%$, charger/powerbank cadangan tersedia.
  - [ ] Pengaturan kamera: Matikan mode *beautification*, matikan HDR agresif, aktifkan *grid line 3x3*, resolusi foto minimum $12\text{ MP}$ (JPEG/RAW kualitas tertinggi).
- [ ] **Peralatan Diseksi & Wadah:**
  - [ ] 2 unit pinset bedah tumpul (*blunt forceps*) stainless steel.
  - [ ] 2 unit spatula silikon mikro (untuk pengikisan saus tanpa mengikis nasi).
  - [ ] 2 unit piring keramik datar putih polos *matte* (tanpa corak/refleksi kilap).
  - [ ] Cawan tara kecil untuk menimbang saus dan neta.
- [ ] **Alat Pelindung Diri & Higienitas:**
  - [ ] 1 boks sarung tangan nitril *powder-free* ukuran pas tangan.
  - [ ] Masker medis dan tisu laboratorium bebas debu (*kimwipes*).
- [ ] **File Logsheet Lapangan:** Template [`FORM_PENGUKURAN_SUSHI_AKTUAL.csv`](../../data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv) telah disiapkan di laptop laboratorium.

---

## 2. Fase Kalibrasi & Setup Lingkungan Hari-H (T-2 Jam)

- [ ] **Meja Kerja Stabil:** Ditempatkan pada lantai yang kokoh tanpa getaran mesin/AC langsung.
- [ ] **Pencahayaan Diffuse LED:**
  - [ ] Softbox / light tent LED dinyalakan pada suhu warna $5000\text{ K} - 5500\text{ K}$.
  - [ ] Biarkan lampu menyala minimal 10 menit agar fluks iluminasi stabil.
  - [ ] Pastikan tidak ada bayangan tajam (*hard shadows*) pada area piring.
- [ ] **Penyetelan Tripod & Busur Derajat Sudut:**
  - [ ] Ketinggian kamera tegak lurus ($90^\circ$ top-down) diatur tepat $35.0\text{ cm}$ di atas permukaan piring.
  - [ ] Tandai posisi ball-head tripod untuk 3 sudut pemotretan:
    - Posisi A: $90^\circ$ (Orthogonal tepat di atas piring)
    - Posisi B: $45^\circ$ (Sudut miring pandangan konsumen meja)
    - Posisi C: $15^\circ$ (Sudut profil horizontal ketinggian sushi)
- [ ] **Kalibrasi Timbangan Digital:**
  - [ ] Letakkan timbangan pada permukaan rata (periksa waterpass).
  - [ ] Nyalakan timbangan, biarkan pemanasan sensor 3 menit.
  - [ ] Letakkan anak timbangan standar $100.0\text{ g}$.
  - [ ] Catat pembacaan timbangan: harus tepat $100.0\text{ g} \pm 0.1\text{ g}$.
- [ ] **Tara Piring Saji (Zero-Tare):**
  - [ ] Letakkan piring saji putih kosong di atas timbangan.
  - [ ] Tekan tombol **Tare/Zero**. Pastikan display menunjukkan `0.0 g` stabil.

---

## 3. Matriks Distribusi Sampel Pilot (Target: 30–50 Porsi)

Untuk memastikan seluruh kelas representatif pada pilot awal, target sampel didistribusikan ke dalam 11 kelas resmi Private11 (`data.yaml`):

| Kategori Sushi | Kelas Hidangan Resmi | Target Porsi | Jumlah Foto ($3\times$) | FDC ID Bahan Kunci | Komposisi Bahan & Karakteristik |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Nigiri (Ikan)** | `aburi_salmon_nigiri` | 4 | 12 | `175167` | 20g nasi sushi + 14g salmon aburi polos (tanpa mayo) |
| **Nigiri (Saus)** | `aburi_salmon_nigiri_mayo` | 4 | 12 | `175167`+`174036` | 20g nasi + 14g salmon aburi + 4g mayones torch |
| **Gunkan** | `corn_mayo_gunkan` | 4 | 12 | `169998`+`174036` | 19g nasi + 15g isian jagung manis & mayo + 2g nori |
| **Komponen/Gunkan**| `gunkan_nori`* | 3 | 9 | `170495` | 19g nasi + 3g mangkok nori (*ambigu/komponen tanpa topping) |
| **Nigiri (Surimi)** | `kani_nigiri` | 4 | 12 | `175185` | 20g nasi + 13g stick surimi kepiting + 1g sabuk nori |
| **Inari** | `kani_salad_inari` | 4 | 12 | `172475`+`175185` | 24g nasi + 16g kantong inari tahu goreng + 12g salad kani |
| **Maki (Sayur)** | `kappa_maki` | 4 | 12 | `169225` | 12g nasi + 5g irisan mentimun kyuri segar + 1g nori |
| **Uramaki** | `tamago_kani_uramaki` | 4 | 12 | `2345388`+`175185`| 18g nasi luar + 6g tamago + 5g kani surimi + 1g nori |
| **Maki (Telur)** | `tamago_maki` | 4 | 12 | `2345388` | 12g nasi + 6g irisan tamagoyaki gulung + 1g nori |
| **Nigiri (Telur)** | `tamago_nigiri` | 4 | 12 | `2345388` | 20g nasi + 17g tamagoyaki iris tebal + 1g sabuk nori |
| **Gunkan (Roe)** | `tobiko_gunkan` | 4 | 12 | `171987` | 19g nasi + 15g telur ikan terbang (tobiko) + 2g nori |
| **TOTAL PILOT** | **11 Kelas Private11** | **43 Porsi** | **129 Foto** | — | **100% Konsisten dengan Detection Head YOLO E1 & E2** |

*\*Catatan Khusus `gunkan_nori`: Merupakan kelas yang memiliki ambiguitas semantik pada Private11 (terkadang diidentifikasi sebagai pembungkus nori atau wadah gunkan kosongan). Data fisik dicatat dengan status `measurement_recorded` dan direview khusus.*

---

## 4. Protokol Eksekusi per Porsi Fisik (Maksimal 10 Menit per Porsi)

Lakukan tahapan berikut untuk setiap porsi fisik secara berulang:

```
[Buka Kemasan Sampel] 
       ↓ 
[Langkah 1: Catat Metadata (session_id, portion_id, kelas)] 
       ↓ 
[Langkah 2: Timbang Porsi Utuh -> W_total (g)] 
       ↓ 
[Langkah 3: Letakkan Marker ArUco 50mm Sejajar Sushi] 
       ↓ 
[Langkah 4: Jepret 3 Foto: 90°, 45°, 15° (Tanpa gerak sushi)] 
       ↓ 
[Langkah 5: Verifikasi Foto di Layar Kamera (Fokus & Marker OK)] 
       ↓ 
[Langkah 6: Kikis Saus/Garnish -> Timbang W_sauce (g)] 
       ↓ 
[Langkah 7: Angkat Neta -> Timbang W_topping (g)] 
       ↓ 
[Langkah 8: Timbang Shari -> Timbang W_rice (g)] 
       ↓ 
[Langkah 9: Hitung Delta Rekonsiliasi Massa: |W_total - Sum(W_k)| <= 0.5g] 
       ↓ 
[Langkah 10: Bersihkan Piring & Tara Ulang -> Porsi Berikutnya]
```

### Checklist Pengawasan Kritis Selama Eksekusi:
- [ ] **Batas Waktu Penguapan (Evaporation Watchdog):** Waktu total dari porsi diletakkan hingga penimbangan komponen shari selesai adalah **$< 10\text{ menit}$**.
- [ ] **Marker ArUco Tetap Kering:** Marker tidak boleh terkena tetesan saus, minyak, atau bulir air kondensasi.
- [ ] **Zero Motion Blur:** Sudut $15^\circ$ dan $45^\circ$ diambil menggunakan timer shutter 2 detik atau remote shutter untuk mencegah goyangan tangan.
- [ ] **Cek Selisih Rekonsiliasi Massa:**
  $$\Delta = \left| W_{\text{total}} - (W_{\text{rice}} + W_{\text{topping}} + W_{\text{sauce}}) \right|$$
  - Jika $\Delta \le 0.5\text{ g}$: Centang **PASS**, catat nilai $\Delta$ di kolom `reconciliation_delta_g`.
  - Jika $\Delta > 0.5\text{ g}$: Periksa sarung tangan/spatula (apakah ada nasi atau saus tertinggal). Catat penyebab deviasi di kolom `notes`.

---

## 5. Fase Pasca-Sesi & Validasi Integritas Data (T+1 Jam)

- [ ] **Penyimpanan File Citra:** Seluruh foto diunduh dari kamera dan disimpan langsung ke folder:
  `data/sushiportion_bench_real/images/`
  Nama file wajib sesuai: `{portion_id}_{angle}.jpg` (contoh: `p01_001_90deg.jpg`).
- [ ] **Penyimpanan File Metadata:** Data penimbangan disimpan dalam format UTF-8 CSV pada:
  [`FORM_PENGUKURAN_SUSHI_AKTUAL.csv`](../../data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv)
- [ ] **Eksekusi Validasi Integritas Otomatis:**
  Jalankan perintah verifikasi ketat dari terminal:
  ```bash
  ./Env/bin/python validate_portion_dataset.py \
      --schema FORM_PENGUKURAN_SUSHI_AKTUAL.csv \
      --images-dir data/sushiportion_bench_real/images \
      --tolerance 0.5 \
      --strict
  ```
- [ ] **Kriteria Keberhasilan Pilot (Pilot Exit Criteria):**
  1. Jumlah porsi fisik terverifikasi $\ge 30$ porsi ($90$ file citra utuh).
  2. $\ge 90\%$ porsi memenuhi kriteria rekonsiliasi massa $\Delta \le 0.5\text{ g}$.
  3. Skrip validasi menghasilkan status akhir: **`RESULT: PASSED (SCHEMA & INTEGRITY VERIFIED)`**.
  4. Seluruh baris memiliki status `ground_truth_status = "physical_measurement_verified"`.

