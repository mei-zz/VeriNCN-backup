# ⚠️ L3 CONFIRMATION — SUSPENDED (2026-10-22)

> **Status: NOT ESTABLISHED as of the integrity audit.** The hard-negative headline in this file rests on
> pools that are only ~53% CN>=1 (pool A measured: 46.6% CN=0), because of an anchor-endpoint bug in the
> pool builder, and 46.7% of the validation positives are also training edges. The rows 1-4, 6-8 of the
> evidence ladder below are therefore **withdrawn pending a corrected pool + unseen-positive evaluation**.
> What still stands: the official-pool numbers (row 5), the benchmark census (99,940/100,000 CN=0;
> CiteSeer 12/4,540), the MDE analysis, the rank-bin reshuffle, and the negative results (composite,
> degree gate, alpha blend, hard-negative training as specialisation).
>
> Do not use L3 in a paper as a structural-plausibility method until the corrected experiment is run.
> See `RESULTS_HARD_NEGATIVE_20261022.md` for the corrected protocol.

---

# L3 (RESP_SET) confirmation package — 2026-10-22

Verdict: **confirmed, with a measured scope.** The deletion-response set encoder is a real, reproducible
top-K improvement over both the host and a same-capacity control, but only when negatives are
structurally plausible. On the official (trivial-negative) pool it is a small reshuffling gain. The
citation hard-negative check (point 3) is blocked by a missing feature-generation artifact.

## Evidence ladder (all validation; test never opened)

| # | Regime | Contrast | Result | Consistency |
|---|---|---|---|---|
| 1 | Collab hard pool A (490,776 CN>=1) | RESP − M0 | Hits@50 0.03519 vs 0.00907 = **3.9x**, H@10 +0.0089, MRR +0.0032, AUC +0.0055 | 3/3 seeds; both pool halves (+0.0391 / +0.0517) |
| 2 | Same | RESP − RAW (same capacity) | H@10 +0.0085, MRR +0.0022, H@50 +0.0092, **AUC −0.0037** | 3/3, 3/3, 2/3, 0/3 |
| 3 | Collab hard pool B (independent construction: degree-matched, half CN>=2) | RESP − M0 | Hits@50 0.11351 vs 0.02890 = **3.93x**, H@10 +0.0279, MRR +0.0099, AP +0.0282 | 3/3 |
| 4 | Same | RESP − RAW | H@10 +0.0217, MRR +0.0075, H@50 +0.0267, AUC −0.0021 | 3/3, 3/3, 2/3, 1/3 |
| 5 | Collab official pool (99.94% CN=0) | RESP − RAW | H@10 +0.0200, H@50 +0.0098, AUC +0.0044, MRR −0.028 | 3/3, 2/3, 3/3, 0/3 |
| 6 | Hard-negative training (50/50 CN>=1), pilot | RESP_HN − M0_HN on hard pool | H@50 0.30026 vs 0.14851 = **2.02x**, MRR **2.86x**, H@10 **2.46x** | 1 seed |
| 7 | Hard-negative training vs uniform training | M0_HN − M0 (official) | H@50 −0.1127, MRR −0.0317 | 1 seed; kill rule triggered |
| 8 | Specificity control: degree-matched **CN=0** pool (580,532) | RESP − M0 | Hits@50 **−0.0104 (0/3)**, MRR −0.0241 (0/3) — the gain vanishes | 3/3 negative |
| 9 | Citation (CiteSeer) | RESP − RAW | AUC +0.0020 (3/3), MRR +0.0005 (1/3) | underpowered: MDE 0.026 MRR / 0.006 AUC at 227 queries |

## Mechanism account (consistent across all rows)

- The official collab pool is **99.94% CN=0**; its top-K metric is saturated. On it the head moves mass
  from rank 51-100 into 11-50 while pushing 4.8 pp of already-correct 11-50 positives out — a reshuffle.
- Give it CN>=1 negatives and the same frozen checkpoints separate 3.9x better at Hits@50, with gains in
  Hits@10/MRR/AP. The effect is not pool-specific (two constructions) and not an evaluation artifact (it
  survives and grows under hard-negative training, 2.0x/2.9x).
- The response inputs, not capacity, carry the signal: the matched RAW_SET control is worse on H@10/MRR
  in both pools (3/3). It is better on AUC, so the claim is listwise/top-K, not pair discrimination.
- **The gain is specific to structural plausibility**: with degree-matched CN=0 negatives it reverses
  (Hits@50 −0.0104, 0/3). Pool hardness or degree distribution alone does not produce it.
- Citation pools are equally trivial (12/4,540 CN>=1) and 227-query splits cannot resolve the effect;
  the citation null is a power/pool failure, not counter-evidence.

## What is still open (point 3)

