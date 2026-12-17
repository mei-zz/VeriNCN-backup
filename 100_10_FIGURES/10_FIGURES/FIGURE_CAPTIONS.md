
## FIGURE_A_MAIN_PERFORMANCE

MRR on the single final test pass. Points show individual seeds; larger points and error bars show mean and sample SD. No test result was used for model selection.

## FIGURE_B_PAIRED_SEEDS

Each line connects the same seed under M0→M1 and M2→M3 for final test MRR.

## FIGURE_C_INNOVATION_GAINS

Distribution of paired per-seed test MRR gains for R-HSPE (M1−M0) and DSR increment over uniform fusion (M3−M2).

## FIGURE_D_ROUTER_WEIGHTS

DSR candidate-specific router weights on the frozen test candidate population; points underlying distributions are deterministic sampled rows in the companion CSV. Dashed line is uniform 1/3.

## FIGURE_E_ROUTER_BY_CONTEXT

Mean learned router weights stratified by R token-count bins. Bin thresholds are occurrence-weighted tertiles over nonzero train candidates only; descriptive test analysis.

## FIGURE_F_STRUCTURAL_COVERAGE

Descriptive per-query contribution of the full DSR model over NCNC by R token-count bins. Query labels are used only to compute held-out metrics after the single final pass; occurrence-weighted bin boundaries use train features only.

## FIGURE_G_PERFORMANCE_EFFICIENCY

Test MRR versus mean logged training wall time over 10 seeds. Points are labeled by method; exact parameter counts are listed under each dataset panel and in the source CSV. Per-model test inference time was not persisted by the frozen runner and is marked NR in the source data.
## FIGURE_H_ABLATION_HEATMAP

Validation-only mean paired ΔMRR: R-component rows relative to R0/B1; DSR-component rows relative to D2/B6. No test values enter the ablation heatmap.
