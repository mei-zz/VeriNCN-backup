# Final protocol lock

Status: LOCKED before validation training and test access. No search, validation-based tuning, checkpoint selection, rescue, or changes after this lock.

## Identity and freezes

Workspace DCDLP-main; local Git commit 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74. Remote execution will use an isolated DCDLP-main deployment with a hash manifest; the older /home/ubuntu/lchr_v2 is not overwritten. Frozen definitions are FREEZE_I1.json and FREEZE_I2.json.

## Common training

- Datasets: Cora, PubMed, Citeseer.
- Main and ablation seeds: 0..9, paired across arms.
- Five epochs; score the fixed final-epoch checkpoint once on validation.
- Use exact frozen V17.4/V32 NCNC architecture, per-dataset NCFG, Adam groups, negative sampler, in-batch maskinput=True behavior, feature constructor, target masking and branch/router initialization.
- Precompute the five-epoch per-seed PyG negative schedule from train positives only. Every arm shares and verifies it. No validation/test-label filtering.
- Train-positive feature requests remove their own target edge. Validation/test structures use the training graph only. Feature normalization uses that seed's actual training occurrences only.
- No best-checkpoint selection.

| Dataset | xdp | tdp | pt | preedp | predp | gnndp | scale | offset | alpha | gnnlr | prelr | batch | twolayerlin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Cora | 0.7 | 0.3 | 0.75 | 0.4 | 0.05 | 0.05 | 4.3 | 2.8 | 1.0 | 0.0043 | 0.0024 | 1152 | false |
| Citeseer | 0.4 | 0 | 0.75 | 0 | 0.55 | 0.75 | 6.5 | 4.4 | 0.4 | 0.0085 | 0.0078 | 384 | true |
| PubMed | 0.3 | 0 | 0.5 | 0 | 0.05 | 0.1 | 5.3 | 0.5 | 0.3 | 0.0097 | 0.002 | 2048 | false |

## Locked models and exact overlap reuse

Primary: M0=NCNC/B0; M1=NCNC+R/B1; M2=NCNC+R/G/P uniform/B4; M3=NCNC+DSR/B6.

Innovation 2: B0=A0; B1=A1; B2=NCNC+G/A2; B3=NCNC+P/A3; B4=A4; B5=global learned weights/A5; B6=full dynamic DSR/A6; B7=DSR(G,G,G)/A7; B8=DSR(R,R,R)/A8; B9=shuffled router context/A9; B10=constant router context/A10. A4-A10 preserve V32's 308-parameter convention, including its disconnected capacity pads in A4/A5.

R ablations: R0=B1; R1 zeroes rank descriptors but retains counts; R2 retains descriptors, zeros both count channels; R3 mean only; R4 max only; R5 mean+max without counts; R6 collapses repeated identical tokens and uses the unique-token count; R7 shuffles rank descriptors within exact token-count/support strata while retaining candidate counts; R8 uses a candidate-independent constant input in the 75-parameter active branch. All keep R0 slot-0 initialization and 75 parameters.

DSR ablations: D0=B4; D1=B5; D2=B6; D3/D4/D5 mask R/G/P router weight to zero while keeping the 308-parameter three-slot model; D6=B9; D7=B10; D8=B7; D9=B8; D10 zeros the two R coverage router inputs; D11 zeros the two path coverage inputs; D12 zeros endpoint-degree context. D10-D12 preserve exact model capacity.

Unique core arms: B0-B10 + R1-R8 + D3-D5 + D10-D12 = 25 x 3 datasets x 10 seeds = 750 runs. Shared arms are reused once and are never double-counted.

## Auxiliary validation matrices

- NCN host: NCN and NCN+R, seeds 0..9, five epochs: 60 runs.
- Split robustness: derive three validation splits from original training positives using split seeds 320032, 320033, 320034. Train M0/M1/M3 with seeds 10,11,12 per split and dataset: 81 runs. These remain validation-only and cannot tune the model.
- Total pretest neural runs: 891.

## Metrics and inference discipline

MRR primary. Secondary: Hits@10, Hits@20, ROC-AUC, AP where valid, CE. Report per-seed values, mean, sample SD, median, paired deltas, wins, and 95% paired bootstrap percentile intervals. Use all 2^10 exact sign assignments for 10-seed paired sign-flip tests. Bootstrap: 10,000 paired resamples, RNG seed 20261007. Never claim all metrics improve unless every metric does.

## Coverage and efficiency

Use train-only occurrence-weighted quantile bins: zero/absent, then tertiles over nonzero values for R token/support, P path context and GRAPH common-neighbor count. Bins are descriptive only. Save candidate features, scores, labels, reciprocal-rank contributions and router weights.

Record parameters, added parameters, preprocessing and cache bytes, epoch/total train seconds, validation/test inference seconds, peak CPU RAM and GPU VRAM. Run five warm-up/repeat timing trials on validation on the same V100. The final test pass is single-use; record its elapsed inference time once, never rerun test for timing.

## Test

The final test scorer runs once only after every validation run and ledger audit passes. It uses only the fixed final checkpoints, writes access/hash logs, and cannot trigger any model, epoch, feature, hyperparameter, or dataset change.
