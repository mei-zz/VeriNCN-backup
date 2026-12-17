# Structural Feasibility Review — Innovation 3

**Role:** independent mathematical / structural audit  
**Workspace:** `DCDLP-main`  
**Disposition:** **NO EXECUTABLE CANDIDATE ESTABLISHED**  
**Training:** none  
**Historical test arrays, labels, predictions and metrics:** not accessed

## 1. Finding

I do not find an I3 operator that currently meets the required combination of (a) a precise candidate-local definition, (b) an exact distinction from the frozen R/G/P inputs and common topology summaries, (c) nontrivial conditional coverage in train-derived discovery *and* confirmation candidates, and (d) a structure-destroying control that is both valid and adequately powered. This is a bounded evidence-based stop, not a theorem that every possible graph statistic is determined by R/G/P.

There are mathematical distinctions in this project. They fail where the experiment needs observed support: support-partition variation occurs only in a tiny Cora training bucket; branch matching, C4 and cross-support incidence measures are too sparse or conditionally unidentifiable in prospective pools. Therefore no model-training proposal is justified by these audits. R-HSPE and DSR remain frozen.

## 2. What the frozen inputs encode

For a candidate `(u,v)`, every feature must be built from the candidate-masked training graph `G_uv`; if `(u,v)` is an observed positive, remove that edge **before** recomputing neighborhoods, paths, raw stars, supports, degrees, projections or spectra. Held-out positives are absent from the message-passing graph. Candidate-label identity must not enter feature computation, normalization, matching, or control construction.

R-HSPE's raw-star incidence is graph-derived. For distinct vertices in the masked undirected graph,

`m(x,w) = 2 A_uv[x,w] + A_uv^2[x,w]`.

Its support set is the common support of these multiplicities. Its rank-pair tokens are generated from endpoint-role star centers for each shared support, then pooled as a multiset. The token count and support count are recoverable from the weighted projection; the full token multiset is independently reconstructible from the visible graph, center degrees, the train-only size ECDF and target masking. Thus a proposed I3 feature can be a different inductive bias, but cannot be described as an independent observation beyond the source graph.

The relevant graph/path controls already include endpoint degrees, CN/AA/RA, simple P3/P4, PBD, BCR, branch-degree marginals and (in V31) C4. R/G/P and controls are symmetric link-prediction inputs. Any scalar operator must obey `f(u,v)=f(v,u)`. Under any node bijection `π`, its value must be unchanged after relabeling the graph and candidate: `f_{πG}(πu,πv)=f_G(u,v)`. An implementation must derive roles from the candidate and structure, not node-ID ordering; canonical endpoint sorting is permissible only if the final scalar is symmetric. Internal branch representations must quotient arbitrary ordering of each neighbor set.

## 3. Reviewed operators and what their counterexamples establish

