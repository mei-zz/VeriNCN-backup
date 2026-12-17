# Conditional-R and LPFormer budget audit, locked 2026-10-17

Objective: preserve the new three-dataset H engineering signal while testing whether its R-HSPE branch remains necessary beyond conventional COS. Do not count performance as novelty, repeat rejected semantic formulas, or reopen historical test data.

Previous FAST45 completed45/45, and all90 score files were independently checked against five recorded metrics. H beats NCNC on all9 optimizer pairs; a COS-only baseline was missing. This is a post-discovery falsification campaign using the already observed discovery set, not blind confirmation.

## Fixed work

- Three datasets Cora/PubMed/CiteSeer, paired optimizer seeds0/1/2.
- Reuse FAST immutable input/cache/schedules and old M0/M1/M3/H results read-only.
- New conditional arms C, H_SHUFFLE, H_COUNT:27 fixed20epoch runs; primary checkpoint20, secondary5. No variant search. H_REAL is reused exactly.
- C is NCNC+ordinary33parameter COS; H_SHUFFLE preserves real-R architecture/initialization and moves only the whole R representation; H_COUNT replaces R by the stronger203parameter nonlinear T/S count branch. Count is not described as parameter matched.
- Donor input signatures are permutation-invariant multisets with multiplicities retained. No labels enter donor construction. Report all-candidate and informative-candidate change rates. An interpretable perturbation requires >=10 changed candidates and >=10% changed among candidates informative before OR after permutation in both training and discovery. This is a feasibility rule, not a statistical-power guarantee.
- A dataset screens positive only if H_REAL exceeds all three new arms by mean MRR>=.002 and at least2/3 wins per contrast, with the shuffle condition above. At least two datasets are required before recommending independent confirmation. Failure closes the tested family without rescue. Even passing only recommends confirmation; no sealed arrays are scored automatically.

## Nearest baseline budget diagnostic

Keep the already locked official-source HeaRT recipe. Nine LPFormer runs from scratch, fixed100epochs, same seed/data, exact original20epoch negative prefix extended deterministically using only inner-train positives as filter. Reuse original PPR read-only. Record every5epoch discovery metric/score and each epoch loss/LR, and an explicitly exploratory best-discovery checkpoint. First5/20 metric differences from FAST are reported.

This is not a new architecture or hyperparameter sweep, not a fully official benchmark reproduction, and not sealed confirmation. The upstream repository's ordinary-negative recipe differs from its HeaRT recipe; we do not switch after viewing scores. Its global training PPR is not per-target masked. A development-selected LPFormer checkpoint cannot be compared to fixed20epoch hosts as if selection opportunities or compute were equal. Fixed20/100 and exploratory selected curves remain separately labeled. No claim of fully converged superiority from this diagnostic.

## Resources, outputs and stop

36 jobs total. Detached controller admits up to4 GPU workers with conservative memory reservations/live checks; GPU workers2 CPU threads, no large cache regeneration. Keep5GiB disk reserve. CUDA OOM permits one unchanged-config retry with exclusive scheduling; preserve attempts. No automatic new candidates, tests or confirmation. Complete raw runs are resumable. Controller writes final descriptive contrasts and the recommendation gate into result/innovation_strengthening/PAPER_CONDITIONAL_R_20261017. Foreground exits once actual progress, source integrity and absence of errors are verified.
