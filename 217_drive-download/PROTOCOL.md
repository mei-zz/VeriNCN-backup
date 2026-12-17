# Response-role coalition extension: focused L3 strengthening

Frozen before the new training queue, 2026-10-22. Workspace DCDLP-main. Existing experiments and I1/I2 unchanged.

## Question and rationale

Can the exact signed nonadditivity of deleting a response-defined neighbor group improve predictions beyond the existing individual deletion-response set, raw attribute similarities and generic grouped pooling?

RESP_SET's AUC/AP gains and mixed MRR motivate examining information beyond individual events, not adding ranking losses or another generic gate. Same-w common-neighbor pairing was deprioritized: old validation populations have only0.65–0.70% candidates with at least2 common witnesses. Old ROLE_COALITION instead used common/private groups, absolute scalar r=q-b remainders and a33-parameter summary head. Old PAIR_SYNERGY compressed selected pairs into two signed scalar averages. This experiment retains separate signed q/b group remainders and their event association in the set encoder. It is a focused extension of those families, not a claim to invent coalitions or interactions.

## Fixed method

All attributes are unit-normalized. For masked endpoint i, opposite endpoint j and visible masked neighbor set N_i:

q_i(S)=0.5 x_j^T normalize(sum_{w in S} x_w),
b_i(S)=0.5 x_i^T normalize(sum_{w in S} x_w).

The original single-event responses are d^q_iw=q_i(N_i)-q_i(N_i\{w}) and d^b_iw analogously. Define four fixed roles by the signs `(d^q_iw>0,d^b_iw>0)`; zero belongs to the nonpositive branch. No learned thresholds, labels or feature redesign.

For each proper group C with2<=|C|<|N_i|:

Jq_iC=q_i(N_i)-q_i(N_i\C)-sum_{w in C} d^q_iw,
Jb_iC=b_i(N_i)-b_i(N_i\C)-sum_{w in C} d^b_iw.

Singleton and complete-neighborhood groups get zero interaction. Each original6D event token is extended by the signed2D context of its group. The frozen set encoder/readout and host structure remain identical apart from widening its first6→16 layer to8→16. Total L3 head1201 parameters,32 more than RESP_SET. First6 weights/bias and all other modules copy the exact frozen initialization; the new two weight columns initialize to zero. No extra forward passes through NCNC per perturbation.

This is an analytic context intervention; do not call it a causal effect on real links, a Shapley value, a native hypergraph encoder, or an exact pairwise-only interaction decomposition.

## New arms: same1201-parameter head and paired initialization

1. COALITION: original6D + true response-role Jq/Jb.
2. ROLE_RANDOM: original6D + exact Jq/Jb after deterministic, label-free reassignment of the role labels within each endpoint. Preserve the number of neighbors assigned to each of four roles exactly; all target masking and formulas identical.
3. ROLE_MEAN: original6D + group mean individual d^q/d^b, directly derivable from existing tokens. Tests whether generic grouped context suffices without group deletion information.
4. FULL_EVENT: original6D + raw cross/own attribute cosine. Strong same-capacity ordinary feature control.

Reference existing M0/RESP_SET/RAW_SET from stage45 and existing100-epoch NCNC/BUDDY/SOC; do not rerun them. All new arms train jointly from the same paired host initialization. No different candidate per dataset.

## Budget and observations

Cora and PubMed, existing FINAL split, seeds0,1,2,100 epochs, fixed epoch100 primary:24 fits. Same negative populations, all100 negative hashes asserted against existing SOC references; no new split and no test. Intermediate epochs5,10,20,...100 saved, never used to select the best epoch.

Predeclared focus metrics: AP and AUC. Report MRR,Hits10,Hits20,CE as well, including adverse results. Descriptive additional discrimination metrics: meanTPR over FPR[0,.01] (raw ROC integral divided by .01, not McClish-standardized partialAUC) and maximum empirical recall at FPR<=.01. Low-degree (<4) and complementary query groups are fixed before outcomes. These are exploratory additional analyses, not retrospectively independent confirmation. Do not change targets based on which new arm wins. Existing raw scores can provide these extra metrics for the reference methods without training or accessing new data.

## Bounded interpretation / stopping

Toy gate: independently enumerate exact coalition remainders, target deletion invariance, and a realizable attributed-graph example with identical original event tokens but different new J. This distinguishes the input representations, not the full NCNC host expressivity. Train-only feasibility: nonzero interaction on>1% training candidates; report actual train/validation coverage and randomized-control change rate. No validation labels enter construction.

Useful signal: AP or AUC improves over both FULL_EVENT and ROLE_MEAN on at least one dataset, with at least2/3 paired seed wins for that metric. MRR need not also rise. If the same focus metric also beats ROLE_RANDOM with2/3 wins, it supports the selected-role interpretation; otherwise narrow the mechanism claim and retain any useful system signal as exploratory. No significance or universal-win requirement. If there is no useful focused gain, stop this extension without sweeping thresholds, loss weights, role counts, seeds or hidden dimensions. No automatic additional training or manuscript changes.

## Runtime

10.16.126.245, /home/ubuntu/DCDLP-main, mei_env. CPU-parallel exact feature construction. Up to4 workers with measured memory reservations and4GiB disk reserve. A first recognized OOM preserves the failed attempt, drains workers and restarts that fit with one worker, identical model/batch/optimizer/seed; no model modification. Stop foreground monitoring after verified stable training.
