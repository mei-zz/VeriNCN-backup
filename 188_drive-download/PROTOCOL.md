# Stage 53 frozen host diagnostic (2026-10-23)

Cora and PubMed, existing FINAL split, seeds 0/1/2. Reuse each completed stage43 M0 epoch100 checkpoint. Three additional100epoch fits per seed: FROZEN_RAW, FROZEN_RESP, JOINT_RESP;18 full fits total. Do not evaluate test. Fixed additional epoch100 is primary, clean validation MRR primary; retain AP/AUC/Hits/CE and every seed.

Same1169parameter set head initialization and same M0 checkpoint per seed. RAW substitutes cross/own cosine for response channels; all other metadata and pooling unchanged. Fresh Adam in every stage2 arm, historical frozen learning rates and batch size. Replay exact original100epoch negative schedule; verify every negative hash. Shared epoch-start RNG seeds pair minibatch ordering. Frozen arms fix encoder and decoder parameters and BN/dropout in eval mode; frozen decoder forward uses no_grad. Joint arm uses normal train mode. This explicit mode difference is part of the training-strategy comparison.

Host uses official minibatch-positive maskinput=True throughout both frozen and joint training. Event input reuses existing per-target masked caches and train-frequency normalization. No unmasked positive-score cache is substituted for the frozen host. Frozen host full state, including buffers, is checked after every epoch.

Each arm costs100 additional epochs atop100 shared M0 pretraining epochs; report cumulative200 epochs without portraying M0 pretraining as free. Full stage2 budget is1800 training epochs, plus discarded two-minibatch smoke per dataset/arm. M0 validation scores are reused. Smoke must replay the old M0 scores within1e-4, verify zero initial residual and nonzero second-step input/head gradient, and complete validation. Smoke and full runs are distinct processes.

Preflight gates both datasets and all three arms, checks matching checkpoint/host/head/capacity, then admits at most2 workers with measured peak-GPU reserve and3GiB disk reserve. Preserve all logs/results and old definitions. A nonzero failure marks the controller failed; no silent dropping of jobs. No manuscript or figure generation.
