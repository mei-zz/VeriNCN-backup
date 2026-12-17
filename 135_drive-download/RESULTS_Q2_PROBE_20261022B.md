# Q2 probe results — 2026-10-22 (second round)

Two multi-agent audits + four main-agent analyses were run to test whether a stronger Q2 claim exists.
The answer is: **not from the current score/pool setup** — the top-K gain is a reshuffle on trivial
negatives. The actionable next experiment is a hard-negative pool.

## 1. Calibrated residual injection (alpha blend) — tested and rejected

Post-hoc sweep `s = (1-a)*host + a*head` on saved scores found an apparent interior optimum:

| Dataset | best a | Δ MRR | Δ Hits@50 |
|---|---:|---:|---:|
| CiteSeer | 0.5 | +0.0118 (3/3) | — (saturated) |
| PubMed | 0.7 | +0.00395 (3/3) | — (saturated) |
| Collab (33p head) | 0.3 | +0.00082 | +0.00249 (2/3) |

**Split-half tuning (tune a on even queries, evaluate on odd) does not reproduce it**: ANCHOR mean
a*=0.47, held-out ΔHits@50 +0.00143 (1/3), ΔMRR +0.00576 (2/3); RESP_SET selects a*=0 in all seeds.
The Pareto point is selection-driven. Audit verdict: the head's output scale is already unidentifiable
(its output layer sets scale), so a "learned alpha" would optimise BCE, not rank. **Not a method.**

## 2. Hardness census of the official collab pool — 99.94% trivial

| Negative class | count (of 100,000) |
|---|---:|
| CN = 0 | 99,940 |
| CN = 1 | 43 |
| CN >= 2 | 17 |

Negative endpoint degree quantiles: 3 / 7 / 18 (median / p90 / p99). The official validation pool is a
uniform random non-edge sample: it contains essentially no structurally plausible negatives. Every
head-level metric in this project has been measured on this pool.

## 3. Rank-bin diagnostic — the head reshuffles the top-50, it does not add correct top-K

ΔHits@50 by the host's rank bin (collab, 3 seeds):

| Host rank bin | share | Δ (33p head) | Δ (RESP_SET) |
|---|---:|---:|---:|
| 1-10 | 46.1% | 0.0000 | −0.0003 |
| 11-50 | 16.2% | **−0.0475** | **−0.0843** |
| 51-100 | 5.0% | **+0.2221** | **+0.2713** |
| 101-1k | 12.8% | +0.0132 | +0.0232 |
| >1k | 19.9% | +0.0001 | +0.0007 |

The head pushes 4.8 pp (of 16.2%) of already-correct rank-11-50 positives *out* of the top-50 and pulls
22.2 pp (of 5%) of rank-51-100 positives *in*. The net +0.5 pp is a reshuffle, not added discrimination.
RESP_SET is worse: it loses 8.4 pp of the 11-50 band and gains 27.1 pp of the 51-100 band, net ≈ 0.
This is exactly the "MRR mass" argument the audit made: 96% of MRR sits in ranks 1-10, where nothing
moves; the Hits@50 gain lives in a band holding ~3% of MRR.

## 4. Consequence for the claim

The current sentence "deletion-response features improve top-K retrieval" is **not** supported: on a
trivial-negative pool the head trades positions inside the top-50. Combined with the 3-seed seed-level
uncertainty (Hits@50 SD across seeds 0.0085, t95 CI ±0.021), the effect is not established at the
seed level either. The paper must not claim top-K improvement from these runs.

## 5. The next experiment that can decide it: a structurally plausible negative pool

Design (pre-registered):

- Pool construction (train graph only): for each validation positive, sample 20 non-adjacent pairs with
  CN >= 1 (2-hop), degree-matched to the positive endpoints; reject any pair present in train/valid.
- Size: 60,084 x 20 = 1.2 M hard negatives, plus a CN >= 2 subset.
- Evaluation only: score M0 / ANCHOR_ONLY / RESP_SET / RAW_SET from frozen epoch-100 checkpoints.
- Primary: Hits@10 / Hits@50 / MRR on the hard pool. Secondary: the same on CN>=2.
- Kill: if RESP - RAW and head - host are both <= 0 on hard negatives, the response claim is dead and
  the paper becomes the evaluation/methodological contribution (trivial-pool + MDE + reselection).
- Cost: the 33p head and host need no event bank (head is a function of [cos, r]); RESP/RAW need the
  event bank rebuilt for the new keys (~20 min features + 2 min prepare + 5 min scoring).

If the head's advantage grows on hard negatives, that is the Q2 result: discrimination where it matters.
If it does not, the negative result is itself publishable with the trivial-pool census.
