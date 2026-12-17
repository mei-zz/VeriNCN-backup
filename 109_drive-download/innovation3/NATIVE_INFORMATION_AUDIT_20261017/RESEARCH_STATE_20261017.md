# Research state and contribution decision — 2026-10-17

## Where the project stands

The project now has many controlled link-prediction experiments and reproducible positive signals, but **three persuasive, independent innovations are not established**. Recent fast falsification screens closed the full-token and COUNT+COS claims at their preregistered general-population gates. The latest native-event audit was CPU-only; no new models were trained. All historical test arrays and the reserved Enron suffix remain untouched.

## Positive results worth retaining

| Finding | Evidence | Limit |
|---|---|---|
| R-HSPE utility in the original paper campaign | Historical test ΔMRR vs NCNC: Cora +0.0181 (9/10), PubMed +0.0299 (10/10) | CiteSeer −0.0191; V34A full-token increment vs weighted projection is mixed/negative; graph-derived and exactly reconstructible from the source graph. Not independent raw-hypergraph information. |
| DSR as a particular structural-fusion implementation | PubMed new-split F2 vs fixed fusion +0.005258, 12/12 split wins | Candidate-context shuffle effect +0.000542, Holm p=.18457; Cora near zero; CiteSeer severe negative transfer. Routing principle/novelty not established. |
| R-HSPE+COS as an engineering combination | FAST45 new split, epoch20 ΔMRR vs NCNC: Cora +.027162, PubMed +.009344, CiteSeer +.021889; 3/3 seeds in each | COS is conventional; no COS-only cell in FAST45, so its historical H comparison cannot isolate R increment. |
| COUNT+COS on Actor | Fixed100 uniform MRR .518971 vs NCNC .498790; custom RA/COS-hard .222967 vs NCNC .167064 | Versus COUNT alone: uniform −.003045 (0/3 wins), hard +.010596 (3/3). The locked all-population gate fails; hard candidates are selected using the same RA/COS cue family. One source graph and three optimizer seeds only. |

## Recent closeouts

- **Conditional R on the FAST split:** 36/36 runs finished. H_REAL−COUNT+COS MRR at20 epochs: Cora see the conditional report; the precise contrasts show fullR loses to the higher-capacity nonlinear count control on Cora, PubMed and CiteSeer. H_REAL did beat COS-only and whole-R shuffling, preserving a contextual structural-signal hypothesis. Count control has203 active parameters versus R51 active/75 declared, so this is a stronger-capacity falsifier, not an equal-capacity causal proof. Full-token necessity and novelty remain unestablished.
- **LPFormer budget diagnostic:** nine fixed100-epoch runs finished. Final and discovery-selected checkpoints are both reported; development selection is exploratory and cannot be compared to fixed-final host checkpoints as if they had equal selection rights. The original first5 metric drift is unresolved. This screen is not an official benchmark reproduction or SOTA test.
- **Native Enron audit:** data feasibility had 276 warm-start training first-pair examples and 280 warm-start discovery first-pair examples; this was a count gate, not efficacy. Among 8903 non-singleton events in the inspected first85%, endpoint-union reconstruction was proved for 8725 events only under the additional assumption that the native event count at each timestamp is known. Full timestamped dyadic pairs alone are not proved injective. Given per-time weighted pair counts plus the native event-size multiset, all 8903 inspected interaction events were uniquely reconstructed; this extra side metadata must be disclosed.
- **Pair-projection-preserving native trades:** 7 event-multiset and 1 unique-simple trades were verified. They changed J on 153/8323 and 39/8323 missing-root pairs respectively; proposal sampling was bounded and nonuniform, so these are witnessed lower bounds, not prevalence estimates. J is exactly half the prior V16 NHMC overlap-token sum. It distinguishes selected static projections but is not a new mechanism or training result.

## Current three-contribution assessment

1. **Candidate-specific structure encoding:** retain the R-HSPE definition and its dataset-specific utility. Narrow it to a graph-derived inductive bias. The complete rank-token representation has not shown consistent necessity over a stronger nonlinear count substitute.
2. **Adaptive structural routing:** report DSR as an evaluated structural-fusion component. Its PubMed gain is real in the tested splits, while candidate-context necessity, general transfer and novelty remain unresolved.
3. **Independent new mechanism:** none of the tested recent candidates qualifies. Semantic binding failed its label-free control-power gate and was not trained; exact implicit pooling passed numerical checks but showed no real efficiency advantage; V35A listwise, full R necessity and COUNT+COS all-population gates are closed. Actor hard-only benefit does not clear the uniform gate. Native J overlaps exactly with the prior NHMC channel.

These facts can support a bounded empirical paper with two frozen methods and a controlled evidence/limitations contribution. They do **not** support a claim that three independent algorithmic innovations are established, and no experiment can promise an exact journal quartile or acceptance. A future third method needs a distinct hypothesis, an explicit strong falsifier, and independent evidence before it can be added to the paper.

## Immediate recommendation

Stop variations of full R tokens, generic gates and COUNT+COS optimization. Do not launch GPU training for the J overlap scalar: it exactly summarizes old NHMC overlap information. Treat the Enron CPU audit as a completed information-identifiability study, not an algorithm screen. If the three-method novelty requirement is mandatory, the next work should begin from a genuinely different prediction problem or input source after a source-grounded novelty review, with a new preregistered test design. Otherwise the fastest honest route is to revise the paper around the verified, dataset-dependent R-HSPE/DSR evidence and the observed negative controls.

Historical test opened by these new campaigns: NO. Enron sealed suffix scored: NO. Manuscript automatically modified: NO. Server processes after native audit completion: 0.
