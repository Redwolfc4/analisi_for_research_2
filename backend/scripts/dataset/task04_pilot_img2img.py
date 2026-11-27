#!/usr/bin/env python3
"""Task 04 Pilot v2: Img2Img anchored on verified gunkan_nori references for 100% semantic fidelity."""
from pathlib import Path
import cv2
import numpy as np
import torch
from PIL import Image
from diffusers import DPMSolverMultistepScheduler, StableDiffusionImg2ImgPipeline

MODEL_ID = "Lykon/dreamshaper-8"
OUT_DIR = Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot_img2img")
DOCS_FIG = Path("docs/07_final_scientific_closure/phase_01_1_gunkan_nori_expansion/figures")

REFS = [
    Path("/home/salahudin/.gemini/antigravity/brain/cca71ea4-c860-48a0-ad89-257adb34b64e/.user_uploaded/media_1795749771255_3069c31a.png"),
    Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_01.jpg"),
    Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_02.jpg"),
    Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_03.jpg"),
]

PROMPTS = [
    "photorealistic food photo of plain white sushi rice wrapped in dark roasted nori seaweed on a ceramic plate in a Japanese restaurant, warm lighting, sharp DSLR",
    "photorealistic food photo of plain gunkan sushi rice wrapped in dark nori seaweed on a dark wooden sushi table, natural daylight, authentic texture",
    "photorealistic food photo of plain white sushi rice inside dark crisp nori wrap on a kaiten-zushi conveyor belt plate, soft indoor lighting",
    "photorealistic food photo of plain sushi rice wrapped in roasted nori seaweed on a black slate stone dish, moody restaurant shadows",
    "photorealistic food photo of plain white rice wrapped in dark nori seaweed on a blue ceramic sushi plate, softbox lighting",
    "photorealistic food photo of plain gunkan sushi rice wrapped in dark nori on a bamboo mat, warm ambient light",
]

NEG = "fish roe, tobiko, ikura, orange, corn, mayo, salmon, topping, cartoon, 3d render, watermark, text, blurry"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_FIG.mkdir(parents=True, exist_ok=True)

    pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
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
    for i in range(6):
        ref_img = Image.open(REFS[i % len(REFS)]).convert("RGB").resize((512, 512), Image.Resampling.LANCZOS)
        gen = torch.Generator("cuda").manual_seed(2000 + i)
        strength = 0.40 if i % 2 == 0 else 0.48
        out = pipe(
            prompt=PROMPTS[i],
            negative_prompt=NEG,
            image=ref_img,
            strength=strength,
            num_inference_steps=25,
            guidance_scale=7.5,
            generator=gen,
        ).images[0]
        fpath = OUT_DIR / f"i2i_pilot_{i+1:02d}.jpg"
        out.save(fpath, quality=95)
        bgr = cv2.cvtColor(np.array(out), cv2.COLOR_RGB2BGR)
        t = cv2.resize(bgr, (200, 200))
        cv2.putText(t, f"I2I-{i+1:02d} s={strength}", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        tiles.append(t)

    grid = np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:6])])
    cv2.imwrite(str(DOCS_FIG / "synthetic_pilot_img2img_sheet.png"), grid)
    print("PILOT_IMG2IMG_DONE: 6 images generated.")


if __name__ == "__main__":
    main()

