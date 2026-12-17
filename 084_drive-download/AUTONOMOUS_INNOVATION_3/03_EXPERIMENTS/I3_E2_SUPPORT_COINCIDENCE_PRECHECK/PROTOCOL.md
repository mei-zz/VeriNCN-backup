# I3-E2 Cross-Support Incidence Concordance: Structural Precheck

**Date:** 2026-10-09  
**Status:** PRECHECK ONLY; no training authorized.

## Hypothesis

For candidate (u,v), let S(u,v) be the common-neighbor support set in the frozen raw-star weighted two-section. For each endpoint x in {u,v} and support s, let C_x(s) be the active raw-star centers whose closed star contains both x and s, using the exact candidate-mask and singleton exclusion of frozen R-HSPE. Define q_x(s,t)=|C_x(s) intersect C_x(t)| for unordered support pairs {s,t}, then

    CSIC(u,v) = sum_{s<t} q_u(s,t) q_v(s,t).

This is invariant to endpoint swap and support ordering. It measures whether the same pairs of support vertices co-occur in active stars on both candidate sides. It is distinct in definition from I3-A, which partitions token values by one support, and from I3-E1, which matches exclusive 3-hop branches.

## Inputs and restrictions

Use only V34A inner-train graph and train/discovery/confirmation candidate caches. Never load class labels, final-test arrays, predictions or metrics. R-HSPE, DSR and all historical result packages stay frozen. This phase computes only structure and controls.

## Predeclared go gates

All must pass before proposing any model run:

1. A same-graph exact counterexample or real candidate collision must keep identical flat R-HSPE rank-token multiset, support-token grouping, endpoint degree pair, CN, P3, exact P4, exact PBD rational pair, branch-degree marginals, and C4 while CSIC differs.
2. CSIC must be nonzero for at least 5% of both discovery and confirmation candidates on at least one dataset.
3. At least 0.5% of all discovery and confirmation candidates on that dataset must belong to exact-control buckets where CSIC differs. This avoids claiming an identifiable effect from singleton contexts.
4. A degree-preserving bipartite double-edge-switch control on endpoint-support-to-star-center incidence must have at least 32 sampled eligible contexts and change CSIC in at least 50% of them. The switch preserves every support-row and star-center column degree; no labels are used.
5. Target masking, endpoint-swap invariance, exact token reconstruction samples and finite/integer diagnostics pass.

If any gate fails, preserve as a no-training precheck result. The candidate remains subject to prior-art review even if these gates pass; this is not a novelty claim.
