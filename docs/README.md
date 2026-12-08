# 📚 SUSHI AI: INDEKS DOKUMENTASI & LAPORAN AUDIT RISET

**Proyek:** Sushi AI — Estimasi Kalori & Makronutrisi Berbasis Citra dengan Detektor Terpadu 21 Kelas (**E11-B**)  
**Arsitektur Dokumen:** Modular Clean Documentation (135 Dokumen Riset + Indeks ini)  
**Terakhir Diperbarui:** 8 Desember 2026  
**Model Aktif Terkunci:** `E11_B_hard_negative_200` (`test_internal` mAP50 **96.83%**, dev HN FPR **0/6**) pada `backend/data/sushi_v9_hard_negative_curated/` — Phase 1.1 Hard Negative Remediation (`CONDITIONAL PASS`)  

---

## 🧭 Panduan Navigasi Dokumentasi

Seluruh dokumen teknis, audit data, desain dataset, protokol lapangan, laporan eksperimen, spesifikasi aplikasi web, dan penutupan ilmiah (`07_final_scientific_closure/`) dikelompokkan secara modular ke dalam 7 direktori utama:

```
docs/
├── 01_audits_and_integrity/        # 📁 6 Dokumen Audit Sistem, Hardware, & Dataset
│   ├── 01_preflight_system_audit.md
│   ├── 02_hardware_runtime_audit.md
│   ├── 03_dataset_combined21_audit.md
│   ├── 04_annotation_gunkan_nori_audit.md
│   ├── 05_e2_weight_transfer_tensor_audit.md
│   └── 06_final_scientific_comparison_e1_vs_e2_audit.md
├── 02_architecture_and_plans/      # 📁 9 Dokumen Desain Arsitektur, Protokol, & Dataset Baru
│   ├── 01_system_architecture_option_c.md
│   ├── 02_experiment_readiness_plan.md
│   ├── 03_e2_transfer_learning_plan.md
│   ├── 04_e2_stage1_readiness_plan.md
│   ├── 05_e2_stage2_fine_tuning_plan.md
│   ├── 06_ground_truth_weight_calorie_acquisition_plan.md
│   ├── 07_sushiportion_bench_dataset_plan.md
│   ├── 08_multi_seed_stability_validation_plan.md
│   └── 09_portion_weight_and_calorie_regression_plan.md
├── 03_experiment_reports/          # 📁 7 Dokumen Laporan Eksekusi Pelatihan & Evaluasi Model
│   ├── 01_e1_pilot_execution_report.md
│   ├── 02_e1_pilot_reconciliation_report.md
│   ├── 03_e1_full_training_report.md
│   ├── 04_e1_gunkan_nori_diagnostic_report.md
│   ├── 05_e2_stage1_public10_report.md
│   ├── 06_e2_stage2_private11_report.md
│   └── 07_comparative_benchmark_e1_vs_e2.md
├── 04_portion_and_calorie_benchmark/ # 📁 26 Dokumen Implementasi SushiPortion-Bench, Validasi Gizi, & Tahap 5E-5F
│   ├── 01_roadmap_penelitian_joutica.md
│   ├── 02_sushiportion_bench_implementation.md
│   ├── 03_nutrition_reference_validation.md
│   ├── 04_sop_pengambilan_data_sushi.md
│   ├── 05_checklist_pengambilan_sampel.md
│   ├── 06_audit_synthetic_to_real.md
│   ├── 07_laporan_kesiapan_tahap5.md
│   ├── 08_laporan_audit_dan_kesiapan_tahap5b.md
│   ├── 09_laporan_pilot_akuisisi_readiness.md
│   ├── 10_audit_class_mapping_private11.md
│   ├── 11_audit_konsistensi_nutrisi.md
│   ├── 12_audit_quality_gate_5c1.md
│   ├── 13_laporan_kesiapan_final_akuisisi.md
│   ├── 14_audit_referensi_berat_nutrisi.md
│   ├── 15_baseline_calorie_methodology.md
│   ├── 16_rencana_baseline_kalori_tahap5e.md
│   ├── 17_laporan_koreksi_referensi_tahap5e.md
│   ├── 18_laporan_implementasi_baseline_tahap5e.md
│   ├── 19_laporan_pengujian_inferensi_kalori.md
│   ├── 20_audit_final_referensi_nutrisi_5e.md
│   ├── 21_audit_numerik_dan_inferensi_tahap5e_2_1.md
│   ├── 22_laporan_final_koreksi_tahap5e_2_2.md
│   ├── 23_rencana_analisis_sensitivitas_tahap5f.md
│   ├── 24_audit_ketidakpastian_baseline_kalori.md
│   ├── 25_gap_validasi_regresi_porsi.md
│   └── 26_laporan_analisis_sensitivitas_tahap5f.md
├── 05_web_application_and_demonstration/ # 📁 14 Dokumen Perencanaan & Implementasi Aplikasi Web (Tahap 5G-5H)
│   ├── 01_rencana_pengembangan_aplikasi_tahap5g.md
│   ├── 02_arsitektur_sistem_sushi_ai.md
│   ├── 03_spesifikasi_ui_ux_sushi_ai.md
│   ├── 04_rencana_pengujian_aplikasi_tahap5h.md
│   ├── 05_standar_clean_code_dan_naming_konvensi.md
│   ├── 06_laporan_implementasi_backend_tahap5g_sprint1.md
│   ├── 07_laporan_implementasi_frontend_tahap5g_sprint2.md
│   ├── 08_laporan_implementasi_tahap5g_sprint3.md
│   ├── 09_audit_sprint3_dan_rencana_export_sprint4.md
│   ├── 10_audit_final_agregasi_nutrisi_dan_export_gate.md
│   ├── 11_laporan_implementasi_tahap5g_sprint4.md
│   ├── 12_laporan_quality_gate_sprint4_1.md
│   ├── 13_rencana_final_testing_tahap5h.md
│   └── 14_laporan_final_pengujian_tahap5h.md
├── 06_scientific_validation/           # 📁 3 Dokumen Validasi Ilmiah & Penyelarasan Publikasi
│   ├── 01_audit_publication_readiness.md
│   ├── 02_literature_gap_and_manuscript_blueprint.md
│   └── 03_e8_unified21_scientific_alignment_report.md
└── 07_final_scientific_closure/        # 📁 70 Dokumen Closure Phase 1, Phase 1.1, E10, & E11-B (Aktif)
    ├── phase_01_model_dataset_lock/
    ├── phase_01_1_scientific_gap_closure/
    ├── phase_01_1_gunkan_nori_expansion/
    └── phase_01_1_e11_hard_negative_remediation/   # Laporan Resmi Model Aktif E11-B & sushi_v9
```

