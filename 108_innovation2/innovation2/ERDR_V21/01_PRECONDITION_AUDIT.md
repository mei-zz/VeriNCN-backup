# V21 precondition audit

AUDIT_STATUS: APPLICABLE

Canonical protocol: CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1.

Source: `HYPERGRAPH_RESEARCH/CHRI_V18/scripts/chri_features.py`, `build_structure`, `Structure.tokens`, `RelationPredictor.endpoint`; deterministic endpoint reduction in `CHRI_V18_1R/scripts/deterministic_aggregation.py`.

1. For every incident star hyperedge e containing focal u, h_e includes u. Star membership is `{center} union training_neighbors(center)`; descriptors aggregate ALL current members.
2. Identical semantics apply to v on the opposite side.
3. The 33-dimensional raw descriptor is cached per star center. For training-visible candidate targets, the star centered at the focal endpoint is recomputed with the opposite endpoint removed. Thus raw descriptors are mostly cached, but h_e is candidate-dependent under target masking and always recomputed by the current trainable encoder. Learned h_e is not globally cached.
4. Node attributes are multiplied by a fixed Gaussian projection to 16 dimensions. Mean/std normalization is fitted on training-incident nodes only. A set descriptor concatenates member-wise mean (16), maximum (16), and log1p cardinality (1). H is this descriptor followed by the canonical 33->32->16 ReLU MLP.
5. Target masking removes the opposite endpoint from the focal-centered star and removes the opposite-centered incident star. It preserves the focal endpoint. A focal star of degree one disappears after target deletion. Unaffected third-centered stars retain their original members, including the focal endpoint.
6. H(e minus focal) can be computed exactly with the SAME projection, fixed normalization, descriptor definition, and current encoder weights. Reconstruct members from TRAIN edges only, apply canonical candidate target masking first, then remove the focal endpoint. No labels are needed. Endpoint exclusion changes content only.
7. Canonical active stars have at least two nodes; target-masked singleton stars disappear. An empty context, if encountered, is explicitly assigned a zero 16-vector with valid=0; it must not be encoded through biased layers. Otherwise valid=1. Report empirical coverage before training.

The full/complement distinction is structurally meaningful. ERDR is applicable; no substitute architecture is needed. This audit was recorded before implementing ERDR.
