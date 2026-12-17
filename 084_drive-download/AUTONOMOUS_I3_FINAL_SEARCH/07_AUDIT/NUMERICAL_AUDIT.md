# Numerical audit

## Stage 0 diagnostic values

The only new numeric computation in this task was a label-blind, inference-only absorption diagnostic. It computed expert-score products, endpoint-swap errors, and fixed five-fold hash-partitioned ridge-surrogate statistics on training-feature-cache keys. It did **not** compute link-prediction metrics.

- Dataset candidate counts: Cora 427,269; PubMed 3,769,133; CiteSeer 377,857.
- Endpoint-swap max absolute error: exactly 0 for router weights and expert scores in all datasets.
- Each of the nine products exceeded absolute magnitude 1e-3 on 100% of rows.
- OOF surrogate R² range: 0.971740–0.998655.
- Residual MSE / raw product variance range: 0.135%–2.826%.
- Exact per-product values and input provenance: `03_STAGE0/CANDIDATE1_ABSORPTION_RESULTS.json` and `03_STAGE0/CANDIDATE1_STAGE0_FINAL.md`.

The surrogate folds hold out rows from the surrogate fit only; the frozen DSR checkpoint itself was trained on the same training graph. These numbers therefore describe in-sample model representation geometry, not held-out model predictions, conditional independence, or predictive performance. No MRR, CE, Hits@10, Hits@20, AUC, paired difference, confidence interval, parameter delta, or candidate runtime was measured for an I3.

## Integrity and limits

The report assembler validated the frozen protocol hash and selected local/remote source hashes. The Stage 0 execution used script SHA-256 `11a533b0c4c053fa5adcbca196a92df0f527966419fdd3cca017da8ed1643c14`; the currently corrected local packaging script has SHA-256 `87881e63c9c267d23e13005aee443ed6a25d626804f2248ce7fc81f5a30b32e4`. The executed calculation code was not changed in the corrective packaging edit; the corrected script was not rerun. Detailed provenance is in the JSON artifact and fetched remote logs.

Historical figures appearing in requested source documents remain quotations of existing reports; they are not new calculations. No raw historical test data, labels, predictions, or per-example outputs were opened. See `LEAKAGE_AUDIT.md` for the aggregate-text disclosure.