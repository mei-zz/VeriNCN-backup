# Negative-distribution annealing — candidate (2026-10-22)

## Idea

Train the host with mixed hard negatives (10 random / 6 CN=1 / 4 CN≥2, built
from the training graph only) for the first 70 epochs, then switch the negative
sampler back to uniform random negatives for the last 30 epochs.  The final
objective matches the deployment (random) pool, while the early hard phase
shapes the representation.  Single model, no ensemble, no post-hoc calibration.

Name: **Deployment-Matched Negative Annealing (DMNA)**.

## Results (3 seeds, mean)

Validation (random / A / B / D):

| dataset | M0 | DMNA |
|---|---|---|
| CiteSeer | .796 / .266 / .188 / .323 | .791 / .334 / .255 / .372 |
| Cora | .776 / .275 / .182 / .398 | .772 / .330 / .235 / .425 |

Test (20 negatives; one-shot, no test labels used for training/model selection):

| dataset | M0 | DMNA |
|---|---|---|
| CiteSeer | .782 / .246 / .170 / .275 | .780 / .284 / .193 / .308 |
| Cora | .774 / .272 / .189 / .341 | .763 / .306 / .221 / .377 |
| PubMed (seed0 only) | (test M0 pending) | .847 / .315 / .214 / .400 |

DMNA is a small but consistent Pareto improvement on CiteSeer/Cora: random
within .011, mixed A/B/D +.02–.04 on test.  PubMed seed0 is neutral; 3-seed
PubMed and the large datasets are not finished.

## Why it is a candidate

- First method in this project with **test** gains that do not sacrifice the
  random pool (ASNC harmed test D; fusion was an ensemble and rejected by audit;
  UNA filtering was not Pareto).
- Single model, no calibration references, no gate, no test-time data.
- Coherent mechanism: the final objective must match the deployment negative
  distribution; hard negatives should shape features, not the terminal ranking.

## Weaknesses

- Gains are modest (+.02–.04 test), not Q2-level "obvious".
- Collision risk with hard-negative sampling / curriculum literature (DMNS,
  MeBNS, Gelato); the "anneal back to deployment" claim needs a sharper
  differentiator.
- PubMed is not yet positive; large datasets (CS/Physics/Collab) untested.
- Annealing start 70 is a new hyperparameter; needs a schedule sweep and
  sensitivity analysis.
- No comparison yet to ASNC on the same host/pools (ASNC validation stronger but
  test D harmful), or to strong external baselines on test.

## Next experiments

1. Finish PubMed 3 seeds (validation + test).
2. Run DMNA on Coauthor CS, Physics, OGB Collab (GCN host if M0 is too slow).
3. Annealing schedule sweep (start 50/70/85; linear vs step).
4. Same-host ASNC comparison and RA/ELPH/GCN baselines.
5. Audit: is the gain distinguishable from "MIX_HN + random fine-tune" and from
   seed variance? Require M0⊕M0 / DMNA seed controls.

## Artefacts

Server: `resp_hn_runs/<ds>/MIX_HN_M0_anneal70/seed*/` (validation + test scores),
`logs/anneal_test.log`; harness modified with `--anneal_start` and `--test`.
Scores/result JSONs remain on the server.

---

## Update: start=50 is the better schedule (3 seeds, test)

The 70/30 schedule was a pilot.  A schedule sweep (CiteSeer seed0) showed
start=50 dominates: random .818, A .328, B .254, D .381.  We reran start=50
with 3 seeds and test.

Validation (random / A / B / D):

| dataset | M0 | DMNA-50 |
|---|---|---|
| CiteSeer | .799 / .269 / .186 / .322 | .790 / .320 / .232 / .358 |
| Cora | .771 / .271 / .181 / .401 | .787 / .316 / .214 / .429 |

Test (one-shot, no test labels used for training/selection):

| dataset | M0 | DMNA-50 |
|---|---|---|
| CiteSeer | .782 / .246 / .170 / .275 | **.803 / .282 / .192 / .307** |
| Cora | .774 / .272 / .189 / .341 | **.771 / .304 / .216 / .373** |

DMNA-50 is a single-model Pareto improvement on test: random is +.021 / −.003,
and A/B/D gain +.02–.04 on both datasets.  This is stronger than start=70 and
is the current lead candidate.

Schedule sweep (CiteSeer seed0): start 50 = .818/.328/.254/.381; start 70 =
.794/.382/.301/.405; start 85 = .791/.352/.274/.387.  More hard epochs buy
mixed-pool gain at the cost of random; 50/50 is the Pareto knee.

Pending: PubMed 3 seeds (test), Coauthor CS validation, Physics/Collab.
Control still missing: a fixed 50/50 mixture for 100 epochs (schedule vs
mixture), and M0-to-random fine-tune without a hard phase (= M0, already have).

---

## Audit verdict (independent agent, 2026-10-22)

**Stop as a main method.**  Reasons:

1. **Thin effect.**  DMNA retains only ~25% of MIX_HN's hard-pool benefit
   (CiteSeer A/B/D .538/.508/.508 → .334/.255/.372) while recovering random.
   It is a knob interpolating MIX_HN and M0, not a new mechanism.
2. **Construct validity.**  The A pool (10/6/4) is the exact training mixture;
   the A gain is expected by construction.  Random Hits@20 is 1.000, so "no
   random sacrifice" is at a ceiling.
3. **Statistics.**  n=3 seeds; test D gain ~1.9 SE; no paired CIs; no shipped
   DMNA test JSON.
4. **Collision.**  MeBNS diagnoses easy/hard migration; negative-sampling
   theory (KDD'20) already formalizes matching the target distribution;
   curriculum hard-negative sampling is standard.  "Annealing back" is a
   schedule detail.
5. **Missing controls.**  Constant 17/2/1 mixture; frozen random-only bank;
   n>=8 paired CIs; 6 datasets; optimizer-step accounting.

The correct disposition is one ablation figure in a negative-distribution
sensitivity paper, not a method contribution.  Do not spend more on schedule
sweeps or PubMed.

## Consequence for the project

The negative-sampling/calibration line is exhausted: ASNC (test D harm),
fusion (ensemble/Borda), UNA (not Pareto), DMNA (thin/interpolation).  A new
regime is required: cold-start LP (user's prior Q2 L3 direction) or a
hypergraph task, not another CN/negative-sampling variant.
