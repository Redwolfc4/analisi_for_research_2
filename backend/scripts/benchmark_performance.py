#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI Performance Benchmarking Script (Tahap 5H Fase 2)
==========================================================
Measures cold-start, warm-up, and 30 sequential inference requests against FastAPI backend.
Calculates Min, Mean, Median (P50), P95, Max, and Standard Deviation for:
- YOLOv8n inference latency (reported by backend from PyTorch CUDA timer)
- Total HTTP request duration (client-measured roundtrip)

Outputs detailed JSON metrics and Markdown table for JOUTICA scientific report.
"""

import argparse
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path
import httpx

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_IMAGE = (
    PROJECT_ROOT
    / "extracted/sushi_dua_tahap/private11/test/images/private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg"
)
CHECKPOINT_PATH = PROJECT_ROOT / "runs/sushi/E2_stage2_private11/weights/best.pt"


def compute_sha256(path: Path) -> str:
    """Computes SHA-256 of file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def run_single_inference(
    client: httpx.Client,
    api_url: str,
    image_bytes: bytes,
    conf_thresh: float = 0.25,
    baseline_method: str = "B2",
) -> tuple[float, float, dict]:
    """
    Executes single POST /api/v1/inference/analyze and measures total client latency.
    Returns: (total_http_ms, yolo_ms, response_json)
    """
    start_time = time.perf_counter()
    response = client.post(
        f"{api_url}/api/v1/inference/analyze",
        files={"image": ("benchmark_plate.jpg", image_bytes, "image/jpeg")},
        data={
            "conf_thresh": conf_thresh,
            "iou_thresh": 0.50,
            "containment_thresh": 0.40,
            "baseline_method": baseline_method,
        },
        timeout=30.0,
    )
    end_time = time.perf_counter()

    if response.status_code != 200:
        raise RuntimeError(f"HTTP request failed with status {response.status_code}: {response.text}")

    total_http_ms = (end_time - start_time) * 1000.0
    data = response.json()
    yolo_ms = float(data.get("image_metadata", {}).get("inference_time_ms", 0.0))
    return total_http_ms, yolo_ms, data


def calculate_stats(data: list[float]) -> dict:
    """Computes Min, Mean, Median, P95, Max, and StdDev."""
    if not data:
        return {}
    sorted_data = sorted(data)
    n = len(sorted_data)
    # P95 index
    p95_idx = int(0.95 * n) - 1 if int(0.95 * n) > 0 else 0
    return {
        "min_ms": round(min(data), 2),
        "mean_ms": round(statistics.mean(data), 2),
        "median_ms": round(statistics.median(data), 2),
        "p95_ms": round(sorted_data[p95_idx], 2),
        "max_ms": round(max(data), 2),
        "std_dev_ms": round(statistics.stdev(data) if n > 1 else 0.0, 2),
    }


