# Scientific and document QA — V3.1

## Scientific checks

- [x] D7 root cause matches campaign source, locked labels, and exact existing pair audit.
- [x] D7 removed from manuscript Table 5/Figure 5 evidence; historical artifacts untouched.
- [x] M0–M3 values and paired inference retained unchanged from frozen result files.
- [x] CiteSeer negative transfer remains in abstract, results, discussion, conclusion, and Table 3.
- [x] PubMed M3−M2 remains described as suggestive, not Holm-significant (adjusted p=.058594).
- [x] R2/R5 called one duplicate count-ablation control, not two replications.
- [x] D8 repeated-GRAPH near-tie, prior seed replication result, active-capacity limitation, and validation reuse are stated.
- [x] Candidate-conditioned link mixture precedent (Link-MoE) is addressed without a novelty-priority claim.
- [x] Other M/R/D label mappings, source branches, router inputs, and saved records audited; no second dispatch defect found.
- [x] No raw test result arrays read or test evaluation performed in this remediation. The manuscript accurately states the historical final experiment previously opened test once.

## Numerical and source checks

- [x] V3.1 Table 5 has 36 rows: 12 retained arms for each of three datasets; D7/B10 absent.
- [x] Figure 5 source has 36 DSR rows and excludes B10; R-HSPE panel has 27 rows (9 arms × 3 datasets).
- [x] Figure 5 generated from the retained source CSVs; displayed range ±0.030053 covers the maximum absolute plotted difference.
- [x] Main table source/provenance copied from frozen V3; main metrics were not regenerated or modified.
- [x] V3.1 table and figure inputs have SHA-256 recorded in `tables/PROVENANCE_V3_1.md`.
- [x] 750 unique core validation rows checked in the original audit; 36 append-only ledger rows carry an earlier runner hash, disclosed in the dispatch audit.

## Document rendering

- [x] `main.tex` compiled with the bundled Tectonic runtime; bibliography processed. Final PDF: 17 pages.
- [x] Rendered PDF pages and visually reviewed the title/abstract, equations, all seven figures and captions, all tables, Table 5, and references. Figure 5 was height-constrained so the full heatmap and its single full caption fit together; the final TeX log has no LaTeX warnings, overfull/underfull boxes, missing glyphs, or unresolved references/citations.
- [x] Citation-key comparison against `references.bib` found no missing entries.
- [ ] DOCX generation and render QA: blocked; the Codex workspace dependency-loader is unavailable to the current tool set. No substitute converter was used.

## Release gate

The P0 scientific defect is resolved by excluding its evidence, with no other control dispatch defect found. PDF build and visual review pass. V3.1 is not to be labeled venue-ready until DOCX generation/render QA is run in an environment with the approved document runtime, venue-specific formatting is applied, and the outstanding submission risks are reviewed.
