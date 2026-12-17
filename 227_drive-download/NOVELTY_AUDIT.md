# Multiagent prior-art and feasibility audit

Three agents separately examined response statistics, model designs and prior art, then exchanged critiques; primary agent selected ten operational hypotheses. Two rejected families: generic jackknife uncertainty renamed as innovation; cross-endpoint double-delete interactions, algebraically zero under original r. A general perturbation-attention/DeepSets proposal was replaced by exact cross/self cancellation statistics to reduce PREM-SEAL overlap. No global originality guarantee.

## Verified adjacent primary literature

- [CRIAGE, NAACL2019](https://aclanthology.org/N19-1337/): adversarial fact additions/deletions and influence in knowledge graph link prediction. Perturbation-based LP importance is not new.
- [GraphMask, ICLR2021](https://arxiv.org/abs/2010.00577) and [PGExplainer, NeurIPS2020](https://arxiv.org/abs/2011.04573): learned masks/explanations of GNN predictions. We use fixed candidate-semantic deletion statistics as predictive side features, not learned explanation masks.
- [JuryGCN, KDD2022](https://arxiv.org/abs/2210.05959): jackknife/influence uncertainty. Mean/variance jackknife alone is excluded from innovation claims.
- [NORA, WWW2024](https://arxiv.org/abs/2403.08333): efficient node-deletion influence; deletion sensitivity itself is prior art.
- [MAGE](https://arxiv.org/abs/2405.14352): interaction/group attribution. Same-side pair/group statistics are mature tools; only specific candidate semantic response use could be distinctive.
- [Counterfactual Links, ICML2022](https://proceedings.mlr.press/v162/zhao22e.html): LP counterfactual construction. Matched replacement here is not presented as first counterfactual LP or a causal identification argument.
- [PREM-SEAL,2026](https://link.springer.com/article/10.1007/s44443-026-00849-6): LP using multiple target-edge-deleted perturbations. Avoid generic perturbation ensemble claims.
- [NLLP,2026](https://www.sciencedirect.com/science/article/abs/pii/S0378437126001512): influence/noisy-link LP. No first influence-based robustness claim.

## Candidate-specific boundaries

1. SIGNED_REDUNDANCY: signed effective-response diversity, bounded0–1; Herfindahl/effective-count tool is classic. Distinction from path PBD/BCR: distribution over exact semantic deletion responses, not three-hop path counts. Control required.
2. SHARED_COMPENSATION: identity-coupled two-endpoint responses, not just count or marginal moments. Product coupling can be sparse or pairing-permutation-invariant; report shared≥2 coverage and actual control change.
3. DIRECTIONAL_LEVERAGE: response relative to exact normalized-neighbor rotation and endpoint semantic direction. Geometric ratio is simple and could reduce to amplitude/degree proxy; compare geometry-only and response moments.
4. MATCHED_REPLACEMENT: deletion versus matched nonneighbor substitution distinguishes removability from semantic replaceability. Counterfactual literature overlap substantial; match quality/fallback and random same-pool control mandatory.
5. PROVENANCE_INFLUENCE: witness source coherence modulates exact candidate LOO response. Coherence/reliability weighting mature; degree-matched donor and degree/coherence generic challenge specificity.
6. CROSS_SELF_CANCELLATION: evaluates alignment/cancellation of **response components**, not only four original graph-level dot products. Ordinary moment MLP and raw-four control may reproduce gain.
7. TAYLOR_REMAINDER: exact-minus-tangent deletion curvature. Taylor residuals are classical and degree/norm may dominate; linear-only and candidate-shuffle controls.
8. ROLE_COALITION: proper shared/exclusive within-endpoint group interaction, group-size-controlled. Attribution/group explanations prior art; no causal claim. No entire-neighborhood collapse.
9. PAIR_SYNERGY: genuine same-endpoint nonadditivity (normalization), not cross-endpoint separable artifact. Top-four truncation bias remains; random-four control same compute.
10. EGO_INFLUENCE: centered response organization on neighbor-induced edges, distinct from old raw-direction EGO check. Spatial autocorrelation tool is classic; permuted response and oldEGO controls required.

**Audit decision:** all ten admissible as bounded exploratory tests with meaningful differences from exact prior candidates and controls. No candidate yet qualifies as a publishable new algorithm. Lack of identical retrieved formula is not proof of novelty. Existing original L3/LOO gains motivate tests, not guaranteed improvements. Ten-family multiple screening and reused validation constrain conclusions. Do not delete unfavorable outcomes or select final test checkpoints from this screen.
