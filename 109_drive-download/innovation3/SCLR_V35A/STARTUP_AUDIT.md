# V35A Startup Audit — Snapshot

**Snapshot status:** RUNNING; this is not the final experiment report.

## Workspace and server

- Local project: `E:\我的资料库\Documents\Downloads\DCDLP-main`
- Git root and project identity: `DCDLP-main`
- Local commit: `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`
- Remote project path: `/home/ubuntu/lchr_v2` (runtime deployment; remote `.git` is absent)
- Source and isolated dependency hashes: PASS
- Environment: `conda activate mei_env`, Python 3.11.11, PyTorch 2.8.0+cu128
- GPU: Tesla V100-PCIE-16GB; the runner was active at PID `3767641` when this snapshot was taken.

## Progress at snapshot

At the first training snapshot, the detached runner had completed Cora seed 0. At the latest check (PID 3767641, elapsed 1:55), all 21 Cora discovery runs (seeds 0–2 × seven arms) and the first PubMed seed-0 A0 run were complete; the runner was active on PubMed seed 0, A1. The log showed ongoing V35A_DONE records and STATUS remained PHASE_A_RUNNING. Test data was not opened.

| Arm | Cora discovery MRR, seed 0 |
|---|---:|
| A0: M3 + BCE | 0.595377 |
| A1: M3 + ordinary listwise | 0.636888 |
| A2: M3 + score-hardness listwise | 0.641318 |
| A3: M3 + structural-similarity listwise | 0.637872 |
| A4: shuffled A3 weights | 0.634358 |
| A5: GRAPH-only weights | 0.639038 |
| A6: M1 + A3 weights | 0.635997 |

These values are retained as the initial seed-0 snapshot only. They are not the final Cora Phase A result; all three discovery seeds are now complete and the runner will compute the predeclared paired contrasts after all datasets finish.

## Prechecks

- Cora candidate feature rows: 41,718.
- Eight training negatives per inner-training positive; 20 evaluation negatives per discovery/confirmation positive.
- Training and evaluation negative universes were disjoint; candidate target masking and symmetric canonicalization passed.
- Exact simple three-hop path toy check passed; P3 matched the independent path counter.
- Cora A3 weight group-variation fraction: 0.454875. A3/A5 weight Pearson and Spearman correlations: 0.829955 / 0.895103. These are weight diagnostics, not predictive gains.
- CUDA one-batch smoke checks passed for A3 (308 added parameters) and A6/M1+A3 weights (75 added parameters). The A4 derangement mapping passed a CUDA marginal-preservation smoke check.
- Training-only false-negative sensitivity remains possible and is recorded in the loss/sampling audit.

The detached runner handles the predeclared Phase A gate, fresh confirmation seeds 3–7, and separate 20-epoch robustness branch automatically. This snapshot was written after verifying the process and its first completed model set; no ongoing monitoring is represented here.

