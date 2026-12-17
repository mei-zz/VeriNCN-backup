# Query-level evidence from the frozen formal-test scores

## Scope and checks

All numbers are recomputed from stored scores; no model was rerun. Files were at the expected path, `04_正式实验全量数据/逐次运行与模型评分/test/<dataset>/seed_<0-9>/<ARM>/scores.npz` (keys `positive` (Q,), `negative` (Q,20)); Q = 527 (Cora), 4432 (PubMed), 455 (CiteSeer). All four arms are complete for the 30 dataset–seed cells; no file missing. Candidate hashes are identical across all 17 arms × 10 seeds per dataset, so row *i* is the same query with the same ordered 20 negatives in every file. All 510 test `.npz` reproduce the published per-seed MRRs exactly. Rank uses the paper's midpoint rule, ρ = 1 + ½(#{n_ij > p_i} + #{n_ij ≥ p_i}); no exact score ties occur, so the correction is inactive.

## Methods

Differences are per-query reciprocal-rank differences over ten seeds. Percentages pool query × seed cells; per-seed ranges and all-ten-seed counts describe stability. Intervals are percentile 95% CIs from 10,000 bootstrap resamples of the Q queries, keeping all ten seed rows (RNG seed 20261017); this is wider than resampling 10Q cells, which pseudo-replicates queries and seeds. The sign summary is an exact two-sided binomial test on ten-seed mean signs (zero means excluded); it ignores dependence and is descriptive.

## Full model versus DSR

**Table 1. D_CONTEXT − B3 (DSR), ten seeds.**

| Dataset | Mean ΔMRR | 95% CI | Improved/tied/worsened (%) | Seeds Δ>0 | Seed improved% range | Improved in 10/10 | Query signs +/− |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cora | +0.046160 | [+0.037462, +0.055132] | 25.0 / 71.9 / 3.1 | 10/10 | 17.8–29.8 | 45 of 527 | 223 / 46 |
| PubMed | +0.032202 | [+0.029823, +0.034571] | 9.9 / 88.5 / 1.6 | 10/10 | 5.4–17.7 | 6 of 4432 | 1373 / 222 |
| CiteSeer | +0.052503 | [+0.038227, +0.066914] | 17.8 / 76.7 / 5.5 | 10/10 | 16.7–18.9 | 15 of 455 | 150 / 43 |

All ten seed differences are positive, reproducing the published 10/10 wins. Most cells are unchanged (72–89%); 77–92% of tied cells are rank-1 ties, as both arms already place the positive first. The gain is a net balance of large reorderings in a minority. Improved cells gain +0.209/+0.378/+0.412 MRR, worsened cells lose −0.197/−0.321/−0.377, and improvers outnumber worseners 8.0:1, 6.2:1, 3.5:1; regressions offset 13–39% of gross gain. Seed direction is consistent, but improved queries differ: only 45, 6, and 15 improve in all ten.

## Full model versus DSR+cosine

**Table 2. D_CONTEXT − D_COS, ten seeds.**

| Dataset | Mean ΔMRR | 95% CI | Improved/tied/worsened (%) | Seeds Δ>0 | Seed improved% range | Improved in 10/10 | Query signs +/− |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cora | +0.010823 | [+0.004651, +0.017105] | 15.1 / 77.9 / 7.0 | 9/10 | 8.9–20.7 | 19 of 527 | 147 / 95 |
| PubMed | +0.010959 | [+0.009199, +0.012733] | 5.1 / 92.7 / 2.2 | 10/10 | 2.9–8.8 | 2 of 4432 | 792 / 379 |
| CiteSeer | +0.018167 | [+0.006889, +0.029073] | 10.1 / 84.6 / 5.3 | 10/10 | 8.1–12.7 | 11 of 455 | 82 / 56 |

Cora has one negative seed mean (−0.003664) and 147 versus 95 query signs. PubMed is broad (792/379). CiteSeer has ten positive seed means but only 82 versus 56 query signs (descriptive binomial p = 0.033), the weakest query-level breadth: its mean gain rests on a subset with larger effects.

## Exploratory: fixed fusion versus DSR

**Table 3. B2 − B3 from the 510 per-seed test rows (exploratory, not in the predeclared 18-test family; paired-seed bootstrap CI, exact two-sided sign-flip p).**

| Dataset | B2 MRR | B3 MRR | Mean Δ | B2 wins | 95% CI | Exact sign-flip p |
| --- | --- | --- | --- | --- | --- | --- |
| Cora | 0.689022 | 0.689095 | −0.000073 | 5/10 | [−0.001025, +0.000751] | 0.875 |
| PubMed | 0.864744 | 0.869229 | −0.004485 | 1/10 | [−0.007230, −0.001922] | 0.0117 |
| CiteSeer | 0.828867 | 0.832935 | −0.004068 | 2/10 | [−0.009246, +0.001857] | 0.205 |

Cora is null. PubMed and CiteSeer point slightly toward DSR with 1/10 and 2/10 wins; the PubMed p is unadjusted (Holm across these three: 0.035). No test evidence shows equal-weight fusion is worse than the learned router, consistent with the manuscript's validation-only fixed-fusion control. B2 keeps its original disconnected-capacity padding convention, so this is not a clean capacity-matched ablation.

## Verification and limitations

Recomputed seed means match the published formal-test means to six decimals (0.735255/0.901430/0.885437; DSR 0.689095/0.869229/0.832935; D_COS 0.724432/0.890472/0.867270), and the deltas +0.046160/+0.032202/+0.052503 and +0.010823/+0.010959/+0.018167 match the published 18-test table to |Δ| ≤ 4.9×10⁻¹⁷. No mismatch.

Limitations: queries are not independent: each shares its 20 negatives, all arms score one fixed candidate population, and seeds are optimizer repeats on one graph and split. The query bootstrap describes score dispersion, not graph sampling, and the reused test split is not a fresh holdout. Sign/binomial summaries ignore dependence and multiplicity; with Q up to 4432, tiny p values do not imply general effects. Per-query MRR is discrete on 21 candidates; 72–93% tied cells and rank-1 saturation make percentages insensitive to reordering among already-misordered queries. The B2–B3 contrast is exploratory, has ten seeds (exact p resolution 1/1024), and is uncorrected; it should not be promoted to confirmatory evidence.

Files: `paper_analysis/per_query_summary.csv`, `paper_analysis/b2_vs_b3_summary.csv`, `paper_analysis/per_query_analysis.py`.