---

## 1. Kelompok 01: Audit Sistem, Hardware, & Integritas Data (`01_audits_and_integrity/`)

Fokus: Validasi kepatuhan metodologis, integritas anotasi bounding box, mitigasi kebocoran data, audit tensor bobot, dan rekonsiliasi metrik independen.

| No | Dokumen | Status | Ruang Lingkup & Temuan Kunci |
|:--:|---|:---:|---|
| 01 | [01_preflight_system_audit.md](01_audits_and_integrity/01_preflight_system_audit.md) | **AUDITED (PASS)** | Evaluasi kesiapan sistem menyeluruh sebelum training. Memvalidasi 3.428 pasang citra, integritas YAML, dan isolasi runtime. |
| 02 | [02_hardware_runtime_audit.md](01_audits_and_integrity/02_hardware_runtime_audit.md) | **AUDITED (PASS)** | Audit hardware NVIDIA RTX 3080 Laptop GPU (8GB), PyTorch CUDA, isolasi virtual environment `Env`, dan uji inferensi kontrol. |
| 03 | [03_dataset_combined21_audit.md](01_audits_and_integrity/03_dataset_combined21_audit.md) | **AUDITED (PASS)** | Audit dataset gabungan Combined21 (6.863 file). Menemukan anomali fundamental: *Zero Co-occurrence* dan konflik semantik (dish vs ingredient). |
| 04 | [04_annotation_gunkan_nori_audit.md](01_audits_and_integrity/04_annotation_gunkan_nori_audit.md) | **SUSPECTED ISSUE** | Audit mendalam 14 bounding box `gunkan_nori` pada test set E1 yang mencatatkan 0.00% recall. Dilabeli `SUSPECTED_LABEL_ISSUE`. |
| 05 | [05_e2_weight_transfer_tensor_audit.md](01_audits_and_integrity/05_e2_weight_transfer_tensor_audit.md) | **EMPIRICAL PASS** | Audit tensor pembuktian transfer bobot: 319 tensor (89.86%) ditransfer utuh, termasuk cabang regresi BBox `cv2` (class-agnostic). |
| 06 | [06_final_scientific_comparison_e1_vs_e2_audit.md](01_audits_and_integrity/06_final_scientific_comparison_e1_vs_e2_audit.md) | **VERIFIED AUDIT** | Evaluasi metodologis, rekonsiliasi metrik aktual vs `results.csv`, parameter NMS terkunci, dan analisis pergeseran distribusi inferensi. |

---

## 2. Kelompok 02: Desain Arsitektur, Protokol, & Benchmark Dataset (`02_architecture_and_plans/`)

Fokus: Perancangan metodologi, spesifikasi arsitektur pipeline hierarkis Opsi C, desain dataset benchmark berat nyata, protokol multi-seed, dan metodologi regresi.

