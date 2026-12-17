# DSR method and source audit

## Workspace and provenance

- Local Git root and project name: `E:/我的资料库/Documents/Downloads/DCDLP-main` / `DCDLP-main`; commit `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`.
- The historical V32 source audit records the remote project path `/home/zhoulihui/DCDLP-main` and matched the frozen R-HSPE dependency hashes.
- V2 uses V1's source manuscript as its base. V1 is unchanged. No workspace-info tool was available.

## Authoritative sources

| Item | Source | Verified detail |
|---|---|---|
| V32 architecture, arms, phases | `HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py`, V32 completed per-seed JSON | Exact expert and router definitions, masks, seed phases, final-epoch checkpoint. |
| GRAPH branch | `PAPER_SPRINT_01/scripts/sprint01.py`, reused in V32 | `[log1p(CN), CN / max(min(d_u,d_v),1)]` on target-masked raw-star unweighted two-section. |
| PBD branch | `PBD_V30B/scripts/run30b.py`, reused in V32 | All legal simple length-three paths; symmetric inverse-Simpson effective branch counts. |
| R-HSPE | Frozen V17 source/protocol dependencies listed in V32 `SOURCE_AUDIT.json` | 75-parameter definition unchanged. |
| Final decision | V32 `DECISION_CORRECTION.md` | Supersedes the initial incorrect multi-source replication status. |

File SHA-256 values are recorded in `audit_sources/SOURCE_HASHES.json`; source JSON snapshots are in `audit_sources/DSR_V32/`. No model was trained by the manuscript build script.

## Exact V32 method

NCNC computes the host score and is not routed. Three 75-parameter slots produce residuals `Delta_R`, `Delta_G`, and `Delta_P`. The GRAPH features are target-masked projected common-neighbor count and its normalization by the smaller projected degree. PBD uses `P3 = sum_a c_u[a] = sum_b c_v[b]`, where counts enumerate valid simple paths `u-a-b-v` with four distinct vertices. `D_u=P3^2/sum_a c_u[a]^2`, `D_v=P3^2/sum_b c_v[b]^2` (both zero when P3=0); PBD is `[log1p((D_u+D_v)/2), log1p(abs(D_u-D_v))]`.

The six symmetric, target-masked router inputs are, in source order: `log1p(R token count)`, `log1p(R support count)`, `log1p(P3)`, `log1p(P4)`, `log1p(deg_u+deg_v)`, and `log1p(abs(deg_u-deg_v))`. Each scaler is fitted on that seed's actual training-occurrence schedule only. Validation labels are not router inputs.

The router is `Linear(6,8) → ReLU → Linear(8,3) → softmax` (83 parameters). The final layer is zero-initialized, so initial weights equal `(1/3,1/3,1/3)`. Zero-initialized expert heads preserve the NCNC host score exactly at initialization. For each pair, `score = score_NCNC + alpha_R*Delta_R + alpha_G*Delta_G + alpha_P*Delta_P`; the alpha values sum to one. This is a soft mixture, not discrete expert selection.

A6 adds 225 expert parameters plus 83 router parameters, 308 total. A4/A5 also have 308 declared parameters, but V32 verified their disconnected pads had no gradients: A4 has an 83-parameter pad; A5 has three active global logits and an 80-parameter pad. Declared count therefore does not equal effective capacity. G/P adapters use two populated values in a six-wide input; the embedding is duplicated in mean/max slots and count slots are zero. Candidate path features are cached; path enumeration without a cache scales with enumerated simple three-hop paths. The final scalar bundle does not separately time path-cache preprocessing or isolated inference latency. V32 job-level times and peak memory are in `tables/tableS8_runtime.csv`.

## Control-label correction

The user task text attached the +0.00441 / 4-of-5 Phase B PubMed gain to “repeated GRAPH.” The executed source defines A4 as the fixed equal-weight R/G/P mixture. A7 is the actual three-GRAPH candidate-routed control. Recomputed independent-seed A6−A7 PubMed is **−0.00137762 MRR, 2/5 wins**. The positive A6−A4 value is **+0.00440995, 4/5 wins**. The V32 decision correction explains the initial aggregation bug: it promoted A7 based on another contrast nominated for the same dataset. Final status is `MULTI_SOURCE_GAIN=EXPLORATORY`. No training, score, checkpoint, or model definition changed during correction.

All 156 jobs are complete. Determinism, endpoint symmetry, candidate masking, and initialization audits passed. The first supervisor report assembly failed with `KeyError('A6')` only after jobs completed; the report was regenerated from existing scalar result records, with original failure and recovery preserved. Test was unopened and Innovation 1 was unchanged.
