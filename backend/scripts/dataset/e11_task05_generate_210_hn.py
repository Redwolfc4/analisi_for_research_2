#!/usr/bin/env python3
"""E11 Task 05 Production: Generate 210 diverse synthetic hard-negative topped-gunkan images via Img2Img."""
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
BASE = Path("backend/datasets/gunkan_nori_hard_negative")
ANCHORS_DIR = BASE / "anchors"
SYN_IMG = BASE / "synthetic" / "images"
SYN_LBL = BASE / "synthetic" / "labels"
MAN_DIR = BASE / "manifests"
DOCS_DIR = Path("docs/07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation")
DOCS_FIG = DOCS_DIR / "figures"
DOCS_TBL = DOCS_DIR / "tables"

CATS = [
    ("uni_gunkan", "fresh orange sea urchin uni roe"),
    ("ikura_gunkan", "glistening orange-red ikura salmon roe pearls"),
    ("shiroebi_gunkan", "translucent white shiroebi baby shrimp"),
    ("kobashira_gunkan", "pale cream kobashira scallop muscles"),
    ("marinated_squid_gunkan", "glossy marinated squid ika strips"),
    ("spicy_shrimp_gunkan", "chopped spicy shrimp mayonnaise ebimayo"),
]

SCENES = [
    "on a dark ceramic sushi plate, warm Japanese restaurant lighting, DSLR",
    "on a white porcelain dish, soft studio lighting, sharp food photography",
    "on a wooden sushi geta board, natural daylight, authentic texture",
    "on a kaiten-zushi conveyor belt plate, indoor restaurant lighting",
    "on a black slate stone platter, moody low-light shadows",
]
NEG = "empty gunkan, plain white rice without topping, cartoon, illustration, 3d render, watermark, text, blurry, deformed"


def augment_anchor(im: np.ndarray, rng: random.Random, size: int = 640) -> np.ndarray:
    H, W = im.shape[:2]
    # Trim 6% edges to avoid any chart border
    im = im[int(0.06 * H):int(0.94 * H), int(0.06 * W):int(0.94 * W)]
    sq = cv2.resize(im, (size, size), interpolation=cv2.INTER_LANCZOS4)
    if rng.random() < 0.5:
        sq = cv2.flip(sq, 1)
    angle = rng.uniform(-12.0, 12.0)
    scale = rng.uniform(0.80, 1.08)
    tx = rng.uniform(-0.07 * size, 0.07 * size)
    ty = rng.uniform(-0.07 * size, 0.07 * size)
    M = cv2.getRotationMatrix2D((size / 2.0, size / 2.0), angle, scale)
    M[0, 2] += tx
    M[1, 2] += ty
    return cv2.warpAffine(sq, M, (size, size), borderMode=cv2.BORDER_REFLECT_101)


def main():
    for d in [SYN_IMG, SYN_LBL, MAN_DIR, DOCS_FIG, DOCS_TBL]:
        d.mkdir(parents=True, exist_ok=True)
    for p in SYN_IMG.glob("*.jpg"):
        p.unlink()
    for p in SYN_LBL.glob("*.txt"):
        p.unlink()

    anchor_pool = {}
    for cat, _ in CATS:
        anchor_pool[cat] = [cv2.imread(str(ANCHORS_DIR / f"{cat}_1.jpg")), cv2.imread(str(ANCHORS_DIR / f"{cat}_2.jpg"))]

    pipe = StableDiffusionImg2ImgPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16, safety_checker=None).to("cuda")
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="dpmsolver++", use_karras_sigmas=True)

    rng = random.Random(1142)
    rows = []
    tiles = []
    total = 210  # 35 per category across 6 categories

    for idx in range(total):
        cat, topping_desc = CATS[idx % len(CATS)]
        ref_im = anchor_pool[cat][(idx // len(CATS)) % 2]
        canvas = augment_anchor(ref_im, rng, 640)
        scene = SCENES[idx % len(SCENES)]
        prompt = f"photorealistic food photo of authentic Japanese gunkan-maki sushi topped with {topping_desc} inside dark roasted nori wrap, {scene}"
        strength = round(rng.uniform(0.38, 0.48), 2)
        seed = 11000 + idx
        gen = torch.Generator("cuda").manual_seed(seed)

        pil_in = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)).resize((512, 512), Image.Resampling.LANCZOS)
        out_pil = pipe(
            prompt=prompt, negative_prompt=NEG, image=pil_in,
            strength=strength, num_inference_steps=20, guidance_scale=7.5, generator=gen,
        ).images[0].resize((640, 640), Image.Resampling.LANCZOS)

        fname = f"syn_hn_{idx+1:04d}.jpg"
        fpath = SYN_IMG / fname
        lpath = SYN_LBL / f"syn_hn_{idx+1:04d}.txt"
        out_pil.save(fpath, quality=94)
        lpath.write_text("", encoding="utf-8")  # Empty label: out-of-taxonomy hard negative
        sha = hashlib.sha256(fpath.read_bytes()).hexdigest()

        rows.append({
            "image_id": f"syn_hn_{idx+1:04d}",
            "filename": fname,
            "target_category": cat,
            "generator_tool": "local_diffusers_img2img",
            "model_version": MODEL_ID,
            "seed": seed,
            "strength": strength,
            "resolution": "640x640",
            "sha256": sha,
            "provenance": "SYNTHETIC_HARD_NEGATIVE",
            "quality_status": "PENDING_QC",
        })
        if idx < 20:
            t = cv2.resize(cv2.cvtColor(np.array(out_pil), cv2.COLOR_RGB2BGR), (200, 200))
            cv2.putText(t, f"{idx+1:03d} {cat[:8]}", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 0), 1)
            tiles.append(t)

    if tiles:
        grid = np.vstack([np.hstack(tiles[r:r+5]) for r in range(0, len(tiles), 5)])
        cv2.imwrite(str(DOCS_FIG / "e11_syn_sample_20.png"), grid)

    for target in [MAN_DIR, DOCS_TBL]:
        with open(target / "synthetic_generation_manifest.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    (MAN_DIR / "generation_prompt_registry.json").write_text(
        json.dumps({"model_id": MODEL_ID, "categories": CATS, "scenes": SCENES, "negative_prompt": NEG}, indent=2),
        encoding="utf-8",
    )
    print(f"E11_SYN_HN_DONE: {len(rows)} synthetic hard negatives generated.")


if __name__ == "__main__":
    main()

