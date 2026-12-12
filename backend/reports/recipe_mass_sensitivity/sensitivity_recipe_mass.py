"""Sensitivity of recipe-reference energy to configured ingredient masses (all masses are unverified portion
assumptions: weight_provenance = UNVERIFIED_PORTION_ASSUMPTION for the 21 classes in the v4 nutrition table).
Energy of a piece = rice*1.30 + topping*density/100 + nori*2.97 + sauce*6.80 (kcal), as in the application.
Targets: photograph 0344 export (8 predictions, 7 annotated) and the extra detections on negative photographs."""
import csv, json, os, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = os.path.dirname(os.path.abspath(__file__))
rows = {int(r["class_id"]): r for r in csv.DictReader(open(ROOT + "/backend/data/schemas/usda_verified_nutrition_reference_v4.csv"))}
f = lambda r, k: float(r[k] or 0)
def piece(c, s=(1, 1, 1, 1)):
    r = rows[c]
    return (f(r, "shari_weight_g")*s[0]*1.30 + f(r, "topping_weight_g")*s[1]*f(r, "topping_kcal_100g")/100
            + f(r, "nori_weight_g")*s[2]*2.97 + f(r, "sauce_weight_g")*s[3]*6.80)
# 0344 predictions (0-based class ids): corn_mayo_gunkan 12, tobiko_gunkan 20, aburi 10, kani_nigiri 14, kappa x3 16, kani_salad_inari 15
P0344 = [12, 20, 10, 14, 16, 16, 16, 15]; BORDER = 15
neg = json.load(open("/tmp/claude-1000/s/961666310939/scratchpad/r2008/neg.json"))
NEG = {"historical": [], "new": []}
for v in neg.values():
    if v["set"] in ("historical", "fresh"):
        NEG["historical" if v["set"] == "historical" else "new"] += [x[0] - 1 for x in v["direct_0.3"]]
SC = {"baseline": (1, 1, 1, 1), "all masses -20%": (.8,)*4, "all masses +20%": (1.2,)*4,
      "rice -20%": (.8, 1, 1, 1), "rice +20%": (1.2, 1, 1, 1), "topping -20%": (1, .8, 1, 1), "topping +20%": (1, 1.2, 1, 1),
      "nori -20%": (1, 1, .8, 1), "nori +20%": (1, 1, 1.2, 1), "mayonnaise -20%": (1, 1, 1, .8), "mayonnaise +20%": (1, 1, 1, 1.2)}
res = {"scenarios": {}}
for name, s in SC.items():
    exp = sum(piece(c, s) for c in P0344); border = piece(BORDER, s)
    res["scenarios"][name] = dict(exported_0344=round(exp, 2), annotated_only=round(exp - border, 2), border_piece=round(border, 2),
                                  border_share_pct=round(100*border/exp, 1),
                                  hist_extra=round(sum(piece(c, s) for c in NEG["historical"]), 2),
                                  new_extra=round(sum(piece(c, s) for c in NEG["new"]), 2))
rng = random.Random(42); draws = []
for _ in range(10000):
    sc = {c: tuple(rng.uniform(.8, 1.2) for _ in range(4)) for c in range(21)}   # per class, per ingredient
    exp = sum(piece(c, sc[c]) for c in P0344); b = piece(BORDER, sc[BORDER])
    draws.append((exp, exp - b, 100*b/exp, sum(piece(c, sc[c]) for c in NEG["historical"]), sum(piece(c, sc[c]) for c in NEG["new"])))
def q(i):
    v = sorted(d[i] for d in draws); return [round(v[int(.025*len(v))], 2), round(v[int(.5*len(v))], 2), round(v[int(.975*len(v))-1], 2)]
res["monte_carlo_independent_per_class_ingredient_pm20pct"] = dict(draws=len(draws), seed=42, columns="2.5%, median, 97.5%",
    exported_0344=q(0), annotated_only=q(1), border_share_pct=q(2), hist_extra=q(3), new_extra=q(4))
json.dump(res, open(OUT + "/results.json", "w"), indent=1)
for k, v in res["scenarios"].items(): print(k.ljust(18), v)
print(json.dumps(res["monte_carlo_independent_per_class_ingredient_pm20pct"]))
