# L3_ANCHOR_SET100_20261021 — pre-registered protocol

## Motivation

The 43-batch history has one robust result and one fragile one:

- The old 33-parameter L3 head (`r = q − b` matched contrast, 2→8→1) is the only head that beats an
  information- and capacity-matched control at n=10 seeds on test MRR (vs D_COS:
  +0.0108/+0.0110/+0.0182 at 5 epochs; +0.0133/+0.0067/+0.0102 at 20, Holm 0.041).
- RESP_SET's gain over M0 is real as a *component* (+0.0065 MRR, 3/3 CiteSeer seeds), but ~92% of it is
  reproduced by the same-capacity RAW_SET control; only AUC survives vs RAW_SET (+0.0022, 3/3), and that
  only at the terminal epoch.

Hypothesis: the set encoder overfits a saturated feature space. Anchoring it to the already-validated
low-variance prior and letting it learn only a residual should recover the prior's robustness and keep
the response-specific discrimination.

## Arms (same host, same init, same schedule, same negatives)

| Arm | 33p prior | RESP_SET set encoder | Purpose |
|---|---|---|---|
| `M0` | removed | no | host-only reference (reproduces 40's M0) |
| `ANCHOR_ONLY` | L3-design head (33p, zero-init) | no | prior alone under the same host-training budget |
| `RESP_SET` | removed | yes | current method (reproduces 40) |
| `ANCHOR_SET` | L3-design head (33p, zero-init) | yes | anchored method |

The anchor is the exact old-L3 head design: `[cos, r] -> 8 -> 1`, zero-initialized output layer, seed
`350100+seed`, features normalized by the frozen `context_cache` training statistics. It is **trained
jointly** with the host, exactly as in the original L3 arm. This is a design-level replication, not a
transfer of stored weights (the shipped `NO_SOC` reference zeroes the 33p head, so no trained head
checkpoint exists to freeze). The claim tested is therefore "the validated matched-contrast head design
plus a response set encoder", not "a frozen prior plus a residual".

## Data and metric

- CiteSeer canonical split; train/validation only. Test is never opened or deserialized.
- Fixed 100 epochs, fixed epoch 100, 3 seeds (0,1,2), identical negative schedules to 40/41.
- Primary: MRR at fixed epoch 100 (same protocol as 40/41 for direct comparability).
- Secondary: AP, AUC, CE, Hits@10; per-seed paired deltas.

## Pre-registered contrasts

1. `ANCHOR_SET − ANCHOR_ONLY` — does the response set encoder add anything on top of the validated prior?
2. `ANCHOR_SET − RESP_SET` — does anchoring help the set encoder?
3. `ANCHOR_SET − M0` — total component effect.

## Decision rule (fixed before results)

- **KEEP**: contrast 1 > 0 in ≥2/3 seeds AND contrast 2 > 0 in ≥2/3 seeds, with no metric showing a
  catastrophic regression (>0.01). Then extend the same 4 arms to Cora.
- **DEMOTE**: contrast 1 ≤ 0 in ≥2/3 seeds. The set encoder adds nothing over the prior; the paper ships
  the test-validated 33p prior (T1) and RESP_SET is reported as a bounded negative.
- **INCONCLUSIVE**: mixed signs with |delta| < seed SD. Report as null; do not tune, do not re-seed, do
  not add layers.

## Forbidden

- Changing epochs, seeds, negatives, masking, learning rates, or initialization after seeing results.
- Best-epoch selection, early stopping, or promotion of epoch 20/50.
- Adding arms or variants in response to the outcome.
- Any test access.

## Reproduction note

`cache/` is copied verbatim from `40_L3_RESPONSE_GRAPH100_20261021/cache` (same event construction,
same keys, same training-occurrence normalization). `prepare` is a no-op when `cache/READY.json` exists.
`M0` and `RESP_SET` serve as an internal reproduction check of the 40 results. The 20-epoch negative
schedules were regenerated with `budget20_common.prepare_schedules()` (FROZEN_POOL_RESAMPLE_V1, first
five epochs bitwise identical to the frozen schedule). M0 seed0/1/2 reproduced MRR 0.905620 / 0.909286 /
0.912940, identical to the historical values, so the port is exact.
