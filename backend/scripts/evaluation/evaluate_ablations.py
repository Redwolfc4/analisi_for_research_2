#!/usr/bin/env python3
"""Private-plate diagnosis: one image per private source photograph (61), application settings, corrected v11 labels.
Every detector is scored with the same script; errors that involve a torched-salmon class (10, 11) are also counted apart."""
import json, sys, tempfile
from collections import Counter
from pathlib import Path
from evaluate_v11 import B, DS, ENERGY, MODELS, NAMES, SRC, YOLO, boxes_of, match, predict, val

R = B/"runs"; SEEDS = (42, 123, 2026)
CFG = {"E11-B v10": {42: MODELS["E11B_v10"], **{s: R/f"sushi_v11_ablation/v10/S3_seed{s}/weights/best.pt" for s in SEEDS[1:]}},
       "E12": {s: MODELS[f"E12_seed{s}"] for s in SEEDS},
       "E12, old salmon labels": {s: R/f"sushi_v11_ablation/oldsalmon/S3_seed{s}/weights/best.pt" for s in SEEDS},
       "E12, with hard negatives": {s: R/f"sushi_v11_ablation/withhn/S3_seed{s}/weights/best.pt" for s in SEEDS}}


def main():
    test = sorted((DS/"test_internal/images").iterdir()); first = {}
    for p in test: first.setdefault(SRC(p.name), p)
    one = sorted(first.values()); res = []
    for cfg, ms_ in CFG.items():
        for seed, w in ms_.items():
            if not w.exists(): print("missing", cfg, seed); continue
            m = YOLO(str(w)); err = Counter(); n = Counter(); ke = {"private": 0.0, "public": 0.0}
            with tempfile.TemporaryDirectory() as t: b = val(m, test, Path(t))
            for p in one:
                g_ = "private" if p.name.startswith("private") else "public"; pred, W, H = predict(m, p); gt = boxes_of(DS/"test_internal/labels"/(p.stem+".txt"), W, H); mt, ex, mi = match(pred, gt)
                e = [(gt[j][0], pred[i][0]) for i, j in mt if gt[j][0] != pred[i][0]]+[(None, pred[i][0]) for i in ex]+[(gt[j][0], None) for j in mi]
                n[g_] += 1; exact = Counter(q[0] for q in pred) == Counter(q[0] for q in gt); n[g_+"_exact"] += exact
                n[g_+"_exact_wo_salmon"] += exact or not [x for x in e if not {10, 11} & set(x)]
                ke[g_] += abs(sum(ENERGY[q[0]] for q in pred)-sum(ENERGY[q[0]] for q in gt))
                if g_ == "private":
                    for x in e: err["salmon" if {10, 11} & set(x) else "other"] += 1; err[f"{NAMES[x[0]] if x[0] is not None else '-'} -> {NAMES[x[1]] if x[1] is not None else '-'}"] += 1
            pc = b["per_class"]; r = dict(config=cfg, seed=seed, F1=b["F1"], mAP50=b["mAP50"], mAP50_95=b["mAP50_95"], recall_salmon=pc[10]["R"], recall_salmon_mayo=pc[11]["R"], **n, private_kcal_mae=ke["private"]/n["private"],
                                          public_kcal_mae=ke["public"]/n["public"], errors=dict(err.most_common(12))); res.append(r); print({k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()}, flush=True)
    out = Path(sys.argv[1]); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(res, indent=1, default=float)); print("EVAL_DONE", flush=True)


if __name__ == "__main__":
    main()
