# CiteSeer epoch-100 re-analysis with query-level uncertainty (2026-10-22)

Source: saved `validation_epoch100.npz` from `40_L3_RESPONSE_GRAPH100_20261021` and
`41_L3_RAW_SET_CONTROL100_20261021` (3 seeds each). Script: `bootstrap_citeseer.py`; output:
`logs/bootstrap_citeseer.txt`.

## Reproduction

Per-query recomputation reproduces the reported epoch-100 means exactly:
M0 0.909283, RG 0.910968, RESP_SET 0.915825, RAW_G 0.909459, RAW_SET 0.915333 (MRR); AUC 0.983186 /
0.983774 / 0.984728 / 0.982819 / 0.982746. The archive is internally consistent.

## Paired query-level bootstrap (seeds stacked, 20k resamples, 95% percentile CI)

| Contrast | Metric | Mean | 95% CI | Per-seed |
|---|---|---:|---|---|
| RESP_SET − RAW_SET | MRR | +0.00049 | [−0.01341, +0.01433] | −0.00107, +0.00409, −0.00154 |
| RESP_SET − RAW_SET | AUC | +0.00198 | [−0.00110, +0.00558] | +0.00132, +0.00352, +0.00110 |
| RESP_SET − M0 | MRR | +0.00654 | [−0.00550, +0.01936] | +0.01429, +0.00373, +0.00161 |
| RESP_SET − M0 | AUC | +0.00154 | [−0.00140, +0.00470] | +0.00176, +0.00198, +0.00088 |
| RAW_SET − M0 | MRR | +0.00605 | [−0.00730, +0.02001] | +0.01537, −0.00036, +0.00314 |
| RAW_SET − M0 | AUC | −0.00044 | [−0.00374, +0.00242] | +0.00044, −0.00154, −0.00022 |

## Reading

1. **Every contrast has a CI that crosses zero.** The "3/3 seeds" statements are sign consistency at
   n=3 (p=0.125 under a sign test), not statistical evidence.
2. **The component gain is generic.** RAW_SET − M0 (+0.00605 MRR) is essentially equal to
   RESP_SET − M0 (+0.00654); the response-specific increment is +0.00049 with a CI spanning ±0.014.
3. **The AUC-specific claim does not survive uncertainty.** +0.00198 with CI [−0.0011, +0.0056].
   It is a consistent-sign but underpowered observation on 227 queries.
4. This is a resolution problem, not a coding problem: 227 queries at 1:20 cannot resolve effects of
   this size. Non-significance is not proof of no effect, but it blocks any "improves X" claim.

## Consequence for the paper

- RESP_SET cannot be written as a validated improvement over its capacity-matched control on CiteSeer.
- Legitimate options: (a) report it as a bounded/negative ablation; (b) require a larger evaluation
  pool (e.g. 1000 negatives/query or full non-edge ranking) to gain power; (c) find an effect large
  enough to clear the noise floor.
- The anchored-head experiment (`L3_ANCHOR_SET100_20261021`) tests whether the set encoder adds
  anything on top of the validated 33p head — the only remaining route for a positive response-specific
  claim on this dataset.


## Minimum detectable effect (80% power, alpha=0.05, paired query bootstrap)

Computed from the per-query paired deltas (`power_analysis.py`, `logs/power_analysis.txt`).
Delta = (1.96 + 0.8416) * SD(delta) / sqrt(Q).

| Contrast | Metric | SD(delta) | Q | MDE at Q=227 | Queries needed for Δ=0.002 | Δ=0.005 | Δ=0.010 |
|---|---|---:|---:|---:|---:|---:|---:|
| RESP_SET − M0 | MRR | 0.1419 | 227 | **0.0264** | 39,491 | 6,319 | 1,580 |
| RESP_SET − M0 | AUC | 0.0321 | 227 | **0.0060** | 2,019 | 323 | 81 |
| RESP_SET − RAW_SET | MRR | 0.1505 | 227 | **0.0280** | 44,433 | 7,109 | 1,777 |
| RESP_SET − RAW_SET | AUC | 0.0356 | 227 | **0.0066** | 2,493 | 399 | 100 |

### Reading

- The CiteSeer validation split (227 queries) can only detect an MRR effect of ≈0.026 and an AUC effect
  of ≈0.006 at 80% power. Every head effect pursued in batches 25–38 (+0.0005 to +0.010) sits **3–10×
  below that floor**. Those experiments could not have resolved the effects they were selecting on; the
  "3/3 seeds" promotions were sign-counting on noise.
- AUC needs ~2,000 queries for Δ=0.002; MRR needs ~6,300 for Δ=0.005. PubMed (2,216 valid queries) has
  enough for AUC only; Cora (263) and CiteSeer (227) have enough for neither.
- ogbl-collab has 60,084 validation positives against a 100k pool. At the same per-query SD, its MDE is
  ≈0.0016 MRR / ≈0.0004 AUC — an order of magnitude finer than CiteSeer. **Collab is the only dataset
  in this project with power to test head-level effects.**

### Consequence

1. Any future citation-only head comparison must either use ≥1,000 negatives per query with a larger
   query set, or be reported as descriptive with CIs and an explicit MDE.
2. The paper can make a genuine methodological contribution: report MDE/power for each benchmark and
   show that the literature's small-head gains on 200-query splits are below the resolution limit.
3. Collab is not just a "cross-network check"; it is the powered test. Its outcome should decide the
   RESP_SET claim.
