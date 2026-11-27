# Task 02 — `gunkan_nori` (Class ID `13`) Semantic Definition Lock

**Status:** `AWAITING_APPROVAL_A`  
**Class ID:** `13` (`gunkan_nori` / `private_gunkan_nori`)

---

## 1. Empirical Ground-Truth Audit Findings

Two distinct visual/semantic definitions exist in the repository artifacts:

1. **Canonical Schema & Calorie Engine Definition (`nutrition_dataset_schema.csv`, `calorie_service.py`, and User Reference `media_1795749771255_3069c31a.png`):**
   - **Description:** *"Sushi, base gunkan rice cup wrapped with nori strip without topping"* (`19g sushi rice + 3g nori strip (empty cup)`, `gunkan_component`).
   - **Anti-Double Counting Role:** Subsumed if overlapping a topped gunkan (`tobiko_gunkan`, `capelin_roe_gunkan`, `corn_mayo_gunkan`); flagged as an isolated empty gunkan cup otherwise.
2. **Historical Private11 `train`/`valid` Visual Ground Truth (`figures/gunkan_nori_reference_contact_sheet.png`, `figures/gunkan_nori_valid_contact_sheet.png`):**
   - All `34` `valid` instances and inspected `train` crops from Private11 show a **nori-wrapped gunkan piece with a white creamy/egg-salad-like topping** on a dark conveyor-belt plate (many with motion blur), NOT an empty rice cup.

## 2. Explicit Class Differentiation

| Class ID | Class Name | Distinguishing Features |
|---:|---|---|
| `13` | `gunkan_nori` (Canonical Empty Base) | Oval compact white sushi rice wrapped in vertical dark roasted nori strip, **no topping** |
| `20` | `tobiko_gunkan` | Gunkan base **with bright orange/red flying fish roe** on top |
| `1` | `capelin_roe_gunkan` | Gunkan base **with fine orange/reddish capelin roe (masago)** on top |
| `12` | `corn_mayo_gunkan` | Gunkan base **with sweet corn kernels + mayonnaise** on top |
| `16` | `kappa_maki` | Cylindrical hosomaki roll with nori outside, rice + cucumber center (cut cross-section) |
| N/A | Nori without rice (Hard Negative) | Plain dried seaweed sheet/strip without sushi rice cup |

## 3. Recommended Canonical Lock for `E10_gunkan_nori_expansion`

Adopt the **Canonical Empty Gunkan Base** definition (`nutrition_dataset_schema.csv` + `media_1795749771255_3069c31a.png`) for all new 200+ training, validation, and independent test images, while keeping historical `valid` (`34` Private11 instances) clearly separated from the new `test_external_gunkan_nori` set so historical vs. canonical generalization can be reported transparently.

