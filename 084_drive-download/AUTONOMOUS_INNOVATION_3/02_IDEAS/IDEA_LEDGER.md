# Idea Ledger (append-only)

## Initialization — 2026-10-09

| ID | Hypothesis | Evidence | Status | Gate |
|---|---|---|---|---|
| I3-A support-partitioned tokens | Token-to-shared-support grouping may add organization lost by flat R-HSPE pooling | Untested; high prior-art overlap with hierarchical sets and incidence encoders | Hypothesis only | After V34A: toy counterexample, coverage, targeted literature, matched reassignment control |
| I3-B role quotient matrix | Cross-role connectivity may distinguish equal role marginals | Untested; SEAL/ELPH/BUDDY and motifs are close | Deferred | Exact operator and non-isomorphic counterexample |
| I3-C structural consistency | Cross-source conflict may identify unreliable evidence | CHRI/FCI/MERI/ERDR/GSIR/RCP/CRM families did not promote prior forms | Deferred | Algebraic distinctness and structure-specific control |
| I3-D evidence selection | Reject unreliable local structural evidence | Generic routing is prior art and DSR was already evaluated | Deferred | Must define a new structural operator, not another router |

No I3 candidate has been trained in this loop yet. Historical V30A/B/C and V31 are not counted as I3 training.

## Evidence update — 2026-10-09 (append-only)

| ID | Hypothesis | Evidence | Status | Gate / next action |
|---|---|---|---|---|
| V34A | R-HSPE structural necessity / graph reducibility | Completed 81 discovery + 90 confirmation + 45 fixed-20-epoch robustness runs; hashes 216/216. Discovery selected CiteSeer (C1−C2 +0.018053, C1−C4 +0.019501); confirmation seeds 3–7 gave CiteSeer −0.001626 vs C2 and −0.007733 vs C4; all 15 Phase-B MRR contrasts Holm nonsignificant. C1 loses to C4 in all three Phase-B dataset means. Source/rank tokens reconstruct from weighted graph projection in 9/9 caches. | FULL_CONTEXT_GAIN_EXPLORATORY by predeclared performance rule; mechanism beyond projection unsupported; novelty not established | Preserve raw results and report-only corrections. No I1 rescue under the same hypothesis. |
| I3-A bounded exact precheck | Support partition adds information beyond flat rank-token multiset | Corrected exhaustive same-graph search over simple graphs n=4,5,6 and 502,144 candidate contexts; no example met identical flat token multiset/support count/masked endpoint-degree pair/CN/P3 with different group assignment. The preliminary toy was invalid. | PRECHECK_NOT_PASSED; not a universal impossibility result | No training absent a valid larger or real-candidate distinction witness. |
| I3-E1 | Exclusive-branch vertex-disjoint length-3 witness packing | Define B_uv on exclusive endpoint neighborhoods; maximum matching M counts mutually internally vertex-disjoint paths u-a-b-v. A same-graph toy with separate 3x3 components has identical endpoint degree, CN=0, P3=4, PBD=(8/3,8/3), branch-degree multisets [2,1,1] per side and C4=0, but M=2 versus M=3. Real-data coverage/literature not yet audited. | PRECHECK_REJECTED | M≥2 is only 0.27–1.41% on validation candidate pools; no exact P3/P4/PBD/branch-degree/C4-conditioned informative buckets appeared in the 5,000-pair hash samples; matched C4/P4-preserving degree swaps were rarely eligible and never changed M on validation samples. No training. |


## Real-candidate update - 2026-10-09 (append-only)

| ID | Hypothesis | Evidence | Status | Gate / next action |
|---|---|---|---|---|
| I3-A real support-partition audit | Preserve which support vertex owns each R-HSPE rank-pair token, beyond the flat token multiset | For every candidate key in the V34A train/discovery/confirmation caches, reconstructed candidate-masked graph-only tokens from the hashed inner-train graph; no labels/test arrays were opened. Exact cache reconstruction and endpoint-swap invariance passed 32 deterministic samples per split per dataset. Cora: one informative exact-flat-signature bucket in train (2/32,310, 0.0062%), none in discovery (0/9,408) or confirmation (0/9,450); pooled 2/51,168 keys (0.0039%). PubMed: zero in train/discovery/confirmation and pooled 0/429,516. CiteSeer: zero in train/discovery/confirmation and pooled 0/44,118. The Cora example has support_count=3, token_count=10, masked degree pair [2,4], CN=1 and P3=1; its flat token multiset matches while group assignments differ. | PRECHECK_FAILED_COVERAGE; no training | The distinction does not occur on any discovery/confirmation pool, and PubMed/CiteSeer show none. Do not train I3-A. Full hashes, edge counts and elapsed times are in `03_EXPERIMENTS/I3_A_SUPPORT_PARTITION_REAL_PRECHECK/SUPPORT_PARTITION_REAL_AUDIT.json`. |

| I3-E2 cross-support incidence concordance | CSIC=sum over unordered shared-support pairs of the endpoint-wise counts of active raw-star centers co-covering each support pair, multiplied across endpoints | Label-blind discovery/confirmation scan. Nonzero Cora rates 5.56%/4.83%, PubMed 4.21%/4.17%, CiteSeer 2.77%/2.85%. Zero exact-control variation buckets after matching R-HSPE flat tokens/groups, endpoint degree, CN, P3/P4, exact PBD, branch-degree marginals and C4. Degree-preserving incidence rewiring changed CSIC in some sampled cases but does not fix coverage/identifiability. | PRECHECK_FAILED; no training | Do not train. Preserve `I3_E2_REAL_PRECHECK.json` and `REAL_PRECHECK_REPORT.md`. |
