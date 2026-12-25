#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""System testing of Sushi AI for the journal manuscript (E14, dataset v14).

Three independent modes, each writing one JSON file to backend/reports/e14_piece_labels/system_testing/:

  whitebox  Runs the backend unit-test suite in-process and measures line coverage of the
            application code (backend/api, backend/machine_learning) with sys.monitoring.
            Also reports cyclomatic complexity of every function in those packages.
  blackbox  Sends HTTP requests to a running backend (default http://127.0.0.1:8008) using
            equivalence partitioning and boundary-value analysis. The backend is treated as a
            closed box: only the documented request and response contract is checked.
  accuracy  Sends every internal-test image through the HTTP API and compares the returned
            record (pieces per class, recipe kcal) with the record built from the approved
            annotations. Also stores client-side latency of each request.

Usage (from the repository root):
  backend/Env/bin/python backend/scripts/evaluation/system_testing.py whitebox
  backend/Env/bin/python backend/scripts/evaluation/system_testing.py blackbox --api-url http://127.0.0.1:8008
  backend/Env/bin/python backend/scripts/evaluation/system_testing.py accuracy --api-url http://127.0.0.1:8009

The blackbox mode needs a backend with the default rate limit (30 requests / 60 s), because it
also checks the 429 response. The accuracy mode sends hundreds of requests, so start that backend
with SUSHI_RATE_LIMIT_ENABLED=false.
"""
from __future__ import annotations

import argparse
import ast
import csv
import io
import json
import os
import re
import statistics
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BACKEND = ROOT / "backend"
OUT = BACKEND / "reports" / "e14_piece_labels" / "system_testing"
DATA = BACKEND / "data" / "sushi_v14_relabel"
ENERGY_CSV = BACKEND / "data" / "schemas" / "recipe_energy_reference_v5.csv"
OFFLINE = BACKEND / "reports/e14_piece_labels/evaluation/new/E14_seed42.json"
GOLDEN = BACKEND / (
    "extracted/sushi_dua_tahap/private11/test/images/"
    "private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg"
)
COVERED_PACKAGES = ("backend/api", "backend/machine_learning")


# --------------------------------------------------------------------------- whitebox
def _executable_lines(path: Path) -> set[int]:
    """Lines that carry bytecode, found by walking every nested code object.

    Python 3.14 compiles type annotations into separate `__annotate__` code objects that only run when
    the annotations are inspected. They are not application logic, so they are left out of the count.
    """
    code = compile(path.read_text(encoding="utf-8"), str(path), "exec")
    lines: set[int] = set()
    stack = [code]
    while stack:
        c = stack.pop()
        if c.co_name == "__annotate__":
            continue
        lines.update(ln for _, _, ln in c.co_lines() if ln)
        stack.extend(k for k in c.co_consts if hasattr(k, "co_lines"))
    return lines


def _complexity(path: Path) -> list[dict]:
    """McCabe cyclomatic complexity per function: 1 + decision points."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    rows = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        cc = 1
        for sub in ast.walk(node):
            if isinstance(sub, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp)):
                cc += 1
            elif isinstance(sub, ast.BoolOp):
                cc += len(sub.values) - 1
            elif isinstance(sub, ast.comprehension):
                cc += 1 + len(sub.ifs)
        rows.append({"file": str(path.relative_to(ROOT)), "function": node.name, "line": node.lineno, "cc": cc})
    return rows


