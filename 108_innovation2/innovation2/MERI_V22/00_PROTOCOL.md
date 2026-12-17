# V22 MERI: Mixed Endpoint-Role Interaction

CANONICAL_PROTOCOL: CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

Validation only. Cora/PubMed, seeds 0/1/2, five fixed-final epochs, Z/RAW/DUP/MERI/FIRST/SHUFFLE. No test, Citeseer, Phase B, R-HSPE combination or rescue tuning.

Reuse the verified V21 raw context caches and shared canonical hyperedge encoder. Canonical projection, training-only normalization, mean/max/log1p descriptor, target masking and zero-context validity semantics remain unchanged. Histories and Innovation 1 are immutable.

ONE literal shared canonical relation MLP phi: 48->32->16 ReLU. Inputs are canonical [x+y,abs(x-y),x*y]. Evaluate FF=phi(h_e,h_f), FC=phi(h_e,c_f), CF=phi(c_e,h_f), CC=phi(c_e,c_f). No new relation encoder or token transformation parameters. MERI token is exactly FF-FC-CF+CC. RAW pools FF with the unchanged deterministic canonical reduction and candidate-boundary chunking.

Additional branches pool only context-valid interactions, with signed mean/max. Zero if no valid interaction. No validity scalar is added. DUP pools the same FF tokens again. FIRST uses the endpoint-symmetric, fixed dimension-matched token (d_U+d_V)/2, where d_U=FF-CF and d_V=FF-FC. This is a first-order sum, not the mixed difference. All added branches have 32 dimensions. DUP/MERI/FIRST/SHUFFLE use the identical 385->64->32->1 decoder and exactly matched trainable parameter counts. Original first 353 decoder columns/bias and subsequent layers are copied exactly. Added-column initialization seed is 21002+seed (paired; same fixed stream as V21). All canonical encoder/relation streams and optimizer rules remain unchanged.

SHUFFLE rotates right endpoint context tokens within EACH sorted candidate by a nonzero cyclic offset derived from SHA256(seed,u,v,number_right_tokens). All indices are deranged when right-token count>1; count<=1 is unshufflable and retained. Context validity is permuted with context vectors. FF and CF keep their original full inputs; FC/CC use the permuted right contexts. Context multiset, token counts, Z, RAW and parameter count are unchanged. Report effective shuffle power rather than treating singleton groups as evidence.

Preflight: additive-separable and bilinear identities, direct mixed-formula check, V21 source/context consistency, exact canonical RAW source identity and parameter matching. Then PubMed seed0 MERI/FIRST/SHUFFLE each independently twice. Exact checkpoint/score-vector/every-step parameter trajectory/history/cache hashes required; first replicates reused in Phase A. Canonical negatives and candidate order unchanged.

Primary gate on BOTH datasets: positive mean DeltaCE vs RAW and >=2/3 CE wins, positive mean DeltaCE vs DUP/FIRST/SHUFFLE/Z. DeltaCE=CE(comparator)-CE(MERI). Ranking is descriptive. Train-only float64 ordinary least squares probes predict pooled MERI from RAW and Z, evaluated on validation. Validation labels are used only for metrics and descriptive positive/negative diagnostic populations.

Detached supervisor: six GPU training workers, two CPU threads each; three GPU diagnostic workers. Existing historical files and canonical caches are frozen by hash. Stop the chat after healthy server execution; the supervisor completes the protocol and writes the final handoff automatically.
