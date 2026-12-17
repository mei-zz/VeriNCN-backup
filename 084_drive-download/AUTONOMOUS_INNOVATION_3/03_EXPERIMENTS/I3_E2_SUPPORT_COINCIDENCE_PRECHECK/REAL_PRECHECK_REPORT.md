# I3-E2 Cross-Support Incidence Concordance: Real-Candidate Precheck

## Decision

**PRECHECK FAILED - DO NOT TRAIN.** CSIC has sparse candidate coverage, and after conditioning on frozen R-HSPE tokens/groups and exact low-order controls, there are no discovery/confirmation buckets in which CSIC varies. The degree-preserving incidence-switch diagnostic can change the statistic for some sampled contexts, but it cannot overcome the absence of validation identifiability.

## Definition

For a target-masked candidate (u,v), let S(u,v) be its shared support vertices in the raw-star weighted two-section. For endpoint x and support s, C_x(s) is the set of active raw-star centers whose closed star contains both x and s, applying the frozen target-mask and singleton rules. For each unordered support pair {s,t}, q_x(s,t)=|C_x(s) intersect C_x(t)|. The screened statistic is CSIC(u,v)=sum_{s<t} q_u(s,t)q_v(s,t).

This is endpoint-swap invariant. The control rewires one endpoint-support-to-star-center incidence matrix using degree-preserving bipartite double-edge switches; support-row degrees and center-column degrees remain exact. The control does not change the underlying graph, so all graph statistics and frozen R-HSPE arrays stay fixed.

## Results

| Dataset | Split | Candidates | support_count >= 2 | CSIC nonzero | Exact-control variation contexts | Switch eligible / sampled | CSIC changed / eligible |
|---|---|---:|---:|---:|---:|---:|---:|
| cora | discovery | 9408 | 540 (5.74%) | 523 (5.56%) | 0 (0.000%) | 99 / 256 | 49 / 99 (49.5%) |
| cora | confirmation | 9450 | 481 (5.09%) | 456 (4.83%) | 0 (0.000%) | 92 / 256 | 48 / 92 (52.2%) |
| pubmed | discovery | 79107 | 3700 (4.68%) | 3327 (4.21%) | 0 (0.000%) | 176 / 256 | 129 / 176 (73.3%) |
| pubmed | confirmation | 79149 | 3650 (4.61%) | 3299 (4.17%) | 0 (0.000%) | 179 / 256 | 136 / 179 (76.0%) |
| citeseer | discovery | 8127 | 232 (2.85%) | 225 (2.77%) | 0 (0.000%) | 132 / 225 | 89 / 132 (67.4%) |
| citeseer | confirmation | 8127 | 238 (2.93%) | 232 (2.85%) | 0 (0.000%) | 129 / 232 | 86 / 129 (66.7%) |

The best nonzero rate is Cora discovery (523/9,408 = 5.56%); Cora confirmation is 456/9,450 = 4.83%. PubMed is 4.21% and 4.17%; CiteSeer is 2.77% and 2.85%. No dataset meets the predeclared 5% requirement in both discovery and confirmation. The more decisive failure is that no split has a bucket with identical flat R-HSPE token multiset, per-support token grouping, endpoint degree pair, CN, P3, exact P4, exact PBD, branch-degree marginals and C4, but different CSIC.

Cora switch-control change rates are 49/99=49.5% in discovery and 48/92=52.2% in confirmation. PubMed rates are 129/176=73.3% and 136/179=76.0%; CiteSeer rates are 89/132=67.4% and 86/129=66.7%. These results show the switch control can alter CSIC in some contexts, but the feature still lacks the required validation coverage and conditional identifiability.

## Integrity

- Read only V34A inner_train edge lists plus discovery/confirmation `keys.npy`, `support_count.npy`, and per-cache metadata. No labels, test arrays, predictions or metrics were opened.
- Inner-train edge hashes matched the V34A split manifests.
- Twelve deterministic eligible contexts per split were checked for cached support-count equality and endpoint-swap invariance; up to four per split also matched cached graph-token rows exactly.
- Candidate-key and support-count hashes are in `I3_E2_REAL_PRECHECK.json`.
- Total local runtime: 35.90 seconds.
- No model was trained and no server training job was started.
