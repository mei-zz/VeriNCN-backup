# PubMed replication — verdict (2026-10-22)

Pre-registered in `L3_ANCHOR_PUBMED_20261022/PROTOCOL_PUBMED.md` before the run. 12 fits, 4 arms × 3
seeds × 100 epochs, epoch 100 fixed, 2,216 validation queries. Test never opened.

## Overall means

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| M0 | 0.951478 | 0.902864 | 0.992619 | 0.096235 |
| ANCHOR_ONLY (33p head) | **0.952806** | 0.906277 | 0.992960 | 0.099374 |
| RESP_SET | 0.952146 | 0.907090 | **0.993213** | 0.097172 |
| ANCHOR_SET (composite) | 0.952823 | **0.907753** | 0.993127 | **0.091419** |

Every overall difference is ≤0.0014 MRR. ANCHOR_SET − M0 = +0.001345, per-seed
[+0.004685, −0.000504, −0.000145] → **1/3 positive**.

## Pre-registered test of the composite — FAILED

- H1: ANCHOR_SET − M0 MRR > 0 for `deg<4` in ≥2/3 seeds. PubMed: +0.002305, per-seed
  [+0.00729, −0.00024, −0.00014] → one clear win, one tie, one loss. Not met.
- H2: `deg>=4` not positive. PubMed: +0.000125 → not met.
- H3 (gated composite): +0.001290 MRR, per-seed [+0.00408, −0.00013, −0.00008] → 1/3. Not met.

**The CiteSeer composite effect did not replicate. The composite is a null result.**

## What did replicate: the 33p head's low-degree effect (post-hoc, exploratory)

| Dataset | Arm | Bucket | n | Δ MRR vs M0 | Per-seed |
|---|---|---|---:|---:|---|
| PubMed | ANCHOR_ONLY | deg<4 | 1240 | **+0.003686** | +0.00071, +0.00337, +0.00698 (3/3) |
| PubMed | ANCHOR_ONLY | deg>=4 | 976 | −0.001667 | +0.00393, −0.00538, −0.00355 (1/3) |
| CiteSeer | ANCHOR_ONLY | deg<4 | 186 | +0.005977 | +0.00655, −0.00749, +0.01887 (2/3) |
| CiteSeer | ANCHOR_ONLY | deg>=4 | 41 | +0.002033 | −0.00813, +0.01423, 0.00000 (1/3) |

Degree-gated head (use the head when `deg<4`, M0 otherwise; post-hoc, zero new parameters):

| Dataset | Gated MRR | Δ vs M0 | Per-seed |
|---|---:|---:|---|
| PubMed | 0.953540 | **+0.002062** | +0.00040, +0.00188, +0.00391 (3/3) |
| CiteSeer | 0.914180 | **+0.004897** | +0.00537, −0.00614, +0.01546 (2/3) |

The gated AUC is also positive on PubMed (3/3, +0.00046). This is the only cross-dataset consistent
signal in the entire program: the matched-contrast head helps where the host is information-poor and
is neutral-to-harmful where it is not. It is exploratory (the threshold and gate come from CiteSeer),
but it replicates on a 10×-larger query set.

## Paper-level conclusions

1. **Method**: the 33p matched-contrast head remains the only component with 10-seed test evidence; its
   mechanism is now supported on two datasets (low-degree concentration, high-degree neutrality).
2. **Composite/RESP_SET**: null on both datasets. Report as bounded ablations; do not claim.
3. **Deployment rule**: degree-conditioned application of the head (+0.002 PubMed / +0.005 CiteSeer)
   is a candidate contribution, clearly labelled post-hoc, pending a pre-registered confirmation.
4. **Methodology**: at 227 queries the 80%-power MDE is 0.026 MRR; the CiteSeer/Cora splits cannot
   resolve head-level effects. This explains the 43-batch selection-on-noise pattern and is a
   publishable evaluation contribution.
5. **Next**: finish the collab gate (RESP_SET vs M0/RAW). It is the only remaining powered,
   pre-registered test in the project.


## Per-epoch curve (the mechanism result)

PubMed MRR at each saved checkpoint (means over 3 seeds; `epoch_curve.py`):

| Epoch | M0 | ANCHOR_ONLY | RESP_SET | ANCHOR_SET | ANCHOR_ONLY − M0 |
|---:|---:|---:|---:|---:|---:|
| 5 | 0.904034 | 0.915326 | 0.908833 | 0.917207 | **+0.011293** |
| 10 | 0.933157 | 0.938742 | 0.937724 | 0.939965 | +0.005585 |
| 20 | 0.946213 | 0.947292 | 0.950378 | 0.950658 | +0.001078 |
| 30 | 0.950130 | 0.949993 | 0.953895 | 0.952523 | −0.000137 |
| 40 | 0.950333 | 0.950047 | 0.952636 | 0.950951 | −0.000286 |
| 50 | 0.952460 | 0.951906 | 0.954741 | 0.952233 | −0.000554 |
| 60 | 0.949845 | 0.949819 | 0.952358 | 0.952181 | −0.000026 |
| 70 | 0.952007 | 0.951271 | 0.953772 | 0.952346 | −0.000736 |
| 80 | 0.950283 | 0.951534 | 0.952932 | 0.950394 | +0.001251 |
| 90 | 0.950077 | 0.951727 | 0.951659 | 0.952240 | +0.001650 |
| 100 | 0.951478 | 0.952806 | 0.952146 | 0.952823 | +0.001328 |

The head's advantage is **largest at the earliest checkpoint (+0.0113 at epoch 5), decays monotonically to
zero by epoch 30, then oscillates around +0.001**. This is direct evidence for the "early-training prior"
mechanism proposed in the audit, and it matches the historical budget pattern (5-epoch test gains are
larger than 20-epoch gains). A single terminal-epoch comparison hides the effect; report the curve.

Consequence: the 43-batch practice of comparing at one fixed budget produced sign flips that were
interpreted as method differences. Both the MDE analysis and this curve point to the same correction.
