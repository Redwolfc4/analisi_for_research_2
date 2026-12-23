#!/usr/bin/env python3
"""Two diagnostic variants of v11 (images hard-linked, v11 itself is not touched).
  sushi_v11_abl_oldsalmon  torched-salmon labels put back to their v10 class (11 -> 10 where v10 says 10), train and valid
  sushi_v11_abl_withhn     v11 plus the 210 syn_hn hard negatives of v10 (used in step 3 only)"""
import os
from pathlib import Path
D = Path(__file__).resolve().parents[2]/"data"; A = D/"sushi_v11_gunkan_unified"; O = D/"sushi_v10_gap30_split"


def box(l): c, x, y, w, h = l.split()[:5]; return int(c), *map(float, (x, y, w, h))


def link(src, dst):
    for s in ("train", "valid", "test_internal"):
        for k in ("images", "labels"): (dst/s/k).mkdir(parents=True)
        for p in (src/s/"images").iterdir(): os.link(p, dst/s/"images"/p.name)
        for p in (src/s/"labels").glob("*.txt"): (dst/s/"labels"/p.name).write_text(p.read_text())
    (dst/"data.yaml").write_text((src/"data.yaml").read_text())


a = D/"sushi_v11_abl_oldsalmon"; link(A, a); n = {}
for s in ("train", "valid"):
    for p in (a/s/"labels").glob("*.txt"):
        q = O/s/"labels"/p.name
        if not q.exists(): continue
        old = [box(l) for l in q.read_text().splitlines() if l.strip()]; out = []; ch = 0
        for l in p.read_text().splitlines():
            if l.strip():
                b = box(l)
                if b[0] == 11 and any(o[0] == 10 and max(abs(u-v) for u, v in zip(o[1:], b[1:])) < .01 for o in old): l = "10"+l[l.index(" "):]; ch += 1
            out.append(l)
        if ch: p.write_text("\n".join(out)+"\n"); n[s] = n.get(s, 0)+ch
print("oldsalmon: boxes put back", n)
h = D/"sushi_v11_abl_withhn"; link(A, h); k = 0
for p in (O/"train/images").glob("syn_hn_*"):
    os.link(p, h/"train/images"/p.name); q = O/"train/labels"/(p.stem+".txt"); (h/"train/labels"/q.name).write_text(q.read_text() if q.exists() else ""); k += 1
print("withhn: hard negatives added", k)
