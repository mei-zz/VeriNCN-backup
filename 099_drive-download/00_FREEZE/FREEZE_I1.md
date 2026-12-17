# Innovation 1 freeze: R-HSPE

Status: FROZEN. No source, feature constructor, historical result, or experiment file for Innovation 1 is changed.

For candidate (u,v), construct the exact training-visible raw-star hypergraph and use the frozen target-masking rule. The frozen V16 pair-projection routine returns the shared support set and the incident hyperedge lists. For every shared support w, form the two endpoint/support incident-hyperedge sets. When the target is present in the training graph, remove its contribution before computing effective sizes. Drop effective sizes <=1. For every Cartesian pair (e,f) across the two sets, retain one token including repeats. The raw symmetric token is phi(a,b)=(a+b, |a-b|, a*b, 0,0,0), where a=log(1+effective_size(e)) and b=log(1+effective_size(f)). The frozen rank token replaces a,b by right-continuous empirical CDF ranks over train-visible effective hyperedge sizes and applies the same phi.

T_uv is the emitted token count; S_uv is shared-support count. Each 6-vector is encoded by Linear(6,8)+ReLU. Concatenate token mean, coordinatewise max, log(1+T_uv), and log(1+S_uv) into 18 coordinates; zero-initialized Linear(18,1) produces the residual. The branch has 75 trainable parameters. The exact executable definition and target masking in the frozen source remain authoritative.

Workspace: DCDLP-main
Local Git commit: 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74
Implementation: HYPERGRAPH_RESEARCH/HSPE_V17_1/scripts/hspe_v17_1.py
Implementation SHA-256: b4b477d86ceb55f62cefb02ea1a652085b725ca92793707a29586976016970fc
Canonical protocol: HYPERGRAPH_RESEARCH/R_HSPE_FINAL_FROZEN/CANONICAL_PROTOCOL.json
Protocol SHA-256: 624c61f2e500052c11739a31c8cf90975079c0c647924c21d47db84ac0f7b939
Frozen dependency manifest: HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/SOURCE_HASHES.json
Manifest SHA-256: 8ddef3169103bd6e10b9a46d89f053aca775ae072f5cbf378bd19ea08530d449
V17.4 adapter: HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py
Adapter SHA-256: b0c47242f77ba3156d6267a1503d6adc0ec323000b4c7f69f8e46fcfc9f901f2

Historical V17.4/V17.5 absolute scores are supplementary only; they are not pooled with this campaign's locked protocol.
