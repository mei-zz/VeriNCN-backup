# V4.2 revision notes

Source: `09_论文机制修订V4_1/manuscript.md` (V4.1). This is a **working draft**, not a submission-ready PDF. No original V4.1 file was modified; this is a copy with edits.

## What changed in V4.2

1. **Abstract**: added the 210-run 20-epoch budget result, the Cora/PubMed vs CiteSeer contrast-specific boundary, and the explicit short-budget caveat.
2. **§5.1**: added the 210-run validation-only 20-epoch study (seven arms, ten seeds, three datasets; fixed-candidate-pool extension); added the 60-run capacity-matched routing follow-up; updated the trajectory count to 1020 (630 formal + 120 mechanism + 210 budget + 60 capacity). Added the host training configuration (hidden width, batch, LRs, dropout, no weight decay/early stopping).
3. **§5.2**: added the external-baseline scope statement: only LPFormer is a protocol-clean external test reference; CN/AA/RA and NCN are validation-only; no SEAL/BUDDY/ELPH/Neo-GNN/GCN/GAE baseline under the same 1:20 protocol.
4. **§5.3**: added the discrete-resolution note: with ten seeds, the exact sign-flip minimum p is 0.00195; Holm over 18 tests gives 0.035156. Equality of adjusted p-values is a resolution artifact, not identical evidence.
5. **§6.1**: moved LPFormer out of the five-epoch Table 3 into a separate Table 3b; Table 3 now contains only five-epoch host rows.
6. **§6.2**: added query-level improved/tied/worsened percentages and improver:worsener ratios from the stored test score arrays; labeled descriptive.
7. **§7.2**: added 20-epoch count/fixed-fusion results, the exploratory B2 fixed fusion vs B3 DSR test (Cora −0.000073, 5/10, p=0.875; PubMed −0.004485, 1/10, p=0.0117; CiteSeer −0.004068, 2/10, p=0.205), and the 20-epoch capacity-matched ROUTER_SHUFFLE_CONTEXT / GLOBAL_CAP_CONTEXT controls. No capacity-matched routing contrast is Holm-significant.
8. **§7.5 (new)**: training-budget sensitivity. Table 9 gives 5→20 epoch validation MRR for seven arms; Table 9b gives the complete model at 20 epochs minus DSR/D_COS/fixed/count; Table 9c gives the capacity-matched routing controls. Added the LPFormer validation-budget comparison (epochs 5/20/100) and the fixed-candidate-pool limitation.
9. **§9**: added the budget-dependence paragraph, the capacity-matched routing boundary, and the external-baseline boundary; narrowed the I3 claim and the "consistent increment" wording.
10. **§10**: added the short-budget test + budget-sensitivity + capacity-matched routing conclusion.
11. **Authorized 20-epoch test pass**: added Table 3c (nine-arm 20-epoch test MRR), Table 4b (complete model minus controls, 21-test Holm), §6.2/§6.3/§7.2/§7.5/§9/§10 test-level results. Complete model 20-epoch test MRR = 0.815154/0.941374/0.912040; +0.0799/+0.0399/+0.0266 over five epochs (10/10; Holm 0.0293); full−D_COS significant on all three (10/10; Holm 0.0410); full−DSR positive on all three but Cora not Holm-significant (0.0547); full−COUNT n.s.; capacity-matched routing n.s.; complete model above the 100-epoch LPFormer test reference on all three, with different budget/PPR/masking conventions. Test-score count is 780 checkpoint scores (510 original + 270 20-epoch); training trajectories remain 1020.
12. **CN/AA/RA deterministic test pass**: added Table 3d; test MRR 0.468820/0.481154/0.480205 on Cora, 0.344143/0.345482/0.345369 on PubMed, 0.401002/0.402467/0.402467 on CiteSeer. Training-adjacency only; no seeds; raw-score CE is not calibrated; test labels used only for metrics. The external boundary now reads LPFormer + deterministic CN/AA/RA; NCN remains validation-only.

## Numeric provenance

- 20-epoch results: `10_后续实验_20261017/budget20/server_results/reports/RESULTS.json`, `ALL_PER_SEED_METRICS.csv`, `FINAL_REPORT.md`.
- Capacity-matched routing: `10_后续实验_20261017/cap20/RESULTS_SUMMARY_ZH.md`, `server_results/reports/RESULTS.json`, `ALL_PER_SEED_METRICS.csv`, `FINAL_REPORT.md`; 60/60 complete, validation-only.
- 20-epoch test: `10_后续实验_20261017/test20/RESULTS_SUMMARY_ZH.md`, `server_results/reports/RESULTS.json`, `ALL_PER_SEED_TEST_METRICS.csv`, `FINAL_REPORT.md`; 270/270 complete, one authorized second pass; test reuse.
- CN/AA/RA test: `10_后续实验_20261017/classical_test/server_results/reports/FINAL_REPORT.md`, `CLASSICAL_TEST_METRICS.csv`, `results/RESULTS.json`; deterministic, training-adjacency only, one authorized pass.
- LPFormer validation budget: `11_论文修订V4_2/analysis/LPFORMER_VALIDATION_BUDGET.md` and `.csv`, computed from the stored LPFormer validation score NPZ. This is validation-only; the formal LPFormer test row remains 100 epochs.
- Query-level and B2/B3 statistics: `10_后续实验_20261017/paper_analysis/PER_QUERY_STATS.md`, `per_query_summary.csv`, `b2_vs_b3_summary.csv`.
- External-baseline inventory and gap list: `11_论文修订V4_2/analysis/EXTERNAL_BASELINE_AUDIT.md`.
- Frozen 5-epoch test numbers are unchanged; all edits use those values as-is.

## Pending / not yet included

- The 20-epoch test pass is complete and included; it is a reuse of the original test candidates, not a fresh blind holdout. The fixed-candidate-pool negative schedule remains a limitation.
- CN/AA/RA test is complete and included as deterministic references; CE is raw-score and not calibrated.
- References/BibTeX are still incomplete; the References section is empty, dataset citations and HeaRT/PPR/baseline citations are missing.
- Table numbering is provisional: Table 8 precedes Table 7 in the current source; Table 3b/3c/3d/4b/9b/9c are working labels. A final formatting pass must renumber consistently.
- Figures 3–7 have not been redrawn for the budget/test analysis; Figure 3 still shows the five-epoch test table (with LPFormer) and needs a separate 20-epoch panel or a clear caption.
- No PDF has been compiled; no journal template, author/affiliation/CRediT/competing-interest statements, or code/data URL has been added.
- NCN is still validation-only; no modern external neural baseline (SEAL/BUDDY/ELPH/Neo-GNN) has been run. Adding them requires separate authorization/training.

## Verification to run before submission

- Programmatically compare every unchanged 5-epoch test number against the V4.1 manuscript and the 04 source tables.
- Check Table 9/9b values against `budget20/server_results/reports/FINAL_REPORT.md`.
- Recompute MRR from the stored score NPZ for all 17 test configurations (the per-query agent reproduced the published values with max deviation 0).
- Confirm no validation 20-epoch value is mixed into a test table.
