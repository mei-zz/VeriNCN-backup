# L3_WITNESS_CONTRAST_20261020 — one bounded L3 improvement

## Stop and diagnostic basis

User requested cancellation of the remaining SOC attribution jobs and a new improvement based on delegated diagnosis. SOC_ATTRIBUTION100_20261020 was stopped with51/60 completed,45citation controls complete and6collab complete; all files/checkpoints preserved. No source/result deletion. Original L3 remains retained; failure to isolate SOC is not failure of originalL3.

The observed controls are consistent with overly restrictive second-order compression and model/optimization interaction, not proof of a specific cause. Cora SOC−CAPACITY MRR+.000775(1/3); PubMed SOC−NO_SOC−.001269(0/3); CiteSeer FOUR exceedsSOC by.002627. These facts do not demonstrate higher-order distribution information will improve prediction.

Two reviewers propose nonlinear cross/self neighborhood evidence, while the implementation reviewer proposes finite-frequency distribution discrepancy. Main agent selects the former to avoid excluding degree-one neighborhoods and to minimize a new statistical-estimator family. This is one fixed candidate, not a temperature or model search.

## Definition frozen before feature generation

Unit raw attributes x; candidate-local target-deleted training neighborhoods N_u^-v and N_v^-u. For a query vector x_t:

F_i(t)=tau*log[(1/|N_i|) sum_{w in N_i} exp(x_t dot x_w/tau)].

Define d_u=F_u(v)-F_u(u), d_v=F_v(u)-F_v(v), and z=[(d_u+d_v)/2, abs(d_u-d_v)]. Empty-neighborhood F is defined as0; report coverage. A single-neighbor F equals its dot product, so the nonlinear effect vanishes there. Use exact full neighborhoods, no sampling/random projection. Stable computation uses global shift1 because unit-vector inner products are bounded[-1,1].

Temperature is fixed once per dataset from training-visible unique-edge cosine standard deviation: tau=clip(std(train-edge cosine),.02,.2). No labels fromvalidation, no search, learned temperature or later rescue changes. Source features and diagnostics explicitly record the scale and effective witness counts.

Keep original L1/L2/L3 host definition unchanged. Append a33parameter2→8→1ReLU head with zero output initialization. New features receive training-frequency standardization. This is a new optional residual, not silent replacement of the originalL3.

## Arms and exact controls

- WITNESS: the two features above.
- LINEAR_PAIR: replace each F by arithmetic mean of the same neighbor dot products, keeping the same bidirectional mean/imbalance form and33parameterhead. Distinguishes nonlinear aggregation from merely exposing directional imbalance or changing normalization.
- FOUR_LME: all four F_u(u),F_v(v),F_v(u),F_u(v) feed a4→4→2→1head,33parameters; symmetric average under endpoint swap. Tie training means and second moments within swapped coordinate pairs beforeSD. Tests whether the explicit cross/self construction improves over a plain head with the same information. Same parameter count, different layer shapes; not tensorwise identical initialization.
- SHUFFLED_AXES: same WITNESS construction after the fixed coordinate permutation seed20261023 applied to query vectors only. An equivalent inverse permutation can be viewed on neighbors; this breaks semantic coordinate alignment without changing neighborhood sizes. It is not candidate-correspondence shuffling. Use its own training normalization.

Reuse completed NO_SOC and CAPACITY in experiment29 on exactly the same splits,seeds,budgets; do not retrain them. ExistingFOUR_MOMENT/VAR/SOC remain historical comparators but are not renamed or promoted as new algorithms.

## Small first, then conditional long budget

Datasets Cora and CiteSeer, seeds0/1/2. Their use is exploratory, chosen after prior results and for cheap screening; it is not a sealed transfer evaluation or evidence of generalization toPubMed/collab.

PhaseA:4newarms×2datasets×3seeds=24trajectories, fixed20epochs. Same host initialization, training-visible graph,target masking,optimizer/lr/batch and exact negative schedule as experiment28/29. Save epochs5,10,20; primaryscreenMRR20. Record allsixmetrics without selective seed reporting.

Promotion per dataset: for at least one predeclared metric(MRR,Hits10,Hits20,CE,AUC,AP), WITNESS must have favorable mean and at least2/3paired wins against BOTH NO_SOC and CAPACITY on that same metric. No all-dataset/all-metric or significance gate. Strong LINEAR/FOUR/shuffle controls are fully reported and narrow mechanism claims, not automatically erase a practical signal.

PhaseB only on qualifying datasets: continue all four arms and all3seeds from the exact20epoch model/optimizer/RNG checkpoint to fixed100epochs. This is the same training trajectory, not24extra independentfits or a new split. Up to24continuations80moreepochs; at most24distinctnewtrajectories. No new architecture, temperature or seed choice. Fixed100MRR primary; same11-point validation grid and best-validation secondary as prior100protocol. If PhaseA has no qualifying dataset, stop without long runs. A positive20-only signal is screening evidence, not final paper proof.

## Minimal correctness and scientific limits

Before training: compare fullGPU computation to toy brute force; check endpoint swapping, target-edge fresh deletion, empty/singleton neighborhoods, and a unit-vector example with identical whole-neighborhood mean/covariance but different nonlinear evidence. This demonstrates representation distinction on that example, not novelty or predictive gain. Fit no feature using validation labels.

Report feature coverage/variation, nonlinear-minus-linear variation, correlations withSOC/cosine/linearfeatures, and descriptive regression residuals on candidate features. Near-zero variation stops training; no strict coverage campaign or newholdout. Match same-shaped head initialization using fork_rng/seed20261023+seed and exact host hashes. Save allperseedresults,rawscores,pairedcontrasts,low-degreegroups,branchinputs/outputs,normalizedself/crossevidence,effectivewitnesscounts,maxweights,loss,timing,training-negativehashes,20/50/100recoveryweightsandbestweights. New inference uses validation only; no old/new test.

## Novelty audit and conservative story

This is not probability-density estimation, a calibrated likelihood ratio, a newsoftmax function or a first candidate-adaptiveattention mechanism. LPFormer already learns adaptive candidate pairwise encodings with attention (https://arxiv.org/abs/2310.11009); PNA combines multiple aggregators (https://arxiv.org/abs/2004.05718). Nonlinear distribution embeddings are established (https://jmlr.org/papers/v19/16-291.html).

Potential contribution is limited to the concrete same-neighborhood cross-versus-self evidence correction plus bidirectional imbalance as a lightweight LP supplement. It may overlap prior attention/log-partition pooling; originality remains unconfirmed. If plainFOUR orLINEARmatches, retain the empirical design if useful but narrow this explanation. Do not turn a genericMLPwin into a third new algorithm. If no useful signal, stop this family, retain originalL3 and completed external evidence, and do not automatically rescue by changingtau or launchingcollab.

## Resources and handoff

10.16.126.245 / mei_env. ExistingSOCqueuesstopped; do not restartthem. LocalGit plus remote projectpath/layout/sourcehashverification; remoteno.git disclosed. Smallcitationdatasets only, up to6memory-admittedworkers,8secondlaunchstaggering. Initialfreeabout4.7GiB; estimatedmaxoutputsunder1.5GiB; keep2GiBreserve. No serverdeletionneeded.

Stop foreground monitoring after exactfeatureprecheck,4realgradientchecks and advancing detachedtraining. Controller executes only this finite protocol, then stops. No test,newsplit,figures,manuscriptupdatesorautomaticnextcandidate.
