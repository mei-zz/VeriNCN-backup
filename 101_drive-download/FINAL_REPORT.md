# PAPER_EXPERIMENTS_FINAL_01 — Final report

## Protocol status

- Workspace: DCDLP-main. Validation ledger: 891/891 unique rows ({'FINAL': 750, 'NCN_FINAL': 60, 'SPLIT_320032': 27, 'SPLIT_320033': 27, 'SPLIT_320034': 27}).
- Final test: 120/120 frozen scores; test opened after validation gate; no test-directed model selection.
- R-HSPE and DSR V32 remained frozen. M0=NCNC, M1=NCNC+R-HSPE, M2=uniform R/G/P, M3=DSR(R/G/P).
- All main results below use the single final test pass. Ablations, NCN host and split robustness are validation-only.

## Main results

| Dataset | Method | MRR mean ± SD | median | ΔMRR vs M0 | paired wins | CE | Hits@10 | Hits@20 | AUC | AP |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| cora | M0 | 0.6713 ± 0.0221 | 0.6720 | 0.0000 | 0/10 | 0.7117 | 0.8676 | 0.9721 | 0.8519 | 0.5112 |
| cora | M1 | 0.6893 ± 0.0125 | 0.6841 | 0.0181 | 9/10 | 0.6679 | 0.8964 | 0.9757 | 0.8742 | 0.5136 |
| cora | M2 | 0.6890 ± 0.0111 | 0.6874 | 0.0178 | 9/10 | 0.6829 | 0.8918 | 0.9751 | 0.8703 | 0.5250 |
| cora | M3 | 0.6891 ± 0.0105 | 0.6867 | 0.0178 | 9/10 | 0.6816 | 0.8924 | 0.9751 | 0.8706 | 0.5245 |
| pubmed | M0 | 0.8294 ± 0.0444 | 0.8425 | 0.0000 | 0/10 | 0.2247 | 0.9979 | 1.0000 | 0.9736 | 0.6785 |
| pubmed | M1 | 0.8593 ± 0.0290 | 0.8695 | 0.0299 | 10/10 | 0.2099 | 0.9982 | 1.0000 | 0.9784 | 0.7282 |
| pubmed | M2 | 0.8647 ± 0.0298 | 0.8750 | 0.0354 | 10/10 | 0.2046 | 0.9979 | 1.0000 | 0.9790 | 0.7549 |
| pubmed | M3 | 0.8692 ± 0.0264 | 0.8802 | 0.0399 | 10/10 | 0.2046 | 0.9981 | 1.0000 | 0.9796 | 0.7534 |
| citeseer | M0 | 0.8444 ± 0.0086 | 0.8457 | 0.0000 | 0/10 | 0.3839 | 0.9895 | 0.9998 | 0.9669 | 0.7546 |
| citeseer | M1 | 0.8253 ± 0.0187 | 0.8332 | -0.0191 | 2/10 | 0.2694 | 0.9919 | 0.9998 | 0.9647 | 0.6779 |
| citeseer | M2 | 0.8289 ± 0.0121 | 0.8344 | -0.0155 | 1/10 | 0.2779 | 0.9912 | 0.9998 | 0.9654 | 0.6976 |
| citeseer | M3 | 0.8329 ± 0.0131 | 0.8360 | -0.0115 | 2/10 | 0.2608 | 0.9921 | 1.0000 | 0.9672 | 0.6875 |

## Confirmatory paired MRR contrasts

| Dataset | Contrast | ΔMRR | 95% paired bootstrap CI | wins | exact p | Holm p |
|---|---|---:|---:|---:|---:|---:|
| cora | M1-M0 | 0.0181 | [0.0100, 0.0273] | 9/10 | 0.00391 | 0.03516 |
| cora | M2-M0 | 0.0178 | [0.0082, 0.0291] | 9/10 | 0.00391 | 0.03516 |
| cora | M3-M0 | 0.0178 | [0.0084, 0.0284] | 9/10 | 0.00391 | 0.03516 |
| cora | M3-M2 | 0.0001 | [-0.0008, 0.0010] | 5/10 | 0.87500 | 0.87500 |
| pubmed | M1-M0 | 0.0299 | [0.0211, 0.0404] | 10/10 | 0.00195 | 0.02344 |
| pubmed | M2-M0 | 0.0354 | [0.0270, 0.0455] | 10/10 | 0.00195 | 0.02344 |
| pubmed | M3-M0 | 0.0399 | [0.0300, 0.0514] | 10/10 | 0.00195 | 0.02344 |
| pubmed | M3-M2 | 0.0045 | [0.0018, 0.0072] | 9/10 | 0.01172 | 0.05859 |
| citeseer | M1-M0 | -0.0191 | [-0.0298, -0.0086] | 2/10 | 0.01172 | 0.05859 |
| citeseer | M2-M0 | -0.0155 | [-0.0218, -0.0088] | 1/10 | 0.00586 | 0.03516 |
| citeseer | M3-M0 | -0.0115 | [-0.0213, -0.0026] | 2/10 | 0.03125 | 0.09375 |
| citeseer | M3-M2 | 0.0041 | [-0.0018, 0.0092] | 8/10 | 0.20508 | 0.41016 |

## Scope and limitations

- External structural methods without a verified, task-compatible implementation are reported as NOT_COMPARABLE; no values were fabricated.
- CN, AA, and RA use only the training graph and validation candidates. Host and ablation comparisons are not mixed into the final test table.
- Isolated preprocessing seconds, test inference wall time, and training-process peak CPU RAM were not recorded by the frozen runner. Training wall time, cache bytes, sampled validation-process RSS, GPU peak allocation, and the required validation-only repeated inference timing are reported separately; unavailable fields remain NR.
- Per-candidate descriptive tables and train-derived coverage bins do not drive model selection.

## Audit status

- Numerical audit: PASS
- Leakage audit: PASS
- Completeness audit: PASS
- Test used for model selection: NO
- Innovation 1 modified: NO

See `PAPER_RESULTS_SUMMARY_ZH.md`, `11_TABLES/`, and `10_FIGURES/` for the final outputs.
