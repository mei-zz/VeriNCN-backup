# V28 Topological Signal Consolidation

Canonical protocol: CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1.
Workspace identity: DCDLP-main, audited server checkout /home/ubuntu/lchr_v2.
The workspace_info tool is unavailable in this session; WORKSPACE_AUDIT.json records equivalent identity verification using frozen canonical manifests and source hashes.

Historical V27 definitions are reused exactly. SHARED is the literal V22 DUP decoder and is jointly trained with each added feature branch; NCNC stays frozen. The new branch is Linear(6,8), ReLU, Linear(8,1), with zero final weights/bias. SHARED has30529parameters, all12 fusion arms have30594. Feature blocks are standardized with float64 train5-schedule population moments; zero blocks remain zero. Duplicated blocks use the same semantic scaler. Shuffled H uses real H scaling. Same initialization stream27002+seed for every fusion head. Optimizer, loss, floor minibatches, microbatch256, frozen backbone inputs and negative schedules remain canonical.

Arms: SHARED; ZERO6=[0,0,0]; GRAPH6=[G,0,0]; MULT6=[0,M,0]; GDUP=[G,G,0]; MDUP=[M,M,0]; GM=[G,M,0]; GP=[G,P,0]; GMH=[G,M,H]; GMS=[G,M,Hshuffle]; GMP=[G,M,P]; GMG=[G,M,G]; GMC=[G,Mconditionalshuffle,0].

Conditional M shuffle: candidate-key deterministic cyclic derangement within each split and exact strata (projected common-neighbor count, sorted floorlog2(projected degree+1) pair, sorted floorlog2(endpoint-exclusive incidence degree+1) pair). No label use or fallback. Singletons unchanged. Unique-key feature multiset exact; scheduled occurrence weighted marginal shifts explicitly measured. CONTROL_WEAK if matched fraction<80% or actual changed fraction among matched<10%. Weak controls cannot support a mechanism claim.

Phase0 reuses historical SHARED/ZERO/GRAPH/MULT/HDP only after checking source/cache hashes, checkpoint hashes, tensor hashes, scores, metrics and trajectory hashes. No new comparison training before this pass.

PhaseA Cora/PubMed seeds0,1,2 final5epochs, all arms. PubMed seed0 independent duplicates of GM/GMH/GMS/GMP, including independently recomputed normalized feature caches, must match bitwise.

Four independently classified hypotheses: GRAPH vs SHARED/ZERO6; MULT vs SHARED/ZERO6; GM primary vs GDUP/MDUP, secondary vs GRAPH6/MULT6/GP/ZERO6/SHARED/GMC; GMH primary vs GM, mechanisms vs GMP/GMG/GMS and capacity vs SHARED/ZERO6. LEVEL1 retains any positive paired primary seed. LEVEL2 requires positive mean and2/3wins on at least one matched contrast or positive primary means on both datasets. Select at most2 using number of positive cross-dataset minimum-primary means, then average minimum-primary effect, then number of feature blocks. Report all observations regardless of selection.

PhaseB selected hypotheses and exact controls seeds3-7, final5epochs. Report new-seeds-only and all8 separately, with paired-seed percentile bootstrap intervals (10000 draws, seed280028; descriptive, no significance claim). New canonical caches are generated privately, preserving official negative sampling and NCNC10epoch frozen backbone definitions. Existing verified C0 seeds3,4 may be read; seeds5-7 receive new identical-protocol C0 training. Unused CHRI donor transport is dummy in private caches since literal DUP never consumes donors; B normalization is the exact canonical epoch1 rule.

Inner evaluation per dataset only if selected hypothesis has positive new-seed mean against all its primary controls. Fixed10% undirected original-training positive holdout, seed280016. Remaining original edges only form inner-train.20 unique per-query uniform endpoint-corruption negatives exclude the original training pool only. Node attributes remain visible; no original validation labels enter split or negatives. Rebuild raw-star, descriptors, contexts and target masks from inner-train. Fresh NCNC C0 final10epochs trained on inner-train only. Never reuse a full-training checkpoint. Compare paired auxiliary final5 and final10epoch budgets, seeds3,4,5, with common first5 schedules, training-only first5 feature scaler, union10 feature lookup cache. Original and inner protocols never pooled.

Promotion to REPLICATED_SIGNAL requires positive new-seed primary means and positive inner5 primary means on an identified dataset; report inner10 persistence separately. MECHANISM_SUPPORTED conservatively requires all specified controls positive in new seeds and both inner budgets on both datasets, with valid conditional shuffle. Novelty always NOT_AUDITED in V28. No automatic V29 or test access. Historical and Innovation1 files frozen.

Detached supervisor uses6 training workers,2 heavy backbone/cache workers and6 Numba feature workers with6 threads each. Stop this chat after first optimizer updates and stable GPU execution, without sustained monitoring. Conditional phases complete automatically and write exact NOT_RUN reasons if prerequisites fail.
