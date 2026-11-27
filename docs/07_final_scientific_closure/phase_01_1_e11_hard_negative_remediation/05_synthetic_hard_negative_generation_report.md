# Task 05 — Synthetic Hard-Negative Generation Report

- **Required Synthetic Images:** `200` (`max(0, 200 - 0 real training images)`).
- **Pilot:** `6` text-to-image samples (`e11_syn_pilot_sheet.png`) drifted toward maki rolls; pivoted to **Geometric Augmentation + `Lykon/dreamshaper-8` Img2Img** anchored on `12` clean training-only crops from `media_1795765241921_a7c9967e.jpg` (completely disjoint from historical & fresh test sets).
- **Production:** **`210` images generated & accepted** (`35` per category across `uni`, `ikura`, `shiroebi`, `kobashira`, `marinated_squid`, `spicy_shrimp`), verified in `figures/e11_syn_sample_20.png` and `tables/synthetic_generation_manifest.csv`.

