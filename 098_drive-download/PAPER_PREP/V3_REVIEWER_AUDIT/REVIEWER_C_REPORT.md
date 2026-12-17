# Reviewer C — statistics and generalization

## Strongest contribution

The manuscript preserves every main seed and dataset, uses a predeclared 12-test MRR family, recomputes exact paired sign-flip p-values and Holm adjustment, and reports paired bootstrap intervals.

## Three principal weaknesses

1. **P1 — Ten seeds do not represent ten independent data splits.** Section 5.1 fixes one train/validation/test split and changes optimization/sampling randomness. Concrete fix: call these paired seed replicates, not independent split replications; keep the three train-derived validation splits directional and exploratory.
2. **P1 — Validation reuse limits mechanism claims.** Section 5.3 states that component/router ablations were examined during iterative development. Concrete fix: label them exploratory throughout and do not use them to claim confirmed causal mechanisms. R2 and R5 are a single duplicated operation.
3. **P1 — Generalization is materially heterogeneous.** Table 3 has negative MRR for M1/M2/M3 versus M0 on CiteSeer; M2−M0 is Holm-significant negative. M3−M2 does not survive Holm on any dataset. Concrete fix: keep CiteSeer in the abstract, results, and conclusion; do not summarize the result as robust cross-dataset improvement or significant adaptive-routing benefit.

## Additional P0 note

D7 in Table 5 is invalid due to the wrapper alias bug documented in DSR_D7_ROOT_CAUSE_AUDIT.md. The confirmatory main contrast family is numerically correct, but mechanism evidence is affected.

## Recommendation

Statistical calculations for the main family pass. The scientific interpretation must stay fixed-split and dataset-scoped, with exploratory validation clearly separated from confirmatory test comparisons.
