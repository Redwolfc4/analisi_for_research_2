# Task 03 — Gunkan Nori Semantic & Annotation Policy Lock

**Canonical Positive Definition:** `gunkan_nori` (Class ID `13`) = compact white short-grain sushi rice wrapped in a vertical strip of dark roasted nori seaweed **without** any additional topping.

| Object Type | Annotation Policy |
|---|---|
| Empty `gunkan_nori` | Class ID `13` |
| `capelin_roe_gunkan` | Class ID `1` |
| `corn_mayo_gunkan` | Class ID `12` |
| `tobiko_gunkan` | Class ID `20` |
| Uni / Ikura / Shiroebi / Kobashira / Marinated Squid / Spicy Shrimp Gunkan | Out-of-taxonomy hard negative (empty `.txt` label if no Unified21 objects are present; annotate Unified21 objects if mixed plate) |