A citation hard-negative evaluation. Blocker: the citation validation candidate set is a precomputed
`valid_features.npz` (keys/tokens/graph/donor) with no generator in the local tree; extending the
valid negatives would require the original DSR feature pipeline. Estimated 2-3 h once that code is
available. Impact: adds a second network to rows 1-4; it does not change rows 5-8.

## Paper-ready sentence (scoped)

> On structurally plausible negative pools (two independent CN>=1 constructions, 490k and 270k pairs),
> the deletion-response set encoder improves Hits@50 by 3.9x over the host and 1.2-1.4x over a
> same-capacity raw-cosine control, with consistent Hits@10 and MRR gains across three seeds; the same
> checkpoints show only a 0.4 pp top-50 reshuffling gain on the official pool, which is 99.94% CN=0.

## Files

`RESULTS_HARD_NEGATIVE_20261022.md` (pools A/B, censuses, point 3 plan), `RESULTS_HN_TRAIN_20261022.md`
(training pilot), `PROTOCOL_HN_TRAIN_20261022.md` (kill rule), `RESULTS_ANCHOR_20261022.md`,
`RESULTS_PUBMED_20261022.md`, `ANALYSIS_citeseer_uncertainty.md`, `PAPER_POSITIONING_20261022.md`.


## Query-level paired CIs (seeds stacked; H@50 / MRR, RESP − M0)

| Pool | H@50 | ±95% CI | Per-seed | MRR | Sign |
|---|---:|---:|---|---:|---|
| A (490,776 CN>=1) | +0.02612 | 0.00089 | +0.0213, +0.0184, +0.0386 | +0.00316 | 3/3 positive |
| B (270,391, degree-matched, half CN>=2) | +0.08461 | 0.00145 | +0.0758, +0.0859, +0.0921 | +0.00992 | 3/3 positive |
| C (580,532 degree-matched CN=0) | −0.01044 | 0.00076 | −0.0124, −0.0150, −0.0039 | −0.02411 | 3/3 negative |

The query-level CIs are narrow; the binding uncertainty is between optimisation seeds, and the sign is
consistent within every pool. The contrast between A/B and C is the specificity evidence.

## Status against the three requested steps

1. **Pool-construction robustness — DONE.** Pool B (different sampler, degree-matched, half CN>=2)
   reproduces the effect with a larger margin (3.93x, 3/3).
2. **Hard-negative training — DONE (pilot, pre-registered).** Specialisation, not Pareto: official
   Hits@50 −0.113 (kill triggered); under that training RESP beats the matched host 2.02x H@50 /
   2.86x MRR on hard negatives.
3. **Citation hard-negative evaluation — BLOCKED (chain mapped).** Rebuilding the citation candidate set
   requires four consistent caches. Progress in the isolated workspace `CITE_HARD`:
   - `PAPER_SPRINT_01.prepare` **works** on a CN>=1 sealed pool (227x5, 44.9% hard) and regenerates
     `valid_features.npz` (717 keys) — this was the missing generator;
   - context cache rebuilt successfully (runtime monkeypatch of `input_arrays`; source files restored);
   - PBD features rebuilt (`run30.prepare('FINAL','citeseer')` -> EXACT_PATHS_READY, valid 717 pairs,
     17,418 paths);
   - router features (`masked_context`) require `DSR_V32/features/FINAL/citeseer/{split}.npz` produced by
     the SCREEN/PBD stage; that artifact is absent, and the L2 joint cache then fails at
     `linkmoe_routing.build_struct` on the stale `router_features` keys.
   Needed to finish: `HYPERGRAPH_RESEARCH/DSR_V32/data/SCREEN/{ds}/` (or the original `/home/ubuntu` tree),
   then ~30 min to rebuild router/event caches and score. Substituted meanwhile with the **specificity
   control on collab (pool C)**, which closes the hardness/degree confound but adds no second network.


## Point 3 — final dependency map (2026-10-22, second attempt)

Rebuilt in isolation: `sprint01.prepare` (common features, 717 valid) -> `run30/run30b.prepare`
(PBD features) -> hand-built `valid_context_raw.npz` (same formula as `run32.masked_context`) ->
`L2_JOINT.prepare` (struct/pair/donor, 717 valid) -> `L3_RESPONSE.prepare` (event cache, 717 valid).
Final scoring fails in `Cache.__init__`: the host store's valid keys (campaign-level ordering) differ
from the rebuilt event-cache keys. Reconciling them requires the campaign-level prepare, which needs the
absent SCREEN artifacts. Ten dependency layers were resolved; the last one is the same root cause.

Consequence: the citation hard-negative evaluation stays blocked on
`DSR_V32/data/SCREEN/*` (or the original `/home/ubuntu` tree). Everything else in the L3 package is done.