| No | Dokumen | Status | Ruang Lingkup & Temuan Kunci |
|:--:|---|:---:|---|
| 01 | [01_system_architecture_option_c.md](02_architecture_and_plans/01_system_architecture_option_c.md) | **DESIGN APPROVED** | Blueprint lengkap arsitektur Opsi C: Pipeline hierarkis 2-tahap (Deteksi Hidangan Private11 + Deteksi Topping Public10 + Regresi Nutrisi). |
| 02 | [02_experiment_readiness_plan.md](02_architecture_and_plans/02_experiment_readiness_plan.md) | **PLANNED** | Matriks parameter teknis eksperimen E1-E4, alokasi memori (batch=8/4, workers=2, AMP=fp16), dan strategi pencegahan crash Linux OOM. |
| 03 | [03_e2_transfer_learning_plan.md](02_architecture_and_plans/03_e2_transfer_learning_plan.md) | **PROTOCOL READY** | Hipotesis ilmiah dan desain Two-Stage Transfer Learning: Pra-latih representasi seafood pada Public10 $\to$ fine-tuning ke Private11. |
| 04 | [04_e2_stage1_readiness_plan.md](02_architecture_and_plans/04_e2_stage1_readiness_plan.md) | **PRE-FLIGHT PASS** | Protokol verifikasi jalur data, model dasar `yolov8n.pt`, dan parameter eksekusi Stage 1 (Public10, 60 epochs). |
| 05 | [05_e2_stage2_fine_tuning_plan.md](02_architecture_and_plans/05_e2_stage2_fine_tuning_plan.md) | **PROTOCOL READY** | Desain Stage 2 fine-tuning ke Private11. Konfigurasi komparatif utama: `freeze=0` (fair comparison vs E1) dan variasi sekunder `freeze=10`. |
| 06 | [06_ground_truth_weight_calorie_acquisition_plan.md](02_architecture_and_plans/06_ground_truth_weight_calorie_acquisition_plan.md) | **SOP STANDARDIZED** | Standar Operasional Prosedur (SOP) akuisisi data timbangan analitik riil (shari vs neta terpisah) dan kalori empiris. |
| 07 | [07_sushiportion_bench_dataset_plan.md](02_architecture_and_plans/07_sushiportion_bench_dataset_plan.md) | **DESIGNED SPEC** | Spesifikasi desain dataset ground truth baru **SushiPortion-Bench** untuk memvalidasi regresi berat fisik nyata (tanpa sintesis fiktif). |
| 08 | [08_multi_seed_stability_validation_plan.md](02_architecture_and_plans/08_multi_seed_stability_validation_plan.md) | **READY FOR EXEC** | Protokol eksperimen berpasangan multi-seed (seeds: 42, 100, 2026) dan paired t-test untuk membuktikan signifikansi statistik E1 vs E2. |
| 09 | [09_portion_weight_and_calorie_regression_plan.md](02_architecture_and_plans/09_portion_weight_and_calorie_regression_plan.md) | **METHOD DESIGNED** | Desain komparasi 3 metode regresi kalori: Naive Lookup, Geometric Quasi-Ellipsoid, dan Deep Feature Regression dengan evaluasi Group-Aware. |

---

## 3. Kelompok 03: Laporan Eksekusi & Hasil Eksperimen (`03_experiment_reports/`)

Fokus: Dokumentasi hasil pelatihan, metrik validasi ($P, R, \text{mAP}_{50}, \text{mAP}_{50-95}$), diagnostik performa, dan kurva konvergensi model.

