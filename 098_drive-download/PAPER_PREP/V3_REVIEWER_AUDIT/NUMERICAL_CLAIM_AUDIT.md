# Numerical and claim audit

## Independent recomputation

scripts/recompute_statistics.py recomputed the stored M0–M3 metrics from MAIN_TEST_PER_SEED.csv. It read no raw test scores and ran no model. All 120 rows (4 methods × 3 datasets × 10 seeds) are complete and paired. Means and sample SDs match TABLE_3_MAIN_RESULTS.csv at zero error in stored precision. V3 Table 3 matches all 12 frozen rows for its displayed numeric fields and rounded per-seed vector. All 8 CSV source hashes in V3 PROVENANCE.md match and the manuscript-side CSV copies are byte-identical. The locked contrast table, exact sign-flip p-values, Holm adjustment, and bootstrap intervals reproduce exactly. STATISTICAL_REVIEW.json reports PASS.

## Main stored test metrics: mean ± sample SD

| Dataset | Method | Metrics |
|---|---|---|
| cora | M0 | MRR 0.6713 ± 0.0221; CE 0.7117 ± 0.0605; Hits@10 0.8676 ± 0.0210; Hits@20 0.9721 ± 0.0124; AUC 0.8519 ± 0.0189; AP 0.5112 ± 0.0263 |
| cora | M1 | MRR 0.6893 ± 0.0125; CE 0.6679 ± 0.0620; Hits@10 0.8964 ± 0.0156; Hits@20 0.9757 ± 0.0115; AUC 0.8742 ± 0.0116; AP 0.5136 ± 0.0299 |
| cora | M2 | MRR 0.6890 ± 0.0111; CE 0.6829 ± 0.0606; Hits@10 0.8918 ± 0.0151; Hits@20 0.9751 ± 0.0115; AUC 0.8703 ± 0.0115; AP 0.5250 ± 0.0223 |
| cora | M3 | MRR 0.6891 ± 0.0105; CE 0.6816 ± 0.0607; Hits@10 0.8924 ± 0.0154; Hits@20 0.9751 ± 0.0115; AUC 0.8706 ± 0.0116; AP 0.5245 ± 0.0221 |
| pubmed | M0 | MRR 0.8294 ± 0.0444; CE 0.2247 ± 0.0354; Hits@10 0.9979 ± 0.0012; Hits@20 1.0000 ± 0.0000; AUC 0.9736 ± 0.0089; AP 0.6785 ± 0.0735 |
| pubmed | M1 | MRR 0.8593 ± 0.0290; CE 0.2099 ± 0.0301; Hits@10 0.9982 ± 0.0009; Hits@20 1.0000 ± 0.0001; AUC 0.9784 ± 0.0054; AP 0.7282 ± 0.0441 |
| pubmed | M2 | MRR 0.8647 ± 0.0298; CE 0.2046 ± 0.0245; Hits@10 0.9979 ± 0.0010; Hits@20 1.0000 ± 0.0000; AUC 0.9790 ± 0.0056; AP 0.7549 ± 0.0449 |
| pubmed | M3 | MRR 0.8692 ± 0.0264; CE 0.2046 ± 0.0293; Hits@10 0.9981 ± 0.0009; Hits@20 1.0000 ± 0.0000; AUC 0.9796 ± 0.0052; AP 0.7534 ± 0.0385 |
| citeseer | M0 | MRR 0.8444 ± 0.0086; CE 0.3839 ± 0.1695; Hits@10 0.9895 ± 0.0037; Hits@20 0.9998 ± 0.0007; AUC 0.9669 ± 0.0027; AP 0.7546 ± 0.0153 |
| citeseer | M1 | MRR 0.8253 ± 0.0187; CE 0.2694 ± 0.0786; Hits@10 0.9919 ± 0.0029; Hits@20 0.9998 ± 0.0007; AUC 0.9647 ± 0.0040; AP 0.6779 ± 0.0328 |
| citeseer | M2 | MRR 0.8289 ± 0.0121; CE 0.2779 ± 0.0813; Hits@10 0.9912 ± 0.0037; Hits@20 0.9998 ± 0.0007; AUC 0.9654 ± 0.0033; AP 0.6976 ± 0.0316 |
| citeseer | M3 | MRR 0.8329 ± 0.0131; CE 0.2608 ± 0.0671; Hits@10 0.9921 ± 0.0043; Hits@20 1.0000 ± 0.0000; AUC 0.9672 ± 0.0036; AP 0.6875 ± 0.0305 |

## Paired mean test-metric differences

Each cell is the left-hand method minus the right-hand method. MRR is the only confirmatory metric. CE, Hits, AUC, and AP are descriptive and can point in different directions.

