# RA-RESP working note (2026-10-22)

## Status

Candidate next innovation: **Ranking-Aware RESP_SET (RA-RESP)**.  This is a
training-objective change on top of the existing RESP_SET branch, not a new
head.  The archived RESP_SET snapshot and all test boundaries remain unchanged.

## Problem with the current training

The legacy host is trained with two independent logistic losses:

```
L_pos = -log sigmoid(s_pos)
L_neg = -log sigmoid(-s_neg)
```

The RESP_SET branch therefore improves the *level* of the scores (CE, AUC) but
not reliably the *relative order* of the positive against its negatives.  The
audit found: RESP_SET vs M0 MRR +0.0065 (3/3), but vs the matched RAW_SET only
+0.0005 (1/3), with tail MRR negative.  The response branch is being optimized
as a calibrator, while the paper's primary metric is ranking.

## Method

Keep the host, the 1,169-parameter RESP_SET head, the candidate-masked event
features, the optimizer and the 100-epoch schedule.  Add one pairwise term:

```
L_rank = -log sigmoid(s_pos - s_neg)
L = L_pos + L_neg + lambda * L_rank
```

`lambda=0.5` is the balanced setting (canonical random validation), `lambda=1.0`
is the hard-negative-oriented setting.  The term uses the same negative that is
already sampled for `L_neg`; no new data or model parameters are introduced.

Why it should work: the pairwise term is invariant to a global score shift and
directly penalizes a positive ranked below its sampled negative.  It converts
response evidence into order rather than calibration.  The control `M0 + rank`
tests whether the ranking loss alone is sufficient; the interaction with the
RESP_SET head is the claimed mechanism.

## Evidence so far

### Controlled NCN-style harness (CiteSeer, 3 seeds, 100 epochs, validation)

| arm | random MRR | random AP | random AUC | random CE | hard MRR | hard AUC | hard CE |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 0.7994 | 0.7156 | 0.9463 | 0.1741 | 0.5820 | 0.7437 | 1.5843 |
| M0 + rank 0.5 | 0.8076 | 0.7119 | 0.9490 | 0.1628 | 0.5789 | 0.7427 | 1.5696 |
| RESP_SET | 0.8106 | 0.7169 | 0.9415 | 0.1652 | 0.5830 | 0.7513 | 1.4616 |
| **RESP_SET + rank 0.5** | **0.8273** | **0.7336** | **0.9518** | 0.1637 | **0.5926** | 0.7510 | 1.4219 |
| **RESP_SET + rank 1.0** | 0.8145 | 0.7241 | 0.9485 | **0.1433** | **0.6125** | **0.7569** | **1.3678** |

Paired deltas (3 seeds): RESP_SET+rank0.5 vs M0 random MRR +0.0279 (3/3),
hard MRR +0.0107 (2/3), hard AUC +0.0073 (3/3), hard CE -0.1624 (3/3).
RESP_SET+rank1.0 vs RESP_SET BCE hard MRR +0.0296 (3/3).  M0+rank0.5 does not
improve hard MRR (mean -0.0031, 1/3).  The hard pool is a label-blind
CN/degree-matched pool (positive CN mean 0.55 vs random-negative CN 0.0035).

### Legacy paper host (CiteSeer seed0, exact training loop + loss patch)

5 epochs:

| arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RESP_SET (b0) | 0.8341 | 0.7402 | 0.9577 | 0.2400 |
| RESP_SET + rank0.5 | **0.8942** | **0.7914** | **0.9797** | **0.2065** |

100 epochs (same environment):

| arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RESP_SET (b0) | 0.9096 | 0.8314 | 0.9828 | 0.1618 |
| RESP_SET + rank0.5 | 0.9161 | 0.8263 | 0.9806 | 0.2200 |
| **RESP_SET + rank1.0** | **0.9191** | **0.8460** | 0.9828 | 0.2385 |

The rank1.0 operating point improves both primary ranking metrics: MRR +0.0095
and AP +0.0146, with AUC unchanged, at the cost of CE +0.0767.  This is a
ranking/calibration trade-off, not a uniform win.  The 5-epoch ranking advantage
largely fades; the final gain comes from the stronger rank weight.  Three-seed
runs are in flight.  The calibration-oriented BCE RESP_SET remains the main
method; RA-RESP is a ranking-oriented variant, not a replacement claim.  Report
MRR/AP/AUC and CE separately; do not claim calibration improvement.

All numbers are validation-only; no test array is read.

## Controls and boundaries

- `M0 + rank`: isolates the ranking objective from the response head.
- `RESP_SET + rank0` vs `rank0.5` vs `rank1.0`: dose/response on the same host.
- Random canonical validation and structure-matched hard validation are reported
  separately; do not mix them.
- Do not claim cross-network generalization, test performance, SOTA, or causal
  neighbor effects.  The paper's old 5/20 test numbers still belong to the old
  33-parameter L3, not to RESP_SET or RA-RESP.
- Next: 3 seeds on CiteSeer, then PubMed and Cora; 5-10 seeds for the final
  CiteSeer table.  Test remains sealed until explicit authorization.
