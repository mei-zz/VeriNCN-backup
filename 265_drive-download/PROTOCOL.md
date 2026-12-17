# L2 neighborhood-semantic-conditioned fusion V1

Frozen before fitting on2026-10-19. Task L2_SEMANTIC_ROUTING_20261019, DCDLP-main. User authorizes continued experimental development and multiple-agent direction review. This task is validation-only, preserves original L1/L2/L3 and old results, and uses no new graph split or test.

## Question and explicit hypothesis

Does the frozen L3 background-corrected endpoint/neighborhood compatibility provide useful *conditioning of structural-source weights*, beyond its already present additive logit residual? The old model adds L3 independently after R/G/P fusion. Here L3's exact cached scalar also influences the structural mixture; L3 itself and all backbone/expert weights stay unchanged.

Predict s=host_frozen+L3_frozen+sum_j alpha_j(z,p,t)e_j_frozen, j=R/G/P. No null experts, hard support masks, new structure statistic, score products, auxiliary loss, temperature search or source-dropout tuning.

Read exact frozen semantic cache, whose columns are direct cosine c, neighboring-mean similarity, q=(xu·mv+xv·mu)/2, b=(xu·mu+xv·mv)/2, r=q−b. The means here are L2-normalized candidate-target-deleted neighbor aggregates. Check r=q−b numerically. Do not reconstruct a different one-sided cross feature from a prose handoff.

## Fixed full-model checkpoints

All arms use BUDGET20_20261017/training/{dataset}/seed_{seed}/D_CONTEXT/final.pt. Replay its stored validation scores before acceptance. This is the same full20 extraction semantics as completed experiment15, not experiment14's B3(no L3) checkpoint. The host+L3 component was co-trained in the full model and is not independently trained N_CONTEXT. Only new gate parameters fit.

## Identical gate width and arms

Rich endpoint summaries10 plus ONE alternative coordinate enter11→16→16; original structural12 enter12→16→16; concatenate32→16→3 softmax. All six gates1523 trainable parameters, exactly identical per-seed initialization. Ordinary three-source softmax remains.

|Arm|One extra coordinate|Source values|
|---|---|---|
|G_RICH|Repeat direct cosine already present among the rich summaries|R,G,P|
|G_CONTRAST, main|r=q−b|R,G,P|
|G_CROSS|Uncentered q|R,G,P|
|G_SUM|q+b|R,G,P|
|G_SHUFFLE|Conditionally shuffled r|R,G,P|
|G_DUP_GRAPH|r|G,G,P: replace R by a repeated G value|

G_RICH is a width-matched rich baseline, not a claim of equal information dimension. Repeated cosine is deliberately redundant; G/G/P deliberately reduces source diversity and induces redundancy in output splitting. Neither is used to claim equal effective function classes or independent token necessity. G/G/P still lets the gate change G-vs-P allocation; we avoid a G/G/G fit whose allocation would be algebraically irrelevant.

Unchanged original full20, same-checkpoint host+L3 and fixedR/G/P are also reported without fitting. Reusing the completed experiment15 extraction kernel is explicit; no legacy source is modified.

## Training and candidates

Existing LINKMOE_ROUTING_20261018 gate population and its pre-existing90/10 monitor-membership mask are reused, not regenerated. Only train-derived pool labels train gates; canonical validation labels do not train gates or select epochs. The frozen host previously saw pool/monitor labels and uses the legacy complete training adjacency during train-pool score extraction: this is not cross-fitted stacking or a fresh blind confirmation. Cached auxiliary structure/semantic features retain individual candidate-target deletion. Do not claim per-candidate target deletion of the full host encoder during this screening.

Inputs normalized only from gate-training rows. Scalar permutations use target-masked degree buckets, projected support S, P3 and direct cosine buckets; additionally remain within existing gate-train/monitor membership. No class labels define shuffle strata. Shuffle train/valid separately, preserve r marginals and train scaling, record changed fraction and singleton limitations. The gate population was independently sourced from historical training negatives, not selected from evaluation negative arrays; incidental population overlap is not asserted absent.

Balanced BCE(pos)+BCE(neg), Adam1e−3/weight_decay0, class batch2048, shared batch permutations across arms, max300 gate epochs, patience30/min_delta1e−6 on existing training-pool monitor BCE. Same recipe as the strongest earlier balanced adapted gate. No result-dependent learning-rate, depth or epoch tuning. Backbone's20epochs and gate epochs are separate budgets.

## Sequential plan and all-result reporting

PhaseA: Cora/PubMed/CiteSeer × seeds0–2 × six gates =54 small gate fits over9 frozen checkpoints. Metrics MRR primary, CE/Hits10/Hits20/AUC/AP secondary.

If at least one dataset has main−G_RICH meanMRR≥0.001 and≥2/3 wins, positive means and≥2/3 wins versus BOTH G_CROSS and G_SUM, and positive means versus G_SHUFFLE and original full: expand exactly the same candidate to seeds3–9 on all three graphs (126 further gates,180total). Report new seven seeds separately and all10. This is a pragmatic screening gate, not an n=3 significance criterion. Gains not meeting it remain exploratory/material; do not erase them or claim all conditioning ineffective.

Primary18 MRR contrasts: main minus original/G_RICH/G_CROSS/G_SUM/G_SHUFFLE/G_DUP_GRAPH across3datasets. Paired differences, seed wins, bootstrap95% intervals, exact sign-flip p and Holm18; explain adaptive selection. Do not claim an independent graph/split replication. All unfavorable comparisons and secondary metrics retained.

If only rich-vs-no-semantic improves, label semantic-assisted fusion, not unique background subtraction. Main must survive uncentered context and correspondence controls before a specific L2–L3 conditioning interpretation. A positive posthoc lead requires a subsequent separately specified end-to-end integration experiment before replacing the final model. Novelty is assessed separately from performance.

## Runtime and boundaries

Server10.16.126.245, mei_env. Four concurrent workers maximum,2torch threads and4numba threads each; admit a worker only with≥3GiB free GPU memory and retain2GiB disk reserve. No new large feature cache or backbone checkpoint. Reuse old compressed caches, save small gates and validation scores. Check detached execution is stable, then stop foreground monitoring as user requested.

IfPhaseA does not qualify, finish the report and stop this exact configuration; no automatic rescue candidate or new test. No change to original archives or V4.5 manuscript. New test passes need bounded authorization.
