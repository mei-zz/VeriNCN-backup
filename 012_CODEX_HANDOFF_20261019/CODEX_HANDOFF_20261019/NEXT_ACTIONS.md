# NEXT ACTIONS — Codex continuation tracker

Date: 2026-10-19. Read `CODEX_HANDOFF.md` first. This file is the action queue; update status as work proceeds.

## P0-L3 — RESP_SET collab and final L3 claim (current priority)

The L3 method is frozen as **RESP_SET** (structurally conditioned deletion-response set encoder, 1,169 parameters). Old 33-parameter `r=q−b` head is historical. Read `L3_RESP_SET_UPDATE.md` first.

**Test evidence gap:** the existing 5/20 test table validates the old 33-param L3, not RESP_SET. RESP_SET has CiteSeer + collab validation only. Choose T1/T2/T3 (see update §8) before writing or opening test.

| ID | Action | Inputs | Output | Stop / done |
|---|---|---|---|---|
| L3-0 | Decide test-evidence route: T1 keep old L3 test-validated main + RESP_SET validation extension; T2 adopt RESP_SET and run new end-to-end training + bounded test; T3 L3-centric validation paper with old test as historical support | user decision | `L3_TEST_ROUTE_DECISION.md` | User explicitly chooses T1/T2/T3; no test opened before |
| L3-1 | Wait for `L3_RESP_SET_COLLAB100_20261021` 9/9; verify STATUS/result files | server task `L3_RESP_SET_COLLAB100_20261021` | `COLLAB_RETRIEVAL.md` | 9/9 complete; no missing seed/arm |
| L3-2 | Compare M0 / RESP_SET / RAW_SET on fixed-100 Hits@50 + all secondary; paired by seed; report 20/50 diagnostics and 50–100 tail | result JSONs/scores | `L3_COLLAB_ANALYSIS.md` | All seeds/arms reported; no best-epoch selection |
| L3-3 | Apply predeclared decision tree A/B/C; write L3 claim scope | analysis | `L3_CLAIM_DECISION.md` | Explicit strong/mixed/negative decision |
| L3-4 | Update V5 L3 method section: RESP_SET definition, old L3 compact baseline, M0/RAW_SET/RESP_SET table, CiteSeer + collab; separate component vs response-specific effects | V5 draft | L3 section | No universal MRR claim; no cross-network claim before collab |
| L3-5 | Prior-art table: DeepSets, GraphSAGE, NORA, LPFormer, PREM-SEAL, IGLP; mark IGLP full text unknown | related work | prior-art table | No “first/only/no overlap” claim |

**Do not:** start new L3 formula/layer/temperature/seed searches; change RESP_SET after seeing collab; open test; mix CiteSeer 20-negative MRR with collab 100k-negative Hits@50; claim graph/ego/identity necessity (RG not better than SET).

## P0 — decisions before any training

| ID | Action | Inputs | Output | Stop / done criterion |
|---|---|---|---|---|
| P0-0 | Read handoff, verify paths/env, confirm no running jobs | `README_FIRST.md`, `CODEX_HANDOFF.md`, `STATE.json`, `EXPERIMENT_LEDGER.csv` | `ENV_CHECK.md` | All local/server paths exist; conda env works; no test opened |
| P0-1 | Write decision memo: Route A/B/C/D, target venue, time budget, adverse results to retain | handoff + user discussion | `DECISION_MEMO.md` | User confirms one route |
| P0-2 | Freeze the chosen route in `STATE.json` and update this file | decision memo | updated state | No experiments before this step |

## P0-A — Route A (L3-centric, recommended)

| ID | Action | Output | Stop / done |
|---|---|---|---|
| A1 | Build V5 manuscript from V4.5: title/abstract/contributions L3-centric; L1/L2 as architecture components | `V5/manuscript.md` | Claim/structure review passes |
| A2 | Finalize main tables/figures (5-epoch test, 20-epoch test, semantic controls, external baselines, NCN transfer, efficiency) | `V5/tables`, `V5/figures` | Every main table traceable to a result file |
| A3 | Add I1 attribution and Link-MoE router swap to supplementary; summarize in limitations | `V5/supplementary` | Adverse results visible; no main-table mixing |
| A4 | References/BibTeX, table/figure numbering, reproducibility/data availability, cover letter | `V5/references`, `V5/reproducibility.md` | Citation QA passes; no unresolved placeholders |
| A5 | Final consistency audit: numbers match source files; no test tuning; no overclaim | `V5/QA.md` | User sign-off |

No new training or test in Route A.

## P0-B — Route B (L3 + L1 representation/analysis)

| ID | Action | Output | Stop / done |
|---|---|---|---|
| B1 | All Route A work | V5B manuscript | Same as Route A |
| B2 | Add L1 as representation/analysis: token construction, zero-token behavior, count-replacement negative ablation, Cora T=0/T>0 diagnostic | L1 section + supplementary | No performance claim |
| B3 | Keep L2 as architecture component; add Link-MoE overlap paragraph | L2 section | No routing novelty/necessity claim |

