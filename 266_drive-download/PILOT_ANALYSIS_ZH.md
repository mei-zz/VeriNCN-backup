# SEAL pilot analysis (2026-10-18)

> **固定标签：`SEAL-style pilot (non-official recipe, validation only)`。本文件不支持 SEAL 性能结论（does not support any SEAL performance conclusion）。**

Status: **exploratory pilot, not an official SEAL baseline**. Validation only; no test. All 30 runs completed and are retained.

## What was run

- 3 datasets x 10 seeds, 20 epochs, dynamic enclosing subgraphs, target edge removed, no cache.
- Non-official config: lr 1e-3 (official runner default 1e-4), max_dist 10 (default 4), max_nodes_per_hop 100 (default None), 20 epochs (default 100), max_z 34 (runner default 1000).
- Training positives both directions; negatives from the BUDGET20 20-epoch schedules (2x train per epoch), i.e. 4x train pairs per epoch.
- No test access; no new split.

## SEAL pilot metrics (validation)

| Dataset | MRR5 | MRR20 | CE5 | CE20 | Hits@10 (20) | Hits@20 (20) | AUC (20) | AP (20) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cora | 0.733006 +/- 0.008498 | 0.718989 +/- 0.006824 | 0.236721 | 0.214199 | 0.873764 | 0.979087 | 0.864601 | 0.643320 |
| PubMed | 0.876222 +/- 0.002283 | 0.886676 +/- 0.002932 | 0.204090 | 0.182535 | 0.997924 | 1.000000 | 0.979413 | 0.805179 |
| CiteSeer | 0.665113 +/- 0.013556 | 0.658587 +/- 0.007895 | 0.212443 | 0.285769 | 0.810132 | 0.973128 | 0.812355 | 0.601768 |

### 20 vs 5 epoch (paired by seed)

| Dataset | Delta MRR | Wins | 95% CI | p |
|---|---:|---:|---|---:|
| Cora | -0.014017 | 1/10 | [-0.020783, -0.007206] | 0.0078 |
| PubMed | +0.010454 | 10/10 | [0.008404, 0.012605] | 0.0020 |
| CiteSeer | -0.006526 | 5/10 | [-0.016859, 0.002474] | 0.258 |

### Training diagnostics

| Dataset | Loss epoch 1 | Loss epoch 5 | Loss epoch 20 | Train seconds/seed | Params | Peak GPU |
|---|---:|---:|---:|---:|---:|---:|
| Cora | 0.4339 | 0.2643 | 0.1693 | 1741.7 (29 min) | 51,201 | 170.2 MiB |
| PubMed | 0.2631 | 0.2241 | 0.2040 | 14561.5 (4.04 h) | 21,345 | 89.3 MiB |
| CiteSeer | 0.4527 | 0.1857 | 0.0956 | 1840.8 (30.7 min) | 123,841 | 156.4 MiB |

Cora and CiteSeer validation MRR falls from epoch 5 to 20 while training loss keeps falling; CiteSeer CE rises from 0.212 to 0.286. This is overfitting/optimizer-mismatch under the pilot recipe, not evidence that SEAL is intrinsically weak.

## Position relative to BUDGET20 20-epoch validation

| Dataset | SEAL | NCNC | DSR | Complete | D_COS | COUNT_CONTEXT | FIXED_CONTEXT |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cora | 0.718989 | 0.753131 | 0.787320 | 0.822200 | 0.809041 | 0.819037 | 0.817324 |
| PubMed | 0.886676 | 0.924381 | 0.936430 | 0.944141 | 0.938906 | 0.943680 | 0.941841 |
| CiteSeer | 0.658587 | 0.869716 | 0.888483 | 0.917796 | 0.906459 | 0.917742 | 0.909034 |

SEAL pilot minus NCNC: -0.034142 / -0.037706 / -0.211128; SEAL pilot minus complete: -0.103211 / -0.057465 / -0.259209. The SEAL pilot is below the host on all three; these are validation numbers with a non-official recipe.

## Sanity check against classical validation

SEAL pilot is well above CN/AA/RA on the same validation split:

| Dataset | SEAL | CN | AA | RA |
|---|---:|---:|---:|---:|
| Cora | 0.718989 | 0.466494 | 0.482083 | 0.482083 |
| PubMed | 0.886676 | 0.368682 | 0.370262 | 0.370487 |
| CiteSeer | 0.658587 | 0.415879 | 0.421018 | 0.421018 |

So the pipeline is functionally learning; it is not a broken/random scorer. The gap to the host is real under this recipe but may be config/budget-driven.

## What this experiment is worth (not wasted)

1. **Engineering audit:** Py3.11/Torch2.8 compatibility, DRNL label bound, target masking, dynamic subgraph extraction, 30/30 completion, no test, resource profile (params, GPU, time). This is directly usable in the Methods/Reproducibility record and for a future official SEAL run.
2. **Sanity/negative control:** the pilot beats CN/AA/RA, so the host gains are not reproduced by a trivial scorer; it also gives an exploratory local-subgraph comparison.
3. **Diagnosis:** Cora/CiteSeer overfit under lr 1e-3 + 20 epochs; PubMed still improves. A fair SEAL comparison must use the official lr/max_dist/max_nodes/epoch recipe; the pilot should not be called "SEAL" in the main table.
4. **No harm to main claims:** the pilot is validation-only and does not alter the 5/20-epoch test results, I1/I2/I3 evidence, or BUDDY/LPFormer comparisons.

## Recommended use

