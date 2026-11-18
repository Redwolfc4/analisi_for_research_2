# STANDAR OPERASIONAL PROSEDUR (SOP): PENGAMBILAN DATA SUSHI FISIK
**Protokol Laboratorium Penimbangan Dekonstruktif, Kalibrasi Marker Metrik ArUco, dan Fotografi Tiga Sudut (SushiPortion-Bench)**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  
**Dokumen:** SOP-LAB-SUSHIPORTION-001  
**Versi:** 1.0 (Final Approved)  
**Tanggal:** 17 November 2026  

---

## 1. Ruang Lingkup dan Tujuan

1. **Tujuan Utama:** Menghasilkan dataset fisik terverifikasi (*ground-truth dataset*) **SushiPortion-Bench** yang bebas dari kebocoran data (*zero data leakage*), memiliki konsistensi massa bahan terukur, dan menyediakan bukti empiris fisik untuk publikasi ilmiah di Jurnal JOUTICA.
2. **Ruang Lingkup:** Meliputi 11 kelas hidangan sushi Private11 dan 10 kelas bahan Public10, mencakup proses kalibrasi instrumen, fotografi tiga sudut standar ($90^\circ$, $45^\circ$, $15^\circ$), pemisahan komponen dekonstruktif (nasi shari, topping neta, saus garnish), serta rekonsiliasi massa.

---

## 2. Peralatan dan Instrumen Laboratorium

| Peralatan / Instrumen | Spesifikasi Teknis Wajib | Fungsi |
| :--- | :--- | :--- |
| **Timbangan Digital Presisi** | Resolusi $0.1\text{ g}$ (atau $0.01\text{ g}$), kapasitas minimal $500\text{ g}$, fitur *Tare/Zero* instan | Menimbang porsi utuh dan dekonstruksi komponen |
| **Anak Timbangan Standar** | Bobot kelas M1/F2 seberat $100.0\text{ g} \pm 0.05\text{ g}$ | Kalibrasi harian timbangan sebelum sesi dimulai |
| **Marker Metrik ArUco** | $50.0\text{ mm} \times 50.0\text{ mm}$ persegi, Kamus `DICT_4X4_50` (ID 0), cetak laser matte *non-reflective* | Konversi ukuran piksel ke milimeter fisik ($px/mm$) |
| **Kamera / Smartphone** | Resolusi min. 12 MP (1080p/4K), mode manual/koreksi distorsi lensa aktif | Perekaman citra resolusi tinggi |
| **Tripod & Rig Multi-Sudut** | Tripod berkepala bola (*ball head*) dengan penanda sudut busur ($90^\circ, 45^\circ, 15^\circ$) | Menjaga konsistensi jarak ($35\text{ cm} - 40\text{ cm}$) dan sudut elevasi |
| **Pencahayaan (Lighting Tent)** | Softbox / Light tent LED $5000\text{ K} - 5500\text{ K}$ (CRI $\ge 90$), *diffuse* tanpa bayangan keras | Standarisasi kondisi iluminasi lintas sesi |
| **Piring Saji Standar** | Piring keramik datar putih polos *matte* (tanpa corak/refleksi) | Wadah penimbangan dan latar belakang visual kontras |
| **Alat Diseksi & Scraping** | Pinset bedah tumpul (*blunt forceps*), spatula silikon mikro, pisau scalpel | Memisahkan saus, neta, dan shari secara higienis |
| **Alat Pelindung Diri (APD)** | Sarung tangan nitril *powder-free*, masker medis, celemek laboratorium | Higienitas pangan dan pencegahan kontaminasi sampel |

---

## 3. Protokol Penamaan Identitas Relasional (Pencegahan Data Leakage)

Untuk memastikan pengujian silang (*GroupKFold* / *Leave-One-Session-Out*) valid secara ilmiah, penamaan wajib mematuhi hierarki relasional:

```
[session_id] -> [portion_id] -> [image_id]
```

1. **Aturan Penamaan Sesi (`session_id`):**  
   Format: `sess_YYYYMMDD_LOC`  
   Contoh: `sess_20261120_lab01`, `sess_20261121_resto02`
