# Context contrast — exploratory final results

All45 fixed20epoch trajectories complete; three optimizer seeds on each existing discovery graph. No test/sealed scoring.

| Dataset | Arm | CE | MRR | Hits10 | Hits20 | AUC |
|---|---|---:|---:|---:|---:|---:|
| cora | COS | 0.33276659 | 0.77892782 | 0.98586310 | 1.00000000 | 0.95284615 |
| cora | MEAN | 0.34762864 | 0.77867408 | 0.98288690 | 1.00000000 | 0.94942345 |
| cora | CROSS | 0.35616531 | 0.77237249 | 0.98363095 | 1.00000000 | 0.94819735 |
| cora | CONTRAST | 0.35131886 | 0.79278692 | 0.98586310 | 1.00000000 | 0.95510329 |
| cora | SHUFFLE | 0.33430128 | 0.77946462 | 0.98735119 | 1.00000000 | 0.95243551 |
| pubmed | COS | 0.13028171 | 0.92296760 | 0.99920361 | 1.00000000 | 0.98831042 |
| pubmed | MEAN | 0.13435644 | 0.92429515 | 0.99929210 | 1.00000000 | 0.98844978 |
| pubmed | CROSS | 0.12841851 | 0.92517929 | 0.99920361 | 1.00000000 | 0.98853768 |
| pubmed | CONTRAST | 0.12535575 | 0.92882794 | 0.99946907 | 1.00000000 | 0.98936502 |
| pubmed | SHUFFLE | 0.13006091 | 0.92287703 | 0.99920361 | 1.00000000 | 0.98833708 |
| citeseer | COS | 0.22167653 | 0.86451727 | 0.98708010 | 0.99827735 | 0.96582871 |
| citeseer | MEAN | 0.22257498 | 0.87641590 | 0.98794143 | 0.99913867 | 0.96761936 |
| citeseer | CROSS | 0.16279933 | 0.87738899 | 0.98708010 | 0.99741602 | 0.96627150 |
| citeseer | CONTRAST | 0.30726364 | 0.87565795 | 0.98966408 | 1.00000000 | 0.97189705 |
| citeseer | SHUFFLE | 0.26082630 | 0.86938223 | 0.98191214 | 1.00000000 | 0.96646346 |

Screen decision: EXPLORATORY_POSITIVE. Mechanism remains unresolved; no originality or independent replication is inferred.

Per-seed values, all paired contrasts and source pointers: RESULTS.json. Negative CE differences favor the candidate. No automatic extension is scheduled.