| No | Dokumen | Tanggal | Metrik Kunci | Ringkasan Hasil |
|:--:|---|:---:|:---:|---|
| 01 | [01_e1_pilot_execution_report.md](03_experiment_reports/01_e1_pilot_execution_report.md) | 16 Nov 2026 | Pilot 5 Epochs | Verifikasi kestabilan runtime; memory footprint VRAM 1.83 GB, konvergensi loss awal stabil. |
| 02 | [02_e1_pilot_reconciliation_report.md](03_experiment_reports/02_e1_pilot_reconciliation_report.md) | 16 Nov 2026 | Audit Ground Truth | Rekonsiliasi jumlah bounding box test set: 2.083 objek terverifikasi eksak; deklarasi independensi test set. |
| 03 | [03_e1_full_training_report.md](03_experiment_reports/03_e1_full_training_report.md) | 16 Nov 2026 | $\text{mAP}_{50}: 94.85\%$<br>$\text{mAP}_{50-95}: 72.43\%$ | Pelatihan penuh 60 epochs Baseline Private11. Konvergensi sangat baik pada 10 dari 11 kelas hidangan. |
| 04 | [04_e1_gunkan_nori_diagnostic_report.md](03_experiment_reports/04_e1_gunkan_nori_diagnostic_report.md) | 16 Nov 2026 | Recall: $0.00\%$ (14 BBox) | Diagnostik penyebab kegagalan evaluasi `gunkan_nori`: anomali ground truth pada test split (anotator melabeli piring/nasi kosong). |
| 05 | [05_e2_stage1_public10_report.md](03_experiment_reports/05_e2_stage1_public10_report.md) | 16 Nov 2026 | $\text{mAP}_{50}: 95.09\%$<br>$\text{mAP}_{50-95}: 72.88\%$ | Pelatihan penuh 60 epochs Stage 1 Public10. Berhasil membentuk representasi visual 10 fitur seafood sebagai fondasi transfer learning. |
| 06 | [06_e2_stage2_private11_report.md](03_experiment_reports/06_e2_stage2_private11_report.md) | 17 Nov 2026 | $\text{mAP}_{50}: \mathbf{96.28\%}$<br>$\text{mAP}_{50-95}: \mathbf{74.03\%}$ | **Pelatihan penuh 58 epochs E2 Stage 2 (Best Epoch 43).** Mengungguli Baseline E1 secara menyeluruh (+1.43% mAP50, +1.60% mAP50-95). |
| 07 | [07_comparative_benchmark_e1_vs_e2.md](03_experiment_reports/07_comparative_benchmark_e1_vs_e2.md) | 17 Nov 2026 | Evaluasi Head-to-Head | Komparasi komprehensif E1 vs E2: membuktikan lonjakan drastis pada kelas tersulit (`aburi_salmon_nigiri_mayo` naik +14.89% mAP50). |

---

## 4. Kelompok 04: Benchmark Porsi, Validasi Gizi, & Protokol Lapangan (`04_portion_and_calorie_benchmark/`)

Fokus: Implementasi dataset SushiPortion-Bench, verifikasi nutrisi USDA FDC, kalibrasi ArUco 50mm, checklist akuisisi empiris 30–50 porsi, dan laporan kesiapan Tahap 5, 5B, 5C.

