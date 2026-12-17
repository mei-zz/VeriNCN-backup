# Figure and table index

## Figures

| Figure | Content | Evidence/source | Formats |
|---|---|---|---|
| 1 | Candidate-specific hyperedge-pair incidence motif; schematic, not a measured instance | Preserved editable V2 draw.io diagram; caption states repeated multiset semantics and candidate masking | PDF, SVG, PNG, DRAWIO |
| 2 | End-to-end R-HSPE + DSR architecture; host path, three residuals, six-value router state, soft mixture | Preserved editable V2 architecture diagram checked against frozen DSR method audit | PDF, SVG, PNG, DRAWIO |
| 3 | Final M0–M3 test MRR means, seed SDs, and individual seed values on Cora, PubMed, CiteSeer | Regenerated directly from the frozen main-results CSV; all ten seed values shown | PDF, SVG, PNG |
| 4 | Paired M1−M0 and M3−M2 per-seed test MRR difference distributions | Frozen paired-delta CSV; boxplots, individual seed points, and means for all ten paired seeds | PDF, SVG, PNG, CSV |
| 5 | R-HSPE ablations and valid audited DSR routing controls; D7 excluded from evidence | Recomputed from frozen R-HSPE/DSR validation CSVs; references R0 and D2; R2/R5 are duplicate controls | PDF, SVG, PNG (600-dpi PNG), source CSVs |
| 6 | Candidate router-weight distribution and means by R-token bin | Final router sample and context-binned CSVs; descriptive validation diagnostic | PDF, SVG, PNG, source CSVs |
| 7 | Final test MRR versus measured training wall time; error bars show seed SD; labels show parameter counts | Recomputed from final Tables 3 and 8; preprocessing/test-inference times omitted as NR | PDF, SVG, PNG, source CSVs |

Every figure is under figures/ and exported as vector PDF/SVG plus PNG. Figure 5 is 600 dpi. Generator inputs and scripts are retained in figures/source_data/ and scripts/. Figures 1–2 are editable draw.io sources.

## Tables

| Table | Content | Full data file | Evidence type |
|---|---|---|---|
| 1 | Dataset and common-protocol statistics | tables/table1_dataset_protocol.csv | Frozen split metadata |
| 2 | External baseline comparability; unavailable scores are NR | tables/table2_external_baselines.csv | Status audit; internal validation-only anchors preserved in source |
| 3 | M0–M3 primary MRR and secondary test metrics | tables/table3_main_results.csv | Final stored test results, 10 seeds; includes raw per-seed metrics |
| 4 | R-HSPE component ablations | tables/table4_rhspe_ablation.csv | Validation-only, retained valid arms, 10 seeds; R2/R5 duplicate control |
| 5 | DSR routing, expert-contribution, shuffle, duplicate-source and router-state controls | tables/table5_dsr_ablation.csv | Validation-only, 12 valid arms per dataset, 10 seeds; invalid D7 excluded, history preserved in audit |
| 6 | NCN host transfer and train-derived inner-split robustness | tables/table6a_host_generalization.csv, tables/table6b_split_robustness.csv | Validation-only |
| 7 | Parameters, train time, GPU memory, inference timing, cache sizes and unavailable fields | tables/table7_efficiency.csv | Frozen-run timing and memory records; NR fields retained |

Reader-formatted tables are in tables/table1.md through table7.md. The table CSVs preserve all original source columns, including per-seed values. `tables/PROVENANCE.md` records the copied V3 sources; `tables/PROVENANCE_V3_1.md` records targeted Table 5/Figure 5 filtering and hashes.
