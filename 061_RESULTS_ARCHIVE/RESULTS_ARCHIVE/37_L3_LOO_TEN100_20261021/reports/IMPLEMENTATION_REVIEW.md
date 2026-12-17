# Independent implementation review

Reviewer: loo_design_models subagent; read-only review after formulas fixed, before main training. No blocking formula or masking error identified. Dense toy tests independently verify364 nonempty candidates, zero-attribute cases, endpoint symmetry, replacement, same-endpoint pairs/groups and first-order expression; max discrepancy8.34e−8. Real candidate caches must additionally agree with legacy LOO to2e−5 before training.

Boundaries retained:

- PROVENANCE_PERM conditions on original training-graph degree buckets. If donor is a candidate endpoint its coherence is target-masked, but original degree bucket is not guaranteed identical to its candidate-masked degree. Do not describe as exact per-candidate masked-degree preservation.
- Degree-one endpoint has tangent deletion response zero and exact remainder equal to that endpoint's original contribution. Low-degree REMAINDER gains do not alone establish higher-order synergy. Read DEGREE_COHERENCE/LOO_DUP controls and low-degree coverage.
- ROLE uses proper shared/exclusive group size≥2 and <endpoint degree. Absolute group interaction is aggregated after endpoint evaluation.
- PAIR uses up tofour strongest witnesses per endpoint and a random-four control. When degree≤4 the control may be identical; actual feature change is reported.
- Shared pairing permutation has no power with zero/one shared witness, or identical responses. EGO permutation has no power with no induced edges. Coverage and actual feature-change rates qualify conclusions.
- All extra heads have33 parameters, but four-dimensional generic controls have different layer shapes. Common host initialization is identical; optimization trajectories need not be.

These are interpretation limits, not grounds to suppress positive scoped data. Report all outcomes; do not infer originality from a positive metric.