2. **Aturan Penamaan Porsi (`portion_id`):**  
   Format: `p{batch:02d}_{sample:03d}` (Setiap satu potong/porsi sushi fisik unik memiliki satu ID porsi).  
   Contoh: `p01_001`, `p01_002`
3. **Aturan Penamaan File Citra (`image_id`):**  
   Format: `{portion_id}_{angle}.jpg`  
   - Sudut $90^\circ$: `p01_001_90deg.jpg` (Tampak atas tegak lurus / *orthogonal top-down*)
   - Sudut $45^\circ$: `p01_001_45deg.jpg` (Tampak miring / *oblique consumer perspective*)
   - Sudut $15^\circ$: `p01_001_15deg.jpg` (Tampak samping profil / *side-elevation profile*)

> [!CRITICAL]
> Satu porsi fisik (`portion_id`) menghasilkan 3 file foto. Ketiga file foto ini **TIDAK BOLEH** dipisahkan ke dalam fold yang berbeda saat cross-validation, melainkan harus selalu berada bersama dalam fold train atau fold test!

---

## 4. Prosedur Kerja Bertahap (Step-by-Step Execution)

```mermaid
flowchart TD
    A["Mulai Sesi: Kalibrasi Timbangan (100g)"] --> B["Tara Piring Kosong (Tare = 0.0g)"]
    B --> C["Letakkan Porsi Sushi Utuh"]
    C --> D["Catat Bobot Utuh: W_total (g)"]
    D --> E["Letakkan ArUco 50mm di Samping Sushi"]
    E --> F["Foto 3 Sudut: 90°, 45°, 15°"]
    F --> G["Kikis Saus/Garnish ke Wadah Tara -> Catat W_sauce (g)"]
    G --> H["Lepas Neta (Topping) -> Catat W_topping (g)"]
    H --> I["Timbang Sisa Shari (Nasi) -> Catat W_rice (g)"]
    I --> J{"Uji Rekonsiliasi: |W_total - (W_rice + W_topping + W_sauce)| <= 0.5g?"}
    J -- "Ya (PASS)" --> K["Simpan Log ke CSV & Folder Gambar"]
    J -- "Tidak (FAIL)" --> L["Catat Deviasi di Kolom Catatan / Selidiki Residu"]
    K --> M["Porsi Berikutnya"]
    L --> M
```

### Langkah 1: Persiapan Lingkungan dan Kalibrasi Harian
1. Bersihkan permukaan meja kerja laboratorium dan nyalakan lampu *diffuse LED* (tunggu stabil 5 menit).
2. Nyalakan timbangan digital, pastikan berada di permukaan rata (gunakan waterpass / *bubble level*).
3. Letakkan anak timbangan standar $100.0\text{ g}$. Jika pembacaan menyimpang lebih dari $\pm 0.1\text{ g}$, lakukan kalibrasi ulang sesuai manual pabrik.

### Langkah 2: Penimbangan Awal (Tare & Total Weight)
1. Letakkan piring saji standar di atas timbangan.
2. Tekan tombol **Tare/Zero** hingga layar menunjukkan persis `0.0 g`.
3. Letakkan porsi sushi utuh di tengah piring dengan menggunakan pinset/sarung tangan.
4. Catat nilai pembacaan stabil sebagai bobot total ($W_{\text{total}}$) pada lembar log (akurasi $0.1\text{ g}$).

### Langkah 3: Peletakan Marker ArUco & Pengambilan Foto Multi-Sudut
1. Letakkan marker ArUco $50\text{ mm}$ pada permukaan piring yang sejajar dengan bidang sushi (jarak $\approx 2 - 3\text{ cm}$ di samping sushi).
2. Pastikan marker tidak terhalang bayangan, tidak basah, dan menghadap lurus ke arah lensa.
3. Ambil 3 foto berurutan tanpa menggeser posisi sushi:
   - **Foto 1 ($90^\circ$ Top-Down):** Kamera tepat tegak lurus di atas sushi pada ketinggian $35\text{ cm}$. Fokus tajam pada tekstur neta.
   - **Foto 2 ($45^\circ$ Oblique):** Kamera pada sudut kemiringan $45^\circ$. Menangkap luas permukaan atas dan ketebalan sisi sushi.
   - **Foto 3 ($15^\circ$ Profile):** Kamera pada sudut rendah $15^\circ$. Menangkap tinggi profil vertikal shari dan neta.
