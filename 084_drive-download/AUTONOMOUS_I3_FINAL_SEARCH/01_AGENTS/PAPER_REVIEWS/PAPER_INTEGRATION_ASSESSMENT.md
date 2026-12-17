# Paper integration assessment for a possible third contribution

## Decision

The current evidence does **not** support adding a third algorithmic contribution. V3.1 already has two specified methods (R-HSPE and DSR) and a third, empirical contribution: a controlled account of their dataset-dependent behavior, limitations, controls, and efficiency. That empirical contribution is the strongest defensible third contribution at present. V35A is explicitly closed as exploratory, mechanism-unresolved, and not an established third innovation. The fresh-split DSR study adds useful evidence for refining the paper's evaluation story, but does not establish a new mechanism or a basis for a new algorithm.

This review read manuscript claims and aggregate summaries only. I did not open historical test arrays, labels, predictions, or scores. The fresh-split DSR report is validation-only and reports that historical test was not accessed.

## What V3.1 currently claims

V3.1's contribution statement is already deliberately bounded:

1. R-HSPE: a specified candidate-local hyperedge-pair residual, with empirical improvement over NCNC on Cora and PubMed but negative transfer on CiteSeer.
2. DSR: a particular learned soft fusion of R-HSPE, GRAPH, and PBD residuals over NCNC, expressly not a claim to invent candidate-adaptive link-prediction mixtures.
3. A controlled empirical account that separates the common-protocol result from validation ablations, repetition controls, split robustness, and efficiency.

The main historical test narrative reports MRR progression on PubMed from NCNC 0.8294, to NCNC+R-HSPE 0.8593, fixed fusion 0.8647, and DSR 0.8692. It also reports the key boundary: DSR over fixed fusion is suggestive but not Holm-significant; the Cora increment is essentially zero, and all augmented main methods lose on CiteSeer. V3.1's scientific QA and claim matrix already forbid universal gains, causal claims for the R-HSPE components, a proven routing mechanism, or an unqualified novelty/priority claim.

**Integration implication:** V3.1 has no evidentially empty slot that requires a third method. Adding one now would expand the narrative and claim burden rather than complete the current paper's argument.

## Evidence update from the assigned reviews

### R-HSPE (I1)

R-HSPE remains frozen, but its evidence should be characterized as conditional and exploratory. The V34A evidence summary says its selected CiteSeer discovery effect reversed on confirmation; all 15 Phase-B MRR tests were Holm-nonsignificant, and the tested mechanism beyond the weighted projection was not established. Its raw-star projection statistics recover token/support counts exactly, so the paper must avoid portraying R-HSPE as an independent source of observational information or as proven superior to the weighted projection. The historic NCNC comparison remains a reported single authorized test pass, not prospective evidence; CiteSeer is a material counterexample.

### DSR (I2)

The fresh-split report strengthens one narrow performance statement while leaving the routing mechanism unresolved. Across 12 train-derived partitions per source graph and 10 paired optimizer seeds, the full DSR arm (F2) beats equal fusion (F0) and global learned fusion (F1) on PubMed by about +0.0053 MRR, with 12/12 split wins and Holm-adjusted p=0.005859 for each contrast. It also exceeds repeated-GRAPH F4 there by about +0.0059 (12/12, Holm-adjusted p=0.005859). On Cora, differences are negligible. On CiteSeer, F2's mean MRR is about 0.6770 versus approximately 0.7658 for F0 and 0.7647 for F1, so the severe adverse transfer remains.

The key mechanism control does not pass: F2 exceeds shuffled-context F3 by only about +0.00054 MRR on PubMed (9/12 split wins, Holm-adjusted p=0.18457; below the predeclared +0.002 margin), and has no positive Cora increment. Thus the fresh-split data support a dataset-conditional advantage of the **full DSR package** over specified alternatives on PubMed; they do not establish that candidate-context routing causes that gain. Twelve re-partitions of each of three source graphs measure partition sensitivity conditional on those graphs, not independent graph-source generalization. Read together with older V32/V28 control results, the conclusion should be “some controlled PubMed predictive increment, routing necessity and expert complementarity unresolved,” not “validated adaptive-routing innovation.”

### V35A (candidate third method)

V35A's SCLR family is closed. Its PubMed confirmation means are positive against generic listwise and score-hardness objectives, but are sensitive to optimizer seed, fail across Cora and CiteSeer, and do not reliably beat the within-group shuffled structural-weight control. Structural weights are highly correlated with GRAPH-only weights, so a structure-specific effect is not isolated. The known-positive sampling-collision rate is small and post-hoc; it does not explain the result or establish a false-negative mechanism. The discovery/confirmation candidates were disjoint subsets of the same source-train population and shared the inner-train graph; after the confirmation was inspected, it is exploratory rather than fresh blind replication. V35A therefore cannot be presented as a distinct third algorithm, nor can ordinary listwise ranking be relabeled as one.

## Evidence a future third algorithm would have to add

A third method should enter this paper only after it contributes evidence that the current two-method story cannot supply. At minimum, it would need:

