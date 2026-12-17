# Contribution and evidence map

## Contribution 1 — R-HSPE candidate-specific hyperedge-pair residual

**Architecture claim.** R-HSPE defines a target-masked multiset of endpoint-role incident hyperedge pairs around shared supports, maps effective star-size ranks through a shared six-to-eight encoder, uses mean/max pooling and explicit token/support counts, and predicts a zero-initialized scalar correction to NCNC. Its exact frozen definition is specified in the manuscript and the authoritative method file.

**Direct final-protocol evidence.** In the common five-epoch, final-checkpoint test protocol, M1 (NCNC+R-HSPE) versus M0 (NCNC) yields:

| Dataset | MRR change | Paired wins | Holm-adjusted p |
|---|---:|---:|---:|
| Cora | +0.018057 | 9/10 | 0.035156 |
| PubMed | +0.029924 | 10/10 | 0.023438 |
| CiteSeer | −0.019088 | 2/10 | 0.058594 |

This supports a dataset-dependent predictive gain on Cora and PubMed in the frozen protocol, accompanied by a negative CiteSeer transfer result. It does not support a universal gain.

**Mechanism evidence boundary.** R-HSPE component interventions (Table 4) are validation-only and have been reused during iterative development. R1 (zero rank inputs) has deltas of +0.0005 on Cora, −0.0023 on PubMed, and +0.0059 on CiteSeer relative to full R-HSPE. R8 (constant input) has −0.0165, −0.0301, and +0.0126. R2 and R5 are duplicate implementations of the same count-ablation transform and yield identical per-seed outcomes. The ablations are suggestive diagnostics, not independent causal proof that ranks, hyperedge size, or a single token property causes the final test improvement.

**Historical evidence kept separate.** V17.4 reported five paired test seeds with NCNC+R-HSPE gains of +0.0258527 on Cora and +0.0071369 on PubMed; historical CiteSeer validation decreased by 0.0273794 (0/3 wins). These used a different protocol and are not pooled with the final five-epoch results. The frozen manual and claim-boundary documents prohibit first, universal, or causal size claims.

## Contribution 2 — DSR candidate-adaptive structural fusion

**Architecture claim.** DSR uses three 75-declared-parameter residual slots (R-HSPE, projected GRAPH common-neighbor statistics, and PBD), an 83-parameter MLP router over six symmetric target-masked structural coordinates, and a softmax-weighted sum added to the NCNC host score. The host scoring path is retained, while host weights train jointly with the residual branches. Total declared additions are 308 parameters.

**Direct final-protocol evidence.** M3 versus M0 test MRR changes are +0.017839 on Cora (9/10 wins, Holm p=0.035156), +0.039873 on PubMed (10/10, Holm p=0.023438), and −0.011469 on CiteSeer (2/10, Holm p=0.093750). The frozen PubMed sequence is 0.8294 → 0.8593 → 0.8647 → 0.8692 for M0 → M1 → M2 → M3.

**Increment over fixed fusion.** M3−M2 is +0.000073 on Cora (5/10 wins; Holm p=0.875), +0.004485 on PubMed (9/10; bootstrap interval [0.001841, 0.007184], Holm p=0.058594), and +0.004068 on CiteSeer (8/10; Holm p=0.410156). The PubMed result is suggestive and does not pass the predeclared Holm threshold. Cross-dataset complementarity and a reliable adaptive-routing increment are not established.

**Mechanism and capacity boundary.** DSR controls are validation-only. DSR versus repeated-GRAPH has validation deltas (duplicate GRAPH minus full DSR) of −0.0014 on Cora, −0.0001 on PubMed, and +0.0023 on CiteSeer, each 5/10 wins. Historical V32 independent seeds did not reproduce a positive candidate-router advantage over repeated GRAPH. Some control arms contain disconnected pads or constant inputs, so matching declared counts is not a complete effective-capacity match. Router weights are descriptive and are not a causal feature-importance analysis.

**Novelty boundary.** Candidate-level expert mixing for link prediction is directly present in Link-MoE (NeurIPS 2024). DSR can be described as a specific residual-fusion instantiation and evaluation, not a new general routing principle or a priority claim.

## Contribution 3 — controlled evaluation and limits

The final experiment provides one common five-epoch protocol for M0–M3, ten paired optimization seeds, three fixed datasets, a single stored authorized test pass, paired tests and Holm correction across 12 MRR contrasts. The validation ledger has 891 unique rows. The final bundle records numerical, leakage, and completeness audits as PASS. Test scores were not used for model or checkpoint selection. Manuscript preparation only reads stored aggregates and source tables; it performs no model forward pass or test re-evaluation.

This is a controlled evaluation contribution, not a third algorithm. Its main value is the same-protocol progression, complete per-seed reporting, explicit negative CiteSeer transfer, and the distinction between test-confirmatory M0–M3 comparisons and validation-only mechanism diagnostics.

## Source traceability

- Final main results and stored per-seed metrics: result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_3_MAIN_RESULTS.csv.
- R-HSPE component controls: result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_5_RHSPE_ABLATION.csv.
- DSR controls: result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_6_DSR_ABLATION.csv.
- Host transfer and split robustness: TABLE_7_HOST_GENERALIZATION.csv, TABLE_9_SPLIT_ROBUSTNESS.csv.
- Efficiency: TABLE_8_EFFICIENCY.csv.
- Protocol, leakage, numerical, completeness, and finalization audits: result/PAPER_FINAL_EXPERIMENTS/12_AUDIT/.
- Frozen R-HSPE definition/claim limits: HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/ and HYPERGRAPH_RESEARCH/PAPER_PREP/INNOVATION_1_R_HSPE/.
- DSR method and evidence limits: PAPER_PREP/R_HSPE_DSR_MANUSCRIPT_V2/DSR_METHOD_SOURCE_AUDIT.md, DSR_LIMITATIONS.md, and DSR_CLAIM_EVIDENCE_MATRIX.md.

