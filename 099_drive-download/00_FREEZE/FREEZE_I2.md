# Innovation 2 freeze: DSR V32 FINAL

Status: FROZEN. The V30B-selected PBD path expert is retained; no new result can reselect it.

Experts: R is the exact frozen 75-parameter R-HSPE branch. G is the target-masked V28 GRAPH vector [log(1+lambda_G), lambda_G/max(1,min(masked endpoint degrees))]. P is the V30B PBD vector [log(1+D_mean), log(1+D_balance)] from exact candidate-masked simple three-hop paths. Each adapter uses the same frozen 75-parameter branch template.

Router inputs, in order: log1p(R token count), log1p(R support count), log1p(P3), log1p(P4), log1p(masked degree sum), log1p(masked degree imbalance). Each seed's normalization uses only its five-epoch train occurrence schedule. Router: Linear(6,8), ReLU, Linear(8,3), softmax; final layer zero-initialized for exact uniform starting weights. Full residual is alpha_R*R+alpha_G*G+alpha_P*P added to the NCNC logit. Three experts plus 83 router parameters give 308 added parameters.

Frozen source: HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py, SHA-256 ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed.
Dependencies are hash-pinned in FREEZE_I2.json. The previous V32 report writer failed with retrospective KeyError('A6'); its integrity audit reports completed training and test closed. This campaign uses the frozen model source and creates fresh reports. The external launcher may adapt only deployment paths/output routing, not model, feature, optimizer, sampler, or checkpoint code.
