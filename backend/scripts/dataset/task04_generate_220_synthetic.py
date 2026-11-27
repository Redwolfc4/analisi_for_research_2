#!/usr/bin/env python3
"""Task 04 Production: Generate 220 diverse photorealistic gunkan_nori images + exact YOLO labels via Composite + Img2Img."""
import csv
import hashlib
import json
import random
from pathlib import Path
import cv2
import numpy as np
import torch
from PIL import Image
from diffusers import DPMSolverMultistepScheduler, StableDiffusionImg2ImgPipeline

MODEL_ID = "Lykon/dreamshaper-8"
BASE = Path("backend/datasets/gunkan_nori_expansion")
SYN_DIR = BASE / "synthetic" / "images"
SYN_LBL = BASE / "synthetic" / "labels"
SHEETS_DIR = BASE / "synthetic" / "contact_sheets"
MANIFESTS_DIR = BASE / "manifests"
DOCS_FIG = Path("docs/07_final_scientific_closure/phase_01_1_gunkan_nori_expansion/figures")

REFS = [
    (Path("/home/salahudin/.gemini/antigravity/brain/cca71ea4-c860-48a0-ad89-257adb34b64e/.user_uploaded/media_1795749771255_3069c31a.png"), (220, 220, 220), 35),
    (Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_01.jpg"), (215, 215, 215), 40),
    (Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_02.jpg"), (45, 45, 45), 42),
]

PROMPTS = [
    ("studio_light", "photorealistic food photo of plain white sushi rice wrapped in dark roasted nori seaweed on a ceramic plate, studio softbox lighting, sharp DSLR"),
    ("warm_restaurant", "authentic Japanese restaurant food photograph of plain gunkan sushi rice wrapped in dark crisp nori seaweed, warm ambient dining lighting, realistic shadows"),
    ("top_down_table", "overhead food photo of plain white short-grain sushi rice inside dark roasted nori seaweed ring, wooden restaurant table, natural daylight"),
    ("conveyor_belt", "kaiten-zushi conveyor belt sushi photo of plain gunkan nori rice base on a round plate, realistic indoor lighting, sharp focus"),
    ("moody_lowlight", "moody low-light Japanese sushi bar photograph of plain gunkan nori sushi rice cup without topping, realistic dark shadows"),
    ("mixed_plate", "authentic Japanese mixed sushi platter photograph with nigiri, maki, and plain gunkan nori sushi rice cup, realistic restaurant lighting"),
]
NEG = "fish roe, tobiko, ikura, masago, orange topping, corn, mayonnaise, cartoon, 3d render, watermark, text, blurry, deformed"


def extract_cutout(img_path: Path, bg_thresh: int = 38):
    im = cv2.imread(str(img_path))
    H, W = im.shape[:2]
    mask = np.zeros((H, W), np.uint8)
    rect = (int(W * 0.12), int(H * 0.12), int(W * 0.76), int(H * 0.76))
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)
    cv2.grabCut(im, mask, rect, bgdModel, fgdModel, 5, cv2.GC_INIT_WITH_RECT)
    fg = np.where((mask == 2) | (mask == 0), 0, 255).astype(np.uint8)
    # Keep largest connected component
    num, labels, stats, _ = cv2.connectedComponentsWithStats(fg)
    if num > 1:
        best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        fg = np.where(labels == best, 255, 0).astype(np.uint8)
    ys, xs = np.where(fg > 0)
    x1, x2, y1, y2 = xs.min(), xs.max(), ys.min(), ys.max()
    crop_bgr = im[y1:y2+1, x1:x2+1]
    crop_alpha = cv2.GaussianBlur(fg[y1:y2+1, x1:x2+1], (5, 5), 0)
    return crop_bgr, crop_alpha


def make_synthetic_background(rng: random.Random, size: int = 640) -> np.ndarray:
    palettes = [
        (235, 235, 232),  # white ceramic
        (42, 44, 48),     # dark slate
        (165, 130, 95),   # warm wood
        (205, 195, 180),  # linen/stone
        (60, 75, 95),     # dark blue plate
        (120, 105, 90),   # rustic table
    ]
    base_col = palettes[rng.randrange(len(palettes))]
    bg = np.full((size, size, 3), base_col, dtype=np.uint8)
    noise = np.random.default_rng(rng.randrange(100000)).integers(-12, 13, (size, size, 3), dtype=np.int16)
    bg = np.clip(bg.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    # Draw subtle plate circle or wood planks
    if rng.random() < 0.7:
        cx = size // 2 + rng.randint(-30, 30)
        cy = size // 2 + rng.randint(-30, 30)
        rad = rng.randint(200, 285)
        pcol = tuple(int(np.clip(c + rng.randint(-25, 25), 15, 245)) for c in base_col)
        cv2.circle(bg, (cx, cy), rad, pcol, -1)
        cv2.circle(bg, (cx, cy), rad, tuple(max(0, c - 20) for c in pcol), 3)
    return bg


def paste_object(canvas: np.ndarray, obj_bgr: np.ndarray, obj_alpha: np.ndarray, cx: int, cy: int, target_w: int, flip: bool):
    if flip:
        obj_bgr = cv2.flip(obj_bgr, 1)
        obj_alpha = cv2.flip(obj_alpha, 1)
    h, w = obj_bgr.shape[:2]
    scale = target_w / float(w)
    nw, nh = max(24, int(w * scale)), max(24, int(h * scale))
    rbgr = cv2.resize(obj_bgr, (nw, nh), interpolation=cv2.INTER_AREA)
    ralpha = cv2.resize(obj_alpha, (nw, nh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0

    H, W = canvas.shape[:2]
    x1 = max(0, cx - nw // 2)
    y1 = max(0, cy - nh // 2)
    x2 = min(W, x1 + nw)
    y2 = min(H, y1 + nh)
    aw, ah = x2 - x1, y2 - y1
    if aw < 20 or ah < 20:
        return None
    a = ralpha[:ah, :aw, None]
    canvas[y1:y2, x1:x2] = (a * rbgr[:ah, :aw] + (1.0 - a) * canvas[y1:y2, x1:x2]).astype(np.uint8)
    return (
        (x1 + x2) / (2.0 * W),
        (y1 + y2) / (2.0 * H),
        aw / float(W),
        ah / float(H),
    )


def main():
    for d in [SYN_DIR, SYN_LBL, SHEETS_DIR, MANIFESTS_DIR, DOCS_FIG]:
        d.mkdir(parents=True, exist_ok=True)

    cutouts = [extract_cutout(p, t) for p, _, t in REFS]

    # Collect clean real mixed plates from sushi_v7_syn/train (without class 13)
    train_img_dir = Path("backend/data/sushi_v7_syn/train/images")
    train_lbl_dir = Path("backend/data/sushi_v7_syn/train/labels")
    mixed_pool = []
    for lbl in sorted(train_lbl_dir.glob("*.txt")):
        if lbl.stem.startswith("syn_"):
            continue
        lines = [l.strip() for l in lbl.read_text().splitlines() if l.strip()]
        if lines and all(int(l.split()[0]) != 13 for l in lines):
            ip = train_img_dir / f"{lbl.stem}.jpg"
            if ip.exists():
                mixed_pool.append((ip, lines))
        if len(mixed_pool) >= 60:
            break

    pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
        MODEL_ID, torch_dtype=torch.float16, safety_checker=None
    ).to("cuda")
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(
        pipe.scheduler.config, algorithm_type="dpmsolver++", use_karras_sigmas=True
    )

    rng = random.Random(42)
    manifest_rows = []
    sheet_tiles = []
    total = 220

    for idx in range(total):
        use_mixed = (idx % 4 == 3) and len(mixed_pool) > 0
        labels_out = []
        if use_mixed:
            bg_path, orig_lines = mixed_pool[(idx // 4) % len(mixed_pool)]
            canvas = cv2.resize(cv2.imread(str(bg_path)), (640, 640))
            labels_out.extend(orig_lines)
            n_add = 1
            scen_name, prompt = PROMPTS[5]
            strength = 0.34
        else:
            canvas = make_synthetic_background(rng, 640)
            n_add = 1 if idx % 3 != 0 else rng.choice([2, 3])
            scen_name, prompt = PROMPTS[idx % 5]
            strength = round(rng.uniform(0.40, 0.50), 2)

        placed_boxes = []
        for k in range(n_add):
            cbgr, calpha = cutouts[(idx + k) % len(cutouts)]
            tw = rng.randint(150, 260) if n_add == 1 else rng.randint(120, 185)
            for _ in range(15):
                cx = rng.randint(130, 510)
                cy = rng.randint(130, 510)
                if all(abs(cx - px) > 130 or abs(cy - py) > 130 for px, py in placed_boxes):
                    bbox = paste_object(canvas, cbgr, calpha, cx, cy, tw, rng.random() < 0.5)
                    if bbox:
                        placed_boxes.append((cx, cy))
                        xc, yc, bw, bh = bbox
                        labels_out.append(f"13 {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}")
                    break

        pil_in = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)).resize((512, 512), Image.Resampling.LANCZOS)
        seed = 5000 + idx
        gen = torch.Generator("cuda").manual_seed(seed)
        out_pil = pipe(
            prompt=prompt,
            negative_prompt=NEG,
            image=pil_in,
            strength=strength,
            num_inference_steps=20,
            guidance_scale=7.5,
            generator=gen,
        ).images[0].resize((640, 640), Image.Resampling.LANCZOS)

        stem = f"syn_gn_{idx+1:04d}"
        img_out = SYN_DIR / f"{stem}.jpg"
        lbl_out = SYN_LBL / f"{stem}.txt"
        out_pil.save(img_out, quality=94)
        lbl_out.write_text("\n".join(labels_out) + "\n", encoding="utf-8")
        sha = hashlib.sha256(img_out.read_bytes()).hexdigest()

        manifest_rows.append({
            "filename": img_out.name,
            "generator_tool": "local_diffusers_img2img",
            "model_version": MODEL_ID,
            "scenario": scen_name,
            "seed": seed,
            "strength": strength,
            "resolution": "640x640",
            "sha256": sha,
            "gunkan_nori_boxes": sum(1 for l in labels_out if l.startswith("13 ")),
            "total_boxes": len(labels_out),
            "provenance": "SYNTHETIC_GENERATED_IMAGE",
        })

        if idx < 20:
            bgr = cv2.cvtColor(np.array(out_pil), cv2.COLOR_RGB2BGR)
            t = cv2.resize(bgr, (200, 200))
            cv2.putText(t, f"{idx+1:03d}", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
            sheet_tiles.append(t)

    if sheet_tiles:
        grid = np.vstack([np.hstack(sheet_tiles[r:r+5]) for r in range(0, len(sheet_tiles), 5)])
        cv2.imwrite(str(SHEETS_DIR / "syn_production_sample_20.png"), grid)
        cv2.imwrite(str(DOCS_FIG / "syn_production_sample_20.png"), grid)

    with open(MANIFESTS_DIR / "synthetic_generation_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()))
        w.writeheader()
        w.writerows(manifest_rows)

    (MANIFESTS_DIR / "generation_prompt_registry.json").write_text(
        json.dumps({"model_id": MODEL_ID, "negative_prompt": NEG, "prompts": PROMPTS}, indent=2),
        encoding="utf-8",
    )
    print(f"SYNTHETIC_PRODUCTION_DONE: {len(manifest_rows)} images generated.")


if __name__ == "__main__":
    main()

