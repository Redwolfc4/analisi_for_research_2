import glob
import json
import os
import random
import sys
from collections import defaultdict
from typing import Any
from ultralytics import YOLO

B = "/run/media/salahudin/New Volume/github/analisi_for_research_2/backend"
D = B + "/data/sushi_v9_hard_negative_curated"
W = B + "/runs/sushi/E11_B_hard_negative_200/weights/best.pt"
S = "/tmp/claude-1000/s/961666310939/scratchpad/r2005"

with open(D + "/data.yaml", "r", encoding="utf-8") as f:
    names = f.read().split("names:")[1]

m = YOLO(W)


def run(yaml_path: str, tag: str) -> dict[str, Any]:
    r = m.val(
        data=yaml_path,
        split="test",
        imgsz=640,
        batch=16,
        workers=0,
        device=0,
        verbose=False,
        plots=False,
        project=S + "/runs",
        name=tag,
        exist_ok=True,
    )
    assert r is not None
    p, rc = float(r.box.mp), float(r.box.mr)
    f1 = 2 * p * rc / (p + rc) if (p + rc) > 0 else 0.0
    out: dict[str, Any] = {
        "tag": tag,
        "P": p,
        "R": rc,
        "F1": f1,
        "mAP50": float(r.box.map50),
        "mAP50_95": float(r.box.map),
        "n_img": int(r.seen) if hasattr(r, "seen") else None,
        "ap50_per_class": {
            int(c): float(a) for c, a in zip(r.box.ap_class_index, r.box.ap50)
        },
    }
    print(json.dumps({k: v for k, v in out.items() if k != "ap50_per_class"}), flush=True)
    return out


def mk(files: list[str], tag: str) -> str:
    root = f"{S}/ds_{tag}"
    os.makedirs(root + "/test/images", exist_ok=True)
    os.makedirs(root + "/test/labels", exist_ok=True)
    for f in files:
        b = os.path.basename(f)
        st = os.path.splitext(b)[0]
        for src, dst in [
            (f, f"{root}/test/images/{b}"),
            (f"{D}/test_internal/labels/{st}.txt", f"{root}/test/labels/{st}.txt"),
        ]:
            if not os.path.exists(dst):
                os.symlink(src, dst)
    y = f"{root}/data.yaml"
    with open(y, "w", encoding="utf-8") as yf:
        yf.write(f"path: {root}\ntrain: test/images\nval: test/images\ntest: test/images\nnc: 21\nnames:{names}")
    return y


imgs = sorted(glob.glob(D + "/test_internal/images/*"))
groups: dict[str, list[str]] = defaultdict(list)
for f in imgs:
    groups[os.path.basename(f).split(".rf.")[0]].append(f)
print("images", len(imgs), "sources", len(groups), flush=True)

res: dict[str, Any] = {"full": run(mk(imgs, "full"), "full")}
mode = sys.argv[1] if len(sys.argv) > 1 else "all"
if mode == "all":
    draws: list[dict[str, Any]] = []
    for seed in range(int(sys.argv[2]) if len(sys.argv) > 2 else 10):
        rnd = random.Random(seed)
        pick = [rnd.choice(sorted(v)) for _, v in sorted(groups.items())]
        draws.append(run(mk(pick, f"u{seed}"), f"u{seed}"))
    res["draws"] = draws

with open(S + "/results.json", "w", encoding="utf-8") as rf:
    json.dump(res, rf, indent=1)
