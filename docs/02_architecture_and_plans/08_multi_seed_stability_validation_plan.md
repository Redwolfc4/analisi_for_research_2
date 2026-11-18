# RENCANA UJI STABILITAS MULTI-SEED & ANALISIS INFERENSI STATISTIK
**Protokol Eksperimen Berpasangan (Paired Multi-Seed Stability) E1 vs E2**

**Peran:** Senior Machine Learning Researcher & Scientific Validation Engineer  
**Proyek:** Sushi AI — Estimasi Kalori Berbasis Citra Menggunakan Deteksi dan Regresi Porsi (Opsi C)  
**Dokumen:** Desain Validasi Statistik Multi-Seed  
**Tanggal:** 17 November 2026  
**Status:** **DISIAPKAN & TERVERIFIKASI (SIAP EKSEKUSI BILA DISETUJUI)**

---

## 1. Rasional Ilmiah & Latar Belakang

Pelatihan model deep learning pada dataset berukuran kecil hingga menengah rentan terhadap variansi stokastik yang diinduksi oleh:
1. Inisialisasi bobot lapisan baru (*pseudo-random head weight initialization*).
2. Urutan pengacakan batch dataloader (*stochastic gradient descent mini-batch ordering*).
3. Transformasi augmentasi data acak (*mosaic, affine, color jitter*).

Untuk membuktikan secara ilmiah apakah keunggulan Transfer Learning E2 terhadap Baseline E1 bersifat konsisten (*robust*) atau sekadar anomali satu seed acak (*seed lucky artifact*), dirancang **Uji Stabilitas Multi-Seed Berpasangan (*Paired Multi-Seed Protocol*)**.

---

## 2. Matriks Eksperimen Berpasangan (Pairwise Experimental Matrix)

Tiga nilai seed acak independen telah ditetapkan dalam `experiment_config.yaml`:
$$\mathcal{S} = \{42, 100, 2026\}$$

| Eksperimen ID | Seed | Tahap Latih | Bobot Awal | Dataset | Target Output | Status Saat Ini |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| **E1_seed42** | 42 | Full Baseline | `yolov8n.pt` | Private11 | `runs/sushi/E1_full_private11` | **SELESAI** |
| **E2_S1_seed42** | 42 | Pre-train S1 | `yolov8n.pt` | Public10 | `runs/sushi/E2_stage1_public10` | **SELESAI** |
| **E2_S2_seed42** | 42 | Fine-tune S2 | E2_S1_seed42 `best.pt` | Private11 | `runs/sushi/E2_stage2_private11` | **SELESAI** |
| **E1_seed100** | 100 | Full Baseline | `yolov8n.pt` | Private11 | `runs/sushi/seeds/E1_seed100` | Direncanakan |
| **E2_S1_seed100**| 100 | Pre-train S1 | `yolov8n.pt` | Public10 | `runs/sushi/seeds/E2_S1_seed100` | Direncanakan |
| **E2_S2_seed100**| 100 | Fine-tune S2 | E2_S1_seed100 `best.pt`| Private11 | `runs/sushi/seeds/E2_S2_seed100` | Direncanakan |
| **E1_seed2026** | 2026 | Full Baseline | `yolov8n.pt` | Private11 | `runs/sushi/seeds/E1_seed2026` | Direncanakan |
| **E2_S1_seed2026**| 2026 | Pre-train S1 | `yolov8n.pt` | Public10 | `runs/sushi/seeds/E2_S1_seed2026` | Direncanakan |
| **E2_S2_seed2026**| 2026 | Fine-tune S2 | E2_S1_seed2026 `best.pt`| Private11 | `runs/sushi/seeds/E2_S2_seed2026` | Direncanakan |

---

## 3. Protokol Kontrol Ketat (Strict Experimental Controls)

1. **Pre-training Independen per Seed:**  
   Untuk setiap seed E2, model Public10 Stage 1 dilatih dari awal menggunakan seed yang bersesuaian, kemudian bobot checkpoint `best.pt`-nya ditransfer ke Stage 2 dengan seed yang sama. Tidak ada pembagian bobot lintas seed.
2. **Keseragaman Split & Data:**  
   Split data `train`, `valid`, dan `test` pada Private11 maupun Public10 dipertahankan identik persis.
