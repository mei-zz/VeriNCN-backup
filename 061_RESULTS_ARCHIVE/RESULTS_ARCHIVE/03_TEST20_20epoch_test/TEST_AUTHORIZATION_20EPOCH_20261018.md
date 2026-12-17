# Test authorization — 20-epoch checkpoint scoring (2026-10-18)

The user explicitly instructed on 2026-10-18: “完成20 epoch test 评分。朝着我论文需要的指标方向继续推进”.

Scope of this authorization:

- One predeclared test-scoring pass over the **existing 20-epoch final checkpoints** from `BUDGET20_20261017` and `CAP20_20261017`.
- Arms (9):
  - BUDGET20: B0 (NCNC), B3 (DSR), D_CONTEXT (complete), D_COS, N_CONTEXT, FIXED_CONTEXT, COUNT_CONTEXT.
  - CAP20: ROUTER_SHUFFLE_CONTEXT, GLOBAL_CAP_CONTEXT.
- Datasets: Cora, PubMed, CiteSeer; seeds 0–9. Total 270 checkpoints.
- The canonical test candidates (1 positive + 20 fixed negatives) are used; no new split, no new candidates, no retraining, no hyperparameter tuning, no best-epoch selection.
- All 270 declared checkpoints are scored once; every result is reported regardless of direction. No model or feature is changed after seeing test results.
- Test labels are used only in the metric step; candidate features and descriptors use the training-visible graph only.
- This is a second authorized test-scoring batch after the original 5-epoch formal test. It is disclosed as test reuse; the original 5-epoch scores remain unchanged.
- This authorization does **not** cover CN/AA/RA, NCN, modern external baselines, or any additional checkpoint. Those require a separate explicit authorization.
