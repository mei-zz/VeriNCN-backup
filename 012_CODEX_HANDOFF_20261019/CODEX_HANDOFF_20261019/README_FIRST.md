# READ FIRST — Codex handoff (2026-10-19; L3 updated 2026-10-21)

> **2026-10-21 update:** L3 has been replaced by **RESP_SET** (structurally conditioned deletion-response set encoder, 1,169 parameters). The old 33-parameter `r=q−b` additive head is historical. Read `L3_RESP_SET_UPDATE.md` before using any L3 numbers in this folder. The current `L3_RESP_SET_COLLAB100_20261021` run (ogbl-collab, M0/RESP_SET/RAW_SET, 3 seeds × 100 epochs) is the cross-network evidence; test is not opened.

This folder is the authoritative handoff for continuing the link-prediction paper.

## Current one-paragraph state

The project has a frozen NCNC-host model with three added modules: **L1/I1 = R-HSPE** (candidate incident-hyperedge-pair rank encoding), **L2/I2 = DSR** (R/G/P structural residual experts + 83-parameter candidate router), and **L3/I3 = RESP_SET** (structurally conditioned deletion-response set encoder, 1,169 parameters; the old 33-parameter `r=q−b` head is historical). The formal 5-epoch test and an authorized 20-epoch reused-test pass are complete. **L3/RESP_SET is the primary method contribution**, but its current full evidence is CiteSeer fixed-100, 3 seeds, 20 negatives/query: RESP_SET − M0 MRR +0.006542/AUC +0.000602/CE −0.033550 (3/3); RESP_SET − same-capacity RAW_SET AUC +0.002230 (3/3), tail +0.001237 (2/3), but MRR +0.000492 (1/3). The cross-network `ogbl-collab` run (M0/RESP_SET/RAW_SET, 3 seeds × 100 epochs, official Hits@50) is currently running; cross-network generalization is **not yet established**. **Test evidence gap:** the existing 5/20 test table validates the old 33-param L3, not RESP_SET; RESP_SET has validation-only evidence and no test. Choose T1 (old L3 test-validated main + RESP_SET validation extension), T2 (adopt RESP_SET, run new end-to-end training + bounded test), or T3 (L3-centric validation paper) before writing. **L1 has no average increment over count replacement**; **L2's router is not uniquely necessary** (balanced Link-MoE-style gate matches/beats it). The paper should be **L3/RESP_SET-centric**; L1/L2 remain architecture components rather than independently validated performance innovations.

## Read in this order

1. **`L3_RESP_SET_UPDATE.md`** — authoritative 2026-10-21 update: RESP_SET definition, CiteSeer evidence, audit decision, current collab run, final L3 claim decision tree.
2. `CODEX_HANDOFF.md` — the detailed manual: paths, methods, all experiment results, evidence boundaries, L1/L2/L3 decisions, remaining experiments, writing plan, statistics, and prohibitions. **Its old L3 section is historical; use the update file for L3.**
3. `STATE.json` — machine-readable snapshot of the same state.
4. `EXPERIMENT_LEDGER.csv` — one row per completed experiment with key result and evidence path.
5. `NEXT_ACTIONS.md` — prioritized P0/P1/P2 backlog with stop rules and first-day checklist.

## Non-negotiable constraints

- Do **not** create a new graph split by default. Reuse the canonical split.
- Do **not** use the test set for tuning or selection. The 5-epoch table is the frozen formal test; the 20-epoch table is a separately authorized reuse. Any new test pass needs a new, explicit, bounded authorization from the user.
- Do **not** rerun SEAL unless the target journal requires it; the pilot is non-official and does not support SEAL performance conclusions.
- Do **not** claim L1 has a performance increment, or L2 has routing novelty/necessity. The current evidence is adverse and must be reported.
- Do **not** modify the original archive `E:/Z/论文与实验完整总结_20261017` or the V4.5 working draft without an explicit instruction. Build a new V5 file.
- Preserve all adverse results and seed-level data. Never filter unfavorable seeds or configurations.
- Credentials are in `E:/我的资料库/Documents/Downloads/DCDLP-main/.env`; never print or copy them into deliverables. Use the existing SSH helpers.

## Fastest path to a submittable paper

**Recommended:** write an **L3/RESP_SET-centric paper**: “a structurally conditioned deletion-response set encoder within a structural residual host.” L1 and L2 remain explicitly specified architecture components with honest negative/conditional ablations. Wait for the ongoing `L3_RESP_SET_COLLAB100_20261021` 9/9 validation run (no test), then finalize the L3 claim scope; no new training/test is required for the current method. The remaining work is L3 claim decision, V5 writing, figures/tables, references, and reproducibility.

If three named innovations are mandatory, the manual specifies targeted validation-only L1/L2 experiments; they are higher-risk and may still not produce general L1/L2 advantages. The L3 method itself is already frozen as RESP_SET; do not start new L3 formula/layer/temperature searches.

## Key evidence paths

- Original frozen archive: `E:/Z/论文与实验完整总结_20261017`
- Consolidated results: `E:/Z/后续实验结果_20261018`
- V4.5 working draft: `E:/Z/后续实验结果_20261018/11_REVIEWER_DRIVEN_COMPLETION_20261018/paper_v4_5/manuscript.md`
- L3 RESP_SET method/audit: `E:/Z/后续实验结果_20261018/42_L3_RESP_SET_PAPER_AUDIT_20261021`
- L3 RESP_SET CiteSeer 100: `E:/Z/后续实验结果_20261018/40_L3_RESPONSE_GRAPH100_20261021`, `41_L3_RAW_SET_CONTROL100_20261021`
- L3 RESP_SET collab 100 (running): `E:/Z/后续实验结果_20261018/43_L3_RESP_SET_COLLAB100_20261021`
- I1 attribution: `E:/Z/后续实验结果_20261018/13_I1_ATTRIBUTION_20261018`
- Link-MoE router swap: `E:/Z/后续实验结果_20261018/14_LINKMOE_ROUTING_20261018`
- SEAL pilot: `E:/Z/后续实验结果_20261018/12_SEAL_PILOT_20261018`
- Server: `/home/ubuntu/DCDLP-main`, conda env `/home/ubuntu/anaconda3/envs/mei_env`
