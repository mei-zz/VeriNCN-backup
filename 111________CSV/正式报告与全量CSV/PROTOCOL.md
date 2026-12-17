# Three-module formal publication experiment — locked existing split

User-directed update2026-10-17: no new data split or independent holdout is requested in this or subsequent tasks. The selected context-contrast module is now included as Innovation3. I1/I2 definitions remain frozen. This experiment measures its standalone increment and integration with DSR; it does not require fresh-split confirmation to retain the module.

## Existing publication protocol

Use the canonical publication train/validation/test arrays and all optimizer seeds0..9. Primary host protocol is five epochs and the fixed final checkpoint, matching PAPER_FINAL_EXPERIMENTS. Earlier20epoch discovery evidence is a separate existing-protocol result and is not mixed into the new main test table. There is no new partition, best-epoch search, dataset choice, or performance-based exclusion. Old results remain intact; all compared host trajectories are newly fitted under this common recipe. The dataset-specific NCNC settings and I1/I2 encoders/initializations are unchanged.

I3 uses frozen x normalization and individually target-deleted contexts: c=cos(xu,xv), q=(xu·mv+xv·mu)/2, b=(xu·mu+xv·mv)/2, r=q-b. The two-input33parameter residual head receives[c,r], initialization350100+seed and a zero final layer. Training-occurrence normalization uses only each seed's five-epoch training schedule. Candidate masking is individual in auxiliary caches and batchwise in the unchanged host; the distinction is disclosed.

## Main and ablation models

All16arms on NCNC,3datasets×10seeds=480fits:

| ID | Definition |
|---|---|
| B0 | NCNC |
| B1 | NCNC+R-HSPE |
| B2 | NCNC+fixed equal R/G/P fusion |
| B3 | NCNC+DSR |
| D_CONTEXT | NCNC+DSR+I3[c,r], complete model |
| P_COS | NCNC+COS[c,c] |
| P_COUNT_COS | NCNC+nonlinear COUNT203+COS33,236 added parameters |
| R_COS | NCNC+R-HSPE+COS |
| R_CONTEXT | NCNC+R-HSPE+I3 |
| D_COS | DSR+COS[c,c] |
| D_MEAN | DSR+[c,neighbor-mean similarity] |
| D_CROSS | DSR+[c,uncentered q] |
| D_SHUFFLE | DSR+[c,conditionally shuffled r] |
| D_SELF | DSR+[c,self-affinity b] |
| D_NO_COS | DSR+[r,r], remove direct cosine coordinate |
| N_CONTEXT | NCNC+I3, without I1/I2 |

The D_* heads all have33trainable parameters and identical initialization; duplicated features have lower effective input rank and are identified as such. The old fixed-fusion model retains its historical disconnected padding convention, not an assertion of equal active capacity with DSR. The COUNT control is236parameters and is explicitly a strong simple reference, not a matched-capacity I1 causal proof. Existing I1/I2 ablation tables can be reused as historical validation evidence; this study does not rerun every old token/routing variant or alter their negative conclusions.

Host generalization: NCN with B0/B1/B3/D_CONTEXT, same3datasets×10seeds×5epochs=120validation-only fits. This changes only the base predictor choice through the frozen NCN factory; I1/I2/I3 modules are identical.

External reference: official-source LPFormer with frozen HeaRT dataset settings,100fixedepochs,3datasets×10seeds=30fits. The first5epochs of its pre-generated negative schedule must equal the canonical shared host schedule. The original global training PPR remains unmasked while propagation targets are batch-masked; this differs from the host's structural semantics.100vs5epochs is a declared reference-budget difference. No original-public-benchmark reproduction/SOTA claim follows from this adapted comparison.

Total630training trajectories. Primary test batch510fixed checkpoints: all480NCNC arms plus30LPFormer. NCN transfer remains validation-only. Report MRR, Hits10/20, AUC, AP and CE with source pointers, per-seed values and adverse controls. Mixed probability/logit output conventions are made explicit; no CE calibration claim from ranking alone.

## Test authorization and freeze

The user explicitly authorized one unified final test evaluation after the recipe is frozen. Save protocol/source hashes before training. Before opening any new test candidates or test feature stores, require630successful validation trajectories, checkpoint hashes and training inputs/schedules matching the lock. This is an integrity gate, not a validation-performance promotion gate. Evaluate every predeclared test checkpoint, regardless of observed validation direction. Each checkpoint receives one successful saved test score; no test rerun for timing or method selection. Failures preserve progress and halt, with no automatic rescue.

The historical test has already appeared in prior paper results. This is another authorized frozen evaluation on an existing test, not a new blind holdout. Repeated prior validation/test exposure and optimizer seeds sharing source graphs remain limitations. A low score cannot trigger dataset/split/epoch/feature redesign. Manuscript wording follows actual outcomes; I3 naming does not by itself prove theoretical originality.

## Efficiency, interpretation and execution

Record per-epoch/total train and validation/test inference seconds, process peakRSS, allocated CUDA peak, parameters, source/cache hashes and incremental I3 preprocessing. Reused historical structural-cache construction cost is not remeasured or reported as free preprocessing. Measure isolated validation inference after all training, only seed0 B0/B3/D_CONTEXT and LPFormer, one warmup and five timed trials; test is never repeated for timing. Save validation router/context diagnostics for figures.

Statistics: paired10seed mean/sampleSD, differences, wins, fixed10000 paired-bootstrap draws and exact1024sign assignments. Holm correction across18predeclared dataset×main contrasts. Report these as optimizer-seed uncertainty conditional on each fixed graph/split. Significance is descriptive support, not the user's mandatory retention gate.

Up to3CPU preparations and6GPU fits, twoCPUthreads per fit, live memory/disk admission checks and12GiB maximum reservedGPUmemory; LPFormer reserves3GiB and hosts1.4GiB. Existing datasets and ongoing experiment directories are preserved. Free-space reserve2GiB. Old caches are read-only; no new split or model search. Foreground can stop after stable detached training. The controller finishes with complete tables/data and an evidence-based paper-readiness report. Manuscript and figures are the next step when metrics are reviewed; failed/negative data are not hidden.
