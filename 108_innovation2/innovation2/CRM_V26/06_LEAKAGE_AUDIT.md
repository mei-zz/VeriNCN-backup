# V26 leakage audit

Canonical x/train/validation candidates only; test arrays never loaded. Node projection, normalization, membership and H/RAW caches immutable. No new upstream node encoder. Canonical membership masking uses training-visible edge keys, not supplied labels. Remove focal endpoint after masking. Same moment logic for positive/negative candidates. Local statistics do not mutate global adjacency. Learned H and canonical phi remain trained by original optimizer.

Shuffle eligible contexts originate from training-visible hyperedges of candidates in the same dataset/seed/split. Matching uses actual context cardinality and optional mean member incidence-degree bin only. Different sorted composition hash required, no arbitrary-size fallback. Keep original endpoint anchor, Z and RAW unchanged. A donor member set may include an original anchor node as a foreign member; the original anchor representation and exact donor cardinality remain unchanged, and no label is consulted. Exact-size control coverage and optional degree-bucket mismatches reported explicitly.

Train-only linear probes, validation-only evaluation; moments/collision diagnostics use no tuning. All prior results/source and Innovation1 frozen. No causal or novelty claims from moment identities.
