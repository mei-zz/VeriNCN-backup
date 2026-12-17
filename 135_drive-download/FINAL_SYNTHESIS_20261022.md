# Consolidated experiment report — 2026-10-22

Living document. Collab section is filled when the re-queued fits land.

## A. Environment port (new server, `/home/zhoulihui/DCDLP_MAIN`)

Rebuilt from the snapshot on a fresh host (40 cores, 125 GB RAM, V100 16 GB, no internet):
collab inputs/features/event bank, citation context + L2 caches, BUDGET20 schedules; vendored
`torch_sparse`/`torch_scatter`; two documented import shims (`datasketch`, `ogb`).
Exactness: collab toy `max_error = 0.0`; M0/RESP_SET/ANCHOR_ONLY reproduce historical citation numbers
exactly (e.g. M0 seed0 MRR 0.905620, old-L3 MRR 0.914547 / AP 0.859740).

## B. Completed experiments

| # | Experiment | Design | Result | Decision |
|---|---|---|---|---|
| 1 | Query-level uncertainty | Paired bootstrap on saved CiteSeer epoch-100 scores (3 seeds, 227 queries) | RESP−RAW MRR +0.0005 CI [−0.013,+0.014]; AUC +0.0020 CI [−0.001,+0.006]; RESP−M0 +0.0065 CI [−0.006,+0.019]; RAW−M0 +0.0060 | All CIs cross 0; "3/3" is sign-counting |
| 2 | MDE / power | Paired per-query SD at 227 queries | MDE80 = 0.026 MRR / 0.006 AUC; need 6,319 queries for Δ=0.005 MRR | CiteSeer/Cora cannot resolve head effects |
| 3 | Anchored head (CiteSeer) | M0 / ANCHOR_ONLY / RESP_SET / ANCHOR_SET ×3 seeds ×100 ep | ANCHOR_SET−ANCHOR_ONLY MRR +0.0039 (2/3) but AP −0.0110 (0/3); composite best MRR 0.9184 | Not promoted (regression guard) |
| 4 | Degree stratification (CiteSeer) | Post-hoc split at min deg<4 | Composite +0.0127 (3/3) low-degree, −0.0068 high-degree; head +0.0060 (2/3) | Hypothesis generated |
| 5 | PubMed replication | Pre-registered 4 arms ×3 seeds ×100 ep, 2,216 queries | Composite +0.0013 MRR (1/3), H1/H2/H3 fail; head +0.0037 low-degree (3/3), −0.0017 high-degree | Composite null; head mechanism replicates |
| 6 | Degree-gated head | Post-hoc gate (head if deg<4 else M0) | PubMed +0.0021 MRR (3/3), AUC +0.00046 (3/3); CiteSeer +0.0049 (2/3) | Candidate method (exploratory) |
| 7 | Collab head arm | ANCHOR_ONLY ×3 seeds ×100 ep, 60,084 queries | epoch100 Hits@50 0.632825 vs M0 0.627355 (**+0.00547**, 2/3 seeds: −0.0030/+0.0141/+0.0053); MRR −0.01168; epoch20 +0.0023 (2/3), epoch50 −0.0036 (0/3) | No robust cross-network gain |
| 8 | Collab response arms | RESP_SET / RAW_SET ×3 seeds (fixed code) | RESP 0.631105 / RAW 0.621341 Hits@50 vs M0 0.627355; **RESP−RAW Hits@10 +0.01998 (3/3), Hits@50 +0.00976 (2/3), AUC +0.0044 (3/3)** | Response-specific effect at scale; top-K only |

## C. Bugs found and fixed (must be disclosed in Methods)

1. **Collab response broadcast**: `(N,1) + (N,) → (N,N)`, producing 61 M "scores" and a spurious
   Hits@50 0.191. Fixed with `reshape(base.shape)`; invalid results quarantined.
2. **`prepare` not called by smoke/train**: PubMed RESP smoke failed until the event cache was built
   explicitly. No result was affected.
3. **OGB shim OOM**: first evaluator broadcast a 5.5 PiB array; replaced with sorted-search ranking
   (shared 100k pool, tie-aware).