def run_whitebox() -> dict:
    targets: dict[str, Path] = {}
    for pkg in COVERED_PACKAGES:
        for p in sorted((ROOT / pkg).rglob("*.py")):
            if "__pycache__" not in p.parts:
                targets[str(p)] = p
    hits: dict[str, set[int]] = {k: set() for k in targets}

    mon = sys.monitoring
    tool = mon.COVERAGE_ID
    mon.use_tool_id(tool, "sushi-line-coverage")

    def on_line(code, line):
        bucket = hits.get(code.co_filename)
        if bucket is not None:
            bucket.add(line)
        return mon.DISABLE

    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.set_events(tool, mon.events.LINE)

    sys.path[:0] = [str(ROOT), str(BACKEND)]
    os.chdir(ROOT)
    import logging
    logging.disable(logging.CRITICAL)

    suite = unittest.defaultTestLoader.discover(str(BACKEND / "tests"), top_level_dir=str(BACKEND / "tests"))

    def flat(s):
        for t in s:
            yield from flat(t) if isinstance(t, unittest.TestSuite) else [t]

    per_module: dict[str, int] = {}
    for t in flat(suite):
        per_module[t.__class__.__module__] = per_module.get(t.__class__.__module__, 0) + 1

    stream = io.StringIO()
    t0 = time.perf_counter()
    result = unittest.TextTestRunner(stream=stream, verbosity=0).run(suite)
    duration = time.perf_counter() - t0
    mon.set_events(tool, 0)
    mon.free_tool_id(tool)

    cc_rows = [r for p in targets.values() for r in _complexity(p)]
    files, tot_exec, tot_hit = [], 0, 0
    for key, path in targets.items():
        ex = _executable_lines(path)
        if not ex:
            continue
        hit = hits[key] & ex
        tot_exec += len(ex)
        tot_hit += len(hit)
        rel = str(path.relative_to(ROOT))
        fn = [r["cc"] for r in cc_rows if r["file"] == rel]
        files.append({"file": rel, "statements": len(ex), "covered": len(hit),
                      "coverage_pct": round(100 * len(hit) / len(ex), 1),
                      "functions": len(fn), "max_cc": max(fn) if fn else 0,
                      "uncovered_lines": sorted(ex - hits[key])})
    cc_vals = [r["cc"] for r in cc_rows]

    return {
        "tests": {"total": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
                  "skipped": len(result.skipped), "per_module": per_module, "duration_s": round(duration, 2)},
        "line_coverage": {"statements": tot_exec, "covered": tot_hit,
                          "coverage_pct": round(100 * tot_hit / tot_exec, 1), "per_file": files,
                          "method": "sys.monitoring LINE events; executable lines from co_lines()"},
        "complexity": {"functions": len(cc_rows), "mean_cc": round(statistics.mean(cc_vals), 2),
                       "max_cc": max(cc_vals), "cc_over_10": sum(v > 10 for v in cc_vals),
                       "top": sorted(cc_rows, key=lambda r: -r["cc"])[:8]},
    }


# --------------------------------------------------------------------------- blackbox
def _png_bytes(width: int, height: int) -> bytes:
    import cv2
    import numpy as np
    ok, buf = cv2.imencode(".png", np.full((height, width, 3), 255, np.uint8))
    return buf.tobytes()


