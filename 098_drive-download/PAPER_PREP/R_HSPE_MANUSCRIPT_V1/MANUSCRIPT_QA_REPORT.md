# Manuscript QA report

Writing-only task; no training, no test inputs, no historical modifications.

| Check | Result | Evidence / limitation |
|---|---|---|
| Workspace identity | PASS | Local Git root DCDLP-main; three required remote/local hashes match; remote deployment lacks Git metadata |
| Source-to-claim mapping | PASS | 260 registry entries; 146 source files; claim matrix and original locators |
| Numerical arithmetic | PASS | Original per-seed means and paired values reconstructed; sample SD used; missing evidence labeled |
| Formulas and implementation | PASS | Actual frozen functions used in executable toy audit; 75 declared parameters; empty-context and rank definitions documented |
| Protocol separation | PASS | Standalone final-10, benchmark best-validation-100, strong-host final-10, factorial final-5 kept separate |
| Bibliographic metadata | PASS | Nine primary-source records verified; exhaustive novelty exclusion not claimed |
| Figures and captions | PASS | Four original vector/PNG figures; editable SVG, three draw.io sources; correct protocol labels and theory boundary |
| DOCX rendering | PASS | 21 pages exported by installed Word, opened readonly; every page visually inspected |
| PDF rendering | PASS | 24 pages compiled by existing MiKTeX; every page visually inspected; no clipped tables or overlapping figures |
| Equation / table references | PASS | 12 numbered equations, six main tables, S1–S5 supplements; LaTeX labels unique; citations resolved |
| Historical preservation | PASS | All 146 hashed source files plus three required source modules unchanged |
| Evidence sufficiency for submission | ISSUES | Mechanism, transfer, exact ablations, selection bias and fine-grained prior overlap remain unresolved |

The packaged DOCX renderer failed because LibreOffice is absent. The installed Microsoft Word export supplied the required visual review instead. Native Codex LaTeX editor/compiler tools were not exposed; the existing installed MiKTeX was used without installing a TeX environment or packages. Draw.io Desktop was absent; diagrams have editable native XML and reproducible vector exports. These fallbacks are recorded in audit/RENDER_AUDIT.json.

The Word and LaTeX documents have different pagination because their equation and table layout engines differ. Both contain the same evidence-grounded content. Word equations are editable OMML (80 inline/display math objects); the 12 display equations are numbered. The neutral layout makes no named-journal compliance claim.

MiKTeX reports nonfatal longtable glue diagnostics; their corresponding pages were inspected and are readable without overlap or clipping. Long tables repeat headers across pages. Some figure-caption prose continues across a page boundary in the neutral LaTeX layout. Venue-specific typesetting remains an author revision item.

No author identity, affiliation, funding or acknowledgment was invented. This is a complete draft for manuscript review, not a submission-ready claim.
