# V26 source precondition audit, before CRM implementation

1. Underlying member representation z_w is the fixed16-dimensional projected and standardized raw attribute vector used by chri_features.build_structure. Projection seed18018; normalization fitted on training-incident nodes only.
2. It is a fixed raw-feature projection, not a learned embedding or GNN output. Frozen NCNC features belong to the separate B branch, not H.
3. Canonical structure caches retain aggregated33d descriptors, not member vectors. Memberships can be reconstructed from the immutable training adjacency and z_w from cached projection/normalization plus x.
4. YES: training raw-star members are sorted unique {center and training neighbors}, with the exact canonical training-visible target masking applied before focal endpoint exclusion.
5. YES: local moments require neither adjacency mutation nor new upstream encoder.
6. Canonical H aggregates mean16, max16 and log1p(actual cardinality), then shared MLP33->32 ReLU->16 ReLU. There is no attention or sum-only feature.
7. NO: no explicit member second raw moment, context variance or covariance is present. MLP nonlinearities are not an explicit second-order member-statistic cache.
8. d=16 in Cora and PubMed.
9. Canonical RAW comparator input is [h_e+h_f,abs(h_e-h_f),h_e*h_f],48d, then48->32 ReLU->16 ReLU. Learned hyperedge latent dimension16 happens to equal member projection dimension16; these vectors are not interchangeable. CRM-CAPACITY duplicates the actual learned-h48d pair feature to96d.
10. YES: CRM uses exactly the original fixed member attributes with no new node encoder. Preserve frozen normalization/projection reconstruction bit identity.

SOURCE_PRECONDITION: PASS. CANONICAL_H_ALREADY_HAS_MOM2: NO.

Parameter constraint requires a user decision before implementation/training: SHARED total30529 includes encoder1616, canonical relation2096 and385->64->32->1 decoder26817. A96->h->16 CRM branch adds113h+16 trainable parameters; even h=1 adds129. Thus unchanged decoder and a positive-width branch cannot satisfy the requirement not to exceed SHARED. Two concrete arithmetic options submitted: decoder385->58->66->1 plus h=4 yields30529 exactly; decoder385->63->32->1 plus h=3 yields30466(-0.206%). No validation or width sweep is used to select dimensions.

Sources inspected: CHRI_V18/scripts/chri_features.py, CHRI_V18_1R/scripts/deterministic_aggregation.py, ERDR_V21/scripts/erdr21.py, MERI_V22/scripts/meri22.py and completed V18.1C through V25 reports. V24 primary classification remains unset by user instruction, with its multipath/multistage structural gates failed. RER_V25 ended RER_REJECTED_DUP_BASELINE. Innovation1 remains FINAL_FROZEN.
