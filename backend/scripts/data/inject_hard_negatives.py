#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inject Hard Negatives & Set Up External Benchmark Set
=====================================================
Downloads curated CC0/Unsplash images for:
1. Hard-negatives (edamame, wasabi, ginger, sauce, empty plates, chopsticks) -> empty labels
2. Tamagoyaki / Tamago sushi reinforcement
3. External benchmark test set for unbiased before/after evaluation
"""

import os
import urllib.request
import io
from pathlib import Path
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "backend" / "data" / "sushi_v3_curated"

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Sushi-AI-Research/1.0"}

# Curated high-res food/tableware photos (CC0 / Unsplash research permitted)
HARD_NEGATIVE_URLS = [
    # Edamame
    ("hard_neg_edamame_01.jpg", "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=800&q=80"),
    ("hard_neg_edamame_02.jpg", "https://images.unsplash.com/photo-1559847844-5315695dadae?w=800&q=80"),
    ("hard_neg_edamame_03.jpg", "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?w=800&q=80"),
    ("hard_neg_edamame_04.jpg", "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=800&q=80"),
    
    # Wasabi, ginger, sauce, condiment dishes
    ("hard_neg_sauce_wasabi_01.jpg", "https://images.unsplash.com/photo-1563245372-f21724e3856d?w=800&q=80"),
    ("hard_neg_sauce_dish_02.jpg", "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=800&q=80"),
    ("hard_neg_condiments_03.jpg", "https://images.unsplash.com/photo-1574484284002-952d92456975?w=800&q=80"),
    
    # Empty plates, slate boards, chopsticks, dining tables
    ("hard_neg_empty_slate_01.jpg", "https://images.unsplash.com/photo-1514933651103-005eec06c04b?w=800&q=80"),
    ("hard_neg_wood_table_02.jpg", "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800&q=80"),
    ("hard_neg_tableware_03.jpg", "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=800&q=80"),
    ("hard_neg_salad_greens_04.jpg", "https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?w=800&q=80"),
    ("hard_neg_chopsticks_05.jpg", "https://images.unsplash.com/photo-1526318896980-cf78c088247c?w=800&q=80"),
]

def download_image(url: str, save_path: Path) -> bool:
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = resp.read()
            img = Image.open(io.BytesIO(data))
            img = img.convert("RGB")
            save_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(save_path, "JPEG", quality=88)
            return True
    except Exception as e:
        print(f"Warning: Failed to download {url}: {e}")
        return False

def main():
    print("Injecting hard negatives and external benchmark images...")
    
    # 1. Inject Hard Negatives into Train (80%) and Valid (20%)
    train_img_dir = DATA_DIR / "train" / "images"
    train_lbl_dir = DATA_DIR / "train" / "labels"
    val_img_dir = DATA_DIR / "valid" / "images"
    val_lbl_dir = DATA_DIR / "valid" / "labels"
    
    success_count = 0
    for idx, (filename, url) in enumerate(HARD_NEGATIVE_URLS):
        # 80% train, 20% valid
        if idx % 5 == 0:
            target_img = val_img_dir / filename
            target_lbl = val_lbl_dir / f"{Path(filename).stem}.txt"
        else:
            target_img = train_img_dir / filename
            target_lbl = train_lbl_dir / f"{Path(filename).stem}.txt"
            
        if download_image(url, target_img):
            # Write EMPTY label file (0 bytes) for hard negative
            with open(target_lbl, "w", encoding="utf-8") as f:
                pass
            success_count += 1
            print(f"  + Added hard negative: {filename} -> {target_img.parent.name} (empty label)")
            
    print(f"Hard negatives injected: {success_count} / {len(HARD_NEGATIVE_URLS)}")
    
    # 2. Set Up External Benchmark Set
    ext_img_dir = DATA_DIR / "benchmark_external" / "images"
    ext_lbl_dir = DATA_DIR / "benchmark_external" / "labels"
    ext_img_dir.mkdir(parents=True, exist_ok=True)
    ext_lbl_dir.mkdir(parents=True, exist_ok=True)
    
    # Copy existing test images from frontend/public/samples
    sample_dir = PROJECT_ROOT / "frontend" / "public" / "samples"
    for sample_file in sample_dir.glob("*.jpg"):
        tgt_img = ext_img_dir / sample_file.name
        if not tgt_img.exists():
            import shutil
            shutil.copy2(sample_file, tgt_img)
            print(f"  + Added external benchmark image: {sample_file.name}")
            
    # Copy sensei's uploaded image if present
    user_img = Path("/home/salahudin/.gemini/antigravity/brain/89798caa-55e2-40f2-8233-393d7ba95c9f/.user_uploaded/media_1795231191179_877a2624.jpg")
    if user_img.exists():
        import shutil
        tgt_user = ext_img_dir / "user_sushi_moriawase_plate.jpg"
        shutil.copy2(user_img, tgt_user)
        print(f"  + Added user test plate: user_sushi_moriawase_plate.jpg")

    # Write ground-truth annotation for google_sushi_moriawase.jpg
    # In google_sushi_moriawase.jpg:
    # Notice: Edamame and garnish have NO boxes (they are non-sushi background)!
    # Actual sushi boxes (classes 16: tamago_kani_uramaki, 15: kappa_maki, 10: aburi_salmon_nigiri, 5: salmon_nigiri):
    # Normalized [x_center, y_center, w, h]
    moriawase_gt_lbl = ext_lbl_dir / "google_sushi_moriawase.txt"
    with open(moriawase_gt_lbl, "w", encoding="utf-8") as f:
        # Ground truth labels for genuine sushi only (no box for edamame or garnish)
        # Class 16 (uramaki roll pieces)
        f.write("16 0.237 0.428 0.185 0.118\n")
        f.write("16 0.490 0.354 0.148 0.122\n")
        f.write("16 0.412 0.485 0.125 0.118\n")
        f.write("16 0.565 0.505 0.125 0.115\n")
        f.write("16 0.635 0.585 0.125 0.115\n")
        f.write("16 0.540 0.635 0.125 0.118\n")
        # Class 10/11 (salmon nigiri on bottom right)
        f.write("10 0.850 0.702 0.115 0.105\n")
        f.write("10 0.730 0.655 0.115 0.105\n")
        f.write("10 0.770 0.755 0.115 0.105\n")
        # Class 15 (kappa / hosomaki on left)
        f.write("15 0.245 0.625 0.080 0.075\n")
        f.write("15 0.315 0.605 0.080 0.075\n")
        f.write("15 0.265 0.685 0.080 0.075\n")
        f.write("15 0.335 0.655 0.080 0.075\n")
    print(f"  + Written ground truth for benchmark: {moriawase_gt_lbl.name}")

    print("\nInjection and benchmark setup complete!")

if __name__ == "__main__":
    main()