def main():
    parser = argparse.ArgumentParser(description="Sushi AI Performance Benchmark")
    parser.add_argument("--api-url", default="http://127.0.0.1:8000", help="FastAPI backend URL")
    parser.add_argument("--image", default=str(DEFAULT_IMAGE), help="Path to test image fixture")
    parser.add_argument("--warmup", type=int, default=5, help="Number of warm-up iterations")
    parser.add_argument("--iterations", type=int, default=30, help="Number of measured warm iterations")
    parser.add_argument("--output-json", default="test-results/benchmark_results.json", help="Output JSON path")
    args = parser.parse_args()

    image_path = Path(args.image)
    if not image_path.exists():
        print(f"Error: image not found at {image_path}", file=sys.stderr)
        sys.exit(1)

    with open(image_path, "rb") as f:
        image_bytes = f.read()

    checkpoint_sha256 = compute_sha256(CHECKPOINT_PATH) if CHECKPOINT_PATH.exists() else "UNKNOWN"
    image_sha256 = hashlib.sha256(image_bytes).hexdigest()

    print("==================================================================")
    print("      SUSHI AI REPRODUCIBLE PERFORMANCE BENCHMARK (TAHAP 5H)      ")
    print("==================================================================")
    print(f"Backend Target  : {args.api_url}")
    print(f"Image Fixture   : {image_path.name} ({len(image_bytes)} bytes)")
    print(f"Image SHA-256   : {image_sha256}")
    print(f"Checkpoint Hash : {checkpoint_sha256}")
    print(f"Warm-up Cycles  : {args.warmup}")
    print(f"Measured Cycles : {args.iterations}")
    print("==================================================================")

    # Use persistent client connection
    with httpx.Client() as client:
        # 1. Cold start measurement
        print("\n[1/3] Measuring Cold-Start Latency (Initial Request)...")
        t_http_cold, t_yolo_cold, sample_data = run_single_inference(client, args.api_url, image_bytes)
        print(f"  -> Cold-Start HTTP Total  : {t_http_cold:.2f} ms")
        print(f"  -> Cold-Start YOLO Model  : {t_yolo_cold:.2f} ms")

        # 2. Warm-up iterations (discarded from statistics)
        print(f"\n[2/3] Executing {args.warmup} Warm-up Cycles...")
        for i in range(1, args.warmup + 1):
            t_h, t_y, _ = run_single_inference(client, args.api_url, image_bytes)
            print(f"  Warm-up #{i}: HTTP={t_h:.2f} ms, YOLO={t_y:.2f} ms")

        # 3. Measured warm iterations (sequential, single concurrency)
        print(f"\n[3/3] Executing {args.iterations} Measured Warm Cycles...")
        http_times = []
        yolo_times = []
        individual_records = []

        for i in range(1, args.iterations + 1):
            t_h, t_y, res = run_single_inference(client, args.api_url, image_bytes)
            http_times.append(t_h)
            yolo_times.append(t_y)
            individual_records.append({
                "iteration": i,
                "http_total_ms": round(t_h, 2),
                "yolo_inference_ms": round(t_y, 2),
                "pieces_detected": res["summary"]["total_pieces_detected"],
                "total_kcal": res["summary"]["total_estimated_kcal"],
            })
            if i % 5 == 0 or i == args.iterations:
                print(f"  Cycle {i:02d}/{args.iterations}: HTTP={t_h:.2f} ms, YOLO={t_y:.2f} ms")

    # 4. Statistical aggregation
    http_stats = calculate_stats(http_times)
    yolo_stats = calculate_stats(yolo_times)

    benchmark_payload = {
        "benchmark_metadata": {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "api_url": args.api_url,
            "image_filename": image_path.name,
            "image_sha256": image_sha256,
            "checkpoint_sha256": checkpoint_sha256,
            "concurrency": 1,
            "measured_cycles": args.iterations,
            "warmup_cycles": args.warmup,
            "cold_start": {
                "http_total_ms": round(t_http_cold, 2),
                "yolo_inference_ms": round(t_yolo_cold, 2),
            },
        },
        "http_total_duration": http_stats,
        "yolo_inference_duration": yolo_stats,
        "individual_runs": individual_records,
    }

    out_file = PROJECT_ROOT / args.output_json
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(benchmark_payload, f, indent=2)

    print("\n==================================================================")
    print("                    BENCHMARK RESULTS SUMMARY                     ")
    print("==================================================================")
    print("Metric                 | Min (ms) | Mean (ms)| Med (ms) | P95 (ms) | Max (ms) | StdDev  ")
    print("-----------------------+----------+----------+----------+----------+----------+---------")
    print(
        f"YOLOv8n Inference (GPU)| {yolo_stats['min_ms']:>8.2f} | {yolo_stats['mean_ms']:>8.2f} | "
        f"{yolo_stats['median_ms']:>8.2f} | {yolo_stats['p95_ms']:>8.2f} | {yolo_stats['max_ms']:>8.2f} | {yolo_stats['std_dev_ms']:>7.2f}"
    )
    print(
        f"Total HTTP Roundtrip   | {http_stats['min_ms']:>8.2f} | {http_stats['mean_ms']:>8.2f} | "
        f"{http_stats['median_ms']:>8.2f} | {http_stats['p95_ms']:>8.2f} | {http_stats['max_ms']:>8.2f} | {http_stats['std_dev_ms']:>7.2f}"
    )
    print("==================================================================")
    print(f"Results successfully saved to: {out_file}")


if __name__ == "__main__":
    main()

