# Adaptive L3: bounded collab screen after observed failure strata

Task L3_ADAPTIVE_BACKGROUND_COLLAB_20261019. Workspace DCDLP-main.

## Evidence motivating this new version

Original3-model collab batch COMPLETE9/9. Full20Hits50.634229 vsNCNC.640298, but top10/AUC positive. Fixed-checkpoint removal of additive L3 hurts globalHits50 by.013276 on average(all3); therefore do not blame all full-model shortfall onL3. Exploratory strata: min endpoint degree2–3 and4–6 full-minus-removeHits50−.011563/−.004616(all3negative),degree>=7+.028756(all3positive); low local-attribute-consistency b stratum also negative. These posthoc diagnostics motivate a hypothesis, not blind confirmation. Actual Link-MoE2-expert adaptation completed, with limitations and full-author-roster benchmark still pending.

## Frozen design before new training

Retain original graph split/candidates, fixed negatives, all host/R/G/P/router definitions/initializations and optimizer from PAPER_OGBL_COLLAB_20261019. Original r remains in L2 router in ALL arms; this experiment varies ONLY additive L3. No old model/result edits. No new graph split or test. No plots/manuscript.

Reference: original Proposed lambda1,head2→8→1,33params; reuse seeds0/1/2 exact saved5/20validation outputs.

Nine new20epoch fits: ADAPTIVE / ORDINARY_MLP / SHUFFLED_CONDITION ×seeds0/1/2. Final20checkpoint primary;5secondary, all reported. No automatic seed extension/rescue or parameter sweep.

Reliability z = training-standardized [log1p(min masked endpoint degree),log1p(CN),b], where b=(xu·mu+xv·mv)/2 from the same original training graph/candidate deletion. No labels/validation statistics in scaling. Node features and neighbors normalized exactly as originalL3.

ADAPTIVE: lambda=2sigmoid(Linear4→1(ReLU(Linear3→4(z)))),21params, final lambda layer zero so lambda starts exactly1. r_adaptive=q-lambda*b. Original33parameter [cosine,r]head retained. Normalize r_adaptive with the ORIGINAL lambda1 training mean/std; implementation r_z_original+(1-lambda)*b/std_r preserves exact initial original r. Lambda bounded0–2, no regularizer or tuning. Total54active-path parameters for added semantic module.

ORDINARY_MLP: [cosine_z,q_z,b_z,logdegree_z,logCN_z]→3ReLU→7ReLU→1,54parameters exactly; final layer zero. Same five distinct information variables as adaptive, no smaller information budget. This stronger ordinary nonlinearity control is required to rule out a mere parameter/input increase. It is a different functional shape, not claimed equal effective expressivity.

SHUFFLED_CONDITION: same54parameter adaptive architecture/initialization, but jointly permute reliability vector within fixed cosine bins(width.2) separately in unique TRAIN candidate pool and unique validation candidate pool, label-free. Keep candidate q,b/cosine and all other inputs unchanged. Report actual feature-change rates and train occurrence weights. Does not move validation labels/features into training. If shuffling weak, don't claim mechanism resolved.

New main added parameters1802 vsoriginal1781; model total39949 vsreference39928. ADAPTIVE/MLP/SHUFFLE all exactly matched; reference has21fewer and isn't the capacity-disentangling comparator. Same predictorLR.0037/hostLR.0082,batch8192,official collab64dim host,shared schedules.

Metrics: official full-validation Hits50 primary; Hits10/20/100,global_pool_MRR,CE,AUC,AP secondary. Full100000negative pool identical across arms/reference; do not compare against Link-MoE calibration-tail absolute scores. Retain useful metric-specific gains, but do not claim adaptive structural necessity unless gain survives ordinaryMLP and effective shuffle controls. A gain only vs lambda1 remains a performance lead with parameter/conditioning explanation unresolved. Novelty NOT_CONFIRMED; no priority claims.

Stop after bounded ninefits and report; no automatic further algorithm or test. Preserve originalL3 even if newcandidate fails.
