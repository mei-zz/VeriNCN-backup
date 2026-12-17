# V34A Research Review — 2026-10-09

## Decision

V34A is complete and technically interpretable after two report-only repairs. The experiment classification remains `FULL_CONTEXT_GAIN_EXPLORATORY`; there is no I1 mechanism confirmation and no novelty result. Do not modify the frozen R-HSPE/DSR definitions or historical test results.

## Protocol and integrity

- Phase A: 81/81 runs, C0–C8, Cora/PubMed/CiteSeer, seeds 0–2, 5 epochs.
- The preregistered Phase-A gate selected CiteSeer only: C1−C2 mean ΔMRR +0.018053 (3/3 wins) and C1−C4 +0.019501 (2/3).
- Phase B: 90/90 runs, C0/C1/C2/C4/C5/C7, seeds 3–7, all three datasets.
- Discovery-only 20-epoch robustness: 45/45 runs.
- Ledger has 216 scientific runs; all 216 checkpoint hashes pass; every run is validation-only; test-access flags are false. No historical test read or reevaluation.
- R-HSPE, DSR and V3.1 remained frozen. Detached server job ended; GPU is idle.
- The first postprocessor emitted malformed contrast labels and NaNs. The corrected contrasts were recomputed from stored per-arm metrics without retraining; unreconciled output is preserved. See `10_AUDIT/POSTPROCESS_RECONCILIATION.json` and the local recovery audit.
- A second, independent report flag was wrong: `rank_reconstruction_exact` was inferred from exact equality of C1/C6 training metric dictionaries. That is not a test of feature reconstruction. All nine cache pairs (three datasets × train/discovery/confirmation) have byte-identical source and independently graph-built token arrays, each matching its metadata hash: 524,802 candidate rows. The exact graph identity/toy audit also passes. Corrected final files preserve their generated originals. See `10_AUDIT/RANK_RECONSTRUCTION_REPORT_CORRECTION.json`.

## Main discovery and confirmation contrasts (MRR)

| Dataset | C1−C2 discovery, mean (wins/3) | C1−C4 discovery, mean (wins/3) | C1−C7 discovery, mean (wins/3) | C1−C2 confirmation, mean (wins/5) | C1−C4 confirmation, mean (wins/5) | C1−C7 confirmation, mean (wins/5) |
|---|---:|---:|---:|---:|---:|---:|
| Cora | +0.001486 (1) | −0.005335 (1) | +0.005097 (3) | +0.004303 (3) | −0.003997 (1) | +0.003802 (2) |
| PubMed | −0.001980 (1) | −0.012139 (0) | −0.008353 (1) | −0.000251 (3) | −0.006303 (0) | −0.003481 (2) |
| CiteSeer | +0.018053 (3) | +0.019501 (2) | +0.010490 (3) | −0.001626 (2) | −0.007733 (2) | −0.005360 (0) |

All 15 preregistered Phase-B MRR contrasts were Holm nonsignificant. With five pairs the exact two-sided sign-flip p-value floor is 0.0625. C1 does not reproduce its selected CiteSeer advantage: the mean reverses against count control, weighted projection and the nonlinear count arm. C1 loses to weighted projection in all three Phase-B dataset means.

The fixed 20-epoch discovery budget is mixed: C1−C4 means are +0.003042 on Cora (2/3 wins), −0.001809 on PubMed (0/3), and +0.001707 on CiteSeer (1/3). This does not rescue the failed confirmation.

## Interpretation

1. Raw-star support count and token count are exactly recoverable from the candidate-masked weighted projection; off-diagonal multiplicity is `2A + A²` under the stated raw-star convention.
2. Rank-pair tokens are exactly reconstructible from the original visible graph, center degrees, train-fitted ECDF and target mask. R-HSPE is graph-derived, with no independent observation claim.
3. Some token multisets distinguish candidates sharing the tested low-order summary signature, but this descriptive distinction did not yield a replicated advantage over weighted projection or controls.
4. Predictive status: **EXPLORATORY** because the predeclared discovery gate passed on one selected dataset and small positive confirmation means exist. Mechanism status: **UNSUPPORTED against the weighted projection for these experiments**; count-control evidence is mixed and all adjusted tests are nonsignificant. Novelty status: **NOT ESTABLISHED**.
5. R-HSPE may remain a useful graph-derived candidate encoding in the frozen system, but V34A does not support an independent-hypergraph-information claim or a robust I1 mechanism claim. New I1 experiments are not justified without a materially different falsifiable hypothesis.

## Next I3 decision

The result weakens the case for simply adding hierarchy to the flat rank tokens. Before any new model run, test whether support-partition organization is exactly distinguishable and sufficiently variable on real train/discovery candidates; compare to the full enclosing-subgraph/Set Transformer/hypergraph-incidence prior art. In parallel, record V33/CRQ as absent unless an actual run package is found. Preserve the known family B/C/D prior-art and historical-failure constraints. Any I3 run must use M3 as frozen host and prospective non-test evaluation, with active-capacity, strongest structural, duplicate-source, and effective structure-destruction controls.
