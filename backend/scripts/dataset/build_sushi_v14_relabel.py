#!/usr/bin/env python3
"""Build data/sushi_v14_relabel from v11: same images and splits, new labels.
  - public photographs (all copies): the piece-level boxes approved by the author, data/relabel_all/labels_v14
  - all other images: the v11 labels
  - crab_meat_nigiri (2) -> kani_nigiri (14), tamago_nigiri_classic (7) -> tamago_nigiri (19): 18 -> 16 classes; ids stay fixed
v11 is read only. Usage: build_sushi_v14_relabel.py [--old-labels]   (--old-labels: only the class merge, to data/sushi_v11_16class, for scoring)"""
import json, os, shutil, sys
from collections import Counter
from pathlib import Path
import yaml
B = Path(__file__).resolve().parents[2]
OLD = "--old-labels" in sys.argv
SRC, NEW = B/"data/sushi_v11_gunkan_unified", B/"data/relabel_all/labels_v14"
OUT = B/"data"/("sushi_v11_16class" if OLD else "sushi_v14_relabel")
MERGE = {"2": "14", "7": "19"}


def remap(text):
    rows = [l.split() for l in text.splitlines() if l.strip()]
    return "".join(" ".join([MERGE.get(r[0], r[0])]+r[1:])+"\n" for r in rows)


def main():
    assert not OUT.exists(), OUT
    names = yaml.safe_load((SRC/"data.yaml").read_text())["names"]; names[2], names[7] = "reserved_2", "reserved_7"
    report = {}
    for s in ("train", "valid", "test_internal"):
        (OUT/s/"images").mkdir(parents=True); (OUT/s/"labels").mkdir()
        c = Counter(); new = 0
        for p in sorted((SRC/s/"images").iterdir()):
            try: os.link(p, OUT/s/"images"/p.name)
            except OSError: shutil.copy(p, OUT/s/"images"/p.name)
            f = NEW/s/(p.stem+".txt"); is_new = f.exists() and not OLD; new += is_new
            assert is_new == ("public__" in p.name and not OLD), p.name
            old = SRC/s/"labels"/(p.stem+".txt")
            t = remap((f if is_new else old).read_text() if (is_new or old.exists()) else "")
            (OUT/s/"labels"/(p.stem+".txt")).write_text(t); c.update(int(l.split()[0]) for l in t.splitlines())
        assert not set(c) & {1, 2, 7, 12, 20} and max(c) < 21
        report[s] = dict(images=len(list((OUT/s/"images").iterdir())), relabelled=new, boxes=sum(c.values()), per_class={names[k]: v for k, v in sorted(c.items())})
    (OUT/"data.yaml").write_text(yaml.safe_dump(dict(path=str(OUT), train="train/images", val="valid/images", test="test_internal/images", nc=21, names=names), sort_keys=False))
    (OUT/"build_report.json").write_text(json.dumps(report, indent=1)); print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
