**Table 7. Dynamic structural routing and matched validation controls**

| Dataset | Phase | A6 MRR mean ± SD | Δ vs A4 fixed mixture | Δ vs A7 repeated GRAPH | Δ vs A5 global mixture | Δ vs A9 shuffle |
|---|---|---:|---:|---:|---:|---:|
| Cora | Phase A, seeds 0-2 | 0.688932 ± 0.014257 | +0.000321 ± 0.002070; 2/3 | -0.001379 ± 0.003796; 1/3 | +0.000062 ± 0.002026; 1/3 | +0.000000 ± 0.000000; 0/3 |
| Pubmed | Phase A, seeds 0-2 | 0.889506 ± 0.013766 | +0.002551 ± 0.003324; 2/3 | +0.001726 ± 0.002709; 2/3 | +0.003630 ± 0.002296; 3/3 | +0.000949 ± 0.000967; 3/3 |
| Cora | Phase B, new seeds 3-7 | 0.685310 ± 0.019786 | +0.000463 ± 0.002371; 2/5 | +0.001905 ± 0.004068; 3/5 | +0.000461 ± 0.002278; 2/5 | +0.000005 ± 0.001345; 3/5 |
| Pubmed | Phase B, new seeds 3-7 | 0.866148 ± 0.033138 | +0.004410 ± 0.004541; 4/5 | -0.001378 ± 0.003107; 2/5 | +0.004413 ± 0.003497; 4/5 | +0.001186 ± 0.000802; 5/5 |

ΔMRR is paired A6 minus comparator. A4 is fixed equal-weight R/G/P; A5 learns candidate-independent global weights; A7 routes among three independently initialized GRAPH experts; A9 shuffles candidate context. A4/A5 declared parameter counts include disconnected pads. Means and sample SDs are seed-level; all rows are validation-only.