| Family | Mathematical distinction | Prospective evidence | Feasibility conclusion |
|---|---|---|---|
| I3-A support-partitioned rank tokens | Keeps which shared support owns each token, after flattening the R-HSPE multiset. The real-candidate audit found one same-flat-signature Cora **training-only** bucket (two contexts); it matched support count, token count, masked endpoint degrees, CN and P3 while support groups differed. The corrected exhaustive search over 502,144 candidate contexts on all simple graphs of 4–6 nodes found no toy witness, so the real training pair is the only located witness in the audited range. | Zero such contexts in discovery and confirmation for Cora, PubMed and CiteSeer. PubMed/CiteSeer train pools also had zero. Exact token reconstruction and endpoint-swap checks passed. | A mathematical distinction exists in a training context, but no validation support. Not executable. |
| I3-E1 exclusive-branch matching | On the masked exclusive-neighborhood bipartite graph, maximum matching `M` can differ at fixed endpoint degrees, CN, P3/P4, PBD, left/right degree multisets and C4. The locked 16-node same-graph toy has candidate gadgets with `P3=4`, `P4=0`, `PBD=(8/3,8/3)`, branch degrees `[2,1,1]` on both sides, `C4=0`, but `M=2` versus `M=3`. Endpoint swap transposes the bipartite graph and preserves `M`. | In discovery/confirmation, `M≥2` ranges only 0.266–1.407% across all datasets; exact summary buckets with multiple M values were 0 in each 5,000-pair P4-conditioned sample. Degree-preserving, C4/P4-matched rewiring had only 0.5–1.5% eligible sampled contexts and did not change M in the eligible validation samples. | The toy separates M from the listed graph summaries, but does not establish a joint R/G/P witness or usable candidate coverage. Not executable. |
| V31 BPI / C4 | C4 is not a function of full left/right branch degree sequences, P3, PBD or BCR. For candidate endpoints attached to four left and four right branches, use either two disjoint `K2,2` blocks or an 8-cycle as the cross edges. Both have P3=8, degree sequences `(2,2,2,2)` on each side, PBD `(log 5,0)` and BCR `(1/7,0)`; C4 is 2 versus 0. This is a rigorous distinction from those graph summaries. | Validation `C4>0` or changed-C4 rates were 0.181% Cora and 1.143% PubMed, below the predeclared 5% gate. P3≥4 upper bounds were 1.213% and 2.127%, so a longer switch chain cannot reach 5%. No Phase A training ran. The toy was not audited as an exact match of the full R-HSPE token multiset, so it is not a complete R/G/P counterexample. | Distinct from the classical path/branch summaries, but sparse and not established against full R/G/P. Not executable. |
| I3-E2 cross-support incidence concordance (CSIC) | `CSIC = Σ_{s<t} q_u(s,t)q_v(s,t)`, where each `q_x` counts active raw-star centers covering the same pair of shared supports. A degree-preserving incidence switch can change CSIC while preserving row/column degrees and the graph/R-HSPE arrays in the *control representation*. This establishes sensitivity of the statistic to incidence arrangement, not that every switched incidence is realizable by a simple input graph. | CSIC nonzero: Cora 5.56%/4.83%, PubMed 4.21%/4.17%, CiteSeer 2.77%/2.85% in discovery/confirmation. Exact-control variation buckets were **zero in all six pools**, even after matching flat and support-grouped R tokens, endpoint degrees, CN, P3/P4, exact PBD, branch marginals and C4. | Nonzero alone is insufficient: there are no observed validation contexts to identify conditional contribution. Not executable. |

These are feasibility results, not model-performance results. No training was run for these I3 candidates.

## 4. Counterexample and permutation details

The strongest compact counterexample is the V31 branch graph above. It is a same-graph construction, not a comparison between unrelated datasets. For either candidate, mask the target pair first; attach the first endpoint to `L={l1,l2,l3,l4}` and the second to `R={r1,r2,r3,r4}`. Put either

- `K2,2 ∪ K2,2` edges: `(l1,r1),(l1,r2),(l2,r1),(l2,r2),(l3,r3),(l3,r4),(l4,r3),(l4,r4)`, or
- an 8-cycle: `(l1,r1),(l1,r2),(l2,r1),(l2,r3),(l3,r2),(l3,r4),(l4,r3),(l4,r4)`.

Every listed cross edge is one simple length-3 endpoint path. Both matrices have eight ones and all row/column sums equal two, while their number of all-ones 2×2 submatrices differs (two versus zero). Transposition under endpoint exchange leaves C4 invariant; relabeling the branch vertices only permutes rows/columns and also leaves it invariant. The target edge is not in the cross matrix and must still be masked before path extraction.

The E1 matching toy uses two disconnected gadgets in one 16-node graph. Each candidate endpoint is linked to three exclusive branches; the 3×3 cross-edge masks are 78 and 85. Their row and column degree multisets are both `[2,1,1]`, P3=4 and M differs 2 versus 3. The feature is invariant to endpoint swap by bipartite transposition and to arbitrary relabeling because matching cardinality is graph-isomorphism invariant. The implementation must exclude shared neighbors from both shores and enforce four distinct vertices on each path.

The I3-A training-only pair is a real graph witness that a flat multiset can lose support assignment. Its support grouping is also symmetric if support IDs are treated as anonymous within the candidate; using literal node IDs as learned token values would violate node-permutation invariance. That witness does not appear in any audited discovery or confirmation population.

## 5. Conditional-identifiability gate for reopening I3

A candidate operator should not move to training until all of these preregistered, label-blind checks pass:

