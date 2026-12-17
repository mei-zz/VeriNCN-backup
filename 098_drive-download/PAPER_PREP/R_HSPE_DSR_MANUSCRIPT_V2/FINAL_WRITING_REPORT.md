# Final writing report — R-HSPE + DSR manuscript V2

**STATUS: COMPLETE**  
**WORKSPACE: DCDLP-main**  
**SOURCE COMMIT: 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74**

## Deliverables

- `manuscript.source.md`, readable `manuscript.md`, `main.tex`, and `references.bib`.
- `R_HSPE_DSR_MANUSCRIPT_V2.docx` and `R_HSPE_DSR_MANUSCRIPT_V2.pdf`.
- Figure 5 source (`figures/figure5.drawio`, `scripts/make_figure5.py`) and SVG/PDF/PNG exports.
- DSR main result table, full per-seed metrics, paired contrasts, router diagnostics, numerical audit, source/method audit, claim-evidence matrix, limitations, title options, and the curated V32 source bundle.
- `audit_sources/OUTPUT_HASHES.json` records checksums for the principal V2 deliverables.

## Research status

- **Innovation 1 — R-HSPE:** frozen; definition and historical evidence retained.
- **Innovation 2 — DSR:** provisional and performance-supported against the predeclared fixed equal-weight R/G/P mixture on PubMed.
- **Mechanism 2:** partially resolved and exploratory. Routing behavior is descriptive; causal expert specialization and effective-capacity advantage are not established.
- **Innovation 3:** not defined and excluded from current contribution claims.

The corrected V32 arm mapping is used throughout. On independent PubMed seeds 3–7, A6 DSR exceeds A4 fixed equal-weight R/G/P by **+0.00440995 MRR (4/5 wins)**. The actual A7 repeated-GRAPH routed control is a separate arm; A6–A7 is **−0.00137762 (2/5)**. The manuscript does not attribute the A4 result to A7 and does not claim a replicated gain over repeated GRAPH. Cora seed 3–7 results are +0.00046272 vs A4 (2/5) and +0.00190467 vs A7 (3/5), which remain weak/exploratory. PubMed inner validation A6–A7 is +0.00161579 (3/3), explicitly exploratory. Citeseer transfer vs NCNC is +0.00662853 (2/3), presented only as a small signal.

## Integrity boundary

No new model training was run. No test data, test labels, or test result files were opened for this manuscript update. Historical V17.4 test summaries already present in the verified V1 manuscript were carried forward as reported summaries only. R-HSPE, V1, and historical experiment outputs were not modified. The V32 post-training `KeyError('A6')` and recovery from existing scalar JSON are disclosed in the audit material.

## Numerical and source audit

V32 result JSON files are validation-only and complete. Paired contrasts and wins were recomputed from per-seed scalar records; corrected A4/A7 comparisons were checked before writing. The report's status is `DYNAMIC_ROUTING_GAIN=REPLICATED` only for the nominated fixed-mixture contrast; `MULTI_SOURCE_GAIN=EXPLORATORY`. Source hashes and the run manifest are retained in `audit_sources/`.

## Build and layout verification

- DOCX was generated from the manuscript source with editable equations and exported through Word for review. The 31-page Word rendering was checked page by page; no figure caption or table content was visibly clipped.
- LaTeX was compiled with XeLaTeX and BibTeX. The final PDF has 38 letter-size pages; the build log has no unresolved citations, missing glyphs, or LaTeX errors. Figure 4 and Figure 5 numbering/captions and the R-HSPE/DSR equations were checked after rendering.
- Dense numeric appendix tables produce a few minor TeX overfull-box warnings. The rendered pages were inspected; a visible novelty-table label collision was corrected and rechecked.
- The working title remains unfinalized; see `TITLE_OPTIONS.md`.