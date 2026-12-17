# Critical reviewer risk report

## Contribution assessment

### 1. Is the first contribution justified?

**As a defined architecture: yes. As a new principle or established mechanism: no.** The paper provides an exact reproducible recipe for target-masked, candidate-specific hyperedge-pair tokens, a training-fitted size-rank transform, invariant pooling, and a residual head. Its test gain over NCNC is supported on Cora and PubMed in the common final protocol, with an explicit adverse CiteSeer result. However, the component evidence is validation-only, rank removal is not uniformly harmful, the constant-input intervention behaves differently across datasets, and R2/R5 are duplicate controls. The experiments cannot attribute the gain specifically to hyperedge size or rank interactions.

### 2. Is the second contribution sufficiently distinct?

**Not established as a novel routing principle.** Link-MoE (NeurIPS 2024) directly mixes link predictors using pairwise/candidate information. DSR's exact residual composition may be a useful applied architecture, but the final DSR-vs-fixed-fusion test comparison is Holm-significant on none of the three datasets. The PubMed difference is promising but adjusted p=0.058594. The repeated-GRAPH validation control is nearly tied, and the historical independent-seed comparison did not replicate a routing advantage. DSR should be framed as an empirical architecture instance and ablation study; novelty and mechanism remain unresolved.

## Claim-to-evidence audit

- **Supported:** M1, M2, and M3 improve over NCNC in final test MRR on Cora and PubMed under this exact five-epoch protocol.
- **Must remain prominent:** all augmented models are below NCNC on CiteSeer test MRR; host-transfer validation and all three CiteSeer inner splits are adverse.
- **Suggestive only:** DSR exceeds fixed fusion by +0.004485 PubMed test MRR, 9/10 paired wins, positive unadjusted bootstrap interval, but Holm-adjusted p=0.058594.
- **Unsupported:** universal cross-dataset improvement, causal size/rank effects, a necessary adaptive router, structural complementarity as a confirmed mechanism, or first/priority claims.
- **Do not conflate:** historical V17.4, V32 validation, final five-epoch test, and inner validation use different evidence populations/protocols.
- **Do not overstate baselines:** SEAL, BUDDY, Neo-GNN, LPFormer lack protocol-compatible scores in the final bundle. CN/AA/RA and NCN are validation-only anchors, not test comparisons.
- **Parameter fairness:** equal declared counts do not guarantee equal active capacity because padded dimensions and disconnected control parameters exist.

## Experimental and statistical risks

1. The final test set was already opened once in the completed experiment. This manuscript performs no new access, but the benchmark is not prospective or blind at submission time.
2. Ten seeds quantify optimization variability on one split per dataset. They do not create independent data splits.
3. Three citation datasets and a fixed set of 20 negatives per positive limit population and ranking generalization.
4. Extensive iterative development reused validation populations. All R-HSPE/DSR ablations, router diagnostics, host transfer, and train-derived inner splits are exploratory and selection-biased.
5. The DSR-vs-fixed PubMed contrast has positive bootstrap interval but fails Holm correction across the locked family. It must not be called significant.
6. DSR control parameter accounting matches declared numbers in several arms, not necessarily functional capacity or gradient-active degrees of freedom.
7. The test pass is complete but test inference time, isolated preprocessing time, and peak training CPU RAM are unavailable. Table 7 keeps those entries NR.
8. Cora's upstream preparation recipe was not independently reconstructed in the final audit; the frozen inputs/hashes and counts are retained.
9. Current novelty review is focused on verified nearby work, not an exhaustive systematic review.

## Literature and citation audit

References were checked against primary venue or publisher records. Link-MoE's NeurIPS proceedings record supports the stated direct overlap in pairwise candidate-conditioned mixture of link predictors. NCNC, SEAL, HGNN, Deep Sets, HNHN, the hypergraph motif paper, and the hyperlink prediction distinction are cited to their primary proceedings/publisher records. The 2026 CCLPH article is included as adjacent recent work, not as a directly comparable baseline. No external baseline metrics have been copied into the results.

A broader novelty search and venue-specific related-work audit remain necessary before any priority claim. The manuscript makes no first claim.

