# Prior-art and historical repetition risks

This is a preliminary scope check, not priority certification or a guarantee of publication.

- NCN/NCNC already pools node representations using common-neighbor structure and completes missing common neighbors. Common-neighbor aggregation is not the new contribution here. Source: https://arxiv.org/abs/2302.00890
- LPFormer already learns candidate-adaptive pairwise encodings through attention. Adding attention or conditioning an encoder on the target pair would be insufficient novelty. Source: https://arxiv.org/abs/2310.11009
- SubgraphX already employs coalition marginal contributions and Shapley-based subgraph importance and discusses link prediction. This prohibits claiming that neighbor coalitions or perturbation interactions are newly invented. The present analytic q/b group residual is a predictive input, not a Shapley estimator or an explanation of a trained GNN. Source: https://proceedings.mlr.press/v139/yuan21c.html
- PREM-SEAL already aggregates locally perturbed subgraph views using a frozen SEAL encoder for link prediction. General perturbation aggregation is prior art. Here no SEAL view encoder is run per coalition; signed analytic context remainders augment the existing event set. Source: https://link.springer.com/article/10.1007/s44443-026-00849-6
- Historical project37 ROLE_COALITION, ROLE_RANDOM and PAIR_SYNERGY precede this task. The new distinction is four response-sign roles, retention of the two signed channels, event-wise association and a modelized set encoder. It is an incremental extension of the existing response family, not a wholly unrelated third algorithm. A higher score alone cannot establish its conceptual novelty.
- Historical RG already tested actual ego-edge and same-identity messages together. That branch did not establish superiority over set pooling. No deeper ego graph or same-w message is being quietly renamed here.

The toy information counterexample concerns the old L3 event-token multiset, not the complete host's GNN representations; full node attributes differ between its two graphs. Proper reporting must retain this limitation. Whether the extension is a sufficiently distinct paper contribution depends on actual useful gains, meaningful controls, and a fuller formula-level comparison before submission.
