# I3-E1 structural precheck protocol (locked before real-candidate results)

Date: 2026-10-09. Idea: exclusive-branch vertex-disjoint 3-hop witness packing.
Workspace: DCDLP-main. This document defines only a structural feasibility screen; no model is trained by this phase.

## Exact operator

For each candidate pair `(u,v)`, first mask the target edge. Let `N_u` and `N_v` be its remaining endpoint neighborhoods, `C=N_u∩N_v`, `L=N_u\C`, and `R=N_v\C`. Form the simple bipartite graph `B_uv=(L,R,E_uv)` where `(a,b)∈E_uv` exactly when `{a,b}` is an observed training edge. A matching in `B_uv` gives 3-hop paths `u-a-b-v` with pairwise distinct internal vertices. Define `M(u,v)=ν(B_uv)`, the exact maximum matching cardinality.

This counts mutually internally vertex-disjoint *exclusive-branch* length-three witnesses. It is symmetric under exchanging endpoints and invariant to node relabeling. It excludes any path whose internal vertex is a common neighbor so that left/right copies cannot represent the same graph vertex.

Matched simple statistics for the precheck are masked endpoint degrees, CN, exact simple P3 and P4, exact PBD fractions on both endpoint branches, unordered exclusive left/right branch-degree multisets, and C4 in `B_uv`. No candidate label is provided to feature extraction.

## Data and label boundary

Use only `00_PROTOCOL/{cora,pubmed,citeseer}_split_ids.npz` copied inside the completed V34A package. The graph is exactly `train_pos` (inner training edges). For each train/discovery/confirmation pool, concatenate the available pair IDs, discard the positive/negative member identity, deduplicate and hash-order before feature computation. Do not access any label arrays, historical final-test files, predictions, scores or evaluation outputs. The split-ID package contains no test or validation-label member; the script asserts the allowed member names before loading. Candidate features and rewiring controls use graph structure only.

## Exactness and counterexample gate

The script must pass: brute-force path DFS for P3/P4; brute-force maximum matching; endpoint-swap invariance; node-relabel invariance; and target-edge masking. A same-graph 16-node toy was constructed before real-data inspection: two disjoint candidate gadgets have identical endpoint-degree pair, CN, P3=4, P4=0, PBD=(8/3,8/3), both exclusive branch-degree multisets `[1,1,2]`, and C4=0, but `M=2` versus `M=3`.

## Real-candidate feasibility gate (predeclared)

No GPU training unless all are true:

1. `M≥2` occurs for at least 5% of the pooled candidate pairs in at least two datasets. `M=1` alone does not express redundant independent evidence.
2. At least 1% of contexts in the deterministic 5,000-pair-per-population audit sample lie in exact-summary buckets (masked endpoint degrees, CN, P3/P4, PBD, branch-degree marginals and C4) containing more than one matching rank. This establishes candidate-data distinguishability beyond the strongest listed summaries.
3. A deterministic sample of 200 pairs per dataset/population admits degree-preserving 2-switch interventions which preserve P3, PBD/BCR, both exclusive branch-degree sequences, C4 and exact simple P4, while changing M for at least 10% of eligible rewired contexts in at least two datasets. Ineligible samples are reported; they are not counted as successful interventions.
4. Targeted prior-art review finds a defensible technical distinction from short-path aggregation, path interaction, connectivity preference and generic subgraph encoding. Performance novelty is not inferred from this precheck.

If any gate fails, record the failure and do not train I3-E1. If passed, create a separately preregistered discovery/replication/confirmation experiment; no V34A confirmation reuse. Frozen M3 remains unchanged. Required controls are M3, active-capacity matched, strongest simple P3/P4 + degree summary, duplicate-source, and effective degree-preserving/C4/P4-matched matching destruction.

## Reproducibility

The script writes a row-wise structural feature CSV without labels, exact hash-verified source metadata, toy tests, conditional-variation summaries and rewiring-power summaries. It does not modify V34A files or any frozen model.