def run_blackbox(api: str) -> dict:
    import cv2
    import httpx
    import numpy as np

    jpg = GOLDEN.read_bytes()
    img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
    png = cv2.imencode(".png", img)[1].tobytes()
    webp = cv2.imencode(".webp", img)[1].tobytes()
    blank = cv2.imencode(".jpg", np.full((640, 640, 3), 255, np.uint8))[1].tobytes()

    client = httpx.Client(timeout=60.0)
    cases: list[dict] = []
    sent = {"n": 0}

    def post(name, tech, expect, filename="plate.jpg", content=jpg, ctype="image/jpeg", data=None, files=True,
             counted=True):
        # counted=False marks requests that FastAPI rejects while parsing form fields (422), before the
        # handler and its rate limiter run; the limiter only counts requests that reach the handler.
        sent["n"] += int(counted)
        kw = {"data": data or {}}
        if files:
            kw["files"] = {"image": (filename, content, ctype)}
        r = client.post(f"{api}/api/v1/inference/analyze", **kw)
        cases.append({"id": f"BB{len(cases) + 1:02d}", "case": name, "technique": tech, "expected": expect,
                      "actual": r.status_code, "pass": r.status_code == expect})
        return r

    def get(name, tech, path, expect, check):
        r = client.get(f"{api}{path}", headers={"Accept": "application/json"})
        ok = r.status_code == expect and check(r)
        cases.append({"id": f"BB{len(cases) + 1:02d}", "case": name, "technique": tech, "expected": expect,
                      "actual": r.status_code, "pass": bool(ok)})
        return r

    # Read-only endpoints
    get("GET / reports ONLINE", "Functional", "/", 200, lambda r: r.json().get("status") == "ONLINE")
    health = get("GET /health reports HEALTHY, model loaded", "Functional", "/api/v1/health", 200,
                 lambda r: r.json().get("status") == "HEALTHY" and r.json().get("model_loaded") is True)
    get("GET /model/info lists 16 classes", "Functional", "/api/v1/model/info", 200,
        lambda r: len(r.json().get("canonical_classes", [])) == 16)
    sec = {k.lower(): v for k, v in health.headers.items()}
    cases.append({"id": f"BB{len(cases) + 1:02d}", "case": "Security headers present on /health",
                  "technique": "Security", "expected": "nosniff + frame deny",
                  "actual": f"{sec.get('x-content-type-options')} / {sec.get('x-frame-options')}",
                  "pass": sec.get("x-content-type-options") == "nosniff" and bool(sec.get("x-frame-options"))})

    # Equivalence classes: valid inputs
    base = post("Valid JPEG, default parameters", "Equivalence (valid)", 200)
    post("Valid PNG", "Equivalence (valid)", 200, "plate.png", png, "image/png")
    post("Valid WebP", "Equivalence (valid)", 200, "plate.webp", webp, "image/webp")
    r_b0 = post("Method B0", "Equivalence (valid)", 200, data={"baseline_method": "B0"})
    r_b1 = post("Method B1", "Equivalence (valid)", 200, data={"baseline_method": "B1"})
    r_b2 = post("Method B2", "Equivalence (valid)", 200, data={"baseline_method": "B2"})
    post("Plate with no sushi (blank image)", "Equivalence (valid)", 200, content=blank)
    trav = post("Filename with path traversal", "Security", 200, filename="../../etc/passwd.jpg")

    # Boundary values of numeric parameters
    for pname, lo, hi in (("conf_thresh", 0.01, 0.99), ("iou_thresh", 0.05, 0.95), ("containment_thresh", 0.05, 0.95)):
        post(f"{pname} = {lo} (lower bound)", "Boundary value", 200, data={pname: lo})
        post(f"{pname} = {hi} (upper bound)", "Boundary value", 200, data={pname: hi})
        post(f"{pname} = {lo - 0.01:.2f} (below lower bound)", "Boundary value", 422, data={pname: round(lo - 0.01, 2)}, counted=False)
        post(f"{pname} = {hi + 0.01:.2f} (above upper bound)", "Boundary value", 422, data={pname: round(hi + 0.01, 2)}, counted=False)

    # Equivalence classes: invalid inputs
    post("Unknown method 'B9'", "Equivalence (invalid)", 422, data={"baseline_method": "B9"}, counted=False)
    post("Request without an image part", "Equivalence (invalid)", 422, files=False, counted=False)
    post("Extension .txt", "Equivalence (invalid)", 400, "note.txt", b"hello", "text/plain")
    post("Extension .gif", "Equivalence (invalid)", 400, "anim.gif", b"GIF89a", "image/gif")
    post("Text content named .jpg (bad magic bytes)", "Equivalence (invalid)", 422, content=b"this is not an image")
    post("Truncated JPEG (valid header, broken body)", "Equivalence (invalid)", 422, content=jpg[:300])
    post("Empty file", "Boundary value", 422, content=b"")
    post("Width 8193 px (one over the 8192 limit)", "Boundary value", 422, "wide.png", _png_bytes(8193, 1), "image/png")
    post("Upload of 10 MB + 1 byte", "Boundary value", 413, content=jpg + b"\0" * (10 * 1024 * 1024 + 1 - len(jpg)))

    # Contract checks on the base response
    body = base.json()
    summary, dets = body["summary"], body["detections"]
    kcal_sum = round(sum(d["estimated_kcal"] for d in dets if not d.get("excluded_from_total")), 2)
    registry = json.loads((BACKEND / "api/core/model_registry.json").read_text(encoding="utf-8"))
    sha_ok = body["parameters"]["checkpoint_sha256"] in json.dumps(registry)
    again = client.post(f"{api}/api/v1/inference/analyze", files={"image": ("plate.jpg", jpg, "image/jpeg")}).json()
    sent["n"] += 1

    def extra(name, expected, actual, ok, tech="Contract"):
        cases.append({"id": f"BB{len(cases) + 1:02d}", "case": name, "technique": tech,
                      "expected": expected, "actual": actual, "pass": bool(ok)})

    extra("Response lists every top-level field", "6 fields", sorted(k for k in body if k in
          {"status", "image_metadata", "parameters", "summary", "detections", "baseline_comparison"}),
          all(k in body for k in ("status", "image_metadata", "parameters", "summary", "detections", "baseline_comparison")))
    extra("Sum of detection kcal equals summary total", summary["total_estimated_kcal"], kcal_sum,
          abs(summary["total_estimated_kcal"] - kcal_sum) < 0.05)
    extra("Estimate is labelled a recipe proxy, not validated", "RECIPE_DERIVED_PROXY",
          summary["estimate_type"], summary["estimate_type"] == "RECIPE_DERIVED_PROXY"
          and "NOT_VALIDATED" in summary["empirical_validation_status"])
    extra("Measured weight stays null (no fabricated weight)", "all null",
          sum(d["actual_weight_g"] is not None for d in dets), all(d["actual_weight_g"] is None for d in dets))
    extra("Checkpoint SHA-256 in response matches the model registry", "match", sha_ok, sha_ok)
    extra("Same image twice gives the same record", "identical", "identical" if again["summary"] == summary else "differs",
          again["summary"] == summary and again["detections"] == dets)
    extra("B1 total equals B2 total", r_b2.json()["summary"]["total_estimated_kcal"],
          r_b1.json()["summary"]["total_estimated_kcal"],
          r_b1.json()["summary"]["total_estimated_kcal"] == r_b2.json()["summary"]["total_estimated_kcal"])
    extra("B0 reports incomplete plate coverage", "INCOMPLETE_PLATE_COVERAGE",
          r_b0.json()["baseline_comparison"]["b0_status"],
          r_b0.json()["baseline_comparison"]["b0_status"] == "INCOMPLETE_PLATE_COVERAGE")
    extra("Path-traversal filename is sanitized in the response", "no slash or '..'",
          trav.json()["image_metadata"]["filename"],
          "/" not in trav.json()["image_metadata"]["filename"] and ".." not in trav.json()["image_metadata"]["filename"],
          "Security")

    # Rate limit: keep sending cheap invalid requests; the 31st request in the window must get 429.
    status_429_at = None
    for _ in range(40):
        sent["n"] += 1
        r = client.post(f"{api}/api/v1/inference/analyze", files={"image": ("x.txt", b"x", "text/plain")})
        if r.status_code == 429:
            status_429_at = sent["n"]
            break
    extra("Rate limit returns 429 on the 31st counted request in a 60 s window", "429 at request 31",
          f"429 at request {status_429_at}", status_429_at == 31, "Security")

    passed = sum(c["pass"] for c in cases)
    return {"api_url": api, "total": len(cases), "passed": passed, "failed": len(cases) - passed, "cases": cases}


