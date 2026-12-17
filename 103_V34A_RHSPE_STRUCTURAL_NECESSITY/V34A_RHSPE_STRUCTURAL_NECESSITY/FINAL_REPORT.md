# V34A — R-HSPE structural necessity and graph reducibility

## Final classification: `FULL_CONTEXT_GAIN_EXPLORATORY`

- Predictive status: **EXPLORATORY**. Representation status: **DISTINCT_FROM_TESTED_LOW_ORDER_SUMMARIES_BUT_GRAPH_DERIVED**.
- Mechanism status: **EXPLORATORY**. Novelty status: **NOT_ESTABLISHED; exact novelty not demonstrated by performance; literature coverage is targeted and non-systematic**.
- Source verification: **PASS with remote runtime snapshot caveat**; workspace DCDLP-main. Frozen R-HSPE/DSR and V3.1 are unchanged.
- Historical final-test arrays/labels accessed: **NO**. Historical final-test reevaluation: **NO**.

## Main discovery and confirmation evidence

| Dataset | C1−C2 ΔMRR | C1−C4 ΔMRR | C1−C7 ΔMRR | C1−C5 ΔMRR | 20-epoch C1−C2 | 20-epoch C1−C4 |
|---|---:|---:|---:|---:|---:|---:|
| cora | 0.001486 ± 0.007030 (1/3) | -0.005335 ± 0.007522 (1/3) | 0.005097 ± 0.002422 (3/3) | 0.015581 ± 0.018943 (2/3) | 0.008233 | 0.003042 |
| pubmed | -0.001980 ± 0.005409 (1/3) | -0.012139 ± 0.008455 (0/3) | -0.008353 ± 0.009493 (1/3) | 0.013215 ± 0.006885 (3/3) | -0.000113 | -0.001809 |
| citeseer | 0.018053 ± 0.013739 (3/3) | 0.019501 ± 0.017091 (2/3) | 0.010490 ± 0.007101 (3/3) | 0.184342 ± 0.072288 (3/3) | 0.006964 | 0.001707 |

Complete per-arm metrics (MRR, CE, Hits@10/20, ROC-AUC, AP), paired seed results and run/checkpoint metadata are in `04_DISCOVERY/PHASE_A_RESULTS.csv`, `04_DISCOVERY/PHASE_A_PAIRED_CONTRASTS.csv`, `05_CONFIRMATION/` when reached, `06_ROBUSTNESS/`, and `MASTER_V34A_LEDGER.csv`. Tables are in `09_TABLES/`.

## Required interpretation

1. **Raw-star support counts from weighted projection:** `S equals the count of distinct shared supports under the candidate-masked weighted two-section`. Off-diagonal multiplicity follows `m(x,w)=2A[x,w]+(A²)[x,w]` after target masking.
2. **R-HSPE token count:** `T equals the sum of weighted multiplicity products over shared supports and equals frozen R-HSPE token_count`; it is T, the multiplicity-product sum, and equals the token multiset cardinality.
3. **Rank-pair reconstruction:** exact. The independently built `source_tokens.npy` and `graph_tokens.npy` have matching SHA-256 hashes in all 9 train/discovery/confirmation caches (Cora, PubMed, CiteSeer; 524,802 candidate rows total); each file also matches its cache metadata, and the graph reducibility toy/candidate audit passes. The original `rank_reconstruction_exact=false` was a report-generation bug: it compared C1 and C6 training metric dictionaries for equality, which does not test feature reconstruction. Training metrics and checkpoints were not changed.
4. **Full vs count-only:** see the per-seed Phase A contrasts and Phase B corrected statistics; positive means without Holm significance are not confirmatory evidence.
5. **Full vs weighted projection:** see C1−C4 paired contrasts for every dataset in the Phase A/Phase B CSVs.
6. **Full vs nonlinear count control:** C7 has 203 active added parameters, compared with the frozen R-HSPE 75 declared/51 active paths; C1−C7 is reported independently.
7. **Residual rank-pair variation:** `01_THEORY/STRUCTURAL_COUNTEREXAMPLES.json` gives verified same-S/T/degree/CN/AA/RA/P3 signatures with different rank-token multisets when found; `02_FEATURES/*/diagnostics.json` reports bucket-conditional descriptor variance.
8. **Most reliable predictive component:** determined from cross-dataset paired results in `04_DISCOVERY/PHASE_A_ANALYSIS.json`, `05_CONFIRMATION/CONFIRMATION_STATISTICS.json` and `06_ROBUSTNESS/`; no ranking from historical test is used.
9. **Longer budget:** 20-epoch fixed-final-checkpoint robustness contrasts are in `06_ROBUSTNESS/TRAINING_BUDGET_CONTRASTS.csv`; no best epoch was selected.
10. **Defensible novelty claim:** at most, a candidate-specific, training-ECDF-normalized raw-star size-pair multiset as a compact inductive bias, if results support it. It is entirely graph-derived; novelty is not established and the literature audit is targeted, not systematic.
11. **Paper explanation:** describe R-HSPE as a graph-derived candidate-pair encoding that may help relative to specified low-order controls. Do not describe it as independent hypergraph information or claim that graph projection destroys information in the original graph.
12. **Further Innovation 1 experiments:** only justified if the frozen controls show a reproducible advantage that survives the count, weighted projection, degree profile, C7 capacity control, and longer budget. If not, narrow the claim rather than add variants.

## Statistical resolution

With 5 pairs, a two-sided exact sign-flip p-value has minimum 0.0625; Holm correction over 15 contrasts cannot reach 0.05 under this predeclared design. Report positive confirmation means as performance signals only.

## Reproducibility and integrity

The pretraining technical duplicates passed: maximum duplicated score difference 1.43e-06, metric difference 1.87e-08; tolerances are recorded in `10_AUDIT/DETERMINISM_AUDIT.json`. Checkpoint hashes passed 216/216. Training uses the official V17.3 function with the V17.4 NCNC model/config and fixed V34A negative candidate IDs; target-edge batch masking is unchanged.
The 36-row V3.1 provenance discrepancy is scoped to a DSR ablation table and does not affect reused R-HSPE/NCNC code or V34A references. Its precise audit is recorded in `00_PROTOCOL/SOURCE_AUDIT.md`.

## Artifacts

- Structural derivation and exhaustive/random checks: `01_THEORY/GRAPH_REDUCIBILITY_THEORY.md`, `01_THEORY/GRAPH_REDUCIBILITY_AUDIT.json`.
- Candidate features and distributions: `02_FEATURES/FEATURE_DEFINITIONS.md`, `02_FEATURES/FEATURE_HASHES.json`, per-dataset `diagnostics.json`.
- Capacity and implementation: `03_CONTROLS/ACTIVE_CAPACITY_AUDIT.json`, `03_CONTROLS/CONTROL_IMPLEMENTATION_AUDIT.md`.
- Six publication figures in SVG/PDF/PNG: `08_FIGURES/`; tables in CSV/Markdown/LaTeX: `09_TABLES/`.
- Literature and hard-negative design: `07_LITERATURE/PRIOR_ART_EXACT_COMPARISON.md`, `06_ROBUSTNESS/HARD_NEGATIVE_FEASIBILITY.md`.
- No V34B, manuscript edit, test run, or rescue training was started.
