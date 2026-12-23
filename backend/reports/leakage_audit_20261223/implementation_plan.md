# Implementation plan (menunggu persetujuan)

Prinsip: tidak menimpa dataset, checkpoint, atau laporan lama. Semua keluaran baru di
`backend/reports/leakage_audit_20261223/` dan `backend/data/sushi_v10_temporal_split/` (hanya manifest + symlink).

## Keputusan yang saya butuhkan

1. **Apakah split v9 dipertahankan atau dibuat ulang?** Rekomendasi saya: **jangan buang v9**. Split privat sudah blok
   temporal dengan jeda >= 9 frame. Jadi jalankan Experiment B (split baru) sebagai pembanding sensitivitas,
   bukan pengganti klaim.
2. **Berapa jeda?** Dengan fps UNKNOWN, usul jeda diukur dalam frame (>= 30) dan dilaporkan sebagai frame, bukan detik,
   kecuali video asli ditemukan.
3. **Boleh memakai GPU RTX 3080 8 GB selama ~2-4 jam untuk retraining?**

## Tahap dan berkas

| Tahap | Pekerjaan | Berkas baru |
|---|---|---|
| A (selesai) | Inventaris, SHA, pHash, blok temporal | `dataset_inventory.csv`, `split_family_counts.csv`, `audit_summary.md` |
| B | Kelengkapan audit anotasi, distribusi kelas per kelompok, verifikasi `artifact_checksums.json` | `annotation_audit.csv`, `dataset_class_distribution.csv`, `experiment_inventory.csv` |
| C | SSIM + embedding pada pasangan kandidat lintas split, validasi visual 20 pasangan, pasangan publik pHash <= 10, kurva jarak temporal vs kemiripan | `near_duplicate_report.csv`, `temporal_leakage_report.csv`, `leakage_visual_samples/`, `data_leakage_assessment.md` |
| D | Usulan split: blok kontigu per kelas, jeda >= 30 frame, tiap kelas privat muncul di valid dan test bila datanya ada, kelas yang tidak muncul dilaporkan | `revised_{train,val,test}_manifest.csv`, `revised_data.yaml`, `revised_class_mapping.yaml`, `split_distribution_report.md` |
| E | Retraining di `runs/sushi_revised/` (YOLOv8n, args sama dengan E11-B: AdamW, lr0 2e-4, 20 epoch, seed 42). Pilih epoch dari validation, test tidak dipakai tuning | `training_config.yaml`, `training_log.csv`, `best.pt`, `last.pt`, `experiment_metadata.json` |
| F | Evaluasi baseline (E11-B pada split lama) vs revised pada protokol yang sama dan juga lintas protokol, dijelaskan | `metrics_comparison.csv`, `per_class_metrics.csv`, kurva PR/F1, confusion matrix |
| G | Bagian naskah ISI: Data Leakage Assessment, Temporal Partitioning, Dataset Distribution, Retraining, Limitations + draft response to reviewer | `manuscript_revision_ISI.md`, `response_to_reviewer.md` |

## Risiko

- Test baru bisa lebih sulit atau lebih mudah. Hasil dilaporkan apa adanya.
- `gunkan_nori` hanya muncul di rentang waktu tertentu. Split tidak akan dipaksa acak. Keterbatasan dilaporkan.
- Frame privat berasal dari satu sesi. Split tidak membuktikan independensi antar-sesi, jadi naskah tidak boleh menyebut "session-based split".
- Angka naskah ISI saat ini (95,15% / 93,96% / 96,83% pada 484 gambar test) berasal dari split v9. Bila split berubah, semua angka evaluasi
  record-level (67,3%, 19,49 kcal) harus dihitung ulang, dan naskah ISI diperbarui.
- Retraining memerlukan GPU. RAM catatan konfigurasi: ~2 GB bebas, workers=2, batch 16 (E11-B berjalan 7.855 detik).

## Estimasi waktu

A selesai. B-C: ~1 jam. D: ~30 menit. E: ~2,2 jam GPU (mengacu pada E11-B 7.855 detik, bisa lebih lama bila dua tahap).
F: ~30 menit. G: ~1 jam.
