# Hypotheses and priority — frozen before new prediction results

C2C|HYPOTHESES_RANKED

## F1: Exclusive semantic witness mass competition — TRAIN

Missing inductive bias: R/G/P use graph-derived counts/sizes, and NCNC aggregates (completed) common-neighbor embeddings. Candidate-specific correspondence among distinct semantic neighbors on opposite sides is not explicitly constrained by a finite shared witness budget. NCNC may approximate it; no global expressivity separation from complete NCNC is claimed.

For candidate(u,v), remove its edge and construct L=N(u)\(N(v)∪{u,v}), R=N(v)\(N(u)∪{u,v}). Let normalized raw attributes yield S_ab=cos(x_a,x_b). Compute entropic balanced transport with uniform row/column masses, epsilon=.2 andat most200 Sinkhorn iterations with a fixed1e-8 row-marginal convergence check after iteration6; average forward/reverse solve for swap symmetry. Candidate feature:[endpoint cosine, transported similarity]. Empty side gives similarity0. Exact full neighborhoods; no sampling/cap.

Hypothesis: balanced semantic correspondence contributes beyond endpoint similarity, independent best matches and average semantic similarity by preventing many left witnesses from repeatedly claiming one right witness.

Falsifiers: matched-capacity semantic-mean, symmetric Chamfer/best-match, repeated GRAPH, and shuffled transport within fixed masked-degree/CN/endpoint-cosine bins. All33parameter adapters, identical optimizer and initialization. If OT fails these controls, no mechanism promotion, even if it beats M3.

Toy mechanism witness: binary similarity matrices A=[[1,0,0],[1,0,0],[0,1,1]] and B=[[1,1,0],[0,1,0],[0,0,1]] have identical mean4/9 and symmetric nearest-match1 but different balanced optima2/3vs1. This demonstrates transport capacity competition, not whole-M3 expressivity. Unit checks also cover target-edge deletion and endpoint swap.

Novelty risk MEDIUM/HIGH. Optimal transport and neighbor-distribution encoders are established. Candidate-specific, target-deleted, exclusive-side balanced matching differs from node-distribution reconstruction and temporal-neighbor selection, but no priority claim is established. Real training is justified as a bounded mechanistic probe, not as a new named algorithm.

## F2: Support deletion/jackknife reliability — NOT TRAINED

Different question: does score sensitivity to deleting individual supports identify unreliable local evidence? Cost moderate; overlap with graph augmentation, uncertainty ensembles and historical perturbation/reliability families is high. No distinct nuisance-preserving intervention currently isolated. Deprioritized before training; not declared predictively invalid.

## F3: Mask-aligned structural encoding — AUDIT ONLY

Question: backbone batch masking versus auxiliary single-target masking can cause input-view mismatch. Correcting it could improve robustness, but changing masking semantics would confound algorithmic novelty with protocol repair. Frozen protocol preserved; not promoted as I3.

## F4: Observation/negative-label uncertainty — NOT EXECUTABLE AS I3

Missing-edge labels require identified observation propensities or independent future events. Neither exists here; direct PULL/PU prior art and V35A closures remain. No relabeled hard-negative/listwise retry.

## Search scope and blacklist

Previous retired graph-only path/motif/role/community/spectral/routing/score-polynomial families remain closed; see AUTONOMOUS_I3_FINAL_SEARCH/02_IDEAS/RETIRED_FAMILIES.md. F1 uses raw-attribute correspondence under capacity-constrained transport, rather than graph-only branch matching or score products. Only one hypothesis currently merits training after triage; inventing a second/third generic variant would violate the novelty and efficiency requirements. Controls are not counted as additional innovations.

## Verified primary literature

- NCN/NCNC, ICLR2024: https://arxiv.org/abs/2302.00890 — structural pooling and common-neighbor completion; not an exclusive-side balanced semantic transport operator.
- Tang/Yang/Li, Neighborhood Wasserstein Reconstruction, ICLR2022: https://arxiv.org/abs/2202.09025 — learns node embeddings through neighbor-distribution reconstruction; close distributional prior art.
- COM, temporal LP,2023: https://arxiv.org/abs/2309.04982 — OT for time-valid neighbor selection; different temporal task, relevant overlap.
- GTRANS,2025: https://arxiv.org/abs/2510.05527 — graphon transfer through intergraph GW alignment; no claim to invent OT or graphon matching.
- Wasserstein2vec,2025 preprint: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5230387 — hypergraph neighborhood distributions; high-level overlap to be reviewed if performance survives.

These sources support a bounded novelty review, not an exhaustive proof of originality.