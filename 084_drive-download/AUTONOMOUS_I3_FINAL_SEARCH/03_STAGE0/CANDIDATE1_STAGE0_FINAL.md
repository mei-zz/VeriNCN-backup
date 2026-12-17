# Candidate 1 — Stage 0 absorption result

**State:** COMPLETE_DIAGNOSTIC  
**Candidate:** pairwise products of frozen DSR R/G/P scalar expert logits  
**Training:** none  
**Validation/test access:** none  
**Workspace:** DCDLP-main

## Definition

For each expert logit, use train-candidate-only standardization and (z_k=\tanh((r_k-\mu_k)/\sigma_k)). The three fixed candidate features are (z_Rz_G, z_Rz_P, z_Gz_P). The proposed extension would add a learned three-coefficient residual over these terms.

## Results

The table reports the product standard deviation, fraction of distinct rounded-to-1e-6 values, correlation with the frozen M3 score, out-of-fold R² from a fixed degree-2 ridge surrogate using the six router-context coordinates plus M3 score, and residual MSE as a fraction of product variance.

| Dataset | Product | Unique candidates | Product SD | Distinct fraction | Corr. with M3 | OOF R² | Residual variance proxy |
|---|---|---:|---:|---:|---:|---:|---:|
| cora | R_G | 427,269 | 0.2142 | 0.0458 | 0.758 | 0.9717 | 2.826% |
| cora | R_P | 427,269 | 0.1858 | 0.0257 | 0.828 | 0.9894 | 1.061% |
| cora | G_P | 427,269 | 0.1770 | 0.0062 | 0.850 | 0.9910 | 0.896% |
| pubmed | R_G | 3,769,133 | 0.2047 | 0.0302 | 0.458 | 0.9810 | 1.898% |
| pubmed | R_P | 3,769,133 | 0.1371 | 0.0023 | 0.316 | 0.9890 | 1.100% |
| pubmed | G_P | 3,769,133 | 0.1330 | 0.0028 | 0.337 | 0.9906 | 0.941% |
| citeseer | R_G | 377,857 | 0.1536 | 0.0048 | 0.788 | 0.9890 | 1.098% |
| citeseer | R_P | 377,857 | 0.1109 | 0.0005 | 0.616 | 0.9986 | 0.142% |
| citeseer | G_P | 377,857 | 0.1110 | 0.0015 | 0.619 | 0.9987 | 0.135% |

Every product exceeded absolute magnitude 1e-3 on 100% of candidates. Endpoint-swap maximum absolute error was exactly 0 for all three router weights and expert outputs in every dataset. The full candidate counts were Cora 427,269; PubMed 3,769,133; CiteSeer 377,857.

## Scientific interpretation

The products are nonconstant and mathematically enlarge the fixed additive DSR function class. The independent theory review supplies an exact score-fiber witness for that algebraic distinction. On the observed in-sample candidate populations, however, the fixed degree-2 surrogate predicts 97.17%–99.87% of product variance; only 0.135%–2.826% remains as out-of-fold residual MSE. Several products also have low rounded distinct-value coverage. This is not a formal conditional-independence result: it only evaluates this specified surrogate and this training-visible population.

The closest mathematical family is already-standard second-order/polynomial interaction decoding, including factorization-machine interactions. The project also contains a learned bilinear interaction between degree and common-neighbor branches. Therefore the current candidate has high prior-art overlap and no evidence that its small residual geometry is label-relevant. No Phase 1 training is justified as an Innovation 3 claim from this screen. The candidate remains an unvalidated decoder ablation idea, not a discovered innovation.

## Scope and limitations

- Checkpoints are the fixed seed-0, five-epoch B6/A6 models. No validation score, label, or test artifact was loaded.
- The candidate set consists only of unique training-feature-cache keys. The frozen checkpoint was trained on that graph, so this is in-sample geometry.
- OOF splits hash candidate keys, and each fold fits its own scaler and ridge coefficients. The score is a representation-absorption probe, not blind confirmation.
- No predictive metrics, capacity-matched training controls, replication, or independent confirmation exist for this candidate.
- Stage 0 used frozen train-only cache files read-only. All new code, logs, and reports remain within `AUTONOMOUS_I3_FINAL_SEARCH/`.

## Provenance

See [protocol](CANDIDATE1_ABSORPTION_PROTOCOL.md), [raw structured results](CANDIDATE1_ABSORPTION_RESULTS.json), the fetched remote attempt logs, and the local/remote source hash table embedded in the JSON. The initial package-finalization error was a stale source-copy path after all dataset results had already been persisted; it did not affect the computations.
