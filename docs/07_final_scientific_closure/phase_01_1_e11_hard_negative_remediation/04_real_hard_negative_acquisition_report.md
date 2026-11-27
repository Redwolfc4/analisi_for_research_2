# Task 04 — Real Hard-Negative Dataset Acquisition Report

- **Source:** Openverse API across 7 English/Japanese query groups (`uni`, `ikura`, `shiroebi`, `kobashira`, `squid`, `spicy shrimp`, `mixed gunkan`).
- **Downloaded & Decoded:** `29` unique CC/PD images (`real_hn_0001.jpg`..`real_hn_0029.jpg`).
- **Visual QC Triage:**
  - **`12` Accepted Real Food Photos:** split cleanly into `6` `hard_negative_dev` (`0002, 0003, 0005, 0007, 0011, 0024`) and `6` `test_hard_negative_fresh` (`0001, 0006, 0008, 0023, 0025, 0026`), kept 100% out of `train`.
  - **`17` Rejected (`rejected/`):** `14` cartoons/illustrations + `3` non-gunkan dishes (`0027, 0028, 0029`).
- **Evidence:** `tables/real_image_sources.csv`, `tables/source_license_registry.csv`, `figures/real_hn_candidates_01.png`, `figures/real_hn_candidates_02.png`.