1. **A distinct scientific claim.** Define the prediction object, input, transformation, and output precisely, then show how the mechanism differs from R-HSPE's graph-derived candidate residual and DSR's mixture of candidate-specific residual experts. A new name, added statistic, or new loss wrapper is not enough.
2. **A falsifiable mechanism prediction.** State an observation that would be unlikely under capacity, repeated input, projected-graph recoverability, score hardness, or generic candidate conditioning. Identify the nearest negative control before training.
3. **Strong matched controls.** Match active trainable capacity, initialization, optimizer budget, training candidates, target masking, and computation. Include the most diagnostic shuffled/correspondence-breaking control, graph-only or projection-equivalent control where relevant, duplicate-feature control, and the strongest existing backbone.
4. **Preregistered evidence independent of discovery.** Use a sealed train-derived confirmation population or, preferably for the paper's generalization claim, independently sourced graphs. Do not tune on the confirmation results. Report paired seed-level values, effect intervals, all planned metrics, and multiplicity correction. Optimizer seeds on one fixed graph cannot stand in for independent graph sources.
5. **Dataset-conditional failure reporting.** Preserve negative transfer and null results. A third method should have a justified target regime and still show a coherent, predeclared pattern rather than a single-dataset winner selected after inspection.
6. **A separate novelty audit.** Compare the exact operation and mechanism against structural LP, graph projection statistics, link-ranking/hard-negative objectives, and candidate-conditioned expert mixtures. Benchmark gains alone cannot establish novelty.

For an algorithmic addition, a sensible bar is a replicated positive effect against the strongest relevant control on a fresh confirmation, plus a clear mechanism-control separation. If the proposal's core claim is graph generalization, it also needs independent graph-source evidence; additional seeds or re-partitions of Cora/PubMed/CiteSeer do not satisfy that claim.

## Where a surviving contribution would fit

If a genuinely distinct I3 survives those gates, place it after the current R-HSPE and DSR method definitions as a separate module with its own mechanism figure and protocol subsection. In the introduction, state a third *method* contribution only if it has its own confirmatory evidence and a clear relationship to the first two. The experiment section would need a separate ablation/control family and a table that keeps its primary claim distinct from the NCNC→R-HSPE→fixed fusion→DSR progression.

If no I3 survives, do not force a new algorithm into Section 4. Keep the third contribution empirical: a transparent controlled evaluation that records where the two frozen additions help, where transfer fails, and which mechanisms remain unresolved. Add the fresh-split DSR evidence as a clearly separate validation study if the authors decide to revise V3.1; label its partitions and inference population accurately and do not merge its values with the historical test table.

## Can this paper credibly support a third algorithm now?

**No.** The paper can credibly retain three contributions in the existing form—two architecture specifications plus a careful empirical analysis—but the available record does not support three successful algorithms. I1's beyond-projection mechanism is unestablished; I2's routing necessity is unresolved and has high prior-art overlap; V35A's third-method claim is explicitly not established. The fresh-split PubMed DSR effect improves the empirical story, but its shuffled-context failure and CiteSeer transfer problem preclude converting it into proof of a novel routing mechanism.

There is also a narrative cost: a third algorithm would make it harder to communicate the current paper's bounded conclusion, which is a dataset-conditional evaluation rather than a universal method claim. It would require a new contribution statement, method section, controls, novelty audit, and potentially a different paper scope. Nothing in the reviewed evidence offsets that cost yet.

## Strongest evidence-backed alternative if no I3 hypothesis survives

Keep the current two-method scope and strengthen the empirical contribution:

- Report the fresh-split DSR result as a separate validation-only study: a reproducible PubMed full-package increment over F0/F1/F4, no meaningful Cora increment, severe CiteSeer degradation, and no demonstrated necessity of the candidate-context router versus F3.
- Narrow I1 wording to a candidate-local graph-derived representation whose performance versus NCNC is dataset-dependent; do not claim an independent hypergraph signal or an advantage beyond the weighted projection.
- Keep R-HSPE component causality, DSR routing, expert complementarity, and novelty as unresolved where the controls do not settle them.
- Make independent-graph transfer the next paper-strengthening evidence target, with frozen I1/I2, matched controls, train-derived selection only, sealed test labels, and one preregistered primary contrast. This targets the largest gap repeated throughout the existing QA: three citation graphs and multiple re-partitions do not establish generalization to new graph sources.

This alternative improves the paper's credibility without pretending an unsupported mechanism is a contribution. It also matches the V3.1 empirical-contribution slot instead of creating a third algorithm solely to satisfy a count.

## Source documents reviewed

- `PAPER_PREP/SUBMISSION_DRAFT_V3_1/manuscript.md`
- `PAPER_PREP/SUBMISSION_DRAFT_V3_1/SCIENTIFIC_QA.md`
- `PAPER_PREP/SUBMISSION_DRAFT_V3_1/CLAIM_EVIDENCE_MATRIX.md`
- `AUTONOMOUS_INNOVATION_3/05_INNOVATION_1/I1_EVIDENCE_STATUS.md`
- `AUTONOMOUS_INNOVATION_3/06_INNOVATION_2/I2_EVIDENCE_STATUS.md`
- `AUTONOMOUS_INNOVATION_3/07_INNOVATION_3/V35A_FINAL_SCIENTIFIC_REVIEW.md`
- `result/innovation_strengthening/DSR_ROUTING_FRESH_SPLIT_CONFIRMATION/RESULTS_SUMMARY_ZH.md`
- `result/innovation_strengthening/DSR_ROUTING_FRESH_SPLIT_CONFIRMATION/09_SCIENTIFIC_REVIEW/PAPER_POSITIONING_AND_NOVELTY.md`
- `result/innovation_strengthening/DSR_ROUTING_FRESH_SPLIT_CONFIRMATION/09_SCIENTIFIC_REVIEW/LINK_MOE_OVERLAP.md`
