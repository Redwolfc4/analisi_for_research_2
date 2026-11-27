# Hard Negative Annotation Guideline (Unified21)

1. Never label topped gunkan (`uni`, `ikura`, `shiroebi`, `kobashira`, `squid`, `spicy shrimp`) as `gunkan_nori` (`13`).
2. If an image contains **only** out-of-taxonomy topped gunkans, write an **empty `.txt` file** (valid YOLO background hard negative).
3. If an image is a **mixed sushi plate** containing any Unified21 sushi (e.g., `salmon_nigiri` = `5`, `tobiko_gunkan` = `20`, `kappa_maki` = `16`, or empty `gunkan_nori` = `13`), annotate **all** visible Unified21 objects accurately and leave only out-of-taxonomy items unannotated.