- Do **not** put this pilot in the main external-baseline table as official SEAL.
- If SEAL is required, either (a) run the official config (lr 1e-4, max_dist 4, max_nodes None, 100 epochs, official num_negs) or (b) first run a cheap official-config 20-epoch diagnostic to confirm the low result is config-driven. Resource estimate for official 100 epochs / 10 seeds / 24 workers is roughly 10 h (PubMed-dominated), validation-only, dynamic subgraphs.
- If SEAL is not required, keep the pilot in the appendix as an exploratory local-subgraph control and proceed with BUDDY/LPFormer/CN-AA-RA as the external comparison. BUDDY is already a strong modern external baseline; the SEAL gap can be stated honestly.

## Current main metrics (for context; see handoff for full tables)

- 5-epoch test complete: 0.735255 / 0.901430 / 0.885437; vs DSR +0.046160/+0.032202/+0.052503.
- 20-epoch test complete: 0.815154 / 0.941374 / 0.912040; vs DSR +0.017844/+0.009097/+0.026791 (Cora Holm 0.0547); vs D_COS +0.013252/+0.006743/+0.010162 (10/10, Holm 0.0410); vs COUNT n.s.; capacity routers n.s.
- BUDDY 20 test: 0.835791 / 0.908982 / 0.878824; BUDDY 100: 0.819520 / 0.893747 / 0.876624.
- LPFormer 100 test: 0.753097 / 0.906113 / 0.852296.
- CN/AA/RA test: Cora 0.4688/0.4812/0.4802; PubMed 0.3441/0.3455/0.3454; CiteSeer 0.4010/0.4025/0.4025.
- I3 has the strongest incremental evidence; I1 count replacement remains approximately equal; I2 routing-specific advantage is not established; the joint A-D gain is conditional on PubMed/CiteSeer.


## Multi-agent audit synthesis (3 independent agents)

**Consensus**

1. **No code bug was found.** Target masking, DRNL label range/max_z, validation negative reshape, center pooling, batch ordering and model input were audited; the recomputed validation MRR matches the saved result JSON exactly.
2. **The pilot is not an official SEAL baseline.** It differs from the official/SEAL-derived recipe on at least six material axes.
3. **The low CiteSeer score is recipe/optimizer/feature-scale driven, not evidence that SEAL is intrinsically weak.** Training loss falls to 0.096 while validation CE rises 0.212→0.286 and MRR5 0.665→MRR20 0.659; CiteSeer is already low at epoch 5, so late overfitting alone cannot explain the level.
4. **A rerun is needed only if SEAL is reported as a paper baseline.** If SEAL is omitted, the pilot is a legitimate engineering audit / exploratory appendix, not a failed experiment.
5. **Do not jump directly to a 100-epoch, 10-seed rerun.** First decide whether SEAL is required; if yes, run a cheap official-config 20-epoch diagnostic as a gate. The 100-epoch PubMed run is ~10–12 h even at 24 workers, and SEAL is not the paper's strongest external competitor (BUDDY already beats the host on Cora).

**Material mismatches**

| Item | Pilot | Official / SEAL-derived recipe |
|---|---|---|
| lr | 1e-3 | 1e-4 |
| epochs | 20 | 100 |
| max_dist | 10 | 4 (BUDDY runner default) / SEAL standard needs pinning |
| max_nodes_per_hop | 100 | None (BUDDY runner default) |
| max_z | 34 | 1000 (runner default; labels are valid at 34) |
| Positive direction | both directions | one orientation in the vendored official loader |
| Negatives | 2×train per epoch, 20 schedules | 1:1 sampled once / official num_negs |
| Checkpoint | fixed epoch 20 | best-validation / fixed checkpoints |
| Split/eval | host canonical split, MRR@20 | official SEAL_OGB LCC + RandomLinkSplit, Hits@100 |
| Test | none | official test; new test needs separate authorization |

The BUDDY runner defaults are shared with BUDDY and are **not** proof of SEAL's paper recipe; a paper-grade run must pin the SEAL_OGB commit/config explicitly and state whether it uses the host protocol (1:20/MRR) or the official OGB protocol (Hits@100). The host-protocol SEAL-GCN is the only version comparable to the paper's main table.

**Decision tree**

- **SEAL not required by target journal/coverage** → keep pilot in appendix as “SEAL-style pilot (non-official recipe, validation only)”; do not rerun. Next: I1 rank/count attribution and I2/Link-MoE.
- **SEAL required** → run official-config 20-epoch diagnostic: 3 datasets × 3 seeds, lr 1e-4, max_dist 4, max_nodes None, max_z 1000, one-direction positives, 1:1 negatives, host canonical split, validation-only; ~2 h. Predeclare stop rule: if still >0.05 below NCNC on ≥2 datasets, stop; if it closes the gap, run 100 epochs ×3 seeds (~10 h) and only then consider 10 seeds. No test without a new bounded authorization.
- **Do not** put pilot numbers in Table 4/9/Figure 3; do not claim “SEAL is weaker”; do not compare pilot validation MRR to 20-epoch test MRR; do not run 100-epoch first.

**Value ranking (agents)**

1. I1 rank/count attribution on existing scores (no training; tests the weakest live claim).
2. Official-config SEAL 20-epoch diagnostic (only if SEAL is required; ~2 h).
3. Link-MoE direct routing comparison (closest prior art for I2).
4. I2 routing conditions; official 100-epoch SEAL; NCN 20-epoch; native 20-epoch resampling; Neo-GNN/ELPH; efficiency.
