# Research gaps after reconstructing the current evidence

This list separates unresolved scientific questions from candidate ideas. It is not yet a promotion decision.

## G1 — Independent graph-source generalization

The empirical record contains three citation source graphs and many repeated partitions/seeds, but repeated splits are conditional on the same graph. I1 and I2 transfer negatively or weakly on CiteSeer. Independent-source validation would address a major paper gap, but by itself is an evaluation contribution, not I3.

## G2 — Candidate-specific routing mechanism

Fresh DSR experiments show a PubMed full-package increment against some fusion controls, while the shuffled-context control remains within the predeclared tolerance; Cora is near-zero and CiteSeer degrades. The value of candidate-conditioned routing beyond generic learned fusion is unresolved. A renamed router is not an acceptable I3.

## G3 — I1 representation necessity

R-HSPE's reported gains are dataset-dependent and the representation is graph-derived. Existing projection controls and V34A leave no established mechanism beyond weighted projection. Repeating support/path/motif variants is not justified without a genuinely new identifiability witness and prospective coverage.

## G4 — Negative-label uncertainty

Randomly sampled absent edges may contain unobserved or future positives. V35A's post-hoc known-positive collision check was limited and did not explain its signal. Positive-unlabeled link prediction has direct prior work (including PULL); an I3 would need a distinct estimand, train-only identification assumptions, and strong false-negative-aware controls rather than another loss wrapper.

## G5 — Attribute–structure interaction

The repository's node encoder uses node features and graph propagation, but the current paper's experimental story is dominated by pairwise structural evidence. A prospective candidate could examine whether semantic/attribute compatibility interacts with candidate-local structural evidence beyond endpoint embeddings, cosine similarity, degree and the frozen M3. This direction is high-overlap risk (feature-based LP, SEAL-style subgraphs, and neural pair decoders); it is not approved until Agent A defines an identifiable operator, Agent B clears nearest prior art, and Agent C demonstrates adequate real-candidate coverage and a mechanism-specific counterfactual.

## G6 — Evaluation protocol sensitivity

The existing manuscript and historical results use multiple candidate-generation protocols. Degree-neutral evaluation and independent graph transfer may materially change conclusions, but are paper-strengthening audits rather than a new algorithm. Do not conflate them with a third method.

## Candidate gate

No candidate is frozen at this point. A hypothesis advances only if it (i) adds a precise inductive bias beyond the complete frozen M3 inputs/decoder, (ii) has a realizable toy distinction, (iii) has adequate label-blind train-derived coverage, (iv) survives a targeted prior-art search, (v) has an intervention that destroys the proposed mechanism while preserving nuisance structure, and (vi) fits matched-capacity controls on the available server budget. Otherwise log and retire it without GPU training.