1. **Exact joint witness:** in a valid target-masked graph, give a small toy where the proposed value changes while the *complete frozen input signature* (R token multiset/counts, G branch, P/path branch, and the relevant common counts) stays fixed. Verify by brute force, node relabeling and endpoint swap. A control-graph edit must preserve the signature and change only the proposed mechanism. If the operator's proposed dependence is not realizable by a simple graph, state that explicitly.
2. **Candidate support:** compute on fresh train-derived discovery and sealed confirmation keys from inner-train edges only. Report fraction nonzero and fraction of candidates in exact or preregistered narrow conditional buckets with operator variation. A toy distinction or training-only collision is not validation coverage. Keep labels unavailable to feature code.
3. **Predeclared adequate variation:** retain family-specific gates rather than lowering them post hoc. Existing gates included ≥5% informative coverage for BPI, ≥5% nonzero in both discovery and confirmation plus ≥0.5% exact-control variation for CSIC, and for E1 ≥5% `M≥2` in at least two datasets plus ≥1% informative conditional buckets and ≥10% matching changes among eligible degree-preserving controls in at least two datasets.
4. **Control power:** require a sufficient number of eligible rewires and demonstrable operator destruction while preserving R/G/P and matched degree/path summaries. Record the eligible denominator. A high change rate among a handful of eligible contexts is not a powered control.
5. **Cost and stability:** profile preprocessing time and peak RAM on each complete permitted pool; report scaling in path/token count. Reject operators whose candidate-local extraction is too costly or whose feature coverage depends on validation-label-informed exceptions.
6. **Prior-art boundary:** identify the nearest link-prediction methods before viewing new validation outcomes. A motif count, path heuristic, enclosing-subgraph sketch or pair-conditioned gate is not novel merely because its formula is new.

Failure at any pre-training gate means preserve the diagnostic and stop; do not train a weak signal to see whether a model can amplify it.

## 6. Compute cost and audit boundary

Observed feature-only costs from the audited artifacts:

- I3-A exact graph-token/support reconstruction: Cora 17.21 s, PubMed 855.05 s, CiteSeer 16.30 s across train/discovery/confirmation pools. This was the most expensive reviewed scan; its output still found no prospective informative bucket.
- I3-E1 structural screen: 21.52 s total for its declared bounded precheck, which sampled at most 5,000 contexts per population for exact P4 conditional signatures and at most 200 for rewiring. Per candidate, matching is more expensive than a path count; Hopcroft–Karp is `O(E√V)` on the candidate's branch bipartite graph, before hashing/controls.
- I3-E2: 35.90 s total in its report; at most 256 contexts per split were sampled for incidence-switch controls. This cost does not imply conditional validation power.
- V31 BPI: persisted full train/validation P3/PBD/BCR/branch summaries; reported peak preprocessing RSS was about 1.01 GiB. Exact C4 on a candidate bipartite graph can be accumulated from pairs of left branches and their common right neighbors, with cost roughly `Σ_{a<c} binom(|N(a)∩N(c)|,2)` in addition to path enumeration. The measured validation signal remained below the 5% gate.

These figures are preprocessing measurements only. No I3 neural fit, GPU cost estimate or predictive metric should be inferred from them.

## 7. Audit sources

- `AUTONOMOUS_INNOVATION_3/03_EXPERIMENTS/I3_A_SUPPORT_PARTITION_REAL_PRECHECK/REAL_CANDIDATE_AUDIT.md`
- `AUTONOMOUS_INNOVATION_3/03_EXPERIMENTS/I3_A_SUPPORT_PARTITION_REAL_PRECHECK/SUPPORT_PARTITION_REAL_AUDIT.json`
- `AUTONOMOUS_INNOVATION_3/03_EXPERIMENTS/I3_E1_BRANCH_DISJOINT_PRECHECK/PROTOCOL.md`
- `AUTONOMOUS_INNOVATION_3/03_EXPERIMENTS/I3_E1_BRANCH_DISJOINT_PRECHECK/STRUCTURAL_DIAGNOSTICS.json`
- `AUTONOMOUS_INNOVATION_3/03_EXPERIMENTS/I3_E2_SUPPORT_COINCIDENCE_PRECHECK/PROTOCOL.md`
- `AUTONOMOUS_INNOVATION_3/03_EXPERIMENTS/I3_E2_SUPPORT_COINCIDENCE_PRECHECK/REAL_PRECHECK_REPORT.md`
- `AUTONOMOUS_INNOVATION_3/09_AUDIT/FINAL_SEARCH_DECISION.md`
- `result/innovation2/BPI_V31/FINAL_REPORT.md`
- `result/innovation2/BPI_V31/DEGREE_SEQUENCE_COUNTEREXAMPLE.md`
- `AUTONOMOUS_INNOVATION_3/00_STATE/METHOD_DEPENDENCY_MAP.md`

**Final structural decision:** No currently audited operator is ready for an I3 training run. Reopen only with a full R/G/P-preserving distinction witness plus actual prospective conditional coverage, or with a genuinely independent structural modality (such as verified native hyperedges, direction or time) that is absent from the current raw-star benchmark.

