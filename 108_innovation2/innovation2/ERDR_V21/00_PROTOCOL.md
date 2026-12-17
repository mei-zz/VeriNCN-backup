# V21 ERDR source-level validation

Protocol: CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1. Validation only, test sealed.

The precondition audit found that canonical full-star descriptors include the focal endpoint. Context descriptors use exactly the cached projection and training-incident normalization, the same member-wise mean/max/log1p-cardinality descriptor and the SAME trainable 33->32->16 encoder weights. Canonical target masking is applied first, then the focal endpoint is excluded. Empty complements have zero latent and valid=0. Imprint is h-c without normalization or attribution claims.

Canonical RAW encoder/relation initialization, RAW mean/max deterministic segment reductions, Z, cache content, candidate ordering, sampler, optimizer, loss, learning rate, 256 microbatch and five fixed-final epochs remain canonical.

A1: Cora/PubMed, seeds 0/1/2, Z, RAW, RAW+DUP, RAW+CC, RAW+AA. New psi_role: 48->32->16 ReLU (same family and dimension as RAW), shared by all role slots. New decoder for DUP/CC/AA: 385->64->32->1; the canonical first 353 input weights and subsequent layers are copied exactly; added columns have a fixed, paired initialization seed. All three have identical trainable counts. Seed streams: role=21001+seed, extended decoder=21002+seed. No validity feature added to decoder.

PubMed seed0 DUP/CC/AA each run twice independently before A1. Require checkpoint-file hashes, final score-vector hashes, every-step updated-parameter trajectory hashes, history, and canonical cached input traces to match exactly. Successful first replicates are reused in A1.

CC advances only if both datasets have mean DeltaCE(CC,RAW)>0 and at least two CE wins, mean DeltaCE(CC,DUP)>0 and mean DeltaCE(CC,Z)>0. DeltaCE=CE(comparator)-CE(method). Failed gate stops further training without rescue.

Only after CC passes: ROLE4 (CC,AC,CA,AA using ONE shared psi_role), matched DUP4, and deterministic context shuffle. ROLE4/DUP4 decoder 481->64->32->1 with equal parameter counts. ROLE4 preferred only if it beats CC and DUP4 in mean CE on both datasets. Context shuffle uses training-only endpoint-excluded context donors matched by member count (hence cardinality bucket); keeps RAW/Z and recipient interaction counts unchanged. CC must beat shuffle mean CE on both datasets to be promising.

Diagnostics use trained CC checkpoints on all three seeds: source/token/pooled cosine similarities and norm ratios, validity coverage, train-only linear probes predicting RCC from RRAW and both from Z, evaluated on validation. Probes do not affect training or gates.

Six independent GPU workers, two CPU threads each, no model hyperparameter changes. Detached supervisor executes gates and writes all reports automatically. The chat stops after confirming healthy execution, as requested in server instructions.

Fixed-node reconstruction uses four BLAS threads for the projection GEMM only, matching the original canonical cache build. A startup forensic check found that two-thread GEMM changes floating summation order. Four-thread reconstruction exactly reproduces the historical projected-node hashes for BOTH datasets; no historical caches are rebuilt. Training remains two threads per worker.
