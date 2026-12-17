# PAPER_V3_P0_REMEDIATION_01 — final report

## Disposition

**Scientific correction: complete. Markdown, LaTeX, Figure 5 exports, and the 17-page PDF are built and visually checked. DOCX is blocked because the approved dependency loader is unavailable in this session.** The sole P0 found in the mandatory source dispatch audit is D7/B10/A10. The original values and artifacts remain intact; the invalid arm is removed from the revised paper's Table 5 and Figure 5 and is not used as method evidence. No training, test re-evaluation, or test-array access was performed for V3.1. R-HSPE and DSR source/methods remain frozen.

The original V3 bundle was not overwritten. V3.1 sources and audit records are in this directory. `MANUSCRIPT_V3_1.pdf` was compiled with bundled Tectonic, rendered to 17 page images, and visually reviewed, including the affected Figure 5/Table 5. Final file hashes are recorded in `tables/PROVENANCE_V3_1.md`.

## Root cause

The locked intervention required a zero six-coordinate router input for D7/B10/A10. The campaign worker set the variant to B10, but the patched router branch checked only for the literal label D7. As a result, the actual B10/A10 arm read candidate-specific context just like full DSR. The exact stored pair audit found equality for 30/30 dataset-seed pairs in metrics, score arrays, router arrays, losses, traces, and checkpoint tensors. This equality is explained by the same executed computation and provides no evidence about constant context.

## Control audit

The full M0–M3, R0–R8, and D0–D12 dispatch map is in `CONTROL_DISPATCH_AUDIT.md`. It compares locked label, actual arm, intervention branch, effective features, router inputs, and result identity. D7 is the only P0 dispatch defect found. R2/R5 are duplicate count ablations, not independent replications. D3–D5 are output-contribution masks under the unchanged three-way router, not a renormalized reduced-expert router. Repeated GRAPH remains close to DSR on two validation datasets, prior new-seed validation did not reproduce a positive candidate-router advantage, and active capacity is not fully equal despite some equal declared counts.

The core validation inventory has 750 unique result records (25 unique arms × 3 datasets × 10 seeds). All 750 were previously checked for completion, five epochs, source/arm/dataset/seed, checkpoint, inputs, and metric consistency. Thirty-six master-ledger rows retain the earlier campaign hash while their run manifests use the later hash; the protocol-preserving patch audit states that saved validation logits/checkpoints were reused and model/sampler/training protocol were unchanged. This append-only provenance issue is disclosed, not repaired by rewriting history.

## Claim changes

- R-HSPE is described as a specific candidate-local hyperedge-pair residual. Cora and PubMed MRR gains and CiteSeer negative transfer are retained. Joint count removal has the most consistent tested validation sensitivity, but separate count/rank/pooling mechanisms are not causally established.
- DSR is described as a specific R-HSPE/GRAPH/PBD residual mixture over NCNC. Its PubMed advantage over fixed fusion remains suggestive but not Holm-significant (Δ=.004485, 9/10 paired wins, 95% paired bootstrap CI [.001841,.007184], adjusted p=.058594). No universal routing benefit, necessity of candidate context, or new general routing principle is claimed.
- Link-MoE is explicitly acknowledged as direct prior art for candidate-pair-conditioned link predictor mixtures. No priority claim is made.
- Negative CiteSeer transfer and reused-validation selection bias remain visible.

## Artifacts

- Revised `manuscript.md`, `main.tex`, and preserved `references.bib`.
- Revised Table 5 and Figure 5 only; other copied results/figures/tables retain V3 source values.
- Figure 5 PDF, SVG, and 600-dpi PNG rebuilt from saved validation CSVs, with source CSV and generator retained.
- D7 correction notice, full dispatch audit, contribution/claim evidence matrices, V3-to-V3.1 changelog, scientific QA, submission risks, and handoff.
- `MANUSCRIPT_V3_1.pdf`: built (17 pages), bibliography resolved, and visual review passed; the final TeX log has no LaTeX/layout/missing-glyph/reference warnings.
- `MANUSCRIPT_V3_1.docx`: not generated because the Codex workspace dependency loader/runtime required by the documents workflow is not exposed in this session. No unapproved substitute converter was used.

## Release status

The scientific P0 is resolved by evidence exclusion; no second P0 was found. PDF build and visual inspection passed. Do not describe the package as venue-ready until the DOCX has been generated and visually checked in the approved document runtime and journal-specific formatting/references have been reviewed.

