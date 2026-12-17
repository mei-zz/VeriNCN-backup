# RA-RESP evidence report (2026-10-22)

Status: validation-only, no test opened.  Legacy host = the archived
NCNC + R-HSPE + DSR host with the exact 40-runner training loop.  Controlled
host = the self-contained NCN-style GCN + pair decoder in
`resp_hn_harness.py`.  Hard pool = label-blind CN/degree-matched negatives.

## 1. What was changed

The only change is the training objective of the existing RESP_SET branch:

```
L = -log sigmoid(s_pos) - log sigmoid(-s_neg)
    + lambda * -log sigmoid(s_pos - s_neg)
```

No new parameters, layers, data, or splits.  `lambda=0.5` (r05) and
`lambda=1.0` (r10) are reported separately.

## 2. Legacy host, CiteSeer, 100 epochs

Five seeds for b0/r05; three seeds for r10.

| arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RESP_SET BCE (b0, n=5) | 0.9109 | 0.8375 | 0.9826 | 0.1755 |
| RESP_SET + rank0.5 (n=5) | **0.9133** | 0.8407 | 0.9822 | 0.1778 |
| RESP_SET + rank1.0 (n=3) | 0.9155 | **0.8428** | **0.9838** | 0.2445 |

Paired r05-b0 (5 seeds): MRR +0.00247 (4/5 wins; per-seed +0.0065, +0.0025,
+0.0050, +0.0034, -0.0051); AP +0.00326 (2/5); AUC -0.00042 (2/5); CE +0.00224
(2/5 better).  r10-b0 (3 seeds): MRR +0.00197 (2/3); AP +0.01092 (2/3); AUC
+0.00102 (3/3); CE +0.03875 (3/3 worse).

Interpretation: r05 gives a small, fragile MRR gain; r10 gives a small AP/AUC
gain at a clear CE cost.  Neither is a uniform improvement.

## 3. Controlled host, 3 seeds, 100 epochs

Random canonical validation:

| dataset | arm | MRR | AP | AUC | CE |
|---|---|---|---:|---:|---:|---:|
| CiteSeer | M0 | 0.7994 | 0.7156 | 0.9463 | 0.1741 |
| CiteSeer | RESP_SET | 0.8106 | 0.7169 | 0.9415 | 0.1652 |
| CiteSeer | r05 | **0.8273** | **0.7336** | **0.9518** | 0.1637 |
| CiteSeer | r10 | 0.8145 | 0.7241 | 0.9485 | **0.1433** |
| Cora | M0 | 0.7811 | 0.7008 | 0.9343 | 0.1333 |
| Cora | RESP_SET | 0.7933 | 0.7143 | 0.9365 | 0.1280 |
| Cora | r05 | 0.7896 | 0.7040 | 0.9324 | 0.1290 |
| Cora | r10 | **0.7975** | **0.7174** | **0.9387** | **0.1235** |

Structure-matched hard pool:

| dataset | arm | MRR | AP | AUC | CE |
|---|---|---|---:|---:|---:|---:|
| CiteSeer | M0 | 0.5820 | 0.1160 | 0.7437 | 1.5843 |
| CiteSeer | RESP_SET | 0.5830 | 0.1202 | 0.7513 | 1.4616 |
| CiteSeer | r05 | 0.5926 | 0.1167 | 0.7510 | 1.4219 |
| CiteSeer | r10 | **0.6125** | **0.1229** | **0.7569** | **1.3678** |
| Cora | M0 | 0.5382 | 0.1118 | 0.7340 | 1.5428 |
| Cora | RESP_SET | 0.5359 | 0.1087 | 0.7414 | 1.4815 |
| Cora | r05 | 0.5386 | 0.1081 | 0.7335 | 1.2665 |
| Cora | r10 | **0.5443** | 0.1104 | **0.7427** | 1.3115 |

The clean CiteSeer r05 gain (+0.0167 over RESP_SET) does not replicate on Cora
(-0.0037).  r10 is the more consistent controlled-host variant (CiteSeer random
+0.0039, hard +0.0296; Cora random +0.0042, hard +0.0084), but the effects are
small and AP/CE are mixed.

## 3b. Legacy host, Cora, 100 epochs (3 seeds)

| arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RESP_SET BCE (b0) | **0.8769** | 0.8031 | 0.9702 | 0.1961 |
| r05 | 0.8739 | 0.8064 | 0.9700 | 0.2132 |
| r10 | 0.8779 | **0.8099** | 0.9704 | 0.2087 |

r05-b0 Cora: MRR -0.0031 (1/3 wins), AP +0.0033 (2/3), AUC -0.0003, CE
+0.0170 (3/3 worse).  r10-b0 Cora: MRR +0.0009 (1/3), AP +0.0068 (3/3),
AUC +0.0002, CE +0.0126 (3/3 worse).

**Cross-dataset result:** the r05 MRR gain does not replicate on legacy Cora
(it is negative).  r10 gives a small, consistent AP gain on both CiteSeer and
Cora (2/3 and 3/3), but MRR is neutral and CE is consistently worse.  This is an
AP-oriented calibration trade-off, not a robust MRR method.

## 4. Verdict

RA-RESP is a **dataset-dependent ranking/calibration trade-off**, not a robust
new method:

- r05 MRR: CiteSeer +0.0025 (4/5), Cora **-0.0031 (1/3)**.  The MRR gain does
  not replicate.
- r10: AP +0.0109 on CiteSeer (2/3) and +0.0068 on Cora (3/3); AUC roughly
  neutral; MRR ~0; CE worse on both.  This is an AP-oriented variant, not an
  MRR method.
- Not supported: a universal MRR gain across CiteSeer/Cora; a calibration
  improvement; cross-network generalization; test performance.
- The robust, transferable finding is the **saturation-aware evaluation**:
  random negatives are trivial (positive CN 0.55 vs random-negative CN 0.0035),
  and structure-matched hard negatives change conclusions.  The second robust
  finding is **host/dataset dependence**: the same ranking objective helps a
  weak CiteSeer host but not Cora/legacy.  These should be the paper's
  evaluation/analysis contribution, not a universal method claim.

Recommendation: stop trying to promote RA-RESP as the main method.  Keep it as
a documented scoped variant, and organize the paper around the saturation-aware
factorial audit (Q3 solid; Q2 conditional on more datasets/test).

## 5. Next

PubMed controlled-host grid is running.  Do not open test.  If PubMed does not
show a consistent r10/r05 gain, retain RA-RESP only as a scoped variant and
organize the paper around the saturation-aware evaluation + 2x2 attribution.
