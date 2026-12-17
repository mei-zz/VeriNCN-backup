# Final protocol audit

- Workspace identity: DCDLP-main, locally verified Git root and matching remote source hashes.
- Innovation 1: frozen R-HSPE; source was not modified.
- Innovation 2: frozen DSR V32 FINAL.
- Final protocol: 3 datasets; fixed five-epoch final checkpoints; seeds 0–9; 891 validation jobs; 120 final test scores (4 frozen methods × 10 seeds × 3 datasets).
- Validation ledger: 891 unique rows; phase counts `{"FINAL": 750, "NCN_FINAL": 60, "SPLIT_320032": 27, "SPLIT_320033": 27, "SPLIT_320034": 27}`.
- Test gate: one authorized pass after all validation rows; final results say `test_used_for_model_selection=false`.
- Primary metric: MRR. Secondary metrics: CE, Hits@10, Hits@20, ROC-AUC, AP.
- Confirmatory inference: exact two-sided paired sign-flip test over 2^10 assignments, Holm correction across 12 MRR contrasts, 10,000 paired bootstrap resamples, RNG seed 20261007.
- The initial statistical-plan draft stated 100,000 bootstrap resamples; it was reconciled to the authoritative frozen lock (10,000) before test access.
- Baseline comparability: CN/AA/RA are training-graph validation baselines; NCN host results are validation-only; SEAL/BUDDY/Neo-GNN/LPFormer remain NOT_COMPARABLE.
- Efficiency: required five warmups and five measured validation inference passes were conducted for seed 0 per dataset and main method. Test inference wall time and training-process CPU peak RAM were not emitted by the frozen runner and are marked NR.
- Numerical audit: `PASS`.
