# Contribution and evidence map — V3.1

## Contribution 1 — R-HSPE candidate-specific hyperedge-pair residual

**Architecture.** The frozen R-HSPE forms a target-masked multiset of endpoint-role incident-hyperedge pairs around shared supports, applies a shared encoder to symmetric rank-pair descriptors, pools with mean and maximum, appends explicit token/support counts, and adds a zero-initialized scalar correction to NCNC. It is an architecture contribution with a narrow input definition, not a lossless hypergraph representation.

**Final-protocol evidence.** Under the common five-epoch final-checkpoint protocol, M1−M0 test MRR is +0.018057 on Cora (9/10 paired wins; Holm p=.035156), +0.029924 on PubMed (10/10; p=.023438), and −0.019088 on CiteSeer (2/10; p=.058594). This supports dataset-dependent utility on Cora and PubMed and retains the negative CiteSeer transfer result. Test figures/metrics are the one stored authorized final pass; this remediation did not reopen or recompute them.

**Mechanism boundary.** Validation-only R-HSPE component ablations were repeatedly used during development. Jointly zeroing both token and support counts reduces mean validation MRR by .003889, .008123, and .002367 on Cora, PubMed, and CiteSeer. R2 and R5 are code-equivalent and have identical per-seed results, so they are one control. The combined intervention does not identify the effect of either count separately. Rank and pooling effects vary by dataset. These results support only a description of relative component sensitivity, not a causal claim that ranks, cardinality, or an individual count drives the final test gains.

## Contribution 2 — DSR candidate-adaptive structural fusion

**Architecture.** DSR combines three residual branches—R-HSPE, projected GRAPH common-neighbor statistics, and PBD—with a soft router over six symmetric target-masked structural coordinates, then adds the mixture to the NCNC score. The frozen implementation has 225 declared branch parameters plus 83 router/capacity parameters (308 total). The host path is retained and its weights are trained jointly; the host score is not itself routed. DSR is a particular residual-fusion instantiation, not a new general mixture-of-experts principle.

**Final-protocol evidence.** M3−M0 test MRR is +.017839 on Cora (9/10 paired wins; Holm p=.035156), +.039873 on PubMed (10/10; p=.023438), and −.011469 on CiteSeer (2/10; p=.093750). The PubMed sequence M0→M1→M2→M3 is .8294→.8593→.8647→.8692. M3−M2 is +.004485 on PubMed (9/10; paired bootstrap 95% CI [.001841,.007184]) but Holm p=.058594. It is suggestive, not confirmatory. Cora's +.000073 is near zero; CiteSeer remains a negative-transfer dataset.

**Mechanism boundary after D7 correction.** The locked D7/B10/A10 constant-context treatment did not occur: the campaign wrapper checked for the literal label D7 while the worker supplied B10. The arm therefore retained candidate-dependent context and cannot support any constant-versus-candidate-context inference. It is removed from V3.1 Table 5 and Figure 5; the historical artifacts remain preserved. The remaining DSR controls are valid within their intervention scope, but are validation-only and repeatedly examined. Repeated GRAPH is nearly tied with full DSR on Cora/PubMed and higher on CiteSeer; prior V32 independent-seed validation did not reproduce a positive candidate-router advantage. Disconnected pads and constant/inactive dimensions mean matching declared counts is not full functional-capacity matching. Routing mechanism and adaptive-routing superiority remain unresolved.

**Prior art.** Link-MoE (NeurIPS 2024) directly combines multiple GNN link predictors based on candidate-pair information. DSR's distinction is its particular R-HSPE/GRAPH/PBD residual mixture over NCNC. No priority or “first candidate-adaptive routing” claim is made.

## Contribution 3 — controlled evaluation and limitations

The paper reports the common M0–M3 protocol, paired seeds, predeclared MRR inference, test/validation separation, validation-only component diagnostics, repeated-feature controls, host transfer, split robustness, and measured costs. This is an empirical evaluation contribution, not a third algorithm. Results support gains on two datasets, a negative transfer case, suggestive PubMed fusion increment, and unresolved mechanism/novelty.

## Traceability

- Final main results and per-seed metrics: `result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_3_MAIN_RESULTS.csv`.
- R-HSPE ablations: `TABLE_5_RHSPE_ABLATION.csv`.
- DSR ablations: `TABLE_6_DSR_ABLATION.csv`; V3.1 retained-row subset and figure inputs are separately hashed in `tables/PROVENANCE_V3_1.md`.
- Host transfer, split robustness, efficiency: `TABLE_7_HOST_GENERALIZATION.csv`, `TABLE_9_SPLIT_ROBUSTNESS.csv`, and `TABLE_8_EFFICIENCY.csv`.
- Frozen protocol, execution, leakage and numerical audits: `result/PAPER_FINAL_EXPERIMENTS/00_FREEZE/`, `12_AUDIT/`, and `PAPER_PREP/V3_REVIEWER_AUDIT/`.
- D7 cause and exact pair artifacts: `PAPER_PREP/V3_REVIEWER_AUDIT/DSR_D7_ROOT_CAUSE_AUDIT.md` and the linked immutable D7 artifact audit.
- Frozen method definitions: `HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/` and `HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py`.

