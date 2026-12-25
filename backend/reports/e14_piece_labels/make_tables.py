"""Manuscript tables (mean and sample SD of seeds 42, 123, 2026) from the stored evaluation JSONs. Writes tables.md."""
import json, statistics as st
from pathlib import Path
H = Path(__file__).resolve().parent; S = (42, 123, 2026)
R = {(k, m, s): json.loads((H/f"evaluation/{k}/{m}_seed{s}.json").read_text()) for k in ("new", "old") for m in ("E12", "E14") for s in S}
def ms(k, m, f): v = [f(R[k, m, s]) for s in S]; return f"{st.mean(v):.2f} ± {st.stdev(v):.2f}"
o = []; BX = ("P", "R", "F1", "mAP50", "mAP50_95"); RC = ("exact_total", "exact_class", "count_mae", "kcal_mae", "mape")
o += ["## Box metrics (%)", "| Labels | Set | Model | Precision | Recall | F1 | mAP50 | mAP50-95 |", "|---|---|---|---|---|---|---|---|"]
for k in ("new", "old"):
    for t in ("test", "test_public", "test_private", "valid"):
        for m in ("E12", "E14"): o.append(f"| {k} | {t} | {m} | "+" | ".join(ms(k, m, lambda r: r["box"][t][b]) for b in BX)+" |")
b = R["new", "E14", 42]["box"]; o.append("| new | test | E14 seed 42 | "+" | ".join(f"{b['test'][x]:.2f}" for x in BX)+" |"); q = b["one_per_source_20"]; o.append("| new | one per source, 20 draws | E14 seed 42 | "+" | ".join(f"{q[x][0]:.2f} ± {q[x][1]:.2f}" for x in BX)+" |")
o += ["", "## Records (confidence 0.30)", "| Labels | Set | Model | Exact total (%) | Exact class (%) | Count MAE | Energy MAE (kcal) | MAPE (%) | Piece precision | Piece recall | Total energy diff (%) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for k in ("new", "old"):
    for t in ("all", "one_per_source", "public", "private"):
        for m in ("E12", "E14"): o.append(f"| {k} | {t} | {m} | "+" | ".join(ms(k, m, lambda r: r["records"][t][b]) for b in RC+("piece_precision", "piece_recall", "total_diff_pct"))+" |")
for t in ("all", "one_per_source", "public", "private"): x = R["new", "E14", 42]["records"][t]; o.append(f"| new | {t} | E14 seed 42 | "+" | ".join(f"{x[b]:.2f}" for b in RC+("piece_precision", "piece_recall", "total_diff_pct"))+" |")
o += ["", "## AP50 per class (%), new labels", "| Class | E12 | E14 |", "|---|---|---|"]
N = __import__("yaml").safe_load((H.parents[1]/"data/sushi_v14_relabel/data.yaml").read_text())["names"]
for c in R["new", "E14", 42]["box"]["test"]["per_class"]: o.append(f"| {N[int(c)]} | "+" | ".join(ms("new", m, lambda r: r["box"]["test"]["per_class"].get(c, {"AP50": 0})["AP50"]) for m in ("E12", "E14"))+" |")
o += ["", "## Class confusions, E14 seed 42", *[f"- {a}: {n}" for a, n in list(R["new", "E14", 42]["records"]["confusions"].items())[:6]], "", "E12 seed 42:", *[f"- {a}: {n}" for a, n in list(R["new", "E12", 42]["records"]["confusions"].items())[:6]]]
for m in ("E12", "E14"): o.append(f"\nGunkan photographs from other places, found per seed, {m}: "+", ".join(str(sum(v.get("found", 0) for n, v in R["new", m, s]["topping"]["real"].items() if n != "_")) for s in S)+" of 41; boxes on 4 photographs without gunkan: "+", ".join(str(sum(len(n["boxes"]) for n in R["new", m, s]["negative"])) for s in S))
(H/"tables.md").write_text("\n".join(o)+"\n"); print("\n".join(o))
