# Changelog — V3 to V3.1

V3.1 is a targeted evidence correction. The original V3 directory and all experiment artifacts remain unchanged.

## Changes

1. Removed the invalid constant-context D7/B10/A10 result row from the manuscript DSR ablation Table 5 and its Figure 5 data/rendering. No replacement run was performed.
2. Updated the abstract, Results, Discussion, Conclusion, and figure/table captions to remove any interpretation of D7 as a valid mechanism control. DSR routing-specific claims remain suggestive/unresolved.
3. Rebuilt Figure 5 from the saved validation CSVs. It contains nine R-HSPE arms and twelve valid DSR arms, with the same source values for all retained rows; R2/R5 remain visible and are identified as duplicate implementations, not replications.
4. Updated the contribution–evidence matrix and added the D7 correction notice, control dispatch audit, claim–evidence matrix, scientific QA, and submission risk status.
5. Retained the Link-MoE comparison, dataset-specific R-HSPE/DSR evidence, negative CiteSeer transfer, and the PubMed M3–M2 Holm-adjusted p-value of .058594.
6. Preserved original Table 3/main-result numbers, paired-seed inference, V3, original D7 files, and the append-only experiment ledger.

## No changes made

- No R-HSPE or DSR method/code was modified.
- No training, forward evaluation, test re-evaluation, or test-array inspection was performed for V3.1.
- No historical metric, checkpoint, ledger, or V3 source was edited.

## Artifact formats

Markdown and LaTeX sources are revised. Figure 5 is exported as PDF, SVG, and 600-dpi PNG. The manuscript PDF is built using the bundled Tectonic compiler if compilation succeeds. DOCX creation and render verification are blocked because the Codex workspace dependency-loader/runtime is not exposed in this session; the document skill does not permit substituting an unapproved system converter. This is an environment limitation, not a completed DOCX deliverable.

