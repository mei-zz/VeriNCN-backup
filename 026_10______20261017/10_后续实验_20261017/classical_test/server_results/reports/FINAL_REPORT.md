# CN / AA / RA test results

Canonical test candidates; training adjacency only; deterministic; one pass; test reuse disclosed.

| Dataset | Method | MRR | CE (raw score) | Hits@10 | Hits@20 | AUC | AP |
|---|---|---:|---:|---:|---:|---:|---:|
| cora | CN | 0.468820 | 0.688991 | 0.430740 | 1.000000 | 0.711960 | 0.374196 |
| cora | AA | 0.481154 | 0.687723 | 0.430740 | 1.000000 | 0.712705 | 0.432324 |
| cora | RA | 0.480205 | 0.690621 | 0.430740 | 1.000000 | 0.712735 | 0.433910 |
| pubmed | CN | 0.344143 | 0.688077 | 0.281588 | 1.000000 | 0.639863 | 0.293207 |
| pubmed | AA | 0.345482 | 0.689857 | 0.281588 | 1.000000 | 0.639903 | 0.301281 |
| pubmed | RA | 0.345369 | 0.692230 | 0.281588 | 1.000000 | 0.639898 | 0.299784 |
| citeseer | CN | 0.401002 | 0.686955 | 0.342857 | 1.000000 | 0.670465 | 0.349175 |
| citeseer | AA | 0.402467 | 0.688038 | 0.342857 | 1.000000 | 0.670606 | 0.365277 |
| citeseer | RA | 0.402467 | 0.691134 | 0.342857 | 1.000000 | 0.670595 | 0.363772 |

Complete model 20-epoch test MRR (TEST20): cora 0.815154, pubmed 0.941374, citeseer 0.912040.

## Boundaries

- Deterministic heuristics have no optimization seeds; no seed SD.
- CE is computed on raw heuristic scores and is not a calibrated probability.
- Test set is reused; this is not a fresh blind holdout.
- No test labels are used to compute the heuristic scores.
- No tuning, threshold selection, or result-based selection.
