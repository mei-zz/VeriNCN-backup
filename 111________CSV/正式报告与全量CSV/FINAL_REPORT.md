# Three-module formal paper experiment — final results

630/630 training trajectories and510/510 fixed-checkpoint test scores complete. No new split; all predeclared datasets, seeds and arms retained.

| Dataset | Method | Epochs | MRR mean ± SD | CE | Hits10 | Hits20 | AUC | AP |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| cora | B0 | 5 | 0.671256 ± 0.022055 | 0.711683 | 0.867552 | 0.972106 | 0.851854 | 0.511232 |
| cora | B1 | 5 | 0.689313 ± 0.012548 | 0.667857 | 0.896395 | 0.975712 | 0.874236 | 0.513556 |
| cora | B2 | 5 | 0.689022 ± 0.011111 | 0.682906 | 0.891841 | 0.975142 | 0.870291 | 0.524987 |
| cora | B3 | 5 | 0.689095 ± 0.010537 | 0.681635 | 0.892410 | 0.975142 | 0.870644 | 0.524529 |
| cora | D_CONTEXT | 5 | 0.735255 ± 0.021726 | 0.662884 | 0.938899 | 0.997343 | 0.913046 | 0.585844 |
| cora | P_COS | 5 | 0.707766 ± 0.026394 | 0.694385 | 0.903605 | 0.985958 | 0.882735 | 0.562415 |
| cora | P_COUNT_COS | 5 | 0.716577 ± 0.013643 | 0.655198 | 0.923909 | 0.986717 | 0.897277 | 0.542537 |
| cora | R_CONTEXT | 5 | 0.730241 ± 0.017431 | 0.650717 | 0.943074 | 0.997533 | 0.914222 | 0.572273 |
| cora | LPFORMER | 100 | 0.753097 ± 0.064712 | 0.244758 | 0.940417 | 0.996015 | 0.916200 | 0.648646 |
| pubmed | B0 | 5 | 0.829356 ± 0.044357 | 0.224725 | 0.997947 | 1.000000 | 0.973603 | 0.678500 |
| pubmed | B1 | 5 | 0.859280 ± 0.028990 | 0.209858 | 0.998172 | 0.999977 | 0.978442 | 0.728195 |
| pubmed | B2 | 5 | 0.864744 ± 0.029777 | 0.204565 | 0.997924 | 1.000000 | 0.979016 | 0.754880 |
| pubmed | B3 | 5 | 0.869229 ± 0.026399 | 0.204580 | 0.998127 | 1.000000 | 0.979647 | 0.753413 |
| pubmed | D_CONTEXT | 5 | 0.901430 ± 0.009371 | 0.179964 | 0.998646 | 1.000000 | 0.984920 | 0.813426 |
| pubmed | P_COS | 5 | 0.861126 ± 0.024878 | 0.206988 | 0.998172 | 0.999955 | 0.978453 | 0.746737 |
| pubmed | P_COUNT_COS | 5 | 0.892831 ± 0.013133 | 0.182476 | 0.998375 | 1.000000 | 0.983541 | 0.794792 |
| pubmed | R_CONTEXT | 5 | 0.894303 ± 0.011607 | 0.184194 | 0.998601 | 0.999955 | 0.983925 | 0.799479 |
| pubmed | LPFORMER | 100 | 0.906113 ± 0.002872 | 0.358037 | 0.999255 | 1.000000 | 0.985409 | 0.830130 |
| citeseer | B0 | 5 | 0.844403 ± 0.008647 | 0.383876 | 0.989451 | 0.999780 | 0.966910 | 0.754568 |
| citeseer | B1 | 5 | 0.825316 ± 0.018694 | 0.269377 | 0.991868 | 0.999780 | 0.964680 | 0.677853 |
| citeseer | B2 | 5 | 0.828867 ± 0.012059 | 0.277874 | 0.991209 | 0.999780 | 0.965431 | 0.697573 |
| citeseer | B3 | 5 | 0.832935 ± 0.013144 | 0.260806 | 0.992088 | 1.000000 | 0.967190 | 0.687544 |
| citeseer | D_CONTEXT | 5 | 0.885437 ± 0.012896 | 0.211177 | 0.994945 | 1.000000 | 0.978887 | 0.806282 |
| citeseer | P_COS | 5 | 0.868962 ± 0.009062 | 0.281372 | 0.989890 | 1.000000 | 0.971374 | 0.784733 |
| citeseer | P_COUNT_COS | 5 | 0.861321 ± 0.016013 | 0.232600 | 0.987033 | 1.000000 | 0.969723 | 0.761061 |
| citeseer | R_CONTEXT | 5 | 0.879830 ± 0.013741 | 0.212647 | 0.995604 | 1.000000 | 0.978006 | 0.805240 |
| citeseer | LPFORMER | 100 | 0.852296 ± 0.005970 | 0.142580 | 0.972527 | 0.998462 | 0.956044 | 0.788481 |

## Interpretation boundary

I3 is retained as the user-authorized practical module. Whether the complete DSR+I3 architecture improves each baseline is determined by the tables, not by its assigned innovation number. CE, ranking and calibration are different questions. Negative CiteSeer/simple-control comparisons remain visible.

LPFormer uses100epochs versus5for hosts, with official global PPR and an adapted shared sampler; this is a documented reference comparison rather than identical training semantics or a full public benchmark reproduction. The existing historical test has appeared in prior paper iterations; this is a new authorized frozen evaluation on that test, not fresh blind evidence.

No method, seed, epoch or dataset was changed from test results. No new split was created. Paired uncertainty is conditional on fixed graphs and optimizer seeds. No originality or causal-necessity claim follows solely from higher metrics.

Paper status: READY_FOR_DRAFT_WITH_REPORTED_LIMITATIONS. Test was not repeated for efficiency. Manuscript writing/figures may use the archived per-seed tables after review; no automatic tuning follows this bundle.