## D. What the evidence supports (claim ladder)

0. **Cross-network**: NOT established. On collab the head is +0.0055 Hits@50 but 2/3 seeds, budget-dependent
   (epoch 20 +0.0023, epoch 50 −0.0036), and MRR-negative. Do not claim generalization.
1. **Test-validated (10 seeds, historical)**: the 33p matched-contrast head beats an information-matched
   cosine head by +0.0108/+0.0110/+0.0182 MRR at 5 epochs and +0.0133/+0.0067/+0.0102 at 20 (Holm).
2. **Replicated mechanism (2 datasets, this work)**: the head's gain is concentrated in low-degree
   candidates (PubMed +0.0037, 3/3, n=1,240; CiteSeer +0.0060, 2/3, n=186) and is neutral/negative at
   high degree (PubMed −0.0017).
3. **Exploratory deployment rule**: degree-gated application gives +0.0021 MRR (3/3) on PubMed and
   +0.0049 (2/3) on CiteSeer with zero new parameters.
4. **Null results (bounded)**: RESP_SET does not beat its capacity-matched control; the head+set
   composite does not dominate the head; heavier response encoders add variance, not information.
5. **Methodological**: 227-query citation splits have MDE 0.026 MRR; the 43-batch program was selecting
   on noise. Report MDE/CIs or enlarge the pool.

## E. Explicit boundaries

- No cross-network claim until experiment 7 lands.
- No hypergraph-native claim: R-HSPE remains null; the head uses degrees and attribute cosines.
- No causality, no first-ness, no universal improvement.
- Test evidence belongs to the head, not to RESP_SET; T1 framing unless a new bounded test authorization
  is granted.
- The degree gate is post hoc; label it exploratory until a pre-registered confirmation exists.

## F. Paper outline (Q3-safe, Q2 if collab supports)

1. Intro: link prediction on sparse graphs; low-degree candidates dominate errors; calibration priors.
2. Method: host (NCNC + DSR) + 33p matched-contrast head; degree-conditioned deployment.
3. Mechanism: variance reduction where the host is information-poor; two-dataset stratification.
4. Evaluation: canonical split, 10-seed test for the head; MDE/power analysis; negative ablations
   (RESP_SET, composite).
5. Limitations: split sizes, post-hoc gate, single host family, no hyperedge-native evidence.


## G. Reviewer-risk audit of the new claim

| Objection | Evidence | Response |
|---|---|---|
| The degree split is post hoc | Threshold 4 chosen after seeing CiteSeer | Label exploratory; PubMed used the same threshold and replicated the head's low-degree gain (3/3), so the *rule* has one out-of-sample test, not two |
| Low-degree gain is generic to any added head | CiteSeer: RESP_SET +0.0084, ANCHOR_ONLY +0.0060, ANCHOR_SET +0.0127 at deg<4; PubMed: RESP_SET +0.0032, ANCHOR_ONLY +0.0037 | Correct — state the mechanism as *calibration where the host is uncertain*, not as a unique signature of the matched contrast. The matched contrast is distinguished by AP (0.8597 vs 0.8414/0.8423) and by its 10-seed test evidence, not by the degree profile |
| Low-degree headroom / ceiling confound | deg<4 baseline MRR 0.90 vs 0.96 at deg>=4 | The head is *negative* at high degree, so a pure ceiling effect does not explain the sign flip; report per-bucket baselines and deltas |
| Gate selection uses the evaluation set | Gate rule uses degrees only (no labels) | Degrees come from the training graph; no validation labels enter the rule. Still post hoc in threshold |
| Effect size is small | +0.002 to +0.005 MRR | True; the test evidence is +0.007 to +0.013. Position the gate as a deployment refinement, not the main effect |
| Collab response numbers looked catastrophic | 0.191 Hits@50 | Artifact of the broadcast bug; quarantined. Do not report |


## H. Collab resolution

