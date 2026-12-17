# LPFormer validation-budget comparison (no new runs)

Source: `04_正式实验全量数据/逐次运行与模型评分/lpformer/runtime/training/{dataset}/seed_{0..9}/validation_epoch{5,20,100}.npz`.
Scoring: midpoint MRR on the saved validation candidate arrays (positive shape Q; negative shape Q×20). Ten seeds per dataset. These are validation scores; they are not test scores and are not used to select a checkpoint.

| Dataset | LPFormer 5 ep | LPFormer 20 ep | LPFormer 100 ep | Complete model 20 ep (BUDGET20) |
|---|---:|---:|---:|---:|
| Cora | 0.783069 ± 0.010834 | 0.791500 ± 0.013453 | 0.763510 ± 0.058233 | 0.822200 |
| PubMed | 0.904802 ± 0.002882 | 0.910968 ± 0.004810 | 0.912732 ± 0.003451 | 0.944141 |
| CiteSeer | 0.822818 ± 0.008788 | 0.850035 ± 0.010161 | 0.842956 ± 0.009120 | 0.917796 |

## What this supports

- On the same canonical validation candidates, the complete model at 20 epochs is higher than LPFormer at epochs 5, 20, and 100 on all three datasets.
- This is a **budget-matched validation comparison only**. LPFormer uses official global PPR, batch-masked propagation targets, probability CE, and a different training budget; the complete model uses NCNC logits and the frozen NCNC protocol.
- The formal LPFormer reference remains the 100-epoch **test** row (0.753097/0.906113/0.852296). Validation and test values must not be mixed.
- LPFormer's epoch-100 validation mean is lower than its epoch-20 value on Cora and CiteSeer; this is descriptive and does not justify selecting epoch 20 as a best checkpoint. The 100-epoch checkpoint is the predeclared formal reference.

## Files

- `LPFORMER_VALIDATION_BUDGET.csv` — per-seed and mean values.
- Script: `compute_lpformer_validation.py`.