| No | Dokumen | Tanggal | Ruang Lingkup & Fokus Utama | Status Kesiapan |
|:--:|---|:---:|---|:---:|
| 01 | [01_roadmap_penelitian_joutica.md](04_portion_and_calorie_benchmark/01_roadmap_penelitian_joutica.md) | 17 Nov 2026 | Master Roadmap IMRAD JOUTICA, target akreditasi SINTA, 8 milestone penelitian, mitigasi reviewer. | **APPROVED** |
| 02 | [02_sushiportion_bench_implementation.md](04_portion_and_calorie_benchmark/02_sushiportion_bench_implementation.md) | 17 Nov 2026 | Arsitektur relasional (`session_id` $\to$ `portion_id` $\to$ `image_id`), aturan rekonsiliasi massa $\Delta \le 0.5\text{g}$. | **VERIFIED** |
| 03 | [03_nutrition_reference_validation.md](04_portion_and_calorie_benchmark/03_nutrition_reference_validation.md) | 17 Nov 2026 | Verifikasi 15 FDC ID USDA resmi, formula anti-double counting, 4 tingkat provenance energi. | **VERIFIED** |
| 04 | [04_sop_pengambilan_data_sushi.md](04_portion_and_calorie_benchmark/04_sop_pengambilan_data_sushi.md) | 17 Nov 2026 | Standar operasional prosedur penimbangan dekonstruktif shari/neta/saus dan fotografi multi-sudut ($90^\circ, 45^\circ, 15^\circ$). | **APPROVED SOP** |
| 05 | [05_checklist_pengambilan_sampel.md](04_portion_and_calorie_benchmark/05_checklist_pengambilan_sampel.md) | 17 Nov 2026 | Checklist operasional pilot 30–50 porsi (H-1, H-2 jam, execution watchdog $< 10$ menit, post-session). | **READY** |
| 06 | [06_audit_synthetic_to_real.md](04_portion_and_calorie_benchmark/06_audit_synthetic_to_real.md) | 17 Nov 2026 | Audit transmisi data sintetis ke nyata, evaluasi kebocoran intra-portion & intra-session, batas optik ArUco. | **VERIFIED AUDIT** |
| 07 | [07_laporan_kesiapan_tahap5.md](04_portion_and_calorie_benchmark/07_laporan_kesiapan_tahap5.md) | 17 Nov 2026 | Laporan penyelesaian Tahap 5A (arsitektur data dan uji dry-run pipeline perangkat lunak). | **AUDITED** |
| 08 | [08_laporan_audit_dan_kesiapan_tahap5b.md](04_portion_and_calorie_benchmark/08_laporan_audit_dan_kesiapan_tahap5b.md) | 17 Nov 2026 | Laporan penyelesaian Tahap 5B (isolasi total artefak sintetis dan guardrail `--mode production`). | **AUDITED** |
| 09 | [09_laporan_pilot_akuisisi_readiness.md](04_portion_and_calorie_benchmark/09_laporan_pilot_akuisisi_readiness.md) | 17 Nov 2026 | Laporan kesiapan Tahap 5C (form bersih 0 baris, audit kelaikan 11 kelas Private11, ingestion gate). | **PILOT READY** |
| 10 | [10_audit_class_mapping_private11.md](04_portion_and_calorie_benchmark/10_audit_class_mapping_private11.md) | 18 Nov 2026 | Rekonsiliasi formal 11 kelas Private11 `data.yaml` vs draf spekulatif, penanganan ambiguitas `gunkan_nori`. | **AUDITED (LOCKED)** |
| 11 | [11_audit_konsistensi_nutrisi.md](04_portion_and_calorie_benchmark/11_audit_konsistensi_nutrisi.md) | 18 Nov 2026 | Audit FDC ID USDA, dekomposisi shari/neta/saus, protokol anti-double counting ($C \ge 0.65$). | **VERIFIED** |
| 12 | [12_audit_quality_gate_5c1.md](04_portion_and_calorie_benchmark/12_audit_quality_gate_5c1.md) | 18 Nov 2026 | Partisi Hard Failure vs Warning, proteksi data fisik dari miss YOLO, 4 status data empiris, 7 kondisi uji software. | **PASS (31/31)** |
| 13 | [13_laporan_kesiapan_final_akuisisi.md](04_portion_and_calorie_benchmark/13_laporan_kesiapan_final_akuisisi.md) | 18 Nov 2026 | Laporan eksekutif final kesiapan operasional lapangan pilot 30–50 porsi dan pernyataan mandatori STOP. | **READY (STANDBY)** |
| 14 | [14_audit_referensi_berat_nutrisi.md](04_portion_and_calorie_benchmark/14_audit_referensi_berat_nutrisi.md) | 18 Nov 2026 | Audit referensi berat kuliner & densitas nutrisi USDA FDC 11 kelas Private11 untuk Baseline Tahap 5E. | **VERIFIED AUDIT** |
| 15 | [15_baseline_calorie_methodology.md](04_portion_and_calorie_benchmark/15_baseline_calorie_methodology.md) | 18 Nov 2026 | Formulasi matematika B0, B1, B2, protokol anti-double counting, skema JSON/CSV, dan kriteria PASS/FAIL. | **LOCKED METHOD** |
| 16 | [16_rencana_baseline_kalori_tahap5e.md](04_portion_and_calorie_benchmark/16_rencana_baseline_kalori_tahap5e.md) | 18 Nov 2026 | Master plan Tahap 5E Fase 1.1, arsitektur B2-to-B1 pipeline, mitigasi gunkan_nori, & gerbang approval. | **PHASE 1.1 COMPLETE** |
| 17 | [17_laporan_koreksi_referensi_tahap5e.md](04_portion_and_calorie_benchmark/17_laporan_koreksi_referensi_tahap5e.md) | 18 Nov 2026 | Laporan koreksi kritis USDA FDC ID lama (mayo, surimi, inari, tobiko, nori) dan rekalkulasi B2 presisi. | **AUDITED & CORRECTED** |
| 18 | [18_laporan_implementasi_baseline_tahap5e.md](04_portion_and_calorie_benchmark/18_laporan_implementasi_baseline_tahap5e.md) | 18 Nov 2026 | Laporan implementasi arsitektur baseline B0/B1/B2, integrasi YOLO E2, eliminasi duplikasi kode, dan uji unit test. | **IMPLEMENTATION (PASS)** |
| 19 | [19_laporan_pengujian_inferensi_kalori.md](04_portion_and_calorie_benchmark/19_laporan_pengujian_inferensi_kalori.md) | 18 Nov 2026 | Evaluasi empiris inferensi citra tunggal dan batch 10 citra test set Private11, analisis overlap, dan dokumentasi batasan. | **EMPIRICAL PASS** |
| 20 | [20_audit_final_referensi_nutrisi_5e.md](04_portion_and_calorie_benchmark/20_audit_final_referensi_nutrisi_5e.md) | 18 Nov 2026 | Audit final terkunci 11 kelas Private11, eliminasi anomali FDC masa lalu, status MEXT nori, dan 6 taksonomi validitas. | **LOCKED & VERIFIED** |
| 21 | [21_audit_numerik_dan_inferensi_tahap5e_2_1.md](04_portion_and_calorie_benchmark/21_audit_numerik_dan_inferensi_tahap5e_2_1.md) | 18 Nov 2026 | Audit investigasi formula B2, rekonsiliasi salmon aburi mayo, bukti reproduksi inferensi E2, dan usulan semantik gunkan_nori. | **AUDITED & APPROVED** |
| 22 | [22_laporan_final_koreksi_tahap5e_2_2.md](04_portion_and_calorie_benchmark/22_laporan_final_koreksi_tahap5e_2_2.md) | 18 Nov 2026 | Laporan final implementasi semantik gunkan_nori, pelacakan 3 dimensi status, penambahan 7 unit test baru, dan uji inferensi. | **IMPLEMENTATION LOCKED (49/49)** |
| 23 | [23_rencana_analisis_sensitivitas_tahap5f.md](04_portion_and_calorie_benchmark/23_rencana_analisis_sensitivitas_tahap5f.md) | 19 Nov 2026 | Desain eksperimen sensitivitas berat, variasi rasio resep saus/nasi, dan penyapuan threshold deteksi YOLO. | **DESIGN APPROVED (STANDBY)** |
| 24 | [24_audit_ketidakpastian_baseline_kalori.md](04_portion_and_calorie_benchmark/24_audit_ketidakpastian_baseline_kalori.md) | 19 Nov 2026 | Audit matematika propagasi galat Taylor, pembuktian dominasi varians mayones ($27.4\times$), dan isolasi CI statistik. | **VERIFIED AUDIT** |
| 25 | [25_gap_validasi_regresi_porsi.md](04_portion_and_calorie_benchmark/25_gap_validasi_regresi_porsi.md) | 19 Nov 2026 | Kajian kritis 6 pertanyaan mendasar judul JOUTICA, dekonstruksi status empiris deteksi vs regresi porsi fisik. | **GAP IDENTIFIED (LOCKED)** |
| 26 | [26_laporan_analisis_sensitivitas_tahap5f.md](04_portion_and_calorie_benchmark/26_laporan_analisis_sensitivitas_tahap5f.md) | 19 Nov 2026 | Laporan hasil empiris analisis sensitivitas berat, variasi saus mayones, sweep deteksi YOLO E2, dan gap JOUTICA. | **COMPLETE & VERIFIED (300 ROWS)** |

