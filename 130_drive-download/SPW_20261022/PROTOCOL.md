# SPW — structural-prior reweighting (pre-registered 2026-10-22)

## Measured motivation (train-only graph, verified on server)

CN strata of ogbl-collab positives (CN in the fixed training graph):

| Population | CN=0 | CN=1 | CN>=2 |
|---|---:|---:|---:|
| training occurrences (1,179,052) | 2.76% | 8.44% | 88.79% |
| training unique edges (967,632) | 2.98% | 9.32% | 87.71% |
| validation positives, all (60,084) | 35.11% | 12.53% | 52.36% |
| validation positives, seen (28,072) | 2.29% | 7.13% | 90.58% |
| validation positives, unseen (32,012) | 63.89% | 17.26% | 18.85% |
| official negatives (100,000) | 99.94% | 0.043% | 0.017% |

Seen positives are structurally indistinguishable from training edges; unseen positives are a
different population (64% CN=0). The training objective therefore sees a positive prior that is
almost the opposite of the new-link prior.

## Hypothesis

Reweighting the positive term by the unseen-positive / training-positive CN density ratio will raise
unseen-positive top-K retrieval without a seen-positive gain, and without changing the negative
distribution. This is a training-signal change only: no new parameters, no new features, no head.

## Arm

`SPW`: weighted BCE on positives, unchanged BCE on negatives.

`L = sum_i w_i * (-log sigmoid(s_i+)) / sum_i w_i  +  mean_j (-log sigmoid(-s_j-))`

Weights by training-graph CN stratum: `w = (26.820, 0.607, 0.234)` for CN=0/1/>=2, normalized to
mean 1 over training occurrences. **Leak-free derivation (train-only):** the target prior is the CN
distribution of 2017 training edges measured in the graph of edges with year <= 2016
(74.08/5.13/20.79% for CN=0/1/>=2) — a chronological holdout inside the training split, so no
validation information is used. The validation-unseen-derived weights (23.13, 2.04, 0.21) are within
16% on CN=0 and are retained only as a sensitivity note. Negative schedule, batch 8192, optimizer,
learning rates, initialization, 100 epochs and seeds 0-2 are identical to the frozen M0 runs.

## Power justification (pre-registered from saved scores)

Query-pooled 80% MDE for a paired unseen-H@50 delta on the official pool is 0.0017-0.0024 (n=32,012,
from saved M0/RESP_SET/RAW_SET/ANCHOR_ONLY per-query scores), so the +0.005 kill threshold is well
above the query-level noise floor. Seed-level MDE80 is 0.010-0.027 (3 seeds); the pre-registered rule
is therefore stated on the mean across seeds with a 2/3 sign requirement.

## Control (Stage 2 only)

`SPW_PERM`: the same weight multiset randomly permuted across training occurrences (NumPy
RandomState(20261022)), which preserves the weight histogram and removes the CN association. Run only
if SPW passes Stage 1; it isolates the structural association from the weight distribution itself.

## Baseline

Frozen `L3_RESP_SET_COLLAB100_20261021/results/M0/seed{0,1,2}` (official pool, same schedule and
initialization, epoch 100). No re-training of M0.

## Endpoints (fixed order, no switching)

1. Primary: unseen-positive Hits@50 on the official 100k pool, n=32,012.
2. Unseen CN=0 Hits@50 (n=20,453).
3. Overall Hits@50 (n=60,084).
4. Global-pool MRR; AUC; AP.
5. Seen-positive Hits@50 (guard; must not be the source of any gain).

## Stage 1 kill rule

Stop and report null if any of:
- mean(SPW - M0) unseen H@50 < +0.005;
- fewer than 2/3 seeds have a positive unseen-H@50 delta;
- mean MRR delta < -0.005;
- seen H@50 drops by more than 0.02.

## Stage 2 success rule

Run SPW_PERM only after Stage 1 passes. Claim a structural-prior effect only if
mean(SPW - SPW_PERM) unseen H@50 >= +0.005 with 2/3 seeds positive. Otherwise the gain is attributable
to the weight histogram, not to the CN association, and is reported as such.

## Fixed operational rules

Validation only; test never opened. Fixed epoch 100, all seeds reported, no per-epoch selection, no
metric switching, no seed dropping. Score files retained for stratified re-analysis.
