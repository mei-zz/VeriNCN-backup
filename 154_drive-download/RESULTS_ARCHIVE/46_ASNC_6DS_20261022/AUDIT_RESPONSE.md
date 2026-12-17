# Independent audit — findings and responses

An independent read-only audit of the package was run on 2026-10-22.  It flagged
five issues.  Responses and current status:

## 1. Provenance / recomputability

**Flag.** The local snapshot initially lacked the server run directories, pool
files, and the final selector JSON; cited mechanism numbers had no local source.

**Response.** The package now contains `host_results/` (144 per-run
`result.json` files with metrics/configs), `results/` (all final JSONs),
`scripts/`, and `RUN_MANIFEST.md` with exact commands and server paths.  Raw
score arrays remain on the server (tens of MB per run); the manifest says so.
The mechanism table is generated from `MECHANISM.json`, now included.

## 2. GCN inconsistency

**Flag.** The old `ASNC_FINAL.json` used a 1-second GCN smoke run
(CiteSeer A 0.217); the ablation used the retrained GCN (0.439).

**Response.** The smoke run is discarded.  The GCN baseline was fixed
(feature row-normalisation + cosine inner-product decoder; 200 epochs; 3 seeds;
all 6 datasets).  All final tables use the retrained scores.  The old
`ASNC_FINAL.json` is not part of this package; the final artifact is
`ASNC_AUTO_FINAL.json`.

## 3. Supervised gate / adaptivity

**Flag.** The gate uses calibration-query positives and behaves as a pool-level
switch (`applied` 0 or 1).

**Response.** This is stated explicitly in `METHOD.md` ("What the gate is and is
not").  The gate is calibration-supervised and cross-fitted; it is not an
unsupervised hard-negative detector.  `applied`/`votes` are reported per cell.
No claim of per-query adaptivity beyond the diversity screen is made.

## 4. Alternatives not excluded

**Flag.** RA beats M0+ASNC on Coauthor-CS A/D; SGC is competitive or better on
several cells; the method could be read as CN-prior correction.

**Response.** RA is reported in T4 and the README explicitly says no SOTA claim
on Coauthor/Amazon.  SGC is in T3; it is catastrophic on random pools
(0.796→0.477 CiteSeer; 0.916→0.201 Coauthor) because it lacks a gate.  The
null-mean variant is exactly a gated global mean; the final selector chooses
CDF vs mean per fold.  The remaining discrimination from a CN prior is the
mechanism table: calibration balances error rates across relative buckets rather
than simply boosting high-CN candidates (CiteSeer 1229/15 → 199/179).

## 5. Test gap and pool construction

**Flag.** All gains are validation-only and on author-built A–E mixtures; a
standard-sampler test table is needed.

**Response.** No test number is claimed; the test split is sealed.  A–E are
stress tests, and the random pool is the uniform-1:20 table.  The next
pre-registered experiment is a single-shot test table with uniform and
OGB-style negatives once authorization is given (`PAPER_PLAN.md`).

## Residual risks

- The no-harm property is empirical, not a theorem; a new dataset/host could
  activate and lose.
- The calibration references are the candidate pool's negatives in the main
  table, but two independent checks now reproduce the gains: a disjoint-half
  split (`HOLDOUT_REFS.json`) and a separately constructed CN/degree-matched
  hard reference bank (`REFERENCE_TRANSFER.md`, +0.13…+0.52; five references per
  query suffice).  A production sampler from the training graph is still the
  recommended deployment variant.
- The method is a post-processor; it cannot recover evidence the host lacks.

## Verdict

Keep ASNC, with claims scoped to structural calibration under mixed hard
negatives.  The evidence supports a Q2/Q3 methods-and-audit paper; the test table
is the gating experiment before submission.

---

# Second audit (three parallel agents, 2026-10-22)

Three independent agents audited (1) metric significance, (2) novelty/collision,
and (3) paper readiness.  Their concrete findings and the corrections made:

## Metric audit

- **Hits bug (real, fixed).**  `hits_final.py` compared reciprocal ranks
  (`r <= k`) instead of ranks, producing a false "all 1.0000 / saturated"
  result.  Fixed and rerun: CiteSeer A Hits@10 .673→.916, B .445→.931,
  D .703→.928.  The manuscript and protocol now report Hits@10 and note that
  only Hits@20 is near-saturated (.987–1.000).
- **No-harm overclaim (real, fixed).**  `HEUR_ASNC.json` has four negative cells
  (Cora AA D −0.0150, CiteSeer AA D −0.0147, Cora RA D −0.0058, CiteSeer CN A
  −0.0048).  README now scopes no-harm to M0/learned hosts and discloses the
  heuristic cells.
- **Budget claim (real, fixed).**  5 vs 20 references differs by up to 0.0095
  (Cora A), not <0.005.  Corrected to ≤0.010.
- **Matched-training baseline (added).**  `MIX_HN_M0` reaches CiteSeer
  random/A/B .647/.538/.508 and Cora .603/.533/.489; ASNC wins all three pools,
  but the A-pool margin over matched training is only +.034/+.025 (B +.10/+.08).
  This is now a reported limitation, not a hidden baseline.
- **Gate sensitivity (added).**  A/B are robust; pool C is borderline.  With
  `p_hard=0.30` or `d=0.25`, C becomes a no-op and loses +.193 (CiteSeer) /
  +.168 (Cora).  Reported in the README and draft.

## Novelty audit

- **Collision risk is medium-high, not low.**  Closest prior lines: HeaRT
  (hard-negative LP evaluation, NeurIPS 2023 D&B), IN-N-OUT (calibrating GNNs
  for LP, 2024), prior/logit adjustment, and group-conditional (Mondrian)
  calibration.  Per-bucket mean/CDF of known non-edges is a conditional PIT /
  fixed-effects estimator; the estimator itself is not new.
- **Defensible differentiator:** the rank-changing, stratum-conditional
  correction applied to the candidate set, with references from *other* queries,
  plus an auditable identity gate.  The claim must be "how much of the
  hard-negative gap is recoverable without retraining", not "a new calibration
  method".
- **Title risk:** "calibration" collides with IN-N-OUT; "null calibration" reads
  as significance testing.  Recommended framing: null-referenced score
  correction / recoverability.  This is a positioning task, not an experiment.

## Readiness audit

- **RESP_SET L3: not paper-ready** (`42_.../AUDIT_DECISION.json`: submission
  evidence false, cross-network not established; collab 0/9).
- **ASNC: not Q2-ready now.**  Blockers: (1) sealed test; (2) the effect is
  pool-induced and the standard random/CN-matched protocols are exact identity;
  (3) novelty not defended against HeaRT/IN-NOUT/group calibration.
- **Recommendation:** do not submit as Q2.  A Q3/workshop evaluation+post-
  processing paper is defensible after the corrected claims and a standard
  sampler table; Q2 requires the authorized test table and novelty positioning.

## Net effect on the claim

The validation-stage result is real but conditional: large on mixed-stratum
citation pools, modest against a matched-training host on pool A, identity on
random/CN-matched pools, and with a borderline pool C.  The direction is
scientifically coherent; the original "LCN" label is not the contribution.
