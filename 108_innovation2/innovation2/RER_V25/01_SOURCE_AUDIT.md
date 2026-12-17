# V25 mandatory source audit, completed before implementation

1. h_e = encoder33->32 ReLU->16 ReLU applied to [mean16,max16,log1p(size)] of training-graph raw-star membership. Node attributes are the frozen random projection18018 of x, standardized using training-incident nodes.
2. All33 descriptor coordinates depend on membership; learned H parameters are shared across hyperedges. H is local descriptor construction plus the canonical encoder.
3. YES: evaluate a sorted unique virtual membership with the same fixed node attributes and descriptor rule, then the same encoder. No learned replacement encoder is needed.
4. No hyperedge-ID embedding, separate cardinality embedding, global message-passing state or stochastic operation in H. log1p(actual size) is metadata and mean divides by actual set size. Existing raw/masked descriptor caches retain fixed membership aggregates. Frozen NCNC features are separate and remain unchanged.
5. YES: local H((e minus focal) union counterpart) needs no adjacency mutation.
6. YES: the original encoder33->32->16 parameters are reused.
7. NO global graph/message-passing change; only auxiliary local descriptors differ.
8. phi=48->32 ReLU->16 ReLU applied to [h_e+h_f,abs(h_e-h_f),h_e*h_f]. Canonical deterministic candidate-contiguous relation pooling uses mean16/max16.
9. YES: exact shared phi accepts substituted16d states.
10. Historical V22 DUP sends [Z321,R_RAW32,R_RAW32] into385->64 ReLU->32 ReLU->1, plus frozen NCNC logit. Both relation slots merge linearly before the first ReLU.
11. YES: replacing the second32d slot preserves every trainable parameter and decoder shape. SHARED/RER all30529; RAW28481; Z26385.

Target masking is determined from training adjacency, never supplied labels. For a training-visible candidate target, opposite-centered incident stars are removed; the focal star loses the opposite endpoint and disappears if degree1. All virtual memberships begin from these already masked incident memberships. SET collision shrinks size by1; noncollision preserves size. Recompute log1p(actual size), mean and maximum accordingly. Candidate sorting follows canonical Structure.tokens; U/V name the lower/higher indexed endpoint, not a semantic direction.

Source: CHRI_V18/scripts/chri_features.py Structure.tokens and RelationPredictor; CHRI_V18_1R/scripts/deterministic_aggregation.py; ERDR_V21/scripts/erdr21.py prepare_context reconstruction; MERI_V22/scripts/meri22.py MERIPredictor DUP decoder/forward. Historical checkout on server is named lchr_v2; source hashes identify DCDLP-main.

SOURCE_PRECONDITION: PASS. Local virtual encoding objects only, with no label or global graph mutation.
