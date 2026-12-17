# Innovation 2: DSR architecture and routing audit

## Separate the performance and mechanism questions

DSR is the frozen three-slot R/G/P structural residual model with an 83-parameter router over six symmetric, target-masked structural coordinates. It retains the NCNC score as the additive host and has 308 declared added parameters. The architecture is fully specified in V3 Section 4. The primary direct performance result is M3 versus M0, not evidence for the router in isolation.

### Complete architecture versus NCNC

Final test MRR: Cora +0.017839 (9/10; Holm p=.035156), PubMed +0.039873 (10/10; Holm p=.023438), CiteSeer −0.011469 (2/10; Holm p=.093750). This supports the complete frozen architecture improving over NCNC on Cora and PubMed under the locked protocol, with negative CiteSeer transfer.

### Adaptive fusion versus fixed fusion

M3−M2 is +0.0000728 on Cora (5/10; Holm p=.875), +0.004484984 on PubMed (9/10; paired bootstrap 95% CI [.001841,.007184], exact p=.011719, Holm p=.058594), and +0.004067538 on CiteSeer (8/10; Holm p=.410156). The PubMed contrast is suggestive and fails the locked Holm threshold. There is no confirmatory dataset where this contrast survives familywise correction.

## D0–D12 validation comparisons

Rows below are validation-only, ten optimization seeds per fixed dataset split, five epochs, final checkpoint. ΔMRR is named-arm minus D2 from the frozen table. Wins are named arm / tie / D2 based on stored per-seed validation MRR. No confidence intervals were stored for this exploratory family. They must not be combined with final-test, historical V32 phase-B, host-transfer, or inner-validation populations.

| Dataset | Arm | Comparison | ΔMRR vs D2 | Paired wins/ties | Seeds | CI | Evidence |
|---|---|---|---:|---:|---:|---|---|
| cora | B6 | D2/full DSR (reference) | +0.000000 | 0/10/0 | 10 | none stored | reference |
| cora | B4 | D0/equal weights | -0.000291 | 5/1/4 | 10 | none stored | descriptive |
| cora | B5 | D1/global weights | -0.000213 | 6/1/3 | 10 | none stored | descriptive |
| cora | D3 | without R | 0.001015 | 4/0/6 | 10 | none stored | descriptive |
| cora | D4 | without G | -0.000913 | 4/0/6 | 10 | none stored | descriptive |
| cora | D5 | without P | -0.002426 | 3/0/7 | 10 | none stored | descriptive |
| cora | B9 | D6/shuffled context | 0.000187 | 2/2/6 | 10 | none stored | descriptive |
| cora | B10 | D7/constant context | 0.000000 | 0/10/0 | 10 | none stored | INVALID CONTROL |
| cora | B7 | D8/duplicate GRAPH | -0.001426 | 5/0/5 | 10 | none stored | descriptive |
| cora | B8 | D9/duplicate R | -0.003562 | 4/0/6 | 10 | none stored | descriptive |
| cora | D10 | without R router input | 0.000323 | 6/1/3 | 10 | none stored | descriptive |
| cora | D11 | without path router input | -0.000441 | 2/3/5 | 10 | none stored | descriptive |
| cora | D12 | without degree router input | 0.001047 | 5/5/0 | 10 | none stored | descriptive |
| pubmed | B6 | D2/full DSR (reference) | +0.000000 | 0/10/0 | 10 | none stored | reference |
| pubmed | B4 | D0/equal weights | -0.003240 | 3/0/7 | 10 | none stored | descriptive |
| pubmed | B5 | D1/global weights | -0.003685 | 1/0/9 | 10 | none stored | descriptive |
| pubmed | D3 | without R | -0.000073 | 6/0/4 | 10 | none stored | descriptive |
| pubmed | D4 | without G | -0.000955 | 4/0/6 | 10 | none stored | descriptive |
| pubmed | D5 | without P | -0.001607 | 1/0/9 | 10 | none stored | descriptive |
| pubmed | B9 | D6/shuffled context | -0.001032 | 1/0/9 | 10 | none stored | descriptive |
| pubmed | B10 | D7/constant context | 0.000000 | 0/10/0 | 10 | none stored | INVALID CONTROL |
| pubmed | B7 | D8/duplicate GRAPH | -0.000125 | 5/0/5 | 10 | none stored | descriptive |
| pubmed | B8 | D9/duplicate R | -0.004402 | 1/0/9 | 10 | none stored | descriptive |
| pubmed | D10 | without R router input | -0.002317 | 2/0/8 | 10 | none stored | descriptive |
| pubmed | D11 | without path router input | -0.003319 | 0/0/10 | 10 | none stored | descriptive |
| pubmed | D12 | without degree router input | 0.000581 | 6/0/4 | 10 | none stored | descriptive |
| citeseer | B6 | D2/full DSR (reference) | +0.000000 | 0/10/0 | 10 | none stored | reference |
| citeseer | B4 | D0/equal weights | -0.012863 | 1/0/9 | 10 | none stored | descriptive |
| citeseer | B5 | D1/global weights | -0.013643 | 1/0/9 | 10 | none stored | descriptive |
| citeseer | D3 | without R | 0.001666 | 6/0/4 | 10 | none stored | descriptive |
| citeseer | D4 | without G | -0.004134 | 2/0/8 | 10 | none stored | descriptive |
| citeseer | D5 | without P | -0.003091 | 3/0/7 | 10 | none stored | descriptive |
| citeseer | B9 | D6/shuffled context | -0.001864 | 2/0/8 | 10 | none stored | descriptive |
| citeseer | B10 | D7/constant context | 0.000000 | 0/10/0 | 10 | none stored | INVALID CONTROL |
| citeseer | B7 | D8/duplicate GRAPH | 0.002293 | 5/0/5 | 10 | none stored | descriptive |
| citeseer | B8 | D9/duplicate R | -0.014027 | 1/0/9 | 10 | none stored | descriptive |
| citeseer | D10 | without R router input | -0.001764 | 5/0/5 | 10 | none stored | descriptive |
| citeseer | D11 | without path router input | -0.002694 | 4/0/6 | 10 | none stored | descriptive |
| citeseer | D12 | without degree router input | -0.013237 | 0/0/10 | 10 | none stored | descriptive |

