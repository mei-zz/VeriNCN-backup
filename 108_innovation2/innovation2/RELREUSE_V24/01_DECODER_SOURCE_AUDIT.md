# V24 mandatory decoder source audit

DECODER_CLASS: CLASS_A_LINEAR_COLLAPSIBLE

Audit completed BEFORE implementation of V24 variants.

Canonical source: `CHRI_V18/scripts/chri_features.py`, `RelationPredictor`; deterministic pooling in `CHRI_V18_1R/scripts/deterministic_aggregation.py`. Historical shared duplicate: `MERI_V22/scripts/meri22.py`, `MERIPredictor.__init__/forward` arm DUP.

1. R_RAW is a batch-by32 tensor: mean16 and max16 of full/full relation tokens, using canonical target masking and deterministic segment reductions. Empty incident-pair sets yield zeros.
2. Z is batch-by321: normalized frozen B257, endpoint-u pooled32 and endpoint-v pooled32. RAW concatenates [Z,R] into353. No R-specific normalization occurs.
3. RAW decoder graph: concat[Z,R] -> Linear(353,64,bias=True) -> ReLU -> Linear(64,32,bias=True) -> ReLU -> Linear(32,1,bias=True). Add frozen NCNC logit B[:,0] outside the decoder. Final linear weight/bias initially zero. No dropout, LayerNorm, BatchNorm, branch projection, gates or other stateful decoder operations. Hyperedge and relation pooling occur BEFORE this decoder.
4. Historical shared duplicate computes the SAME FF tokens through the SAME phi. DUP's second mean/max pool reproduces R exactly under the current verified context validity policy (all extant contexts valid; missing interactions yield zero). Decoder input is literally [Z,R,R],385 dimensions. First Linear(385,64) merges both R slots BEFORE its ReLU; remaining layers are identical to RAW.
5-6. Both R copies are identical input tensors with no separate normalization, activation, dropout, projection or bias. Their independent first-layer COLUMN BLOCKS have different weights, but the weighted contributions are summed into ONE preactivation and ONE shared bias before the first ReLU.
7. There is no branch-specific nonlinear/stateful divergence. Different linear weighted contributions merge before the first nonlinearity. The single shared ReLU sees only their sum.
8-9. Added parameters are solely32*64=2,048 first-layer decoder weights (second R slot), no additional biases. Encoder1,616 + relation2,096 + shared decoder26,817 =30,529. RAW has28,481.
10. Algebraic collapse is exact over real arithmetic: [W_Z,W_1,W_2][Z,R,R]+b = W_Z Z+(W_1+W_2)R+b. Thus duplicated slots do not enlarge the decoder's effective function family. Floating GEMM summation order can differ when evaluating the collapsed expression; test numerical equivalence separately from bit-identical training trajectories.

Historical files, features and definitions remain unchanged. Test is sealed.
