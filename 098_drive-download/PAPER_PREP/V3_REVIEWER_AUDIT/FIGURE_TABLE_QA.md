# Figure and table quality review

## Figures

| Figure | Data/caption audit | Visual/presentation review | Required action |
|---|---|---|---|
| 1 | Schematic of candidate-local hyperedge-pair incidence; caption says schematic and target absent. | Editable draw.io and PDF/SVG/PNG retained; the graphic is conceptual, not a measured sample. | None. Preserve “schematic” language. |
| 2 | Host, R/G/P residual slots, six-value router, weighted residual, and frozen declared counts align with the described architecture. | Formats render; caption correctly warns declared equality is not effective-capacity equality. | None beyond claim revisions elsewhere. |
| 3 | Means, seed SDs, and individual final-test seed values trace to frozen main CSV. | Labels and dataset grouping readable. | None. |
| 4 | Paired M1−M0 and M3−M2 seed differences trace to paired records; all ten seed points are retained. | Paired nature and small n are stated; some point overlap is expected. | Optional: lightly jitter/annotate overlap if target venue requires. |
| 5 | Uses validation-only R-HSPE and DSR table CSVs. D7 is labeled constant context, but final execution was dynamic due to wrapper dispatch defect. | Other control deltas are descriptive. | P0: do not use D7 point as constant-context evidence. In a later approved revision, omit it or mark it invalid; regenerate only from corrected manuscript inputs. |
| 6 | Router weights and token-count bins are descriptive validation diagnostics; source counts are retained. | Caption disclaims causal feature importance; small bins should be read cautiously. | Keep the descriptive disclaimer. |
| 7 | MRR and recorded training time/model size are traced to stored result tables. | Cora/PubMed M2/M3 labels overlap slightly; error bars are seed SD. No test inference or isolated preprocessing cost is shown. | P2: separate labels for venue version; retain limitation that plotted runtime is not full deployment cost. |

## Tables

| Table | Audit |
|---|---|
| 1 | Dataset/split counts map to frozen metadata; no discrepancy found. |
| 2 | Correctly distinguishes protocol-compatible vs NR methods. Ensure “NR” is not read as a zero score; source keeps CN/AA/RA and NCN as validation-only anchors. |
| 3 | All 12 dataset×method rows reproduce frozen means, sample SDs, medians, paired deltas, and secondary means at stored precision. Ten-seed primary metric and negative CiteSeer values are retained. |
| 4 | Validation-only ablations; R2 and R5 are exact duplicate source transformations and produce identical per-seed values. The manuscript already notes this; count as one effective control. |
| 5 | Numeric values accurately copy the historical source CSV, but D7’s name/interpretation is false because B10 executed dynamic context. P0. Do not silently change historical values; exclude D7 from mechanism inference pending scientific review. |
| 6 | Host generalization and three train-derived inner-validation splits are validation-only and identified as directional. All datasets/splits are present. |
| 7 | Parameter/time/memory fields map to frozen efficiency sources; NR timing fields remain explicit. Avoid implying complete end-to-end efficiency. |

## Global checks

- Captions distinguish test results from validation-only diagnostics.
- Main per-seed comparisons remain paired by seed.
- MRR is labeled primary; other metrics are secondary.
- Figures 1–2 are schematics; Figures 3–4/7 are test; Figures 5–6 are validation diagnostics.
- All tables and figure formats are present. Existing rendering QA reports no clipping or missing math/citations; visual inspection found no clipped figure/table content.
- The only numerical presentation mismatch with scientific meaning is D7's invalid control label. Figure 7's label overlap is a minor P2 readability issue.
