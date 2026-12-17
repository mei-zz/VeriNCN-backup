# Replacement datasets + test audit (2026-10-22)

Status: **negative result**.  ASNC is not a general hard-negative method; the
structural-calibration gains are citation-specific and do not transfer to the
new authoritative datasets or to a frozen test transform.  Stop it as the main
method.

## What was done

- Located and validated the canonical citation test candidates:
  CiteSeer 455 / Cora 527 / PubMed 4,432 positives, 20 negatives each;
  train/valid/test = **85/5/10** (not 90/5/5); zero overlap with train/valid.
- Built two replacement datasets:
  - **Coauthor Physics**: 34,493 nodes × 8,415 features, 210,768 / 12,398 /
    24,796 edges (85/5/10), A–E pools exact.
  - **OGB Collab**: 235,868 nodes × 128 features, official time split
    1,179,052 / 60,084 / 46,329; A/B/D pools (B 5/5/10 exact).
- Built citation test A/B/D pools and Physics/Collab test pools.
- Ran a one-shot test with a **frozen validation calibration** and a
  parameter-free RA host (no test label used for fitting/selection).

## Test result (RA host, frozen on validation)

| dataset | A | B | D | random |
|---|---:|---:|---:|---:|
| CiteSeer | .178→.193 (+.015) | .128→.173 (+.045) | .201→.196 (**−.005**) | identity |
| Cora | .210→.245 (+.035) | .152→.234 (+.082) | .277→.254 (**−.023**) | identity |
| PubMed | .138→.148 (+.010) | .103→.143 (+.040) | .159→.159 (0) | identity |
| Coauthor Physics | .586→.586 (0) | .477→.477 (0) | .600→.600 (0) | identity |
| OGB Collab | not finished (slow) | — | — | — |

The validation gains do **not** transfer cleanly: the D pool loses on two
citation datasets, and Physics is an exact no-op.  The frozen transform is not
safe on unseen pools.

## New-dataset validation

- Physics GCN: A .336, B .257, D .354; ASNC applied=0 (no-op).  Fixed SNC
  harms: A .336→.243, B .257→.244, D .354→.287.  RA is already structurally
  normalized; fixed SNC harms A/D.
- Collab RA (5k validation sample): A .465→.447, B .431→.446, D .469→.446.
  Only B improves slightly; A/D harm.
- Collab GCN training was stopped after it exceeded the budget; no result.

## Amazon: no headroom

Oracle grid over `α·log1p(CN)` (all candidates or CN≥2 only) selects the best
α using the evaluation labels: the gain is ≤ **+0.0015 MRR** on Amazon
Photo/Computers.  The no-op is correct; bucket-wise calibration cannot fix the
remaining errors.  Two-sided likelihood-ratio calibration was tested on
Physics/Amazon/CiteSeer GCN and severely harmed all cells (e.g. Physics A
.336→.097); it is rejected.  LCN/CN-refinement variants are CN priors and
collide with RA.

## Verdict

- **ASNC is not Q2/Q3-ready as a main method.**  It is a citation-specific
  structural-bias correction; on strong/already-calibrated hosts the gate is
  correct to do nothing, and the test transform is not safe on new pools.
- The replacement datasets do not rescue the claim: Physics no-ops; Collab
  mostly harms; the test D pool loses.
- Collision risk remains high (HeaRT for hard-negative evaluation; group/prior
  calibration for the transform).

## Recommended next direction

1. **Do not submit ASNC as a method paper.**  Either fold it into an
   audit/negative-result paper ("mixed hard-negative pools expose a
   non-transferable structural calibration offset") or abandon it.
2. If continuing empirically, change the regime rather than another
   post-processor:
   - training-time mixed negatives **with a random-pool anchor** (MIX_HN_M0
     gains on A/B but loses .15 random MRR; an anchor could fix this);
   - cold-start / degree-shift evaluation (the user's Q2 cold-start L3 line);
   - a different task (hypergraph) rather than another CN recalibration.
3. If a test table is required for any surviving method, use the frozen
   protocol in `46.../TEST_PROTOCOL.md` and the validated 85/5/10 test
   candidates; no test-label fitting.

## Artefacts

Server: `DATASETS/citation/{coauthor_physics,ogbl_collab,test_citeseer,test_cora,test_pubmed}.npz`;
pools `mix_pool_*`, `test_mix_pool_*`; scripts `build_replacement.py`,
`build_pools_large.py`, `test_ra_frozen.py`, `diag_physics.py`,
`diag_collab_sample.py`, `cn_refine_diag.py`, `lr_diag.py`.

Logs: `logs/build_replacement.log`, `logs/build_collab.log`,
`logs/pools_*.log`, `logs/test_ra.log`, `logs/gcn_physics_s0.log`.