---

## 5. Kelompok 05: Perencanaan Aplikasi Web & Pengujian Ilmiah (`05_web_application_and_demonstration/`)

Fokus: Arsitektur aplikasi web fullstack (Next.js 15 + FastAPI), spesifikasi UI/UX ilmiah, standar clean code, hierarki komponen reusable, dan rencana pengujian otomatis Playwright/Pytest (Tahap 5G-5H).

| No | Dokumen | Tanggal | Ruang Lingkup & Fokus Utama | Status Kesiapan |
|:--:|---|:---:|---|:---:|
| 01 | [01_rencana_pengembangan_aplikasi_tahap5g.md](05_web_application_and_demonstration/01_rencana_pengembangan_aplikasi_tahap5g.md) | 19 Nov 2026 | Master plan Tahap 5G Fase 1, audit kesiapan monorepo, 4 prioritas sprint MVP, dan mitigasi risiko teknis. | **DESIGN APPROVED** |
| 02 | [02_arsitektur_sistem_sushi_ai.md](05_web_application_and_demonstration/02_arsitektur_sistem_sushi_ai.md) | 19 Nov 2026 | Desain arsitektur decoupled FastAPI + Next.js, singleton lifespan model loader, kontrak REST API Pydantic v2. | **ARCHITECTURE LOCKED** |
| 03 | [03_spesifikasi_ui_ux_sushi_ai.md](05_web_application_and_demonstration/03_spesifikasi_ui_ux_sushi_ai.md) | 19 Nov 2026 | Filosofi desain aplikasi ilmiah, palet warna colorblind-safe 11 kelas, wireframe 2-kolom, dan formula skala BBox presisi. | **DESIGN LOCKED** |
| 04 | [04_rencana_pengujian_aplikasi_tahap5h.md](05_web_application_and_demonstration/04_rencana_pengujian_aplikasi_tahap5h.md) | 19 Nov 2026 | Piramida pengujian perangkat lunak ilmiah, 10 kasus uji Pytest API, pengujian komponen Vitest, dan otomasi Playwright E2E. | **TEST PLAN READY** |
| 05 | [05_standar_clean_code_dan_naming_konvensi.md](05_web_application_and_demonstration/05_standar_clean_code_dan_naming_konvensi.md) | 19 Nov 2026 | Pedoman konvensi penamaan (files, classes, variables, endpoints, types) dan dekomposisi 5 lapisan komponen reusable. | **CLEAN CODE STANDARD** |
| 06 | [06_laporan_implementasi_backend_tahap5g_sprint1.md](05_web_application_and_demonstration/06_laporan_implementasi_backend_tahap5g_sprint1.md) | 19 Nov 2026 | Laporan eksekusi Sprint 1: backend REST API FastAPI, singleton lifespan, validasi input, dan 57/57 tests PASS. | **IMPLEMENTED & VERIFIED** |
| 07 | [07_laporan_implementasi_frontend_tahap5g_sprint2.md](05_web_application_and_demonstration/07_laporan_implementasi_frontend_tahap5g_sprint2.md) | 19 Nov 2026 | Laporan eksekusi Sprint 2: frontend Next.js 16 + Bun, YOLO Visualizer responsif, Plate Summary, 9 Vitest PASS, E2E verified. | **IMPLEMENTED & VERIFIED** |
| 08 | [08_laporan_implementasi_tahap5g_sprint3.md](05_web_application_and_demonstration/08_laporan_implementasi_tahap5g_sprint3.md) | 19 Nov 2026 | Laporan eksekusi Sprint 3: Calorie Dashboard, Scientific Diagnostics, Bidirectional Sync, 15 Vitest PASS, multi-viewport responsive. | **IMPLEMENTED & VERIFIED** |
| 09 | [09_audit_sprint3_dan_rencana_export_sprint4.md](05_web_application_and_demonstration/09_audit_sprint3_dan_rencana_export_sprint4.md) | 19 Nov 2026 | Audit numerik Sprint 3 (persentase & shari 114g vs 122g), reproduksibilitas browser test, dan master plan ekspor Sprint 4 (JSON/CSV/Image/Manifest). | **AUDIT VERIFIED & PLAN READY** |
| 10 | [10_audit_final_agregasi_nutrisi_dan_export_gate.md](05_web_application_and_demonstration/10_audit_final_agregasi_nutrisi_dan_export_gate.md) | 19 Nov 2026 | Audit final dekonstruksi bahan (194g & 274.89 kcal), rekonsiliasi genealogi 5F (114g vs 122g), dan arsitektur ekspor kanvas presisi. | **QUALITY GATE PASS** |
| 11 | [11_laporan_implementasi_tahap5g_sprint4.md](05_web_application_and_demonstration/11_laporan_implementasi_tahap5g_sprint4.md) | 19 Nov 2026 | Laporan eksekusi Sprint 4: Ekspor Riset Ilmiah JOUTICA (JSON/CSV/PNG/Manifest), SHA-256 Checksum, Anti-DDE, 24 Vitest PASS. | **IMPLEMENTED & VERIFIED** |
| 12 | [12_laporan_quality_gate_sprint4_1.md](05_web_application_and_demonstration/12_laporan_quality_gate_sprint4_1.md) | 19 Nov 2026 | Audit Identitas Checkpoint (YOLOv8n vs YOLOv11x), Provenans Nutrisi Granular (USDA FDC & MEXT), dan Verifikasi Integritas Ekspor. | **QUALITY GATE PASS** |
| 13 | [13_rencana_final_testing_tahap5h.md](05_web_application_and_demonstration/13_rencana_final_testing_tahap5h.md) | 19 Nov 2026 | Master Test Readiness Audit, 20 Functional E2E Scenarios, Scientific Integrity Protocol, and Benchmarking Plan. | **PLAN APPROVED-READY** |
| 14 | [14_laporan_final_pengujian_tahap5h.md](05_web_application_and_demonstration/14_laporan_final_pengujian_tahap5h.md) | 19 Nov 2026 | Laporan Final Pengujian Otomatis Playwright E2E (22/22 PASS), Verifikasi Independen SHA-256 Ekspor, dan Benchmark Performa GPU. | **FULL PASS (100%)** |

