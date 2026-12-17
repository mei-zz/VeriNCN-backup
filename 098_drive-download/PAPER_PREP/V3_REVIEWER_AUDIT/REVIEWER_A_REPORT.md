# Reviewer A — structural representation and novelty

## Strongest contribution

The paper provides a specific and reproducible candidate-local hyperedge-pair multiset residual around shared supports. The recipe is technically legible and its complete-model test comparison against NCNC is positive on Cora and PubMed.

## Three principal weaknesses

1. **P0 — The constant-context ablation is not a constant-context model.** V3 Sections 6.3 and Table 5 call D7 constant context, and Figure 5 plots it. The campaign wrapper receives B10 but only zeroes context for the literal label D7. All 30 stored validation D2/D7 pairs share metrics, loss vectors, router arrays, and model tensors. Concrete fix: remove D7 as mechanistic evidence and mark the historical arm invalid; do not silently rewrite source results. The existing manuscript cannot retain conclusions based on that control.
2. **P1 — The novelty boundary is too dependent on a precise recipe without a demonstrated causal mechanism.** Sections 2.2 and 4.1–4.3 need explicit comparison to NHP, NOH, NSLR-HMANN, Deep Sets, and hypergraph motif prediction. Table 4 shows zero ranks can improve CiteSeer and mean/max/dedup controls are often close. Concrete fix: frame R-HSPE as an implementation-specific encoding contribution; avoid asserting that cardinality ranks or token multiplicity explain gains.
3. **P1 — DSR's routing concept overlaps direct prior art.** Section 2.3 and Section 6.3 should state that Link-MoE already uses pairwise information to select link predictors per candidate pair. Concrete fix: limit DSR's contribution to this particular residual R/G/P fusion and its evaluation; do not claim a new general routing principle or priority.

## Recommendation

Major targeted revision. The manuscript is not submission-ready while D7 is presented as valid.
