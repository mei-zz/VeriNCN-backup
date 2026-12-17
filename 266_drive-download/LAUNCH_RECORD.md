# SEAL validation baseline — launch record

Date: 2026-10-18. Status: **RUNNING (background, 24 workers)**. No test access.

## Server task

- Directory: `/home/ubuntu/DCDLP-main/PAPER_SEAL_BASELINE_20261018`
- Controller: PID 1157897 (detached)
- Planned: 30 runs (Cora/PubMed/CiteSeer × seeds 0–9), 20 epochs, validation-only.
- Smoke: Cora seed 0, 1 epoch, loss 0.434731, 51,201 parameters, 108.3 MiB peak GPU, 66.2 s; PASS.
- Live after 24-worker restart: 7/30 complete (Cora), 23/30 running (3 Cora + 10 PubMed + 10 CiteSeer), 0 queued; GPU ~63% utilization, 14.4/16 GiB used, 1.7 GiB free; load ~16; disk 2.58 GiB; `test_accessed=False`.

## Frozen protocol

- Vendored official SEAL components from `PAPER_BUDDY_BASELINE_20261018/third_party/BUDDY_official` (BUDDY commit `3562d94a07d1166faa0949030824bf75ad9bb2c4`; SEAL code based on `facebookresearch/SEAL_OGB`).
- 2-hop DRNL, `max_dist=10`, `max_nodes_per_hop=100`, SEALGCN hidden 32, 3 layers, raw features, dropout 0.5, edge pooling, Adam lr 0.001, weight decay 0, batch 32, 20 epochs, fixed final checkpoint.
- Training positives: both directions of canonical training edges. Training negatives: BUDGET20 20-epoch schedules (2×train per epoch); target edge removed per enclosing subgraph.
- Validation candidates: canonical `valid_pos`/`valid_neg`; no test; no new split.
- No subgraph cache: dynamic extraction. Python 3.11 `random.sample(set)` shim and `max_z = get_max_label(...) + 1` fix.
- Source/input hashes: `SOURCE_FREEZE.json` in the task directory.

## Resource preflight (measured, not assumed)

| Dataset | Extract/s | Avg nodes | Avg subgraph | Forward/backward peak | 2×train cache estimate |
|---|---:|---:|---:|---:|---:|
| Cora | 300 | 43 | 248 KB | 39 MiB (batch 32) | 2.13 GiB |
| PubMed | 283 | 76 | 157 KB | 22 MiB (batch 8) | 11.3 GiB |
| CiteSeer | 293 | 35 | 519 KB | 64 MiB (batch 32) | 3.83 GiB |

Server free disk is 2.59 GiB, so caching is not possible; dynamic extraction is required. The first 6-worker run reached only ~15% GPU and was stopped after 7 completed Cora runs; completed results are reused. The current 24-worker run uses torch 1 thread/worker, 300 MiB GPU reservation/worker, and validation batch 8. Expected wall time: PubMed ~4 h; Cora/CiteSeer ~1 h; controller budget 8 h.

## Retrieve later

From the local project task directory:

```bash
python server.py fetch
```

This writes `server_results/` with `STATUS.json`, `controller.log`, `reports/RESULTS.json`, `reports/SEAL_VALIDATION_PER_SEED.csv`, `reports/FINAL_REPORT.md`, and a tar of per-run `result.json` + validation NPZ (checkpoints excluded).

## Boundaries

- Validation only; no test scores. A future SEAL test requires a separate bounded authorization.
- The 20-epoch SEAL budget is not equal-compute to BUDDY/LPFormer 100-epoch references.
- Seeds are optimization repeats on the same graph/split, not independent graph samples.
