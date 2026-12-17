# Paper plan — ASNC (validation-only stage)

## Working title

**Structural Null Calibration: Making Link-Prediction Scores Comparable Across
Structural Strata under Mixed Hard Negatives**

Alternative: *When Hard Negatives Expose Calibration, Not Representation.*

## Core claim (one sentence)

Under mixed hard-negative candidate pools, a learned link predictor's ranking
loss is dominated by a per-CN-stratum score offset; calibrating each query's
candidates against structurally matched known non-edges, with an adaptive gate,
removes that offset and improves MRR/AUC by up to +0.50 without retraining the
host and without changing random- or CN-matched-pool results.

## Contributions

1. **Evaluation audit.** Random-negative pools saturate (M0 MRR 0.78–0.93) and
   hide host differences; CN/degree-matched and mixed pools (A–E) expose a
   structural bias that is invisible in the standard protocol.  The audit is the
   empirical motivation, not a side note.
2. **Structural null calibration.** A training-free post-processor that maps
   each candidate to a per-CN-bucket percentile/offset relative to known
   non-edges from disjoint calibration queries.  Two null statistics (CDF and
   mean) are available; the calibration CV selects one.
3. **Adaptive activation.** Pool hardness screen, query diversity screen, and a
   cross-fitted gain gate.  On pools/hosts where the transform does not validate,
   the output is exactly the raw score.  This is what makes the method safe on
   Amazon Photo/Computers and on random/hard pools.
4. **Six-dataset, multi-host evidence.** M0/RAW_SET/RESP_SET (learned hosts),
   ELPH (pretrained external), GCN-IP (external), CN/AA/RA (heuristics); 3–5
   seeds; AP/AUC/wins/CIs; disjoint-reference robustness check.

## Evidence map

| claim | evidence | status |
|---|---|---|
| random pools saturate | T1 random rows; T4 heuristics | strong |
| mixed pools expose structural bias | T1 raw A–E; T5 error composition | strong |
| ASNC improves biased hosts | T1/T2; CIs in T6 | strong (4 datasets) |
| identity on random/CN-matched pools | T1/T3 applied=0, exact equality | strong |
| fixed calibration is unsafe | T3: Amazon 0.814→0.642; Coauthor A 0.480→0.438 | strong |
| gate prevents harm | T3 ASNC column = raw on those cells | strong (empirical) |
| model-agnostic | T2 ELPH/GCN/RAW/RESP; T4 heuristic+ASNC | strong on citation, mixed on dense |
| references need not be the evaluated negatives | HOLDOUT_REFS +0.13…+0.46 | strong (3 citation datasets) |
| LCN is a special case but not the best | T3 LCN column | strong |
| test performance | — | **not run (sealed)** |

## Section sketch

1. Introduction: random-negative saturation; a ranking error example where a
   CN=0 negative outranks a CN≥2 positive.
2. Related work: hard-negative evaluation, score calibration, structural
   heuristics, NCN/ELPH.
3. Method: buckets, null references, CDF/mean, cross-fitting, gates.
4. Protocol: 6 datasets, hosts, pools, seeds, metrics.
5. Results: main table; host generality; external baselines; ablations;
   mechanism; CIs; disjoint-reference check.
6. Discussion/limitations: conditional gains, RA competitiveness, calibration
   supervision, validation-only.
7. Conclusion.

## Threats and responses (from the independent audit)

- **Transductive references.** The main tables use pool negatives as references.
  Response: (i) references come from *other* queries, not the evaluated query;
  (ii) a disjoint-reference experiment (calibrate on half of each query's
  negatives, evaluate on the other half) reproduces +0.13…+0.46 MRR;
  (iii) deployment variant: sample CN-stratified known non-edges from the
  training graph.
- **Calibration-supervised gate.** State explicitly that the gate uses
  calibration-query positives (disjoint from the transformed query), not an
  unsupervised detector.  Report the `applied`/votes columns.
- **RA competitiveness.** Report RA raw and RA+ASNC; do not claim SOTA on
  Coauthor-CS/Amazon.  The claim is about improving hosts, not about beating
  every heuristic.
- **Pool construction.** A–E are author-built stress tests.  Add a standard
  sampler table (uniform 1:K and OGB-style) in the revision; currently random
  pool is the uniform-1:20 table.
- **Test gap.** No test number is claimed.  The next step is a pre-registered
  single-shot test table (raw/RA/gated-CDF/gated-mean/ASNC) with CIs.

## What would falsify the story

- ASNC gains vanish under a standard (non-stratified) hard-negative sampler.
- Gains are fully explained by RA/CN-prior reranking (compare per-query, not
  just aggregate).
- The gate applies and harms on a held-out dataset.

## Next experiments (in order)

1. **Test-split evaluation** (needs explicit authorization): 6 datasets, M0 +
   GCN, raw/RA/ASNC, uniform and OGB-style negatives, one shot.
2. Standard hard-negative sampler table to complement A–E.
3. Reference-budget curve (how many calibration queries/negatives are needed).
4. Optional: per-bucket logistic recalibration as a supervised upper bound.