No new training or test in Route B.

## P0-C — Route C (three innovations; targeted experiments)

### C1. L1 zero-token / high-diversity gate (validation-only)

| Item | Content |
|---|---|
| Question | Can full token avoid the T=0 harm and show a stable gain on T>0/high-rank-diversity candidates? |
| Design | Add a T=0 fallback/gate or token-presence × rank-diversity gate (≤20 params); arms: full, count, fallback/gate, fixed |
| Data | 3 datasets × 10 seeds; canonical validation; 5 epochs first |
| Metrics | Overall MRR; T=0/T>0; rank-diversity quartiles; paired seed tests + Holm |
| Success | ≥2 datasets overall full/gate > count with paired CI excluding 0; T=0 no longer significantly negative; T>0 gain reproducible |
| Stop | If no gain on ≥2 datasets at 5-epoch validation, stop; do not run 20-epoch/test |
| Cost | 30–60 5-epoch fits; ~1–2 days |
| Test | None; any test requires new bounded authorization |

### C2. L2 final fusion comparison (validation-only, post-hoc)

| Item | Content |
|---|---|
| Question | Across 3 datasets, is the final fusion DSR router, 6-coord balanced router, or rich-input balanced gate? |
| Design | Add PubMed `DSR_POSTHOC_BAL` and `LM_GATE_S_BAL`; optional capacity-matched balanced gate; same frozen B3 experts and gate pool |
| Data | 3 datasets × 10 seeds; canonical validation |
| Success | If balanced rich gate ≥ DSR_JOINT on ≥2 datasets with Cora/PubMed significant, consider adopting it; otherwise keep DSR router as architecture choice |
| Stop | Do not change the main table from post-hoc results; any new end-to-end model needs new training + bounded test |
| Cost | PubMed 10 seeds × 2–3 arms, ~15–30 min post-hoc; end-to-end new model much more |
| Test | None; new model/test requires authorization |

### C3. L2 routing-specific claim (not recommended)

Do not attempt unless C2 yields a capacity/input-matched DSR variant that significantly beats a Link-MoE-style gate; current evidence is opposite.

## P1 — robustness/writing (Route A/B)

| ID | Action | Trigger | Cost |
|---|---|---|---|
| P1-1 | Native 20-epoch resampling (rebuild negatives/features) | Reviewer explicitly requires; current fixed-pool extension disclosed | High (PubMed cache) |
| P1-2 | NCN test | Only with new bounded authorization; current NCN is validation-only | 30 fits + test |
| P1-3 | Efficiency/cached preprocessing table | Always for submission | Low |
| P1-4 | Figures/tables finalization | Always | Low–medium |
| P1-5 | References/BibTeX/DOI QA | Always | Low–medium |
| P1-6 | Supplementary: I1 attribution, Link-MoE, SEAL pilot, historical ablations, per-seed tables | Always | Low |

## P2 — optional external comparisons

| ID | Action | Trigger | Cost |
|---|---|---|---|
| P2-1 | Official-config SEAL 20-epoch gate | Target journal requires SEAL | ~2 h diagnostic; ~10 h full |
| P2-2 | Neo-GNN/ELPH baseline | Reviewer requires modern external baseline | New training |
| P2-3 | Full Link-MoE reproduction (10 experts + HeaRT) | Not necessary; current router-swap is decisive | High; not recommended |
| P2-4 | New datasets (ogbl-collab/ppa) | Not recommended for current paper | New split/data |

## First-day checklist

1. Read `README_FIRST.md`, `CODEX_HANDOFF.md`, `STATE.json`, `EXPERIMENT_LEDGER.csv`.
2. Verify local/remote paths and conda env; do not open test.
3. Read V4.5 formal 5/20 tables and I1/Link-MoE summaries.
4. Write `DECISION_MEMO.md`; ask the user to choose Route A/B/C/D.
5. Update this file and `STATE.json`; then start only approved P0 actions.
6. After each experiment: fetch summary/result, add a ledger row, update `STATE.json`.
7. Never print credentials; never modify original archives/V4.5; preserve adverse results.

## Status log

| Date | Action | Status | Notes |
|---|---|---|---|
| 2026-10-19 | Handoff package created | DONE | `CODEX_HANDOFF_20261019` |
| 2026-10-21 | L3 replaced by RESP_SET | DONE | Method frozen; old 33-param L3 historical; collab running |
| 2026-10-21 | RESP_SET collab 9 fits | RUNNING | 0/9 at 22:33 CST; ETA 8–10h; test not opened |
| 2026-10-21 | Route decision | PENDING | L3/RESP_SET-centric recommended; user/Codex confirm |