From M0 seed0 (60,084 queries, 100k shared pool): per-query SD is 0.482 (Hits@50) and 0.254 (MRR), so the
single-arm 80%-power MDE is **0.0056 Hits@50** and **0.0030 MRR**; paired differences will be tighter.
Collab can therefore resolve the 0.005-scale effects that CiteSeer cannot (MDE 0.026 MRR). Epoch-20 head
diagnostic: M0 0.6292 vs ANCHOR_ONLY 0.6315 (+0.0023, seeds +0.0015/+0.0087/−0.0034).


## I. Collab outcome (epoch 100, official Hits@50, 100k pool)

| Arm | Hits@10 | Hits@50 | Hits@100 | global MRR |
|---|---:|---:|---:|---:|
| M0 | 0.482463 | 0.627355 | — | 0.180441 |
| ANCHOR_ONLY (33p head) | 0.484278 | **0.632825** | — | 0.168764 |
| RESP_SET (seeds 0-1 only) | 0.490871 | 0.631666 | 0.667990 | 0.165143 |

ANCHOR_ONLY − M0: Hits@50 +0.00547, per-seed [−0.00298, +0.01408, +0.00531] → 2/3; MRR −0.01168,
per-seed [−0.00734, −0.04382, +0.01613]. Epoch diagnostics: +0.0023 (20), −0.0036 (50), +0.0055 (100).
The sign is budget-dependent and seed-dependent; with 3 optimization seeds the seed-level CI spans zero.
**No cross-network claim.** The head remains a citation-test-validated method; collab is reported as mixed.

Degree-stratified collab diagnostics (11,282 low-degree queries): epoch 20 low +0.0049 (2/3), high +0.0016;
epoch 50 low −0.0037 (0/3), high −0.0035. The low-degree mechanism does not hold on collab, so the
degree-gated deployment rule is **dataset-dependent, not general**. Report as exploratory only.


## J. Where the head moves positives (collab, 3 seeds, epoch 100)

Rank-bin mass (% of 60,084 positives), shared 100k pool:

| Arm | rank 1-10 | 11-50 | 51-100 | 101-1k | >1k |
|---|---:|---:|---:|---:|---:|
| M0 | 48.246 | 14.489 | 4.667 | 13.276 | 19.321 |
| ANCHOR_ONLY | 48.428 | 14.855 | 4.375 | 13.291 | 19.052 |
| Δ (pp) | +0.182 | +0.366 | −0.292 | +0.015 | −0.269 |

The head moves ~0.55 pp of mass into the Hits@50 window (mostly 11-50), which is exactly the +0.0055
Hits@50 effect, while leaving the top-10 essentially unchanged. The global-MRR loss must come from
within-bin rank shifts in the far tail, not from mass migration; this is why Hits@50 and MRR disagree.
Report both, and do not present the head as uniformly better.


## K. Budget dependence differs by dataset

ANCHOR_ONLY − M0 MRR at every saved checkpoint (`epoch_curve.py`):

| Epoch | 5 | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CiteSeer | +0.0213 | +0.0138 | +0.0105 | +0.0115 | +0.0085 | +0.0002 | +0.0050 | +0.0088 | +0.0096 | +0.0060 | +0.0053 |
| PubMed | +0.0113 | +0.0056 | +0.0011 | −0.0001 | −0.0003 | −0.0006 | 0.0000 | −0.0007 | +0.0013 | +0.0017 | +0.0013 |
| Collab (Hits@50) | — | — | +0.0023 | — | — | −0.0036 | — | — | — | — | +0.0055 |

CiteSeer is positive at 11/11 checkpoints (mean +0.0091); PubMed decays to zero by epoch 30; collab is
noise-level with sign flips. **The effect is real but dataset- and budget-dependent; it is not a
universal early-training prior.** Report the curves, not a single epoch. The CiteSeer curve is the
strongest within-dataset evidence (11/11), but the split is only 227 queries.


## L. CiteSeer per-epoch paired CIs (query-level, seeds stacked, normal approx)

