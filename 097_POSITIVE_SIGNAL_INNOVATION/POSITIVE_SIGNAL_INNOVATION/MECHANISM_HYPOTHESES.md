# Frozen A/B mechanisms

For (u,v), delete the target; L=N(u)\(N(v) union {u,v}), R=N(v)\(N(u) union {u,v}). x are L2-normalized raw node attributes. No class labels. S_ij=cos(x_i,x_j). Empty sides yield zero evidence. Full neighborhoods, no caps. Define T(S)=.5(mean_i max_j S_ij + mean_j max_i S_ij).

## A: background-excess neighborhood matching

Generate eight deterministic null replicates. For each witness, independently draw a replacement from train-incident nodes in its floor(log2(degree+1)) bucket, with replacement; exclude u,v and every witness in the opposite actual side (therefore no self similarity). Use fixed hash seed 440044 and candidate key. Global rejection draws are uniform over the fixed vertex universe; after 64 failed proposals use a hash-priority race over legal bucket nodes. If none exists, use legal train-incident nodes globally and record fallback fraction. Endpoints are always excluded, so their target-induced degrees cannot alter accepted background draws. This is an explicit reference distribution, not degree-preserving graph rewiring or an identified causal intervention.

For replicate r, n_r=.5[T(S(L,R0_r))+T(S(L0_r,R))]. A=T(S(L,R))-mean_r n_r. Feed [endpoint cosine,A]. Keep signed excess; no threshold tuning. Record null variance, fallback and correlation with uncalibrated MAX/GRAPH. Sampling with replacement and finite Monte Carlo are limitations. Endpoint swap is exact by canonical key; arbitrary graph relabeling is invariant in the null sampling distribution, not for each fixed Monte Carlo realization.

Falsifiers: uncalibrated MAX, null mean alone (A_RANDOM), conditional shuffle of A, COS-only and every strong generic control. Failure means calibrated evidence not supported by this implementation, not that all background models are impossible.

## B: reciprocal background-exceeding support coverage

Attribute-only reference: draw 256 distinct nodes (or all if fewer) once with RandomState(440044). For each witness a, q_a is the 95th percentile of cosine to these nodes excluding itself. This threshold is independent of adjacency and candidate labels; it remains unchanged under target deletion. It is an empirical semantic background threshold, not a calibrated p value.

A pair (a,b) supports B when S_ab is a row maximum AND column maximum (retain all exact ties), and S_ab > max(q_a,q_b). B=.5(covered-left fraction + covered-right fraction). Thus all-zero ties are not support. Feed [endpoint cosine,B]. Record concentration of reciprocal support and coverage. B's threshold is intrinsic non-accidental support screening; the numerical A excess feature is not included in B.

Falsifiers: B_NORECIP removes mutual-max requirement; B_NONULL removes background threshold; B_SHUFFLE destroys conditional candidate correspondence; ONE_MAX is one-way max aggregation from the endpoint with lower masked degree (equal degree: symmetric average), hence swap and vertex-relabel invariant. MAX is bidirectional average. No A+B training before both survive controls.

## Prior-art boundary

- MatchSim (CIKM 2009): maximum neighborhood matching is established; https://www.cse.cuhk.edu.hk/lyu/_media/conference/zlin_cikm2009_matchsim.pdf . Primary-author-hosted search result verified; full PDF fetch currently failed, so exhaustive overlap review remains pending.
- Conneau et al., Word Translation Without Parallel Data, ICLR 2018: CSLS addresses neighborhood density/hubness in semantic matching; https://arxiv.org/abs/1710.04087 . A must not be claimed as inventing background correction/local scaling.
- Zhao et al., Learning from Counterfactual Links for Link Prediction, ICML 2022: creates counterfactual links using a causal model; https://proceedings.mlr.press/v162/zhao22e.html . A is statistical reference calibration, not a causal-effect estimator.
- NCNC and neighborhood distribution encoders already use neighborhood information; https://arxiv.org/abs/2302.00890 and https://arxiv.org/abs/2202.09025 . M3 may approximate these signals; no global expressivity separation is claimed.

Mutual nearest neighbors, coverage, matching and density correction are established primitives. Any positive result is at most PROVISIONAL until exact closest-work comparison, convergence and independent confirmation. No originality claim from this bounded search.
