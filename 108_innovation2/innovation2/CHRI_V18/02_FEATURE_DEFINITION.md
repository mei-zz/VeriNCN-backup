# CHRI feature definition

Exact dimensions and masking rules are preregistered in [00_PROTOCOL.md](00_PROTOCOL.md).

| Variable | Definition | Dimension |
|---|---|---:|
| B_NCNC | Frozen logit + root predecoder representation | 257 |
| C | Absorbed by B_NCNC's candidate-conditioned completion representation | — |
| Raw hyperedge | Mean/max of fixed projected member attributes + log size | 33 |
| Hyperedge latent | Shared MLP(33,32,16), ReLU | 16 |
| P_u / P_v | Independent invariant mean/max incident-set pooling | 32 each |
| Z | [B_NCNC,P_u,P_v] | 321 |
| M_ef | MLP(48,32,16) of symmetric latent-pair descriptors | 16 |
| R_CAT | Invariant mean/max of all M_ef | 32 |
| q0/q1 decoder input | Z plus zero/true/shuffled/null relation slots | 353 |

No node IDs or hyperedge IDs enter learned encoders. Centers index raw training stars only. Candidate orientation is canonical. Target-dependent memberships and descriptors are replaced before latent encoding. Singletons disappear. Permutation and backward checks are in scripts/validate_v18.py.

P is computed independently before R; R consumes only Eu/Ev latents. Initialization is identical across nested arms; the shared encoder subsequently learns under each arm's matched supervised budget. Stage-B learned encoders are frozen and reused unchanged in the module audit.

Approximate shuffle uses training-fitted initial Z; the conditional support diagnostic additionally uses the final learned Z. Matching neither accesses labels nor uses heldout donors. Marginal preservation is measured and its approximation is recorded explicitly.
