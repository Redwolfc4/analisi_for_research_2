#!/usr/bin/env python3
"""Task 04 Clean Production: 220 diverse photorealistic gunkan_nori images via geometric augmentation + Img2Img harmonization."""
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

# Verified ground-truth boxes (xc, yc, w, h) for each reference image
REFS = [
    (Path("/home/salahudin/.gemini/antigravity/brain/cca71ea4-c860-48a0-ad89-257adb34b64e/.user_uploaded/media_1795749771255_3069c31a.png"), [(0.445, 0.470, 0.450, 0.580)]),
    (Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_01.jpg"), [(0.505, 0.490, 0.370, 0.360)]),
    (Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_02.jpg"), [(0.495, 0.482, 0.412, 0.330)]),
    (Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_03.jpg"), [(0.355, 0.500, 0.270, 0.380), (0.660, 0.485, 0.260, 0.370)]),
]

PROMPTS = [
    ("studio_ceramic", "photorealistic food photo of plain white sushi rice wrapped in dark roasted nori seaweed on a ceramic plate, soft studio lighting, sharp DSLR"),
    ("warm_restaurant", "authentic Japanese restaurant food photograph of plain gunkan sushi rice wrapped in dark crisp nori seaweed, warm ambient dining lighting, natural shadows"),
    ("top_down_slate", "overhead food photo of plain white short-grain sushi rice inside dark roasted nori seaweed ring on a dark slate plate, Japanese table"),
    ("wood_geta", "side-angle food photograph of plain gunkan sushi rice wrapped in dark nori seaweed on a wooden sushi geta board, natural daylight"),
    ("conveyor_belt", "kaiten-zushi conveyor belt sushi photo of plain gunkan nori rice base on a small plate, realistic indoor lighting, sharp focus"),
    ("moody_lowlight", "moody low-light Japanese sushi bar photograph of plain gunkan nori sushi rice cup without topping, realistic dark shadows"),
]
NEG = "fish roe, tobiko, ikura, masago, orange topping, corn, mayonnaise, cartoon, 3d render, watermark, text, blurry, deformed"


def transform_image_and_boxes(im: np.ndarray, boxes: list, rng: random.Random, size: int = 640):
    H, W = im.shape[:2]
    # Convert normalized xywh to pixel corners
    corners_list = []
    for xc, yc, bw, bh in boxes:
        x1, y1 = (xc - bw / 2) * W, (yc - bh / 2) * H
        x2, y2 = (xc + bw / 2) * W, (yc + bh / 2) * H
        corners_list.append(np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]], dtype=np.float32))

    # Resize to 640x640 first
    im_sq = cv2.resize(im, (size, size), interpolation=cv2.INTER_LANCZOS4)
    sx, sy = size / float(W), size / float(H)
    corners_sq = [c * np.array([sx, sy], dtype=np.float32) for c in corners_list]

    # Random flip
    if rng.random() < 0.5:
        im_sq = cv2.flip(im_sq, 1)
        for c in corners_sq:
            c[:, 0] = size - c[:, 0]

    # Random slight rotation + scale + translation
    angle = rng.uniform(-10.0, 10.0)
    scale = rng.uniform(0.78, 1.08)
    tx = rng.uniform(-0.08 * size, 0.08 * size)
    ty = rng.uniform(-0.08 * size, 0.08 * size)
    M = cv2.getRotationMatrix2D((size / 2.0, size / 2.0), angle, scale)
    M[0, 2] += tx
    M[1, 2] += ty
    im_tr = cv2.warpAffine(im_sq, M, (size, size), borderMode=cv2.BORDER_REFLECT_101)

    out_boxes = []
    for c in corners_sq:
        ones = np.ones((4, 1), dtype=np.float32)
        pts = np.hstack([c, ones]) @ M.T
        x1 = float(np.clip(pts[:, 0].min(), 0, size - 1))
        y1 = float(np.clip(pts[:, 1].min(), 0, size - 1))
        x2 = float(np.clip(pts[:, 0].max(), 0, size - 1))
        y2 = float(np.clip(pts[:, 1].max(), 0, size - 1))
        if (x2 - x1) >= 24 and (y2 - y1) >= 24:
            out_boxes.append(((x1 + x2) / (2 * size), (y1 + y2) / (2 * size), (x2 - x1) / size, (y2 - y1) / size))
    return im_tr, out_boxes


def main():
    for d in [SYN_DIR, SYN_LBL, SHEETS_DIR, MANIFESTS_DIR, DOCS_FIG]:
        d.mkdir(parents=True, exist_ok=True)
    # Clear old syn_gn_* files
    for p in SYN_DIR.glob("syn_gn_*.jpg"):
        p.unlink()
    for p in SYN_LBL.glob("syn_gn_*.txt"):
        p.unlink()

    loaded_refs = [(cv2.imread(str(p)), boxes) for p, boxes in REFS]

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
        ref_im, ref_boxes = loaded_refs[idx % len(loaded_refs)]
        canvas, out_boxes = transform_image_and_boxes(ref_im, ref_boxes, rng, 640)
        if not out_boxes:
            canvas = cv2.resize(ref_im, (640, 640))
            out_boxes = ref_boxes

        scen_name, prompt = PROMPTS[idx % len(PROMPTS)]
        strength = round(rng.uniform(0.38, 0.48), 2)
        pil_in = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)).resize((512, 512), Image.Resampling.LANCZOS)
        seed = 7000 + idx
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
        lbl_lines = [f"13 {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}" for xc, yc, bw, bh in out_boxes]
        lbl_out.write_text("\n".join(lbl_lines) + "\n", encoding="utf-8")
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
            "gunkan_nori_boxes": len(out_boxes),
            "total_boxes": len(out_boxes),
            "provenance": "SYNTHETIC_GENERATED_IMAGE",
        })

        if idx < 20:
            bgr = cv2.cvtColor(np.array(out_pil), cv2.COLOR_RGB2BGR)
            for xc, yc, bw, bh in out_boxes:
                x1, y1 = int((xc - bw / 2) * 640), int((yc - bh / 2) * 640)
                x2, y2 = int((xc + bw / 2) * 640), int((yc + bh / 2) * 640)
                cv2.rectangle(bgr, (x1, y1), (x2, y2), (0, 255, 0), 3)
            t = cv2.resize(bgr, (200, 200))
            cv2.putText(t, f"{idx+1:03d}", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
            sheet_tiles.append(t)

    if sheet_tiles:
        grid = np.vstack([np.hstack(sheet_tiles[r:r+5]) for r in range(0, len(sheet_tiles), 5)])
        cv2.imwrite(str(SHEETS_DIR / "syn_clean_sample_20.png"), grid)
        cv2.imwrite(str(DOCS_FIG / "syn_clean_sample_20.png"), grid)

    with open(MANIFESTS_DIR / "synthetic_generation_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()))
        w.writeheader()
        w.writerows(manifest_rows)

    print(f"SYNTHETIC_CLEAN_DONE: {len(manifest_rows)} images generated.")


if __name__ == "__main__":
    main()

