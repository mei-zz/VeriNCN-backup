# Final V3 reviewer audit

## Decision

**SUBMISSION_READINESS: BLOCKED_BY_P0**

The main M0–M3 result table, its stored per-seed metrics, predeclared MRR inference family, and V3 Table 3 all reproduce. The critical defect is isolated to the D7 constant-context validation control: the final wrapper routes B10 through candidate-dependent context, so Table 5 and Figure 5 misidentify the intervention. Do not submit V3 in its current form with D7 represented as a valid constant-context control.

## Principal findings

1. Workspace identity passes through the authorized Git-root/project-path/remote verification fallback. Frozen source fingerprints match experiment records.
2. D7 is an **IMPLEMENTATION_DEFECT**, not an unexplained coincidence, functional equivalence, or result-path duplication. Exact root cause and 30-pair artifact audit: DSR_D7_ROOT_CAUSE_AUDIT.md and D7_ARTIFACT_AUDIT.json.
3. I1 is **PARTIALLY_SUPPORTED** as a concrete candidate-local hyperedge-pair residual with Cora/PubMed gains and negative CiteSeer transfer. Ranks, multiplicity, and single-channel causal mechanisms remain unestablished.
4. I2 architecture is **PARTIALLY_SUPPORTED** versus NCNC on Cora/PubMed, with negative CiteSeer. I2 adaptive-routing mechanism is **UNRESOLVED**: the key D7 control is invalid, D8 is close, historical repeated-GRAPH replication failed, and M3−M2 survives no Holm-adjusted test.
5. Main statistical recomputation: PASS. Numerical/table-source audit: PASS for M0–M3 and all eight table CSV provenances. The D7 semantic label is the principal scientific inconsistency.
6. Novelty: R-HSPE is implementation-specific; DSR has high overlap risk with Link-MoE and should not be called a new general routing principle.
7. External methods SEAL, BUDDY, Neo-GNN, and LPFormer have no compatible frozen results and are submission risks for broad comparative claims. No incompatible scores were inserted.
8. Figures/tables render and trace to sources. Figure 5 inherits invalid D7; Figure 7 has minor label crowding. No data or artwork was regenerated.

## Main statistical result

MRR M1/M2/M3 exceed M0 on Cora and PubMed under the frozen test protocol. All three augmented variants are below M0 on CiteSeer. PubMed progression is 0.8294 → 0.8593 → 0.8647 → 0.8692. M3−M2 on PubMed is +0.004485, 9/10 wins, paired bootstrap 95% CI [.001841,.007184], Holm p=.058594; it is suggestive and not significant after correction.

## Required next step

Perform only the targeted manuscript revision in SUBMISSION_REVISION_PLAN.md: withdraw D7 as valid mechanism evidence, preserve its historical files unchanged, bound I1/I2 claims, retain negative CiteSeer transfer, and improve prior-art wording. No retraining is required for this narrower revision; any replacement D7 experiment requires separate approval. Do not rewrite V3 as part of this audit.

See the C2C handoff for the exact status fields and deliverable index.
