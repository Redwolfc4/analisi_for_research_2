# Laporan Penyelarasan Ilmiah & Evaluasi Final — Model Aktif E8 Unified 21-Class (v7)

**Tanggal Audit & Penyelarasan:** 26 November 2026  
**Keputusan Arsitektur:** Opsi 2 — Mengunci aplikasi produksi & dokumentasi ilmiah ke **YOLOv8n E8 Unified 21-Class Physical Bounds (`E8_unified_21class_v7`)**  
**Sumber Bukti Utama:**
- `backend/runs/sushi/evaluation_report_v7/evaluation_summary_v7.json` (Evaluasi Test Split `test_internal`, 484 citra, 2.083 objek)
- `backend/runs/sushi/evaluation_report_v6/evaluation_summary_v6.json` (Evaluasi E7 Unified 21-Class v6)
- `backend/runs/sushi/eval_summary.json` (Evaluasi Test Set Private11 E1 & E2, 137 citra)
- `backend/runs/sushi/E8_unified_21class_v7/results.csv` & `args.yaml`

---

## 1. Ringkasan Eksekutif Penyelarasan

Berdasarkan audit konsistensi repositori dan manuskrip, seluruh metadata API (`/api/v1/model/info`), Developer Portal (`/`), halaman evaluasi frontend (`frontend/src/content/evaluation.ts`), dan dokumentasi proyek telah diselaraskan dengan **kondisi runtime aktual** menggunakan checkpoint **E8 Unified 21-Class (`best.pt`)**.

Perubahan korektif utama yang diterapkan:
1. **Pemisahan Tegas Metrik Validation vs. Test Set:** Seluruh angka evaluasi kini dilabeli secara eksplisit (`Test Split` vs. `Validation Split`) tanpa mencampuradukkan hasil validasi pelatihan sebagai skor uji final.
2. **Sinkronisasi Metadata API Dinamis:** Endpoint `GET /api/v1/model/info` kini membaca daftar 21 kelas langsung dari model head YOLO yang aktif serta memuat metrik uji dari `evaluation_summary_v7.json` (bukan lagi angka statis 11/20 kelas).
3. **Arsitektur Inferensi Tunggal Terpadu:** Dokumentasi diselaraskan dengan implementasi runtime aktual — backend menjalankan **satu checkpoint terpadu 21 kelas (`E8`)** per request dengan *hierarchical containment filtering* untuk `gunkan_nori` serta kalkulasi kalori deterministik B0/B1/B2 berbasis USDA FDC & MEXT Japan.

---

## 2. Perbandingan Eksperimen Terverifikasi (Jujur & Terpisah Cakupan)

> [!IMPORTANT]
> Eksperimen **Private11 (11 kelas)** dan **Unified 21-Class (`sushi_v6_curated`, 21 kelas)** menggunakan jumlah kelas dan split uji yang berbeda sehingga tidak dibandingkan secara langsung sebagai satu kurva kenaikan tunggal.

| Eksperimen | Cakupan Kelas | Split Evaluasi | Epochs | Precision | Recall | mAP@50 | mAP@50-95 | Sumber |
|---|---|---|---:|---:|---:|---:|---:|---|
| **E1 Baseline** | 11 Kelas (Private11) | Test Set (137 citra) | 60 | 96.37% | 88.86% | **88.90%** | 65.99% | `eval_summary.json` |
| **E2 Stage 2** | 11 Kelas (Private11) | Test Set (137 citra) | 58 | 95.21% | 87.67% | **88.68%** | 64.86% | `eval_summary.json` |
| **E7 Unified v6** | 21 Kelas (`sushi_v6_curated`) | Test Eval v6 | 50 | 90.69% | 91.65% | **90.71%** | 72.89% | `evaluation_summary_v6.json` |
| **E8 Unified v7 (Aktif)** | **21 Kelas (`sushi_v6_curated`)** | **Test Split (`test_internal`, 484 citra)** | **15** | **94.54%** | **91.49%** | **91.94%** | **73.96%** | `evaluation_summary_v7.json` |

- **Catatan Training E8:** Pada split validasi selama pelatihan (`results.csv`), E8 mencapai puncak validasi `mAP@50 = 96.64%` (`mAP@50-95 = 79.91%`, `Precision = 93.87%`, `Recall = 92.86%`) di epoch 13.
- **Kecepatan Inferensi E8 (NVIDIA RTX 3080 Laptop GPU):** `1.3 ms` preprocess, `16.9 ms` inference, `1.2 ms` postprocess per citra.

---

## 3. Kinerja Per Kelas E8 pada `test_internal` (21 Kelas, 2.083 Objek)

| ID | Nama Kelas | Precision | Recall | AP@50 | Catatan |
|---:|---|---:|---:|---:|---|
| 0 | `hokkigai_surf_clam_nigiri` | 98.65% | 100.00% | **99.50%** | — |
| 1 | `capelin_roe_gunkan` | 98.38% | 84.55% | **92.16%** | — |
| 2 | `crab_meat_nigiri` | 92.45% | 100.00% | **99.50%** | — |
| 3 | `plain_inari` | 81.34% | 94.67% | **80.49%** | — |
| 4 | `tako_octopus_nigiri` | 94.22% | 98.76% | **99.16%** | — |
| 5 | `salmon_nigiri` | 97.54% | 93.55% | **97.62%** | — |
| 6 | `ebi_shrimp_nigiri` | 94.91% | 93.92% | **97.53%** | — |
| 7 | `tamago_nigiri_classic` | 88.57% | 100.00% | **98.17%** | — |
| 8 | `tilapia_nigiri` | 100.00% | 96.60% | **99.50%** | — |
| 9 | `maguro_tuna_nigiri` | 80.77% | 100.00% | **92.45%** | — |
| 10 | `aburi_salmon_nigiri` | 94.61% | 96.00% | **98.46%** | — |
| 11 | `aburi_salmon_nigiri_mayo` | 95.45% | 91.28% | **98.08%** | — |
| 12 | `corn_mayo_gunkan` | 99.60% | 99.26% | **99.50%** | — |
| 13 | `gunkan_nori` | 100.00% | 0.00% | **0.00%** | Komponen ambigu; disupresi dari total kalori piring |
| 14 | `kani_nigiri` | 96.84% | 94.12% | **97.23%** | — |
| 15 | `kani_salad_inari` | 98.87% | 100.00% | **99.50%** | — |
| 16 | `kappa_maki` | 94.45% | 97.97% | **98.43%** | — |
| 17 | `tamago_kani_uramaki` | 94.95% | 97.31% | **98.05%** | — |
| 18 | `tamago_maki` | 98.07% | 88.16% | **97.17%** | — |
| 19 | `tamago_nigiri` | 93.73% | 98.34% | **96.81%** | — |
| 20 | `tobiko_gunkan` | 91.98% | 96.74% | **91.40%** | — |

---

## 4. Batasan Penelitian & Reproduksibilitas

- **Validasi Berat Fisik:** Engine kalori menggunakan estimasi berbasis resep dan densitas USDA FDC / MEXT Japan (B0, B1, B2). Pengukuran berat fisik laboratorium (`sushiportion_bench_real`) masih merupakan batasan penelitian yang dicatat secara transparan.
- **Penyediaan Checkpoint `.pt`:** File bobot model (`**/weights/*.pt`) dikecualikan dari pelacakan Git melalui `.gitignore`. Untuk menjalankan dari clone baru, letakkan `best.pt` pada `backend/runs/sushi/E8_unified_21class_v7/weights/best.pt` atau atur path melalui variabel lingkungan `SUSHI_MODEL_PATH`.

