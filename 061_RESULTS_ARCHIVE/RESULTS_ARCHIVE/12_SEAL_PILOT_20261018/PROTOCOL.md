# PAPER_SEAL_BASELINE_20261018 — validation-only SEAL baseline

Date: 2026-10-18. Phase: experiment supplementation. No test access.

## Scientific role

Add a local-subgraph GNN route to the external comparison. BUDDY/LPFormer already exist; SEAL is a different mechanism (enclosing-subgraph classification with DRNL). This is an external architecture reference, not a new innovation of this paper.

## Frozen protocol

- Datasets: Cora, PubMed, CiteSeer; existing canonical training graph and validation candidates.
- Splits/candidates: no new split. Validation positives/negatives from `PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs/{ds}.npz`.
- Training positives: both directions of the canonical training edges.
- Training negatives: the first 20 epochs of `BUDGET20_20261017/schedules/{ds}/negatives_seed{seed}.npy` (2×train negative pairs per epoch), i.e. the same fixed candidate pool as BUDGET20.
- Target masking: `k_hop_subgraph` removes the target edge from every enclosing subgraph.
- SEAL: 2-hop enclosing subgraphs, DRNL labeling, `max_dist=10`, `max_nodes_per_hop=100`, SEALGCN hidden 32, 3 layers, raw node features, dropout 0.5, edge pooling, Adam lr 0.001, weight decay 0, batch size 32, 20 epochs, fixed final checkpoint.
- Seeds 0–9. Validation at epochs 5 and 20. No test; no best-epoch selection.
- No subgraph cache: server disk is too small for PubMed caches. Dynamic extraction per candidate.
- Validation batch 8 (training batch 32) to bound GPU memory with 24 concurrent workers.
- Source: vendored SEAL components from `PAPER_BUDDY_BASELINE_20261018/third_party/BUDDY_official` (BUDDY repo commit `3562d94a07d1166faa0949030824bf75ad9bb2c4`, SEAL code based on `facebookresearch/SEAL_OGB`). Source hashes are in `SOURCE_FREEZE.json`.
- Python 3.11 compatibility shim: `random.sample(set)` is converted to a sorted list; the sampling distribution is otherwise unchanged.
- DRNL embedding size: `get_max_label('drnl', 10, 2) + 1 = 34`; labels observed 1–33 in preflight.

## Resource preflight (2026-10-18)

- Cora: 300 subgraphs/s, avg 43 nodes, 248 KB/subgraph, 128-sample forward/backward peak 39 MiB GPU.
- PubMed: 283 subgraphs/s, avg 76 nodes, 157 KB/subgraph, 8-sample forward/backward peak 22 MiB GPU.
- CiteSeer: 293 subgraphs/s, avg 35 nodes, 519 KB/subgraph, 32-sample forward/backward peak 64 MiB GPU.
- Cache estimates at 2×train pairs: Cora ~2.1 GiB, CiteSeer ~3.8 GiB, PubMed ~11.3 GiB; server free disk is ~2.6 GiB. Therefore **no cache**; dynamic extraction.
- Expected wall time with 24 workers: Cora/CiteSeer about 1 h; PubMed about 4 h; controller budget 8 h. Each worker uses torch 1 thread; GPU reservation 300 MiB per worker.
- GPU is not the bottleneck; CPU subgraph extraction is. The first 6-worker run was stopped after 6 complete Cora runs to raise parallelism; completed runs are reused.

## Outputs

- `training/{ds}/seed_{seed}/result.json`, `final.pt`, validation epoch-5/20 NPZ.
- `reports/SEAL_VALIDATION_PER_SEED.csv`, `RESULTS.json`, `FINAL_REPORT.md`.
- All per-seed six metrics; paired SEAL-minus-BUDGET20 contrasts are descriptive (different architectures, same graph/split/seeds).

## Stop conditions

- Non-finite loss or missing source/input hash: stop.
- Disk < 2 GiB, GPU busy before launch, or 8 h budget: stop and preserve completed runs.
- Any failed run: stop; no automatic retry with a different config.
- No test; no new split; no tuning based on validation/test results.

## Boundaries

- Validation only; no test scores. A future SEAL test requires a separate bounded authorization.
- SEAL uses one fixed 20-epoch budget; do not compare it to 100-epoch BUDDY/LPFormer as equal compute.
- Seeds are optimization repeats on one graph/split, not independent graph samples.
- The vendored SEAL code is old; the compatibility shim and DRNL bound are documented and audited.
