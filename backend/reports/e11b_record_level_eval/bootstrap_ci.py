"""Percentile bootstrap 95% CIs for the record-level metrics in results.json.
Set A (all 484 images): cluster bootstrap, resampling the 214 source photographs.
Set B (one image per source, 'first'): image-level bootstrap. Seed 0, 10,000 resamples."""
import json, os, random
H = os.path.dirname(os.path.abspath(__file__))
recs = json.load(open(H + "/results.json"))["records"]
rng = random.Random(0); B = 10000

def pct(v, q):
    v = sorted(v); k = (len(v) - 1) * q / 100; f = int(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def metrics(R):
    n = len(R); cerr = [r["n_pred"] - r["n_gt"] for r in R]; err = [r["kcal_pred"] - r["kcal_gt"] for r in R]
    rel = [abs(e) / r["kcal_gt"] * 100 for e, r in zip(err, R) if r["kcal_gt"] > 0]
    return dict(exact_total_count=sum(c == 0 for c in cerr) / n * 100,
                exact_class_counts=sum(r["class_counts_match"] for r in R) / n * 100,
                count_mae=sum(abs(c) for c in cerr) / n, kcal_mae=sum(abs(e) for e in err) / n,
                kcal_mape=sum(rel) / len(rel))

def boot(groups):  # groups: list of lists of records; resample groups
    n = len(groups); out = {k: [] for k in metrics(groups[0]).keys()}
    for _ in range(B):
        R = [r for _ in range(n) for r in groups[rng.randrange(n)]]
        for k, v in metrics(R).items(): out[k].append(v)
    return {k: (pct(v, 2.5), pct(v, 97.5)) for k, v in out.items()}

by = {}
for f, r in recs.items(): by.setdefault(r["source"], []).append((f, r))
sets = {"all_images_cluster_by_source": [[r for _, r in v] for v in by.values()]}
first = [sorted(v)[0][1] for v in by.values()]
sets["one_per_source"] = [[r] for r in first]
sets["one_per_source_public"] = [[r] for r in first if r["source"].startswith("public")]
sets["one_per_source_private"] = [[r] for r in first if r["source"].startswith("private")]
res = {}
for name, g in sets.items():
    pt = metrics([r for grp in g for r in grp]); ci = boot(g)
    res[name] = {"n_images": sum(len(x) for x in g), "n_clusters": len(g), "point": pt, "ci95": ci}
    print(name, res[name]["n_images"], res[name]["n_clusters"])
    for k in pt: print("  %-20s %8.2f  [%.2f, %.2f]" % (k, pt[k], *ci[k]))
json.dump(res, open(H + "/bootstrap_ci.json", "w"), indent=1)
