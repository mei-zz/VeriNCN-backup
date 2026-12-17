# V23 canonical RAW symmetry audit

RAW_COORDINATEWISE_OVERINVARIANCE: CONFIRMED

Protocol: CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1. Canonical source is `CHRI_V18/scripts/chri_features.py`, `RelationPredictor`, with exact segment reductions from `CHRI_V18_1R/scripts/deterministic_aggregation.py`.

Each hyperedge latent has 16 dimensions. RAW relation input is exactly `[x+y, abs(x-y), x*y]` (48 dimensions). Its MLP is 48->32->16 with ReLU after each layer: 2,096 trainable relation parameters. RAW invariant mean/max pooling gives 32 dimensions. Z comprises the frozen baseline feature vector (257) and two endpoint mean/max latent vectors (32 each), totaling 321. Decoder input is `[Z,R_RAW]` (353), with 353->64->32->1: 24,769 parameters. Hyperedge encoder 33->32->16: 1,616 parameters. RAW total is 28,481; Z freezes relation parameters and has 26,385.

The comparator is invariant under each coordinate's independent endpoint exchange, hence under global exchange as a special case. Distinct globally unordered vector pairs can therefore collide. This is an input expressivity limitation, not evidence of empirical predictive loss.

## V22 baseline discrepancy requiring protocol reconciliation

Actual V22 `MERIPredictor.forward` defines DUP by `T=F`, with F the canonical FF token from the SAME relation module. It pools those tokens a second time into a separate decoder slot. Its total is 30,529 parameters, and it adds NO relation encoder. Therefore V22 RAW+DUP is a TIED duplicate, not the independent-encoder baseline described in V23 sections 8/18. Its reported gains remain valid; they must not be attributed to independent relation subspaces.

A new trainable ordered GSIR encoder plus the same 32-dimensional added branch cannot match 30,529 parameters: the additional decoder columns already consume the full 2,048 parameter difference between RAW and V22 DUP. Reconciliation was requested before starting dependent implementation/training: preserve and reproduce actual V22 tied DUP, additionally run independent DUP (32,625 parameters), and match GSIR to the independent control within the stated 0.5% tolerance. No historical source or result is modified.