# --------------------------------------------------------------------------- accuracy + latency
def _iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def _stats(v: list[float]) -> dict:
    s = sorted(v)
    return {"n": len(v), "min": round(s[0], 1), "mean": round(statistics.mean(v), 1),
            "median": round(statistics.median(v), 1), "p95": round(s[max(0, int(0.95 * len(s)) - 1)], 1),
            "max": round(s[-1], 1), "sd": round(statistics.stdev(v), 1)}


def run_accuracy(api: str) -> dict:
    import cv2
    import httpx
    import numpy as np

    with open(ENERGY_CSV, encoding="utf-8") as fh:
        unit = {int(r["class_id"]): float(r["b2_calculated_kcal"]) for r in csv.DictReader(fh)}
    folder = DATA / "test_internal"
    files = sorted(os.listdir(folder / "images"))
    client = httpx.Client(timeout=120.0)

    recs, http_ms, yolo_ms = {}, [], []
    cold = None
    for i, f in enumerate(files):
        raw = (folder / "images" / f).read_bytes()
        arr = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        H, W = arr.shape[:2]
        gt = []
        lf = folder / "labels" / (Path(f).stem + ".txt")
        for line in (lf.read_text().splitlines() if lf.exists() else []):
            if line.strip():
                c, x, y, w, h = map(float, line.split()[:5])
                gt.append((int(c), [(x - w / 2) * W, (y - h / 2) * H, (x + w / 2) * W, (y + h / 2) * H]))
        t0 = time.perf_counter()
        r = client.post(f"{api}/api/v1/inference/analyze", files={"image": ("p.jpg", raw, "image/jpeg")},
                        data={"conf_thresh": 0.30, "iou_thresh": 0.55, "containment_thresh": 0.40,
                              "baseline_method": "B2", "auto_mode": "true"})
        ms = (time.perf_counter() - t0) * 1000
        r.raise_for_status()
        body = r.json()
        if cold is None:
            cold = ms
        else:
            http_ms.append(ms)
            yolo_ms.append(float(body["image_metadata"]["inference_time_ms"]))
        pred = [(int(d["class_id"]), list(map(float, d["bbox"])), float(d["estimated_kcal"]))
                for d in body["detections"] if not d.get("excluded_from_total")]
        pairs = sorted(((_iou(pb, gb), a, b) for a, (_, pb, _) in enumerate(pred) for b, (_, gb) in enumerate(gt)),
                       reverse=True)
        up, ug, matched = set(), set(), []
        for v, a, b in pairs:
            if v < 0.5:
                break
            if a in up or b in ug:
                continue
            up.add(a); ug.add(b); matched.append((a, b))
        tp = sum(pred[a][0] == gt[b][0] for a, b in matched)
        counts = lambda L: sorted((c, L.count(c)) for c in set(L))
        recs[f] = {"source": re.sub(r"\.rf\.[0-9a-f]+\.jpg$", "", f), "n_gt": len(gt), "n_pred": len(pred),
                   "kcal_gt": round(sum(unit[c] for c, _ in gt), 2),
                   "kcal_pred": float(body["summary"]["total_estimated_kcal"]),
                   "class_match": counts([c for c, _, _ in pred]) == counts([c for c, _ in gt]),
                   "tp": tp, "sub": len(matched) - tp, "extra": len(pred) - len(matched), "miss": len(gt) - len(matched)}
        if (i + 1) % 100 == 0:
            print(f"  {i + 1}/{len(files)} images", flush=True)

    def summarize(keys):
        R = [recs[k] for k in keys]
        n = len(R)
        ape = [abs(r["kcal_pred"] - r["kcal_gt"]) / r["kcal_gt"] * 100 for r in R if r["kcal_gt"] > 0]
        tp, sub = sum(r["tp"] for r in R), sum(r["sub"] for r in R)
        miss, extra = sum(r["miss"] for r in R), sum(r["extra"] for r in R)
        return {
            "images": n, "pieces_gt": sum(r["n_gt"] for r in R), "pieces_pred": sum(r["n_pred"] for r in R),
            "exact_total_count_pct": round(100 * sum(r["n_gt"] == r["n_pred"] for r in R) / n, 2),
            "exact_class_counts_pct": round(100 * sum(r["class_match"] for r in R) / n, 2),
            "piece_precision_pct": round(100 * tp / (tp + sub + extra), 2),
            "piece_recall_pct": round(100 * tp / (tp + sub + miss), 2),
            "class_accuracy_of_matched_pct": round(100 * tp / (tp + sub), 2),
            "kcal_mae": round(statistics.mean(abs(r["kcal_pred"] - r["kcal_gt"]) for r in R), 2),
            "kcal_mape_pct": round(statistics.mean(ape), 2),
            "kcal_accuracy_pct": round(100 - statistics.mean(ape), 2),
            "kcal_median_ape_pct": round(statistics.median(ape), 2),
            "within_5pct": round(100 * sum(a <= 5 for a in ape) / len(ape), 2),
            "within_10pct": round(100 * sum(a <= 10 for a in ape) / len(ape), 2),
            "within_20pct": round(100 * sum(a <= 20 for a in ape) / len(ape), 2),
            "total_kcal_gt": round(sum(r["kcal_gt"] for r in R), 2),
            "total_kcal_pred": round(sum(r["kcal_pred"] for r in R), 2),
            "total_kcal_diff_pct": round(100 * (sum(r["kcal_pred"] for r in R) - sum(r["kcal_gt"] for r in R))
                                         / sum(r["kcal_gt"] for r in R), 2),
            "tp": tp, "sub": sub, "extra": extra, "miss": miss,
        }

    by_src: dict[str, list[str]] = {}
    for k in files:
        by_src.setdefault(recs[k]["source"], []).append(k)
    first = [sorted(v)[0] for v in by_src.values()]
    ref = json.loads(OFFLINE.read_text())["records"]["images"]
    same = sum(abs(recs[k]["kcal_pred"] - ref[k]["kcal_pred"]) < 0.02 and recs[k]["n_pred"] == ref[k]["n_pred"]
               for k in files)
    total_s = sum(http_ms) / 1000
    return {
        "api_url": api,
        "all_images": summarize(files),
        "one_per_source": summarize(first),
        "public_one_per_source": summarize([k for k in first if k.startswith("public")]),
        "private_one_per_source": summarize([k for k in first if k.startswith("private")]),
        "agreement_with_offline_pipeline": {"images_identical": same, "of": len(files)},
        "latency_ms": {"cold_first_request": round(cold, 1), "http_roundtrip_warm": _stats(http_ms),
                       "model_inference_warm": _stats(yolo_ms),
                       "sequential_throughput_img_per_s": round(len(http_ms) / total_s, 2)},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["whitebox", "blackbox", "accuracy"])
    ap.add_argument("--api-url", default="http://127.0.0.1:8008")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"whitebox": run_whitebox, "blackbox": lambda: run_blackbox(a.api_url),
           "accuracy": lambda: run_accuracy(a.api_url)}[a.mode]()
    res["generated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    (OUT / f"{a.mode}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main()
