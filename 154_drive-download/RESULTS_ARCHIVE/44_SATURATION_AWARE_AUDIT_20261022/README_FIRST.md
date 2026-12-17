# Saturation-aware audit — evidence package (2026-10-22)

Validation-only.  No test array was opened.  This package is the basis for the
next-round paper decision after the RA-RESP cross-dataset check failed to
replicate.

## One-paragraph verdict

Random-negative link-prediction validation is saturated: positives have mean
common-neighbour count 0.55–0.66, random validation negatives 0.002–0.009.  A
label-blind, CN/degree-matched hard-negative pool changes the conclusions.  In
a controlled 2×2 on two datasets (3 seeds, 100 epochs), the **set-encoder
component** helps on random pools, but the **input-specific comparison is
dataset-dependent**: the matched RAW_SET control clearly beats RESP_SET on
CiteSeer hard/strata (hard MRR 0.619 vs 0.584; +0.0346, 3/3), while RESP_SET is
slightly better on Cora random/hard (0.7995 vs 0.7961; 0.5379 vs 0.5355) and
RAW_SET is only +0.0036 on Cora strata (1/3).  The legacy CiteSeer 2×2 shows
RESP_SET vs RAW_SET MRR +0.0005 (1/3) and AUC +0.0022 (3/3): a small AUC edge,
not an MRR win.  Ranking-aware training (RA-RESP) is also host/dataset-dependent:
r05 improves legacy CiteSeer MRR +0.0025 (4/5) but hurts legacy Cora −0.0031
(1/3); r10 improves AP on both at a CE cost.  The defensible paper is an
empirical/analysis contribution on saturation-aware evaluation and controlled
attribution, not a universal RESP_SET/RA-RESP performance claim.

## What is in this folder

| File | Content |
|---|---|
| `ANALYSIS_PAPER_PLAN.md` | paper thesis, contributions, tables/figures, limitations, bounded next experiments |
| `PROTOCOL.md` | hard-negative and difficulty-stratified pool construction, metrics, statistical protocol |
| `RESULTS_TABLES.md` | saturation, heuristics, 2×2 controlled, legacy 2×2, RA-RESP tables |
| `TWO_BY_TWO.json` | final a3 controlled 2×2 per-seed metrics, strata, paired bootstrap CIs |
| `TWO_BY_TWO_A2.json` | earlier a2 controlled replicate (random/hard only; no CiteSeer strata) |
| `HEURISTICS.json` | clean saturation + CN/AA/RA random/hard/strata tables (3 datasets) |
| `PROTOCOL_ANALYSIS.json` | full protocol analysis dump (heuristics; partial learned a2) |
| `RA_RESP_evidence.md` | RA-RESP method, 5-seed CiteSeer, 3-seed Cora, verdict |
| `RA_RESP_method_note.md` | formal RA-RESP definition and boundaries |

## Key numbers

Saturation (positive / random-negative / hard-negative CN mean):

- CiteSeer 0.551 / 0.0035 / 0.550
- Cora 0.639 / 0.0089 / 0.620
- PubMed 0.664 / 0.0024 / 0.641

Controlled 2×2, hard pool, 3 seeds (final a3 grid; mean):

| dataset | M0 MRR | RESP_SET MRR | RAW_SET MRR | RAW_SET−RESP_SET |
|---|---:|---:|---:|---:|
| CiteSeer | 0.5847 | 0.5844 | 0.6190 | +0.0346 (3/3) |
| Cora | 0.5419 | 0.5379 | 0.5355 | −0.0024 (1/3) |

Controlled 2×2, random pool, 3 seeds (mean):

| dataset | M0 MRR | RESP_SET MRR | RAW_SET MRR | RAW_SET−RESP_SET |
|---|---:|---:|---:|---:|
| CiteSeer | 0.7896 | 0.8156 | 0.8244 | +0.0088 (2/3) |
| Cora | 0.7818 | 0.7995 | 0.7961 | −0.0034 (0/3) |

Strata (CN=0/1/2+, MRR, CiteSeer): M0 0.848/0.453/0.372, RESP_SET
0.864/0.454/0.374, RAW_SET 0.869/0.509/0.423.  Cora: 0.840/0.528/0.345,
0.848/0.547/0.355, 0.856/0.548/0.360.  The input-specific difference grows with
difficulty on CiteSeer, not on Cora.

## Claim boundaries

- Safe: the controlled set-encoder component improves on random pools; random
  negative saturation is real; hard/strata pools expose module differences.
- Not supported: a universal input-specific advantage in either direction
  (CiteSeer hard/strata favors RAW_SET; Cora random/hard slightly favors
  RESP_SET); a universal RA-RESP MRR gain; calibration improvement from ranking
  loss; cross-network generalization; any test result.
- The old 5/20 test numbers belong to the old 33-parameter L3 and are not reused.

## Next

1. Finish the `a3` strata score grid and add paired bootstrap CIs (running).
2. Build the final tables/figures from `TWO_BY_TWO_A2.json` and the strata
   scores.
3. Write the analysis manuscript around the saturation protocol and the 2×2
   negative attribution; keep RESP_SET as a studied design, not a validated
   universal improvement.
4. If a Q2 target requires a test table, obtain explicit bounded test
   authorization first; do not open test implicitly.
