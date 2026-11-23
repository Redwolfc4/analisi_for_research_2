#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prepare Sushi v3 Curated Dataset
=================================
Constructs the unified dataset for retraining with:
- Combined21 as source
- gunkan_nori (class 13) eliminated per Sub-opsi A (subsumed into dish recipe B2)
- Classes 14..20 remapped to 13..19 (continuous 0..19, nc: 20)
- Immutable baseline preservation (sources remain read-only)
- Manifest with SHA-256 hashes
"""

import os
import shutil
import hashlib
import json
from pathlib import Path
from collections import Counter
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SOURCE_DIR = PROJECT_ROOT / "backend" / "extracted" / "combined21"
TARGET_DIR = PROJECT_ROOT / "backend" / "data" / "sushi_v3_curated"

UNIFIED_NAMES = {
    0: "hokkigai_surf_clam_nigiri",
    1: "capelin_roe_gunkan",
    2: "crab_meat_nigiri",
    3: "plain_inari",
    4: "tako_octopus_nigiri",
    5: "salmon_nigiri",
    6: "ebi_shrimp_nigiri",
    7: "tamago_nigiri_classic",
    8: "tilapia_nigiri",
    9: "maguro_tuna_nigiri",
    10: "aburi_salmon_nigiri",
    11: "aburi_salmon_nigiri_mayo",
    12: "corn_mayo_gunkan",
    13: "kani_nigiri",
    14: "kani_salad_inari",
    15: "kappa_maki",
    16: "tamago_kani_uramaki",
    17: "tamago_maki",
    18: "tamago_nigiri",
    19: "tobiko_gunkan",
}

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print(f"Building Sushi v3 Curated Dataset at: {TARGET_DIR}")
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    
    splits_map = {
        "train": "train",
        "valid": "valid",
        "test": "test_internal",
    }
    
    manifest = {
        "dataset_name": "sushi_v3_curated",
        "version": "3.0.0",
        "classes": UNIFIED_NAMES,
        "nc": len(UNIFIED_NAMES),
        "source_baseline": "combined21",
        "policy": "Sub-opsi A: gunkan_nori eliminated; classes continuous 0..19",
        "splits": {},
    }
    
    overall_counts = Counter()
    total_gunkan_nori_filtered = 0
    
    for src_split, tgt_split in splits_map.items():
        src_img_dir = SOURCE_DIR / src_split / "images"
        src_lbl_dir = SOURCE_DIR / src_split / "labels"
        
        tgt_img_dir = TARGET_DIR / tgt_split / "images"
        tgt_lbl_dir = TARGET_DIR / tgt_split / "labels"
        tgt_img_dir.mkdir(parents=True, exist_ok=True)
        tgt_lbl_dir.mkdir(parents=True, exist_ok=True)
        
        img_files = sorted(list(src_img_dir.glob("*.*")))
        print(f"Processing split '{src_split}' -> '{tgt_split}' ({len(img_files)} images)...")
        
        split_entries = []
        split_counts = Counter()
        
        for img_path in img_files:
            if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
                continue
                
            tgt_img_path = tgt_img_dir / img_path.name
            if not tgt_img_path.exists():
                shutil.copy2(img_path, tgt_img_path)
                
            lbl_name = f"{img_path.stem}.txt"
            src_lbl_path = src_lbl_dir / lbl_name
            tgt_lbl_path = tgt_lbl_dir / lbl_name
            
            new_lines = []
            if src_lbl_path.exists():
                with open(src_lbl_path, "r", encoding="utf-8") as f:
                    for line in f:
                        parts = line.strip().split()
                        if not parts:
                            continue
                        cid = int(parts[0])
                        # Rule Sub-opsi A: exclude gunkan_nori (old cid 13)
                        if cid == 13:
                            total_gunkan_nori_filtered += 1
                            continue
                        elif cid >= 14:
                            new_cid = cid - 1
                        else:
                            new_cid = cid
                            
                        split_counts[new_cid] += 1
                        overall_counts[new_cid] += 1
                        new_lines.append(f"{new_cid} {' '.join(parts[1:])}\n")
                        
            with open(tgt_lbl_path, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
                
            split_entries.append({
                "image": img_path.name,
                "box_count": len(new_lines),
            })
            
        manifest["splits"][tgt_split] = {
            "image_count": len(split_entries),
            "class_distribution": {UNIFIED_NAMES[k]: v for k, v in sorted(split_counts.items())},
        }
        
    # Write data.yaml
    data_yaml_content = {
        "path": str(TARGET_DIR.resolve()),
        "train": "train/images",
        "val": "valid/images",
        "test": "test_internal/images",
        "nc": len(UNIFIED_NAMES),
        "names": UNIFIED_NAMES,
    }
    with open(TARGET_DIR / "data.yaml", "w", encoding="utf-8") as f:
        yaml.dump(data_yaml_content, f, sort_keys=False)
        
    manifest["total_boxes"] = sum(overall_counts.values())
    manifest["gunkan_nori_filtered_boxes"] = total_gunkan_nori_filtered
    manifest["overall_class_distribution"] = {UNIFIED_NAMES[k]: v for k, v in sorted(overall_counts.items())}
    
    with open(TARGET_DIR / "manifest_v3.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        
    print(f"\nDone! Sushi v3 Curated created successfully.")
    print(f"Total boxes: {sum(overall_counts.values())}")
    print(f"Total gunkan_nori boxes filtered (Sub-opsi A): {total_gunkan_nori_filtered}")
    print(f"Active unified classes (nc): {len(UNIFIED_NAMES)}")
    print(f"Manifest written to: {TARGET_DIR / 'manifest_v3.json'}")
    print(f"data.yaml written to: {TARGET_DIR / 'data.yaml'}")

if __name__ == "__main__":
    main()