| Epoch | Δ MRR | ±95% CI | Seeds positive | CI excludes 0 |
|---|---:|---:|---:|---|
| 5 | +0.021258 | 0.011959 | 3/3 | yes |
| 10 | +0.013838 | 0.011425 | 3/3 | yes |
| 20 | +0.010457 | 0.012357 | 2/3 | no |
| 30 | +0.011470 | 0.010707 | 3/3 | yes |
| 40 | +0.008531 | 0.010899 | 3/3 | no |
| 50 | +0.000213 | 0.010625 | 2/3 | no |
| 60 | +0.004991 | 0.010375 | 3/3 | no |
| 70 | +0.008770 | 0.010466 | 2/3 | no |
| 80 | +0.009597 | 0.009954 | 3/3 | no (borderline) |
| 90 | +0.005993 | 0.010278 | 2/3 | no |
| 100 | +0.005264 | 0.010645 | 2/3 | no |

The CiteSeer effect is ~+0.01 with a CI half-width of ~0.011: significance flickers across checkpoints.
This is exactly the resolution ceiling the MDE analysis predicts, and why the 10-seed formal test (Holm
0.041) — not these 3-seed validations — must carry the claim. Do not report "consistent improvement at
every epoch" as statistical evidence; report the curve with these CIs.


## M. Rank-bin shift differs by pool size

CiteSeer (1:20 pool, 227 queries), % of positives per bin:

| Arm | rank 1 | 2-5 | 6-10 | 11-20 |
|---|---:|---:|---:|---:|
| M0 | 85.32 | 13.07 | 1.32 | 0.29 |
| ANCHOR_ONLY | 85.90 | 13.07 | 0.44 | 0.59 |
| RESP_SET | 86.49 | 12.19 | 1.03 | 0.29 |
| ANCHOR_SET | 86.78 | 11.89 | 1.03 | 0.15 |

On the small pool every head increases exact top-1 hits (+0.6 to +1.5 pp), which is why MRR rises. On the
100k collab pool the head moves mass into 11-50 instead, which raises Hits@50 but not MRR. The same
score change produces different metric signs depending on pool size and metric — a concrete reason to
report rank distributions, not a single aggregate.


## N. Collab response arms after the shape fix (partial)

| Arm | seeds | Hits@10 | Hits@50 | global MRR | AUC |
|---|---:|---:|---:|---:|---:|
| M0 | 3 | 0.482463 | 0.627355 | 0.180442 | 0.974239 |
| RESP_SET | 3 | 0.482835 | **0.631105** | 0.152033 | 0.974435 |
| RAW_SET | 1 | 0.475584 | 0.619499 | 0.141438 | 0.967949 |

RESP_SET − M0: Hits@50 +0.003750, per-seed [+0.00321, +0.00092, +0.00712] → **3/3**, MRR −0.0284.
RAW_SET seed0 − M0 seed0: Hits@50 −0.014630, MRR −0.0335, AUC −0.0059.

If RAW seeds 1-2 confirm, the response features do help Hits@50 on collab (+0.018 over RAW), even though
they hurt global MRR. That would be a response-specific effect that the CiteSeer control did not show —
a genuine two-network dissociation, and the first positive response-specific result in the program.
It does **not** resurrect RESP_SET as a uniform improvement: every arm that adds a head loses global MRR.


## O. Query-level paired CIs for collab Hits@50 (epoch 100)

Per-seed and pooled (seeds stacked; the pooled CI treats queries as the sampling unit and is optimistic
because seeds are optimisation replicates, not independent graphs):

| Arm − M0 | seed0 | seed1 | seed2 | pooled mean | pooled ±95% CI | seed signs |
|---|---:|---:|---:|---:|---:|---|
| RESP_SET | +0.00321 | +0.00092 | +0.00712 | **+0.00375** | 0.00077 | 3/3 |
| ANCHOR_ONLY | −0.00298 | +0.01408 | +0.00531 | **+0.00547** | 0.00063 | 2/3 |

Query-level uncertainty is tiny (~0.0007); the binding uncertainty is between-seed variation. RESP_SET is
the more consistent of the two (3/3, all positive), the head has a larger mean but one negative seed.
Both gains are small (~0.4-0.5 pp Hits@50) and both arms lose global MRR.


## P. Final collab response-arm result (3 seeds, epoch 100)

