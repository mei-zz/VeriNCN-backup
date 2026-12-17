# Preregistered screen protocol

Frozen before A/B prediction results. Host: exact M3 NCNC+frozen-definition R/G/P DSR, newly trained from scratch. Same canonical graph/split, maskinput=True, sampler schedule seeds0/1/2, Adam/LRs/dropout, RNG/order checks and final epoch5 validation as prior 54 jobs. R-HSPE/DSR architectures unchanged. Original batch-positive backbone masking versus single-target auxiliary masking difference retained in every arm and reported as a limitation. No test array is loaded.

All added heads are the same 2→8→1 ReLU (33 parameters), seed350100+training_seed, zero final layer, same optimizer group. All new definitions have two coordinates, first always endpoint cosine. COS duplicates endpoint cosine in coordinate2 to match connected parameter count. CAP uses repeated GRAPH exactly as prior. M3 has no added head; mechanism decisions prioritize comparisons among equal-capacity arms. Inputs normalized by seed-specific actual training-occurrence statistics only.

| Arm | Second coordinate / role |
|---|---|
| M3 | no adapter |
| MEAN | mean cross-exclusive cosine |
| MAX | bidirectional nearest cosine average |
| SHUFFLE | original within-stratum shuffled OT; endpoint cosine intact |
| CAP | repeated normalized GRAPH, same head |
| COS | endpoint cosine repeated |
| GLOBAL_SHUFFLE | OT cyclically permuted globally; endpoint cosine intact |
| ONE_MAX | one-way MAX from lower masked-degree endpoint; ties average |
| A | actual MAX minus eight-replicate null mean |
| A_RANDOM | degree-matched null mean alone |
| A_SHUFFLE | A permuted within original label-free strata |
| B | reciprocal background-exceeding coverage |
| B_NORECIP | exceedance coverage without reciprocity |
| B_NONULL | reciprocal coverage without threshold |
| B_SHUFFLE | B permuted within original strata |

A_SHUFFLE/B_SHUFFLE additionally stratify training keys by the full seeds0/1/2 occurrence-frequency vector. Each donor has the same frequency as its recipient for every paired seed, so the actual occurrence-weighted input marginal is exactly preserved. Validation has no frequency conditioning. This retains nuisance-bin information and training-repeat categories, so change rate is not full conditional independence. Original SHUFFLE is preserved unchanged for historical replication; GLOBAL_SHUFFLE diagnoses removal of strata and is not claimed to preserve training-weighted marginals.

Cora/PubMed ×3 seeds ×15 arms =90 jobs. Only qualifying candidates trigger fixed CiteSeer transfer (same45 jobs). No combination in this screen. Four concurrent GPU workers, two Torch threads each, 24 Numba threads during preprocessing. 90-minute soft screen budget from supervisor start, 30-minute per-job timeout, checkpoints and metrics saved; no deletion or cleanup of history. Stop foreground session once real server training is verified stable per server instructions.

Primary validation MRR; secondary CE/Hits10/Hits20/AUC. All per-seed results and paired contrasts saved, plus descriptive t95 intervals (df2; no formal multi-comparison significance claim). No row-level prediction-driven method selection.

Screen lead: candidate exceeds *every* M3/MEAN/MAX/SHUFFLE/CAP/COS/GLOBAL_SHUFFLE/ONE_MAX and its own mechanism controls by mean MRR≥.002 with≥2/3 paired wins on at least one dataset; on the other dataset its mean difference vs every generic control must be≥−.001. A mechanism controls=A_RANDOM/A_SHUFFLE. B=B_NORECIP/B_NONULL/B_SHUFFLE. These practical thresholds screen meaningful effects and are not significance thresholds. Borderline positives remain in ledger; do not promote them or tune after seeing results.

If neither qualifies: NO_GO for these frozen A/B mechanisms and scientific stop, preserving all positive family signals. If a lead exists: PROVISIONAL; mandatory next stages are longer convergence, new seeds and a fresh train-derived holdout built without historical test. Current five-epoch cached negative schedules do not cover20epochs; extending epochs blindly would be invalid. Build and audit new training-visible caches/schedules before that stage. No independent confirmation is claimed by this runner. Full goal remains unfinished if those stages are required.

Hypotheses/control docs and runner are hash-frozen. Any numerical/implementation fix before metrics must be documented; metric-driven architecture or threshold changes are forbidden. Source hashes, parameter counts, paired RNG/sampler/order and target-deletion/symmetry/reference tests must pass.

Pre-training implementation correction: the independent Python toy reference initially passed a Python integer hash to a compiled unsigned hash function and raised OverflowError. Added explicit uint64 at that reference boundary. The production compiled feature definition and hypotheses did not change; no predictive results existed at this point.

The next reference run exposed signed/unsigned return-type unification for sampled vertex IDs. Explicit int64 returns and reference indices remove that boundary ambiguity. This is an indexing correction before all prediction metrics, not a feature or hyperparameter change.
