# Canonical Annotation Guideline — `gunkan_nori` (Class ID `13`)

1. **Positive Criteria:** Tightly enclose the complete gunkan-maki sushi rice cup + vertical roasted nori wrapper when no topping is present (matching `media_1795749771255_3069c31a.png` and `nutrition_dataset_schema.csv` row 13).
2. **Negative Criteria (Do NOT label `gunkan_nori`):**
   - Topped gunkan pieces (`tobiko_gunkan` = `20`, `capelin_roe_gunkan` = `1`, `corn_mayo_gunkan` = `12`).
   - Cylindrical maki rolls (`kappa_maki` = `16`, `tamago_maki` = `18`, `tamago_kani_uramaki` = `17`).
   - Empty dried nori sheets/strips without sushi rice (hard negative).
3. **Mixed Sushi Scenes:** Every visible sushi piece from the 21 Unified21 classes in a mixed plate must be annotated with its true class ID (never leave other visible sushi unannotated).
4. **Bounding Box Policy:** Tight box around the outer edge of the nori wrap and top rice dome; zero-area or out-of-bounds boxes prohibited.
5. **Component vs. Whole-Dish & Anti-Double Counting:** Compatible with `CalorieEstimationService.process_plate()` (`gunkan_nori` subsumed if overlapping a topped gunkan; counted as 22g / 31.9 kcal empty cup when standalone).

