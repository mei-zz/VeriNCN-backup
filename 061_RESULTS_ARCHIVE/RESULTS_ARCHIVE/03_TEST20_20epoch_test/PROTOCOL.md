# TEST20_20261018 — 20 epoch test scoring

Date: 2026-10-18. Status: authorized, one-pass, all declared checkpoints.

## Scope

- 9 arms × 3 datasets × 10 seeds = 270 existing 20-epoch final checkpoints.
- BUDGET20: B0, B3, D_CONTEXT, D_COS, N_CONTEXT, FIXED_CONTEXT, COUNT_CONTEXT.
- CAP20: ROUTER_SHUFFLE_CONTEXT, GLOBAL_CAP_CONTEXT.
- Canonical test candidates, 1 positive + 20 fixed negatives; no new split or candidates.
- No training, no tuning, no checkpoint selection after seeing test results.

## Procedure

1. Verify each source `result.json` is COMPLETE, epochs=20, `test_accessed=false`, and `checkpoint_sha256` matches `final.pt`.
2. Reconstruct the exact arm architecture at `test=True`:
   - standard arms via the frozen `common.make`;
   - FIXED_CONTEXT/COUNT_CONTEXT via the frozen D_CONTEXT wrapper plus the same fixed-fusion/count replacement used in training;
   - ROUTER_SHUFFLE_CONTEXT/GLOBAL_CAP_CONTEXT via A9/A10 router settings.
3. Load the 20-epoch checkpoint; verify the test positive/negative hashes against the formal test result.
4. Score all queries once; save positive/negative scores and six metrics (MRR, CE, Hits@10, Hits@20, AUC, AP).
5. Report mean/SD over ten seeds, paired 20-epoch test contrasts (complete model vs seven controls), and a paired 20-vs-5 test comparison for the five arms that have formal 5-epoch test scores.
6. Report every result; non-significance is not equivalence.

## Predeclared statistics

- Family A: complete model20 − control20 on test, controls = DSR, D_COS, N_CONTEXT, FIXED_CONTEXT, COUNT_CONTEXT, ROUTER_SHUFFLE_CONTEXT, GLOBAL_CAP_CONTEXT; 7×3=21 tests, Holm 21.
- Family B: 20-epoch − 5-epoch test MRR for B0, B3, D_CONTEXT, D_COS, N_CONTEXT (the arms with formal 5-epoch test scores); 5×3=15 tests, Holm 15.
- Paired by seed, 10,000 paired bootstrap 95% CI, exact two-sided sign-flip p, Holm within each family.
- Mean ± sample SD across ten seeds for all six metrics.

## Boundaries

- Test is reused from the original formal study; this is not a fresh blind holdout.
- Seeds are optimization repeats on fixed graphs, not independent graph samples.
- The 20-epoch negative schedules are the fixed-candidate-pool extension from BUDGET20, not native 20-epoch resampling.
- The original 5-epoch test table is unchanged; both budgets must be reported separately.
- No new split; no changes to I1/I2/I3 definitions.

## Stop conditions

- Missing/mismatched checkpoint, test input hash mismatch, non-finite metric, or test authorization marker missing: stop.
- Disk < 2 GiB or total scheduling > 3 hours: stop and preserve completed results.
- No automatic extension to other arms or methods.