| Dataset | Contrast | Mean differences: MRR; CE; Hits@10; Hits@20; AUC; AP |
|---|---|---|
| cora | M1-M0 | MRR +0.018057; CE -0.043826; Hits@10 +0.028843; Hits@20 +0.003605; AUC +0.022382; AP +0.002324 |
| cora | M2-M0 | MRR +0.017766; CE -0.028777; Hits@10 +0.024288; Hits@20 +0.003036; AUC +0.018437; AP +0.013755 |
| cora | M3-M0 | MRR +0.017839; CE -0.030048; Hits@10 +0.024858; Hits@20 +0.003036; AUC +0.018790; AP +0.013298 |
| cora | M3-M2 | MRR +0.000073; CE -0.001272; Hits@10 +0.000569; Hits@20 +0.000000; AUC +0.000353; AP -0.000458 |
| pubmed | M1-M0 | MRR +0.029924; CE -0.014867; Hits@10 +0.000226; Hits@20 -0.000023; AUC +0.004839; AP +0.049695 |
| pubmed | M2-M0 | MRR +0.035388; CE -0.020159; Hits@10 -0.000023; Hits@20 +0.000000; AUC +0.005413; AP +0.076380 |
| pubmed | M3-M0 | MRR +0.039873; CE -0.020145; Hits@10 +0.000181; Hits@20 +0.000000; AUC +0.006044; AP +0.074913 |
| pubmed | M3-M2 | MRR +0.004485; CE +0.000015; Hits@10 +0.000203; Hits@20 +0.000000; AUC +0.000631; AP -0.001467 |
| citeseer | M1-M0 | MRR -0.019088; CE -0.114499; Hits@10 +0.002418; Hits@20 +0.000000; AUC -0.002230; AP -0.076715 |
| citeseer | M2-M0 | MRR -0.015536; CE -0.106002; Hits@10 +0.001758; Hits@20 +0.000000; AUC -0.001479; AP -0.056995 |
| citeseer | M3-M0 | MRR -0.011469; CE -0.123070; Hits@10 +0.002637; Hits@20 +0.000220; AUC +0.000279; AP -0.067024 |
| citeseer | M3-M2 | MRR +0.004068; CE -0.017068; Hits@10 +0.000879; Hits@20 +0.000220; AUC +0.001758; AP -0.010030 |

## Confirmatory MRR family

| Dataset | Contrast | ΔMRR | Wins | Exact p | Holm p (12 tests) | Paired bootstrap 95% CI |
|---|---|---:|---:|---:|---:|---|
| cora | M1-M0 | +0.018057340 | 9/10 | 0.003906 | 0.035156 | [0.009991, 0.027253] |
| cora | M2-M0 | +0.017766419 | 9/10 | 0.003906 | 0.035156 | [0.008221, 0.029092] |
| cora | M3-M0 | +0.017839205 | 9/10 | 0.003906 | 0.035156 | [0.008432, 0.028433] |
| cora | M3-M2 | +0.000072787 | 5/10 | 0.875000 | 0.875000 | [-0.000758, 0.001022] |
| pubmed | M1-M0 | +0.029924144 | 10/10 | 0.001953 | 0.023438 | [0.021146, 0.040365] |
| pubmed | M2-M0 | +0.035387976 | 10/10 | 0.001953 | 0.023438 | [0.027043, 0.045526] |
| pubmed | M3-M0 | +0.039872960 | 10/10 | 0.001953 | 0.023438 | [0.029973, 0.051379] |
| pubmed | M3-M2 | +0.004484984 | 9/10 | 0.011719 | 0.058594 | [0.001841, 0.007184] |
| citeseer | M1-M0 | -0.019087625 | 2/10 | 0.011719 | 0.058594 | [-0.029831, -0.008591] |
| citeseer | M2-M0 | -0.015536228 | 1/10 | 0.005859 | 0.035156 | [-0.021815, -0.008813] |
| citeseer | M3-M0 | -0.011468690 | 2/10 | 0.031250 | 0.093750 | [-0.021301, -0.002579] |
| citeseer | M3-M2 | +0.004067538 | 8/10 | 0.205078 | 0.410156 | [-0.001756, 0.009234] |

The family is the predeclared four contrasts × three datasets, with seeds 0–9 paired by seed, exact two-sided sign-flip over 2^10 assignments, 10,000 paired bootstrap resamples using RNG seed 20261007, and Holm correction across 12 tests. The initially drafted 100,000-bootstrap count was corrected in the authoritative protocol before test access; the locked value is 10,000.

## Claim checks

- V3 correctly reports positive M1/M2/M3 versus M0 MRR on Cora and PubMed and negative transfer on CiteSeer.
- V3 correctly describes PubMed M3−M2 as suggestive, not Holm-significant: +.004484984, 9/10, paired CI [.001840743,.007183642], adjusted p=.058594.
- CiteSeer M2−M0 is negative and Holm-adjusted significant in the locked family (−.015536228, Holm p=.035156); this should remain prominent.
- V3's aggregate and seed statistics are numerically correct. The main numerical defect is not a Table 3 miscalculation: D7 Table 5/Figure 5 labels a dynamic-context execution as constant context.

## Figures and all tables: numerical lineage

Tables 1–7 correspond to the eight source CSVs listed in V3 tables/PROVENANCE.md (Table 6 is split into host and inner-split panels); all source hashes and manuscript copies passed. Figure 3 consumes the frozen main per-seed CSV; Figure 4 consumes paired contrast data; Figure 5 consumes R-HSPE/DSR ablation CSVs and consequently includes invalid D7 points; Figure 6 consumes stored router diagnostics and is descriptive; Figure 7 consumes frozen main MRR and efficiency data. Figures 1–2 are schematics from editable draw.io sources, not measured results. Full numerical traceability checks are in STATISTICAL_REVIEW.json and D7_ARTIFACT_AUDIT.json.
