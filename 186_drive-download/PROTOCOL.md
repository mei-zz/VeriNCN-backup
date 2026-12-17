# Stage52 fixed five-arm adaptation and response distributions

User authorization 2026-10-23: Cora/PubMed, seeds0–2, CLEAN_CAP/AUG_CAP/AUG_GEOM/AUG_RESP/AUG_PERM, fixed100epochs, 30fits. Train/validation only; no new split/test/figures/manuscript.

The original six event input weights/bias are copied; seven additional input weights start at zero, head1281parameters. Retain stage40 downstream initialization. Joint optimization with the frozen L1/L2 architecture; their graph-dependent inputs are rebuilt per observed outer graph. CLEAN_CAP uses clean training; augmented arms cycle clean/drop20_seed0/drop20_seed1, one graph/epoch, original optimization-step count and negative schedule.

Use full original positive supervision, never turn artificially removed positives into negatives. Construct adjacency only from the outer-visible edges; remove current whole-positive-minibatch canonical identities and reverse edges. Auxiliary graph features retain the historical per-candidate masking convention. All100epoch×3seed actual candidates are covered before compact cache construction.

Response and ordinary geometry distributions use the current outer graph plus two further-edge-deleted subgraphs; never restore missing edges from a clean graph. Missing events do not enter conditional response statistics as numerical zeros. Normalization is fitted only on train occurrence frequencies across actually used train views. Seven added dimensions are jointly permuted within candidate×endpoint×common role for AUG_PERM; report actual changed-event coverage.

Primary: absolute AP averaged over missingness0–30% via trapezoidal integral divided by0.3; key secondary:30% Recall@FPR<=1%. Report all predetermined metrics, clean values and actual threshold-transfer FPR. Pair on model seed after averaging perturbation seeds. +0.01 absolute AP against AUG_GEOM and AUG_PERM is a target, not guaranteed and not a reason to hide smaller coherent gains.

Correctness checks: dense distribution agreement, all-candidate schedule membership, canonical target masking, clean one-update replay, nonzero-head shape/symmetry. Record preprocessing, cache/CPU/GPU memory, training and inference costs. Preserve any failed or superseded attempts explicitly.

Initialization correction on2026-10-23: the initial implementation replaced the six inherited columns rather than copying them. Early attempts were superseded and retained under SUPERSEDED_INIT_ATTEMPT_20261023; accepted results must use the corrected copy-six/zero-seven implementation.
