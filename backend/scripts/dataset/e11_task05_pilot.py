#!/usr/bin/env python3
"""E11 Task 05 Pilot: Generate 6 synthetic hard-negative topped gunkan images (1 per FP category)."""
from pathlib import Path
import cv2
import numpy as np
import torch
from diffusers import DPMSolverMultistepScheduler, StableDiffusionPipeline

MODEL_ID = "Lykon/dreamshaper-8"
OUT_DIR = Path("backend/datasets/gunkan_nori_hard_negative/synthetic_pilot")
DOCS_FIG = Path("docs/07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation/figures")

CATS = [
    ("uni_gunkan", "photorealistic food photo of authentic Japanese uni gunkan-maki sushi topped with fresh bright orange sea urchin roe inside a vertical dark roasted nori seaweed wrap, ceramic plate, restaurant lighting, sharp DSLR"),
    ("ikura_gunkan", "photorealistic food photo of authentic Japanese ikura gunkan-maki sushi topped with glistening translucent orange-red salmon roe pearls inside a vertical dark nori seaweed wrap, dark slate plate, sharp focus"),
    ("shiroebi_gunkan", "photorealistic food photo of authentic Japanese shiroebi gunkan-maki sushi topped with piled translucent white baby shrimp inside a vertical dark roasted nori seaweed wrap, ceramic dish, natural light"),
    ("kobashira_gunkan", "photorealistic food photo of authentic Japanese kobashira gunkan-maki sushi topped with small pale cream scallop adductor muscles inside a vertical dark nori seaweed wrap, wooden sushi board"),
    ("marinated_squid_gunkan", "photorealistic food photo of authentic Japanese marinated squid ika gunkan-maki sushi topped with glossy soy-marinated squid strips inside a vertical dark nori seaweed wrap, Japanese restaurant plate"),
    ("spicy_shrimp_gunkan", "photorealistic food photo of authentic Japanese spicy shrimp mayonnaise ebimayo gunkan-maki sushi topped with chopped pink shrimp and creamy spicy mayo inside a vertical dark nori seaweed wrap, plate"),
]
NEG = "empty gunkan, plain white rice without topping, cartoon, illustration, 3d render, watermark, text, blurry, deformed"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_FIG.mkdir(parents=True, exist_ok=True)

    pipe = StableDiffusionPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16, safety_checker=None).to("cuda")
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="dpmsolver++", use_karras_sigmas=True)

    tiles = []
    for i, (cat, prompt) in enumerate(CATS):
        gen = torch.Generator("cuda").manual_seed(9000 + i)
        img = pipe(prompt=prompt, negative_prompt=NEG, num_inference_steps=22, guidance_scale=7.5, width=512, height=512, generator=gen).images[0]
        img.save(OUT_DIR / f"pilot_{cat}.jpg", quality=95)
        t = cv2.resize(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR), (220, 220))
        cv2.putText(t, cat[:18], (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 0), 1)
        tiles.append(t)

    grid = np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:6])])
    cv2.imwrite(str(DOCS_FIG / "e11_syn_pilot_sheet.png"), grid)
    print("E11_SYN_PILOT_DONE: 6 images generated.")


if __name__ == "__main__":
    main()