---

## 6. Kelompok 06: Validasi Ilmiah & Kesiapan Publikasi (`06_scientific_validation/`)

Fokus: Audit bukti ilmiah, keselarasan pertanyaan penelitian, evaluasi kelayakan jurnal (JOUTICA - SINTA 2), matriks keterlacakan bukti, dan perancangan jalur publikasi.

| No | Dokumen | Tanggal | Ruang Lingkup & Fokus Utama | Status Kesiapan |
|:--:|---|:---:|---|:---:|
| 01 | [01_audit_publication_readiness.md](06_scientific_validation/01_audit_publication_readiness.md) | 19 Nov 2026 | Audit Kelayakan Publikasi Ilmiah, Matriks Keterlacakan Bukti, Gap Analysis, Opsi A vs B, dan Rekomendasi JOUTICA. | **CONDITIONAL GO (OPSI B)** |
| 02 | [02_literature_gap_and_manuscript_blueprint.md](06_scientific_validation/02_literature_gap_and_manuscript_blueprint.md) | 19 Nov 2026 | Tinjauan Literatur 10 Artikel (2023–2026), Koreksi 10 Klaim, Novelty Audit, dan Blueprint Naskah IMRAD JOUTICA. | **BLUEPRINT READY (FASE 3)** |
| 03 | [03_e8_unified21_scientific_alignment_report.md](06_scientific_validation/03_e8_unified21_scientific_alignment_report.md) | 26 Nov 2026 | Laporan penyelarasan ilmiah model Unified 21-Class E8 sebelum masuk ke Phase 1 / Phase 1.1. | **SUPERSEDED BY E11-B** |

