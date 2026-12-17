# Conditional R necessity screen — 2026-10-17

Scientific question: does frozen R-HSPE contribute candidate-specific information beyond ordinary endpoint cosine? This screen is a falsification of the existing representation, not a new algorithm candidate.

## Immutable data and methods

Read only `PAPER_FAST_TRACK_20261016/common_inputs`, its 20-epoch shared negative schedules, host feature cache, frozen NCNC/R-HSPE builder, and unchanged `semantic_binding/h_cos.py`. The four allowed discovery input keys are x/train/valid_pos/valid_neg. Historical test and sealed confirmation are not loaded. No previous 45-job model is retrained or overwritten. The fresh previous FAST training-derived discovery split remains exploratory because it has already been inspected.

## Arms

- C: NCNC + unchanged ordinary COS head, 33 added parameters. This fills the missing factorial cell.
- H_REAL: prior FAST H = NCNC + frozen R-HSPE + COS, 108 added parameters, reused read only.
- H_SHUFFLE: same host, 75-parameter R initialization and 33-parameter COS as H_REAL. Only R's lookup redirects to existing candidate donor_R. Entire token multiset and explicit token/support counts move together. COS lookup and GRAPH/PBD caches are untouched.
- H_COUNT: NCNC + count-only residual + COS, 236 added parameters (203+33). Count control follows V34A C7's active topology: two normalized log1p counts ->16 ReLU->8 ReLU; duplicate hidden and append two counts ->18->1. Normalization fits exact seed-specific 20-epoch training occurrences. This is a deliberately stronger capacity falsifier, not a parameter-matched superiority claim.

COS uses the original fork seed 350100+seed, identical to FAST H. Count uses a separate fork seed 350200+seed. Both final heads start at zero; all forks restore shared host RNG. NCNC, optimizer, learning rate, batch iterator, target masking and 20 fixed negative schedules are unchanged. R uses original Expert slot 0 initialization, 3100100+100*seed.

Donors are the previous label-free deterministic permutations within exact complete per-seed occurrence-frequency vectors. Validation is shuffled only within the validation candidate population, without labels. This preserves feature marginals and scheduled training marginals, with the limitation that recurrence strata may implicitly distinguish common positives from rare negatives. Record actual candidate remap, complete R change, T/S change and occurrence-weighted power; weak actual power means mechanism remains unresolved, regardless of a score comparison.

## Fixed budget and evidence

Cora/PubMed/CiteSeer × seeds0,1,2 × C/H_SHUFFLE/H_COUNT =27 new trajectories, each20 epochs. Save discovery scores and CE/MRR/Hits10/Hits20/AUC at epochs5 and20; epoch20 is primary final checkpoint. Paired differences reuse H_REAL and original M0/M1/M3 by matching input/schedule/host initialization and full sampling/RNG trace. Save final checkpoints, source and input hashes, parameter audits, donor audits and gradient connectivity diagnostics. Count capacity is larger than H_REAL and reported explicitly.

No automatic follow-on runs in this runner. Parent review may consider independent seeds3–7 only if H_REAL exceeds C, H_SHUFFLE and H_COUNT by mean MRR≥0.002 with at least2/3 paired wins on at least2 datasets and valid shuffle power. A fresh sealed confirmation is not evaluated until the parent locks an explicit decision. Failure ends this family without variants, architecture tuning, or rescue.