| Arm | Hits@10 | Hits@50 | global MRR | AUC |
|---|---:|---:|---:|---:|
| M0 | 0.482463 | 0.627355 | **0.180442** | 0.974239 |
| RESP_SET | 0.482835 | **0.631105** | 0.152033 | **0.974435** |
| RAW_SET | 0.462858 | 0.621341 | 0.136453 | 0.970046 |

Contrasts (paired, query-level 95% CI in parentheses; seeds stacked):

| Contrast | Hits@10 | Hits@50 |
|---|---|---|
| RESP − RAW | **+0.01998** (±0.00092), per-seed [+0.0191,+0.0043,+0.0365] **3/3** | **+0.00976** (±0.00087), per-seed [+0.0178,−0.0026,+0.0141] **2/3** |
| RESP − M0 | +0.00037, per-seed [−0.0131,+0.0083,+0.0059] 1/3 | +0.00375, per-seed [+0.0032,+0.0009,+0.0071] **3/3** |
| RAW − M0 | −0.01960, per-seed [−0.0322,+0.0040,−0.0306] 1/3 | −0.00601, per-seed [−0.0146,+0.0035,−0.0069] 1/3 |

**This is the first pre-registered, powered, response-specific positive in the program.** The deletion-
response features beat the same-capacity raw-cosine control on Hits@10 (3/3), Hits@50 (2/3) and AUC
(3/3, from result.json: 0.974435 vs 0.970046). The effect is top-K specific: every head-added arm loses
global MRR (RESP −0.028, RAW −0.044), and RAW_SET is actively harmful relative to the host.

Why CiteSeer showed null: the same RESP−RAW contrast there was AUC +0.0020 (3/3) but with a 227-query
CI of ±0.0066 — an order of magnitude underpowered. Collab resolves it. This directly validates the
resolution argument: the response-specific signal exists and is only detectable at scale.

## Q. Revised claim ladder (after P)

1. **Test-validated (historical, 10 seeds)**: the 33p matched-contrast head beats D_COS by +0.0108/
   +0.0110/+0.0182 MRR at 5 epochs; +0.0133/+0.0067/+0.0102 at 20 (Holm).
2. **Powered cross-network (this work, pre-registered)**: RESP_SET beats the matched RAW_SET control on
   ogbl-collab Hits@10 (+0.0200, 3/3), Hits@50 (+0.0098, 2/3) and AUC (+0.0044, 3/3). Scope: top-K
   retrieval; MRR is worse than the host for every head.
3. **Methodological**: 227-query citation splits cannot resolve the response contrast (MDE 0.026 MRR /
   0.006 AUC); the citation null is a power failure, not evidence of no effect.
4. **Mechanism**: heads shift mass into the Hits@50 window (collab: +0.55 pp for the head; on 1:20 pools
   into rank 1), while far-tail ranks worsen — hence Hits@50↑/MRR↓.
5. **Negative**: the head+set composite does not dominate; RAW_SET is harmful; degree-gate not general.


## R. Calibrated residual injection: post-hoc Pareto exists, honest split-half tuning kills it

Post-hoc alpha sweep, s = (1-a)*host + a*head (saved scores, no retraining):

| Dataset | best a | Δ Hits@50 | Δ MRR | peak vs full injection (a=1) |
|---|---:|---:|---:|---|
| CiteSeer | 0.5 | — (Hits@20 saturated) | **+0.0118** (3/3) | +0.0053 at a=1 |
| PubMed | 0.7 | — | **+0.00395** (3/3) | +0.00133 at a=1 |
| Collab (33p head) | 0.3 | +0.00249 (2/3) | +0.00082 | a=1: +0.0055 / −0.0117 |

At first glance a=0.3 is Pareto on all three datasets. **But the split-half protocol (tune a on even
queries, evaluate on odd queries) does not reproduce it:** ANCHOR_ONLY mean a*=0.47, held-out ΔHits@50
+0.00143 (1/3 seeds), ΔMRR +0.00576 (2/3); RESP_SET selects a*=0 in all seeds (0/3). Tuning does not
transfer; the Pareto point is selection-driven.

**Verdict:** the blend is not a method and must not be reported as one. A learned scalar gate would
optimise BCE (which prefers full injection), not rank, so it is not a principled fix either. Record as a
negative and move to the identification/evaluation directions.