3. **Keseragaman Hyperparameter:**  
   Seluruh parameter pelatihan (optimizer AdamW, $lr_0 = 0.001$, $lrf = 0.01$, batch size 8, workers 2, AMP true, cache false, patience 15, max 60 epochs) dikunci sama persis antar-seed.
4. **Isolasi Artefak:**  
   Seluruh artefak hasil multi-seed disimpan di direktori terpisah `runs/sushi/seeds/` tanpa menimpa artefak seed 42 yang sudah ada.

---

## 4. Rencana Analisis Statistik & Rumus Estimasi Ketidakpastian

Setelah ketiga pasang eksperimen selesai, dilakukan analisis agregasi:

### 4.1 Rata-rata dan Standar Deviasi Model
Untuk setiap metrik $\mathcal{M} \in \{\text{mAP50}, \text{mAP50-95}, \text{Recall}, \text{Precision}\}$:
$$\bar{\mathcal{M}}_{\text{E1}} = \frac{1}{N}\sum_{s \in \mathcal{S}} \mathcal{M}_{\text{E1}, s}, \quad \sigma_{\text{E1}} = \sqrt{\frac{1}{N-1}\sum_{s \in \mathcal{S}} (\mathcal{M}_{\text{E1}, s} - \bar{\mathcal{M}}_{\text{E1}})^2}$$
$$\bar{\mathcal{M}}_{\text{E2}} = \frac{1}{N}\sum_{s \in \mathcal{S}} \mathcal{M}_{\text{E2}, s}, \quad \sigma_{\text{E2}} = \sqrt{\frac{1}{N-1}\sum_{s \in \mathcal{S}} (\mathcal{M}_{\text{E2}, s} - \bar{\mathcal{M}}_{\text{E2}})^2}$$

### 4.2 Analisis Selisih Berpasangan (Paired Differences)
Karena setiap seed melatih E1 dan E2 di bawah kondisi inisialisasi acak yang sama, dihitung selisih berpasangan per-seed:
$$\Delta_s = \mathcal{M}_{\text{E2}, s} - \mathcal{M}_{\text{E1}, s}$$
$$\bar{\Delta} = \frac{1}{N}\sum_{s \in \mathcal{S}} \Delta_s, \quad \sigma_{\Delta} = \sqrt{\frac{1}{N-1}\sum_{s \in \mathcal{S}} (\Delta_s - \bar{\Delta})^2}$$

### 4.3 Interval Ketidakpastian (Uncertainty Interval)
Menggunakan distribusi t-Student dengan derajat kebebasan $df = N - 1 = 2$:
$$\text{CI}_{95\%}(\bar{\Delta}) = \bar{\Delta} \pm t_{0.025, df=2} \times \frac{\sigma_{\Delta}}{\sqrt{N}}$$

---

## 5. Peringatan Metodologis Kritis: Temporal Video Frame Clustering

> [!WARNING]
> **Larangan Asumsi Observasi Independen (I.I.D Violation):**  
> Frame-frame video di dalam dataset Private11 berasal dari satu sesi perekaman konveyor sushi yang kontinu. Bounding box pada frame $t$ dan frame $t+1$ memiliki korelasi temporal yang sangat tinggi (*clustered / temporal leakage*).  
> **Dilarang keras** memperlakukan masing-masing frame atau bounding box sebagai sampel independen (*i.i.d.*) dalam uji statistik parametrik (seperti paired t-test per-bounding box). Uji signifikansi hanya boleh dilakukan pada level **agregasi makro per-seed ($N=3$)** atau evaluasi berbasis kluster sesi video (*Cluster-Robust Standard Errors*).

---

## 6. Status Kesiapan Eksekusi

Skrip siap dijalankan dengan loop deterministik bila diinstruksikan oleh user:
```bash
# Contoh perintah terisolasi untuk seed 100:
Env/bin/python train_e1_private11.py --name seeds/E1_seed100 --seed 100
Env/bin/python train_e2_transfer.py --stage 1 --name seeds/E2_S1_seed100 --seed 100
Env/bin/python train_e2_transfer.py --stage 2 --name seeds/E2_S2_seed100 --seed 100
```
**Status Saat Ini:** Rencana validasi multi-seed telah tuntas disusun. Sesuai instruksi, **TIDAK ADA TRAINING TAMBAHAN YANG DIJALANKAN** sebelum ada persetujuan eksplisit.

