# Task 03 — Real Dataset Acquisition Report

**Date:** 2026-11-27  
**Target Class:** `gunkan_nori` (Class ID `13` — Canonical Empty Gunkan Base)

## 1. Search Sources Executed

1. **Openverse API (`api.openverse.org`):** Searched 7 English & Japanese queries (`gunkan sushi`, `gunkanmaki`, `gunkan nori`, `nori sushi rice`, `軍艦巻き`, `軍艦巻`, `シャリ 海苔`) -> `95` unique CC/PD candidates.
2. **Wikimedia Commons API (`commons.wikimedia.org`):** Queried `Category:Gunkanmaki` (`44` files) and `Category:Nori` (`20` files) -> `64` candidates.
3. **Google Images (`playwright-isolated-brave-1`):** Blocked by Google anti-bot gate (`https://www.google.com/sorry/index`, HTTP 429); not bypassed per integrity rules.
4. **Roboflow Universe & Kaggle (`search_web`):** No public CC-licensed dataset containing standalone empty `gunkan_nori` (sushi rice + nori without topping) was found.

## 2. Download & Visual Triage Summary

- **Total candidates inspected:** `159` API candidates
- **Total downloaded & decoded:** `16` unique CC/PD images (`real_0001`..`real_0016`)
- **Accepted as Real Sushi / Hard Negatives:** `15` (`real_0001`..`real_0015`: topped gunkan such as ikura, uni, negitoro, shirako, kanimiso, plus mixed nigiri/maki plates — all valuable real hard negatives)
- **Accepted as Real Empty `gunkan_nori`:** `0` (public CC food photography depicts topped gunkan rather than un-topped prep bases)
- **Rejected:** `1` (`real_0016`, non-sushi festival photo)

## 3. Conclusion for Task 04

Because `Accepted Real Training Images (gunkan_nori) = 0`, per Task 04 policy:
`Required Synthetic Images = max(0, 200 - 0) = 200` quality-controlled synthetic training images, generated via local `Lykon/dreamshaper-8` after Antigravity `image-generator` hit HTTP 429 (`4h59m11s` cooldown) following 3 pilot images (`syn_pilot_01`..`03`).