---

## 7. Kelompok 07: Penutupan Ilmiah & Rilis Aktif (`07_final_scientific_closure/`)

Fokus: Audit kebocoran data, penyelarasan kelas `gunkan_nori`, ekspansi data sintetis terkontrol, *hard-negative mining*, dan penguncian model aktif **`E11_B_hard_negative_200`** di atas dataset **`sushi_v9_hard_negative_curated`**.

| Fase / Subdirektori | Dokumen Utama | Status | Ringkasan Hasil |
|---|---|:---:|---|
| `phase_01_model_dataset_lock/` | [PHASE_01_FINAL_REPORT.md](07_final_scientific_closure/phase_01_model_dataset_lock/PHASE_01_FINAL_REPORT.md) | **LOCKED** | Pembuktian akar masalah 14 label `gunkan_nori` salah di `test_internal` dan eksperimen E9. |
| `phase_01_1_scientific_gap_closure/` | [PHASE_01_1_FINAL_REPORT.md](07_final_scientific_closure/phase_01_1_scientific_gap_closure/PHASE_01_1_FINAL_REPORT.md) | **COMPLETED** | Implementasi *strict model lock* SHA-256 pada API & evaluasi per-kelas transparan. |
| `phase_01_1_gunkan_nori_expansion/` | [GUNKAN_NORI_FINAL_REPORT.md](07_final_scientific_closure/phase_01_1_gunkan_nori_expansion/GUNKAN_NORI_FINAL_REPORT.md) | **COMPLETED** | Pelatihan `E10` (`220` citra sintetis `gunkan_nori`, anchor `5/5`). |
| **`phase_01_1_e11_hard_negative_remediation/`** | **[E11_FINAL_REPORT.md](07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation/E11_FINAL_REPORT.md)** | **MODEL AKTIF (`CONDITIONAL PASS`)** | **Pelatihan `E11-B` pada `sushi_v9_hard_negative_curated` (`test_internal` mAP50 `96.83%`, dev HN FPR `0/6`, anchor `5/5`).** |

---

## 🔗 Matriks Konvergensi & Status Eksperimen Riset

```mermaid
flowchart TD
    subgraph Data_Prep ["Tahap 1: Ekstraksi & Integritas Data"]
        ZIP["Ekstraksi Part 1-6"] --> AUD1["Audit Integritas Data<br/>(docs/01/03)"]
        AUD1 --> SPLIT["Pemisahan Semantik<br/>Private11 vs Public10"]
    end

    subgraph E1_Track ["Jalur E1: Baseline Hidangan"]
        SPLIT --> E1_PILOT["E1 Pilot (5 Epochs)<br/>(docs/03/01)"]
        E1_PILOT --> E1_FULL["E1 Full 60 Epochs<br/>mAP50: 94.85% (docs/03/03)"]
        E1_FULL --> DIAG["Diagnostik Gunkan Nori<br/>(docs/03/04)"]
    end

    subgraph E2_Track ["Jalur E2: Two-Stage Transfer Learning (SOTA)"]
        SPLIT --> E2_S1["E2 Stage 1 (Public10)<br/>mAP50: 95.09% (docs/03/05)"]
        E2_S1 -->|Bobot best.pt (Audit: docs/01/05)| E2_S2["E2 Stage 2 (Private11)<br/>mAP50: 96.28% (SOTA)<br/>(docs/03/06)"]
        E1_FULL -.-> H2H["Perbandingan Head-to-Head<br/>E1 vs E2 (docs/03/07 & docs/01/06)"]
        E2_S2 -.-> H2H
        H2H --> MULTI["Uji Stabilitas Multi-Seed<br/>(docs/02/08)"]
    end

    subgraph Regression_Track ["Jalur Regresi Porsi & Estimasi Kalori"]
        E2_S2 --> FUSION["E4 Dual Model Inference<br/>sushi_ai.evaluation.fusion"]
        E2_S1 --> FUSION
        FUSION --> REG_DESIGN["Desain 3 Metode Regresi<br/>(docs/02/09)"]
        BENCH["Dataset SushiPortion-Bench<br/>(docs/02/07)"] --> REG_DESIGN
        REG_DESIGN --> CALORIE["Estimasi Energi Kalori Terverifikasi"]
    end
```
