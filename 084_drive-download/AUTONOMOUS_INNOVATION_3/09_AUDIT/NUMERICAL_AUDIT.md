# Numerical Audit — V34A (final)

- Duplicate-run preflight: maximum score absolute deviation `1.4305e-6`, metric deviation `1.8746e-8`; configured tolerance `2e-6`.
- All 216 checkpoint hashes passed; result/checkpoint integrity was checked in the final recovery audit. The ledger has 216 completed scientific runs; 81 Phase A, 90 Phase B, 45 20-epoch robustness.
- Postprocessing defects were report-only: a duplicated C prefix in contrast labels (and consequent empty/NaN derived cells) was corrected from arm-level raw metrics; no model rerun. A separate rank reconstruction flag was corrected using exact feature-file SHA-256 comparisons, not model metric equality. The original generated summaries/reports are retained under `*_GENERATED_PRE_RANK_AUDIT.*`.
- Exact raw-star graph reconstruction/toy audit passed. All 9 source/graph token array pairs are byte-identical and match metadata hashes, total 524,802 candidate rows. Audit file: V34A `10_AUDIT/RANK_RECONSTRUCTION_REPORT_CORRECTION.json`.
- PyTorch warned when wrapping a read-only mmap-backed NumPy array as a tensor; the code path is read-only. No nonfinite experimental metric or duplicate scientific record was found in V34A numerical audits.
