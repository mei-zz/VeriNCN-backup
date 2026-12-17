# PBD V30B prior-art risk review

Audit date: 2026-10-06. Primary papers/author manuscripts only. This targeted review is not an exhaustive priority search. No novelty claim is established.

## Exact algebraic identity

For P3>0 put p_a=c_u[a]/P3. Then D_u=1/sum_a p_a^2, and similarly D_v. These are inverse-Simpson effective diversity / Hill numbers of order2. The user-specified symmetric mean, absolute endpoint difference and log1p transform do not make this underlying statistic original. P3=0 uses a defined zero convention rather than a probability distribution.

[Hill (1973), Diversity and Evenness: A Unifying Notation and Its Consequences](https://ricottalab.com/wp-content/uploads/2015/10/hill-1973.pdf), Ecology54:427–432, DOI10.2307/1934352, explicitly gives N2 as the reciprocal of Simpson's index. This algebraic equivalence is our derivation, not a claim that Hill studied link prediction.

## Closest structural prior art

[Pech, Hao, Lee, Yuan and Zhou (2018), Link prediction via linear optimization](https://arxiv.org/html/1804.00124), author full text, discusses independent versus overlapping three-hop paths with equal total path counts (Figure3), and penalizing redundancy using A5 in DLO2. Its Simpson coefficient measures the distribution of path-count scores across candidate pairs, rather than each candidate's endpoint branch proportions. Nevertheless, the broad idea that path overlap/redundancy provides information beyond raw P3 is already explicit in link prediction. PBD cannot be presented as discovering that principle. An exact formula match to this work was not found in the inspected text; absence here does not prove first use.

[Lv, Jin and Zhou (2009), Effective and Efficient Similarity Index for Link Prediction of Complex Networks](https://arxiv.org/abs/0905.3558), Physical Review E80:046122, DOI10.1103/PhysRevE.80.046122, introduces the local path index. Thus short-path information as a link-prediction predictor is established. Our simple target-masked P3/P4 implementation must be distinguished from powers of adjacency counting walks, particularly for P4.

[Chen, Xiao, Zeng and Zhang, Path diversity improves the identification of influential spreaders](https://arxiv.org/abs/1305.7480), author manuscript first submitted2013, combines path number with path diversity in spreading influence estimation. The task and diversity definition differ; the general path-diversity rationale has prior art.

[Backstrom and Kleinberg (2013 manuscript), Romantic Partnerships and the Dispersion of Social Ties](https://arxiv.org/abs/1310.6753), relates neighborhood dispersion to social tie classification. Its mutual-neighbor connectivity dispersion is not the exact three-hop inverse-Simpson branch statistic; terminology and neighborhood-dispersion motivation are established.

[Predicting missing links via effective paths (2014)](https://www.sciencedirect.com/science/article/abs/pii/S0378437114005986), Physica A413:515–522, DOI10.1016/j.physa.2014.07.029: publisher abstract discusses heterogeneous connectivity of paths and effective path influence. Abstract-level access only; no claim that its precise formula equals PBD. The words effective paths alone cannot support novelty.

[Krzakala et al. (2013), Spectral redemption in clustering sparse networks](https://pmc.ncbi.nlm.nih.gov/articles/PMC3876200/), PNAS110:20935–20940, DOI10.1073/pnas.1312486110, uses the nonbacktracking operator. A nonbacktracking walk prohibits immediate reversal, but may revisit earlier vertices; our enumerated simple paths forbid every repeated vertex. Neither simple path counting nor exclusion of backtracking is a novel general principle.

[Aiyappa et al. (2025), Implicit degree bias in the link prediction task](https://proceedings.mlr.press/v267/aiyappa25a.html), ICML/PMLR267, analyzes bias from degree-dependent link sampling and evaluation. Degree buckets and paired sampling are necessary controls, not proof that all degree dependence is removed.

## Permissible interpretation of V30B

A1 asks about duplicated GRAPH information at equal nominal capacity; A2 asks about static exact short-path counts at equal capacity; A4 asks about candidate correspondence conditional on GRAPH, P3 and degree buckets. A0 has lower capacity. A positive A3-A0 alone does not identify branch-dispersion gain. Weak conditional shuffle power prevents a strong correspondence conclusion; singletons are never re-bucketed after observing outcomes. Actual scheduled feature-marginal shifts are reported because a unique-key derangement does not preserve frequency-weighted marginals.

If independent seeds and the fixed TRAIN-derived inner split reproduce A3-A1/A2/A4, a narrowly stated empirical contribution may merit review: effective endpoint branch diversity as an additional predictor in this specific frozen NCNC/R-HSPE protocol. This would not establish a new diversity measure, new path-diversity principle, or information unavailable in the complete graph. All PBD information is a deterministic function of the candidate-masked original training graph. Multi-round validation selection remains a limitation even with fresh seeds; the TRAIN-derived split avoids reusing outer validation labels for that check.

NOVELTY: PRIOR_ART_RISK_REVIEWED

Originality: NOT_CONFIRMED. No performance result is used in this literature assessment.