## Interpretation by contrast

- **D2 vs D0 (equal weights):** nearly tied on Cora; D2 exceeds D0 in PubMed by about .00324 MRR (7/10 D2 wins) and CiteSeer by about .01286 (9/10 D2 wins). Validation-only; does not show routing is necessary.
- **D2 vs D1 (global learned weights):** nearly tied on Cora; D2 leads on PubMed by about .00368 (9/10) and CiteSeer by about .01364 (9/10). Again exploratory and not a confirmatory test.
- **D2 vs D6 (shuffled context):** D2 leads in PubMed and CiteSeer average MRR, but is slightly below D6 in Cora mean despite winning 6/10 Cora seeds, with two ties. The direction is dataset-dependent and the mean/win discrepancy reflects seed magnitudes.
- **D2 vs D7 (constant context):** invalid because of the wrapper dispatch defect documented in DSR_D7_ROOT_CAUSE_AUDIT.md. All apparent equality is uninformative. Do not retain any scientific inference from this contrast.
- **D2 vs D8 (repeated GRAPH):** D2's mean advantage is only +.001426 Cora and +.000125 PubMed, with 5/10 D2 wins on each; D2 trails by .002293 on CiteSeer, also 5/10. This is a major alternative explanation for a distinct multi-source effect.
- **D2 vs D9 (repeated R-HSPE):** D2 leads in mean validation MRR on all three datasets; the sizes vary, and these are exploratory validation results.
- **Expert removals D3–D5:** removing R is not consistently harmful; removing G or P lowers mean validation MRR on all datasets to varying extents. These arms still share the declared three-slot structure with a masked expert, so they are mask ablations, not clean parameter-free necessity tests.
- **Router coordinates D10–D12:** coordinate ablations are heterogeneous by dataset. Correlated structural inputs, reused validation, and no independent feature interventions prevent causal feature-importance claims.

Historical V32 independent seed diagnostics are a distinct validation population: the candidate-router advantage over repeated GRAPH on PubMed was negative (A6−A7 = −.001378, 2/5 wins); against equal mixture it was +.004410, 4/5. This fails to provide independent replication against the critical repeated-GRAPH alternative.

## Parameter, capacity, and optimization cautions

A4–A10 match declared parameter counts, but A4/A5 include disconnected pads, and some controls use constant or masked inputs. Declared equality does not imply equal active capacity. Candidate routing changes gradient flow and training dynamics even when parameter counts match. The final B6/B10 equality cannot be used to resolve this because B10 was executed with dynamic context. More generally, the result cannot isolate benefits from fixed source diversity, global weighting, the router, or candidate-conditioned routing with the current control set.

## Conclusion and claim boundary

**Architecture:** partially supported as a specific R/G/P residual fusion architecture that outperforms NCNC on two datasets and loses on CiteSeer. Keep dataset scope explicit.

**Routing mechanism:** unresolved. The only final-test contrast directly comparing dynamic to fixed fusion is not Holm-significant on any dataset; the repeated-GRAPH validation comparison is nearly tied on PubMed and does not replicate on historical new validation seeds; D7 is invalid. Router weights are descriptive, not causal attribution.

Do not claim a necessary adaptive router, a newly established routing principle, general complementarity, or cross-dataset robustness. Use DSR as an evaluated architecture instance and report its unresolved mechanism.

Source: result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_6_DSR_ABLATION.csv, result/PAPER_FINAL_EXPERIMENTS/03_MAIN_RESULTS/CONFIRMATORY_MRR_CONTRASTS.csv, HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py, HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py, and PAPER_PREP/R_HSPE_DSR_MANUSCRIPT_V2/audit_sources/DSR_V32/DECISION_CORRECTION.md.
