# Final manuscript QA

## Scope and experiment integrity

- Workspace identity verified at the local Git root: `DCDLP-main`; the configured remote points to the `mei-zz/z` repository.
- R-HSPE and DSR are documented from their frozen implementations, final audits, and ledgers.
- New training: **NO**. New test forward pass, scoring, or reevaluation: **NO**.
- The manuscript uses only stored final aggregate/per-seed test CSVs; raw test data files were not opened during manuscript preparation.
- Innovation 1 source and historical outputs were not modified. V1 and V2 manuscript directories were preserved.
- Table 3 retains every method, all three datasets, all ten paired seeds, and every stored primary and secondary metric. CiteSeer losses remain explicit.
- Validation-only analyses are labeled. Repeated-GRAPH / repeated-R-HSPE controls and the identical R2/R5 control path are disclosed.
- Final experiment audits and numerical, leakage, completeness, and protocol ledgers were reviewed; all required frozen-bundle audit statuses are PASS.

## Content, claims, and references

- All requested sections are present: Abstract, Introduction, Related Work, Preliminaries, Proposed Method, Experimental Setup, Main Results, Ablation Studies, Robustness and Efficiency, Discussion and Limitations, and Conclusion.
- R-HSPE and DSR have full mathematical definitions, target masking, parameter counts, path-branch dispersion, router-state standardization, and scoring equations.
- The architecture proposals are separated from mechanisms supported by experiments.
- The PubMed progression is exact: 0.8294 → 0.8593 → 0.8647 → 0.8692.
- DSR versus fixed fusion on PubMed is described as suggestive and not Holm-significant (adjusted p=0.058594).
- Negative CiteSeer transfer appears in the abstract, results, table, figure, and limitations.
- No unavailable external baseline score is invented. External baselines without compatible final-protocol results are labeled NR.
- References were cross-checked against primary venue or publisher records. Link-MoE is disclosed as direct prior-art risk; no priority or novelty claim is made.

## Figures and tables

- Figures 1–7 are supplied as PDF, SVG, and 300-dpi PNG; Figures 1–2 also include editable draw.io sources.
- Figure 3 plots the frozen per-seed results; Figure 4 plots all paired seed differences; Figures 5–6 are validation-only diagnostics; Figure 7 reports only the measured cost fields.
- Tables 1–7 have compact manuscript versions and complete source CSVs. Table 3 labels every dataset for every MRR row; per-seed values remain in the source file.
- Table source hashes and paths are recorded in `tables/PROVENANCE.md`.

## Document rendering and visual QA

- DOCX export: Microsoft Word 2021 native PDF export, Letter page size, 25 pages. The 25 pages were rasterized at 96 dpi; the full contact sheet and selected pages were inspected at original size. The first row of all 20 Word tables repeats across page breaks, and the table section starts on a new page.
- PDF export: XeLaTeX + BibTeX, Letter page size, 17 pages. All pages were rasterized at 96 dpi; the full contact sheet and selected table/figure pages were inspected at original size.
- Figures, equations, tables, references, and page breaks render. No missing citations or bibliography entries were reported.
- The bundled `render_docx.py` route could not run because `pdf2image` is absent, and LibreOffice is not installed. Word-native PDF export was used and visually checked instead.
- XeLaTeX completes with no overfull/underfull box, undefined citation, or bibliography warning in the final pass. The only LaTeX notice is the template's obsolete `fixltx2e` compatibility-package warning. The multiline P3/P4 definition was visually checked on rendered page 5.

## Submission readiness limits

- This is a venue-neutral full draft, not a venue-formatted submission. Target-venue page limits, template compliance, author metadata, and final bibliography style still require venue selection.
- CiteSeer negative transfer, iterative validation reuse, only three fixed datasets, the fixed 1:20 sampled ranking protocol, lack of protocol-compatible external test baselines, and the nonsignificant DSR-vs-fixed-fusion PubMed contrast remain material scientific risks and are reported rather than hidden.