4. Periksa hasil jepretan: jika buram (*motion blur*) atau marker terpotong, ambil ulang seketika.

### Langkah 4: Diseksi Dekonstruktif Komponen
1. **Pemisahan Saus/Garnish:** Jika sushi memiliki saus (misal: mayones, saus unagi, tobiko tabur di atas roll), kikis perlahan menggunakan spatula silikon mikro ke dalam wadah cawan tara. Catat sebagai $W_{\text{sauce}}$ (jika tidak ada saus, isi `0.0`).
2. **Pemisahan Topping (Neta):** Angkat potongan ikan/daging/telur (neta) dari kepalan nasi menggunakan pinset secara hati-hati agar butir nasi tidak menempel pada ikan. Timbang neta dan catat sebagai $W_{\text{topping}}$.
3. **Penimbangan Nasi (Shari):** Timbang sisa kepalan nasi sushi yang telah bersih dari topping. Catat sebagai $W_{\text{rice}}$.

### Langkah 5: Audit Rekonsiliasi Konservasi Massa
Hitung selisih konservasi massa:
$$\Delta_{\text{reconciliation}} = \left| W_{\text{total}} - (W_{\text{rice}} + W_{\text{topping}} + W_{\text{sauce}}) \right|$$

- **Kriteria Penerimaan (PASS):** $\Delta \le 0.5\text{ g}$.
- **Kriteria Penolakan/Penyelidikan:** Jika $\Delta > 0.5\text{ g}$ (misalnya akibat penguapan, cairan kecap meresap, atau butiran nasi tertinggal di sarung tangan), catat nilai aktual $\Delta$ pada kolom `reconciliation_delta_g` dan beri keterangan pada logbook.

---

## 5. Protokol Higienitas dan Batas Waktu Sampel

1. **Batas Waktu Suhu Ruang (Evaporation Limit):** Proses fotografi dan penimbangan satu porsi sushi harus diselesaikan dalam waktu **maksimal 10 menit** sejak dikeluarkan dari kemasan/pendingin. Hal ini untuk mencegah susut bobot akibat dehidrasi/penguapan air pada nasi dan ikan.
2. **Keamanan Pangan:** Sampel sushi yang telah melalui proses diseksi laboratorium **TIDAK BOLEH DIKONSUMSI** kembali dan harus dibuang ke tempat limbah organik setelah pencatatan selesai.

---

## 6. Format Lembar Pencatatan Lapangan (Field Data Sheet)

Gunakan format tabel berikut sebelum diimpor ke file `sushi_portion_schema.csv`:

| Field Name | Deskripsi Data | Contoh Isi |
| :--- | :--- | :--- |
| `portion_id` | ID unik porsi | `p01_001` |
| `session_id` | ID sesi pengambilan | `sess_20261120_lab01` |
| `sushi_class` | Kelas hidangan resmi | `aburi_salmon_nigiri_mayo` |
| `quantity` | Jumlah potong dalam porsi | `1` |
| `measured_weight_g` | Bobot total tertimbang | `38.4` |
| `rice_weight_g` | Bobot nasi tertimbang | `20.6` |
| `topping_weight_g` | Bobot ikan/neta tertimbang | `14.5` |
| `sauce_weight_g` | Bobot saus tertimbang | `3.3` |
| `reconciliation_delta_g` | Selisih total vs komponen | `0.0` |
| `scale_reference` | Tipe penanda skala | `aruco_marker_50mm` |
| `lighting_condition` | Kondisi pencahayaan | `diffuse_indoor_5000k` |
| `measurement_method` | Prosedur pengukuran | `digital_scale_0.1g_deconstructive` |
| `ground_truth_status` | Status validitas data | `physical_measurement_verified` |

---

## 7. Verifikasi dan Pengesahan Data

Setelah file CSV selesai diisi, operator wajib menjalankan skrip validasi integritas:

```bash
./Env/bin/python validate_portion_dataset.py --schema sushi_portion_schema.csv --images-dir path/to/images --strict
```

Skrip di atas akan secara otomatis memverifikasi batas toleransi $0.5\text{ g}$, kelengkapan relasional ID, ketiadaan kebocoran fold, dan integritas file gambar.

