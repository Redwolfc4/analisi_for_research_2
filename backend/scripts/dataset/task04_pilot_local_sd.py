#!/usr/bin/env python3
"""Task 04 Pilot: Local Stable Diffusion generation of plain gunkan_nori sushi base."""
import csv
import hashlib
import json
import time
from pathlib import Path
import cv2
import numpy as np
import torch
from diffusers import DPMSolverMultistepScheduler, StableDiffusionPipeline

MODEL_ID = "Lykon/dreamshaper-8"
OUT_DIR = Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot_sd")
DOCS_FIG = Path("docs/07_final_scientific_closure/phase_01_1_gunkan_nori_expansion/figures")

NEGATIVE_PROMPT = (
    "fish roe, tobiko, ikura, masago, orange topping, corn, mayonnaise, salmon, crab, tuna, "
    "egg, topping on rice, cartoon, 3d render, illustration, anime, watermark, text, label, "
    "bounding box, blurry, deformed, floating"
)

SCENARIOS = [
    ("studio_white", "photorealistic food photo of a single plain Japanese gunkan-maki sushi base, compact white short-grain sushi rice wrapped in a vertical strip of dark roasted nori seaweed, empty cup with no topping, on a white ceramic plate, soft studio lighting, 45 degree angle, sharp focus, DSLR"),
    ("top_down_slate", "overhead top-down food photograph of a single empty plain gunkan nori sushi base, white sushi rice inside dark roasted nori seaweed ring, no topping, resting on a black slate stone plate, warm Japanese restaurant table"),
    ("side_wood_geta", "side-angle macro food photo of two plain gunkan-maki sushi rice cups wrapped in dark crisp nori seaweed without any toppings, sitting on a wooden sushi geta board, natural daylight"),
    ("conveyor_belt", "authentic Japanese kaiten-zushi restaurant photo of a plain empty gunkan nori sushi rice base on a small round conveyor belt plate, dark nori wrap around white sushi rice, no topping, realistic indoor lighting"),
    ("dark_table_multi", "three plain gunkan nori sushi bases, white vinegared rice wrapped in vertical dark nori strips without topping, arranged on a rectangular ceramic dish, dark wood table, moody restaurant lighting"),
    ("close_up_texture", "close-up food photography of authentic plain gunkan sushi base, visible white short-grain rice grains inside a vertical dark green-black roasted nori seaweed collar, no topping, clean plate"),
]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_FIG.mkdir(parents=True, exist_ok=True)

    pipe = StableDiffusionPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float16,
        safety_checker=None,
    ).to("cuda")
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(
        pipe.scheduler.config,
        algorithm_type="dpmsolver++",
        use_karras_sigmas=True,
    )

    tiles = []
    manifest_rows = []
    for i in range(12):
        scen_name, prompt = SCENARIOS[i % len(SCENARIOS)]
        seed = 1000 + i
        gen = torch.Generator("cuda").manual_seed(seed)
        img = pipe(
            prompt=prompt,
            negative_prompt=NEGATIVE_PROMPT,
            num_inference_steps=25,
            guidance_scale=7.5,
            width=512,
            height=512,
            generator=gen,
        ).images[0]
        fname = f"sd_pilot_{i+1:02d}_{scen_name}.jpg"
        fpath = OUT_DIR / fname
        img.save(fpath, quality=95)
        sha = hashlib.sha256(fpath.read_bytes()).hexdigest()
        manifest_rows.append({
            "filename": fname,
            "generator_tool": "local_diffusers",
            "model_version": MODEL_ID,
            "scenario": scen_name,
            "seed": seed,
            "resolution": "512x512",
            "sha256": sha,
            "provenance": "SYNTHETIC_GENERATED_IMAGE",
        })
        bgr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        t = cv2.resize(bgr, (200, 200))
        cv2.putText(t, f"P{i+1:02d} {scen_name[:10]}", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
        tiles.append(t)

    grid = np.vstack([np.hstack(tiles[r:r+4]) for r in range(0, 12, 4)])
    cv2.imwrite(str(DOCS_FIG / "synthetic_pilot_sd_sheet.png"), grid)
    with open(OUT_DIR / "pilot_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()))
        w.writeheader()
        w.writerows(manifest_rows)
    print("PILOT_SD_DONE: 12 images generated.")


if __name__ == "__main__":
    main()

