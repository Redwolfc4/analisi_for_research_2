# Reproduction Protocol — Phase 1.1 (`E9_D_synthetic_expansion`)

## 1. Environment Setup

```bash
cd "/run/media/salahudin/New Volume/github/analisi_for_research_2"
./backend/Env/bin/python --version   # Python 3.14.7
```

## 2. Verify Model Lock & API Metadata

```bash
./backend/Env/bin/python -m unittest discover -s backend/tests -v
```

Expected: `Ran 62 tests ... OK`.

## 3. Verify Frontend Build & Tests

```bash
cd frontend && bun run typecheck && bun run lint && bun run test && bun run build
```

Expected: `8` test files, `48` tests passed, `next build` succeeds cleanly.

## 4. Re-Run Per-Class Evaluation & Robustness Benchmark

```bash
./backend/Env/bin/python backend/scripts/evaluation/phase11_per_class_eval_and_figs.py
./backend/Env/bin/python backend/scripts/evaluation/phase11_expanded_robustness_and_bench.py
./backend/Env/bin/python backend/scripts/dataset/phase11_reproducibility_manifests.py
```

Note: Keep `workers=2` and `cache=False` on 15 GiB RAM / 8 GiB VRAM systems.

