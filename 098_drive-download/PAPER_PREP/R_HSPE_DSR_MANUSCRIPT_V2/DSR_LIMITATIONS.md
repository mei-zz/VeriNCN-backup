# Limitations and interpretation boundary

1. **Validation reuse:** Phase B seeds 3–7 reuse Phase A's validation candidates; fresh seeds assess initialization/training randomness, not an independent dataset. Many previous design decisions used validation, so selection bias remains.
2. **Small samples:** Phase A has three seeds and Phase B five. Differences and win counts are descriptive; no statistical-significance or multiplicity-corrected claim is made.
3. **Repeated GRAPH:** PubMed A6−A7 is +0.001726 (2/3) in Phase A but −0.001378 (2/5) on new seeds. Therefore a repeated-GRAPH improvement did not replicate. The +0.004410 independent result is against A4 fixed equal-weight R/G/P.
4. **Nominal capacity:** A4/A5 include disconnected pads with no gradients. Equal declared parameter counts do not mean equal effective function classes. The observed A6 contrasts do not isolate every optimization/capacity explanation.
5. **Dataset dependence:** PubMed has the clearest signal; Cora effects are small/mixed. Citeseer is +0.006629 MRR vs NCNC on 2/3, not a stable transfer result. Earlier V17.4 Citeseer evidence used another protocol and is not pooled.
6. **Router interpretation:** A6 weights vary across R-token/P3 strata and do not collapse, but these retrospective groupings are descriptive, not causal attribution.
7. **Prior art and information:** Softmax mixture-of-experts is established. PBD's effective branch count is inverse-Simpson/Hill order 2, also established. Raw-star hypergraphs are derived from the original training graph. Prior theory distinguishes R-HSPE from the exact unweighted projection, not from the full source graph or every weighted representation.
8. **Scope:** V32 uses five epochs, a fixed final checkpoint, and sampled 1:20 evaluation. Hits@20 can saturate and CE depends on sampled prevalence. No SOTA, all-node retrieval, native-hypergraph information, or universal generalization claim is made.
9. **Cost:** DSR adds 308 declared parameters; candidate feature construction is cached. Separate path-preprocessing cost and per-query latency are not reported. Job time/peak GPU memory are context, not isolated router overhead.
10. **Novelty:** V32 did not perform an exhaustive priority search for the complete DSR combination. Novelty is not confirmed by the reported performance.
11. **Recovery provenance:** V32's first report aggregation failed with `KeyError('A6')` after training; finalization was rerun from existing scalar JSON with no retraining.

**Status:** Innovation 1, R-HSPE, is frozen. Innovation 2, DSR, is provisional/performance-supported. Mechanism 2 is partially resolved/exploratory. Innovation 3 is not yet defined.
