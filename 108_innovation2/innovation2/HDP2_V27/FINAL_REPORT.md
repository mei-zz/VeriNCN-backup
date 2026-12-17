# V27 HDP2 final report

FINAL_STATUS: HDP2_REJECTED_GRAPH_PROJECTION

{
  "final_status": "HDP2_REJECTED_GRAPH_PROJECTION",
  "gates": {
    "SHARED_and_ZERO": true,
    "GRAPH": false,
    "MULT": false,
    "PAIR": false,
    "SHUFFLE": false
  },
  "shuffle_control": "VALID",
  "true_hyperedge_identity": "NOT_SUPPORTED",
  "ranking_gain_both": false,
  "surviving_structure": "NONE",
  "novelty_audit_next": false,
  "no_rescue": true
}

| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|
| cora | SHARED_vs_RAW | 0.004218121534 | 2/3 | 0.005441052399 |
| cora | HDP_vs_RAW | 0.008470182227 | 3/3 | 0.005195691507 |
| cora | HDP_vs_SHARED | 0.004252060693 | 3/3 | -0.0002453608917 |
| cora | HDP_vs_ZERO | 0.002083792873 | 3/3 | 0.001506830024 |
| cora | HDP_vs_GRAPH | -0.002010522871 | 0/3 | 0.001025463763 |
| cora | HDP_vs_MULT | -0.001992044343 | 0/3 | 0.002335138457 |
| cora | HDP_vs_PAIR | -0.0007928840669 | 0/3 | 0.0001056189269 |
| cora | HDP_vs_SHUFFLE | -6.876743771e-05 | 2/3 | 0.0006337135615 |
| pubmed | SHARED_vs_RAW | 0.001814125408 | 2/3 | 0.001344639533 |
| pubmed | HDP_vs_RAW | 0.004312417756 | 2/3 | 0.005360536058 |
| pubmed | HDP_vs_SHARED | 0.002498292348 | 2/3 | 0.004015896525 |
| pubmed | HDP_vs_ZERO | 0.007188633268 | 3/3 | 0.005154706446 |
| pubmed | HDP_vs_GRAPH | -0.0009808612963 | 1/3 | -0.002402858957 |
| pubmed | HDP_vs_MULT | -0.0007260854761 | 2/3 | -0.003388526335 |
| pubmed | HDP_vs_PAIR | 0.0001827245964 | 2/3 | -0.001483737799 |
| pubmed | HDP_vs_SHUFFLE | 0.001102312642 | 2/3 | -0.0001133476765 |

# V27 mandatory data/masking audit, before HDP computation

1. Target is an undirected citation-network node-pair link in Cora/PubMed, using the frozen canonical train/validation candidate populations. This is not prediction of an unknown native hyperedge ID.
2. Actual available hypergraph is canonical training raw-star incidence: each active center c defines the sorted unique set {c and train neighbors}. It is derived from the training graph, not a new native hypergraph dataset. Hyperedge identity is the center ID even when member sets coincide.
3. Canonical target masking reconstructs deletion of a training-visible candidate edge (u,v): remove v from u's star and u from v's star; stars disappear when the remaining center has no neighbor. Corresponding endpoint incident sets exclude the opposite center and degree1 own-center star. Every other star is unchanged.
4. Validation positive links are absent from train; no hyperedge is created from held-out target existence. Other training-visible stars may contain both endpoints via observed common neighbors; this is indirect evidence, not insertion of a validation edge.
5. HDP applies the same deletion to membership and incidence first, then additionally excludes every endpoint-side star still containing the other endpoint. It uses only endpoint-exclusive sets. The projected-graph control uses the full SAME masked hypergraph, including training-visible common stars, as required; no candidate's deleted training-edge membership contribution remains. Projection can still connect the endpoints through observed third-center co-membership.
6. YES: adjacency, members and features use train only; masking tests train adjacency structurally, never labels. Same function for all candidates.
7. SHARED-DUP uses the literal historical V22 implementation/initialization, original encoder/relation/decoder/trainer. Added residual variants keep this architecture, with canonical parameters trainable; frozen refers to architecture definition and NCNC backbone, not freezing SHARED's learned weights.
8. Node->hyperedges and hyperedge->nodes are available via canonical incident/raw-star reconstruction. A candidate-masked unweighted2-section is computed locally by unioning member sets. No weighted projection or new upstream encoder is required.

MASKING_AUDIT: PASS. Leakage-free local incidence applicable. Hyperedge resources may not be reused by matched paths; ordinary support nodes may be shared. No test access or CHRI token modification.


# V27 feature leakage audit

Only train incidence and candidate identities enter the structural kernel. train-edge membership detection determines target masking identically for all positive/negative candidates; labels are never passed. Validation candidate identities define queries only; no validation edges enter membership. Endpoint-exclusive hyperedges remove direct common-membership witnesses from HDP. Ordinary intermediate nodes may be reused across paths; hyperedge IDs may not.

The graph control is the2-section of the same fully masked training-star hypergraph, not the raw training adjacency or the frozen NCNC minibatch message graph. Endpoints themselves are excluded from common-support counts. Hyperedge center IDs and sorted members remain canonical. Residual features use the fixed requested2D formulas, with no learned/data/validation normalization.

Shuffle seeds SHA256(dataset,split,seed,sorted candidate key), independent of labels. Binary double-edge swaps preserve individual row and column sums, hence S/M exactly; all invariants asserted for every candidate. Different support grouping only. Structurally unshufflable cases are exhaustively detected and reported, not interpreted as a powerful control. No train-feature matching/extraction is repeated per epoch.

Historical source/results/cache hashes frozen. Independent PubMedseed0 feature preprocessing performed twice for the duplicate gate. Test sealed; no K3, max-flow, path-GNN or rescue.


02_MATCHING_SANITY.json

{
  "state": "PASS",
  "algorithm": "deterministic exact augmenting-path BFS, an exact maximum bipartite matching algorithm; not greedy",
  "random_small_graphs": [
    {
      "left": 2,
      "right": 2,
      "matching": 0
    },
    {
      "left": 1,
      "right": 3,
      "matching": 1
    },
    {
      "left": 3,
      "right": 3,
      "matching": 2
    },
    {
      "left": 6,
      "right": 6,
      "matching": 5
    },
    {
      "left": 4,
      "right": 0,
      "matching": 0
    },
    {
      "left": 2,
      "right": 1,
      "matching": 0
    },
    {
      "left": 0,
      "right": 2,
      "matching": 0
    },
    {
      "left": 3,
      "right": 4,
      "matching": 2
    },
    {
      "left": 4,
      "right": 1,
      "matching": 1
    },
    {
      "left": 5,
      "right": 6,
      "matching": 5
    },
    {
      "left": 3,
      "right": 4,
      "matching": 3
    },
    {
      "left": 5,
      "right": 3,
      "matching": 3
    },
    {
      "left": 3,
      "right": 1,
      "matching": 1
    },
    {
      "left": 5,
      "right": 3,
      "matching": 3
    },
    {
      "left": 2,
      "right": 6,
      "matching": 1
    },
    {
      "left": 3,
      "right": 4,
      "matching": 3
    },
    {
      "left": 1,
      "right": 4,
      "matching": 1
    },
    {
      "left": 0,
      "right": 6,
      "matching": 0
    },
    {
      "left": 0,
      "right": 1,
      "matching": 0
    },
    {
      "left": 1,
      "right": 3,
      "matching": 1
    },
    {
      "left": 3,
      "right": 5,
      "matching": 3
    },
    {
      "left": 4,
      "right": 2,
      "matching": 2
    },
    {
      "left": 5,
      "right": 0,
      "matching": 0
    },
    {
      "left": 5,
      "right": 3,
      "matching": 3
    },
    {
      "left": 0,
      "right": 2,
      "matching": 0
    },
    {
      "left": 1,
      "right": 0,
      "matching": 0
    },
    {
      "left": 1,
      "right": 5,
      "matching": 1
    },
    {
      "left": 5,
      "right": 2,
      "matching": 2
    },
    {
      "left": 0,
      "right": 2,
      "matching": 0
    },
    {
      "left": 5,
      "right": 0,
      "matching": 0
    },
    {
      "left": 5,
      "right": 6,
      "matching": 5
    },
    {
      "left": 1,
      "right": 4,
      "matching": 0
    },
    {
      "left": 1,
      "right": 0,
      "matching": 0
    },
    {
      "left": 5,
      "right": 6,
      "matching": 5
    },
    {
      "left": 1,
      "right": 2,
      "matching": 1
    },
    {
      "left": 3,
      "right": 5,
      "matching": 2
    },
    {
      "left": 2,
      "right": 2,
      "matching": 2
    },
    {
      "left": 5,
      "right": 0,
      "matching": 0
    },
    {
      "left": 3,
      "right": 2,
      "matching": 1
    },
    {
      "left": 0,
      "right": 0,
      "matching": 0
    },
    {
      "left": 3,
      "right": 5,
      "matching": 3
    },
    {
      "left": 1,
      "right": 2,
      "matching": 1
    },
    {
      "left": 4,
      "right": 1,
      "matching": 1
    },
    {
      "left": 5,
      "right": 4,
      "matching": 4
    },
    {
      "left": 5,
      "right": 5,
      "matching": 5
    },
    {
      "left": 5,
      "right": 3,
      "matching": 3
    },
    {
      "left": 1,
      "right": 3,
      "matching": 1
    },
    {
      "left": 1,
      "right": 2,
      "matching": 0
    },
    {
      "left": 1,
      "right": 3,
      "matching": 1
    },
    {
      "left": 0,
      "right": 5,
      "matching": 0
    },
    {
      "left": 6,
      "right": 1,
      "matching": 1
    },
    {
      "left": 1,
      "right": 4,
      "matching": 1
    },
    {
      "left": 1,
      "right": 4,
      "matching": 1
    },
    {
      "left": 3,
      "right": 2,
      "matching": 2
    },
    {
      "left": 3,
      "right": 1,
      "matching": 1
    },
    {
      "left": 0,
      "right": 1,
      "matching": 0
    },
    {
      "left": 5,
      "right": 0,
      "matching": 0
    },
    {
      "left": 2,
      "right": 4,
      "matching": 1
    },
    {
      "left": 0,
      "right": 5,
      "matching": 0
    },
    {
      "left": 6,
      "right": 1,
      "matching": 1
    },
    {
      "left": 0,
      "right": 6,
      "matching": 0
    },
    {
      "left": 0,
      "right": 3,
      "matching": 0
    },
    {
      "left": 0,
      "right": 6,
      "matching": 0
    },
    {
      "left": 4,
      "right": 1,
      "matching": 1
    },
    {
      "left": 2,
      "right": 4,
      "matching": 2
    },
    {
      "left": 3,
      "right": 2,
      "matching": 1
    },
    {
      "left": 1,
      "right": 1,
      "matching": 0
    },
    {
      "left": 3,
      "right": 5,
      "matching": 3
    },
    {
      "left": 3,
      "right": 5,
      "matching": 2
    },
    {
      "left": 0,
      "right": 0,
      "matching": 0
    },
    {
      "left": 2,
      "right": 2,
      "matching": 1
    },
    {
      "left": 2,
      "right": 4,
      "matching": 2
    },
    {
      "left": 3,
      "right": 4,
      "matching": 3
    },
    {
      "left": 6,
      "right": 1,
      "matching": 1
    },
    {
      "left": 1,
      "right": 1,
      "matching": 0
    },
    {
      "left": 1,
      "right": 4,
      "matching": 1
    },
    {
      "left": 2,
      "right": 5,
      "matching": 1
    },
    {
      "left": 6,
      "right": 4,
      "matching": 4
    },
    {
      "left": 1,
      "right": 3,
      "matching": 1
    },
    {
      "left": 3,
      "right": 3,
      "matching": 2
    },
    {
      "left": 5,
      "right": 6,
      "matching": 5
    },
    {
      "left": 4,
      "right": 2,
      "matching": 2
    },
    {
      "left": 0,
      "right": 3,
      "matching": 0
    },
    {
      "left": 6,
      "right": 0,
      "matching": 0
    },
    {
      "left": 5,
      "right": 3,
      "matching": 2
    },
    {
      "left": 5,
      "right": 1,
      "matching": 1
    },
    {
      "left": 4,
      "right": 2,
      "matching": 1
    },
    {
      "left": 2,
      "right": 5,
      "matching": 2
    },
    {
      "left": 3,
      "right": 4,
      "matching": 3
    },
    {
      "left": 3,
      "right": 0,
      "matching": 0
    },
    {
      "left": 5,
      "right": 4,
      "matching": 2
    },
    {
      "left": 5,
      "right": 4,
      "matching": 4
    },
    {
      "left": 3,
      "right": 4,
      "matching": 3
    },
    {
      "left": 2,
      "right": 1,
      "matching": 0
    },
    {
      "left": 3,
      "right": 6,
      "matching": 3
    },
    {
      "left": 4,
      "right": 6,
      "matching": 3
    },
    {
      "left": 5,
      "right": 1,
      "matching": 1
    },
    {
      "left": 0,
      "right": 3,
      "matching": 0
    },
    {
      "left": 2,
      "right": 5,
      "matching": 2
    },
    {
      "left": 0,
      "right": 1,
      "matching": 0
    },
    {
      "left": 2,
      "right": 3,
      "matching": 2
    },
    {
      "left": 3,
      "right": 4,
      "matching": 3
    },
    {
      "left": 2,
      "right": 3,
      "matching": 1
    },
    {
      "left": 3,
      "right": 1,
      "matching": 0
    },
    {
      "left": 0,
      "right": 0,
      "matching": 0
    },
    {
      "left": 0,
      "right": 5,
      "matching": 0
    },
    {
      "left": 4,
      "right": 3,
      "matching": 3
    },
    {
      "left": 5,
      "right": 3,
      "matching": 3
    },
    {
      "left": 4,
      "right": 4,
      "matching": 3
    },
    {
      "left": 2,
      "right": 3,
      "matching": 2
    },
    {
      "left": 0,
      "right": 3,
      "matching": 0
    },
    {
      "left": 0,
      "right": 0,
      "matching": 0
    },
    {
      "left": 5,
      "right": 6,
      "matching": 5
    },
    {
      "left": 4,
      "right": 5,
      "matching": 4
    },
    {
      "left": 6,
      "right": 2,
      "matching": 2
    },
    {
      "left": 2,
      "right": 6,
      "matching": 2
    },
    {
      "left": 1,
      "right": 4,
      "matching": 1
    },
    {
      "left": 0,
      "right": 1,
      "matching": 0
    },
    {
      "left": 4,
      "right": 3,
      "matching": 3
    },
    {
      "left": 1,
      "right": 6,
      "matching": 1
    },
    {
      "left": 4,
      "right": 2,
      "matching": 0
    },
    {
      "left": 6,
      "right": 3,
      "matching": 3
    },
    {
      "left": 3,
      "right": 6,
      "matching": 3
    },
    {
      "left": 2,
      "right": 5,
      "matching": 2
    },
    {
      "left": 2,
      "right": 1,
      "matching": 0
    },
    {
      "left": 3,
      "right": 2,
      "matching": 1
    },
    {
      "left": 2,
      "right": 3,
      "matching": 1
    },
    {
      "left": 4,
      "right": 0,
      "matching": 0
    }
  ],
  "sampled_real_small_graphs": [
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        1
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        1,
        1
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        0
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        0
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        0
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        0
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        0,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        0
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        6
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        5
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "cora",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        6
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        6
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        5,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        5
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        5
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        6
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        6
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        5,
        5
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        6
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        5,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        5
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        5,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        5
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        6
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        5,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        5
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        6,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        3,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        3
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        5
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        0,
        0
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        4
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        4,
        2
      ]
    },
    {
      "dataset": "pubmed",
      "shape": [
        2,
        2
      ]
    }
  ]
}

03_STRUCTURAL_SANITY.json

{
  "state": "PASS",
  "tests": {
    "one_resource": {
      "matching": 1,
      "compatibility_edges": 3,
      "raw_support_path_count": 3,
      "swap_and_permutation": true
    },
    "two_routes": {
      "matching": 2,
      "compatibility_edges": 2,
      "raw_support_path_count": 2,
      "swap_and_permutation": true
    },
    "complete22": {
      "matching": 2,
      "compatibility_edges": 4,
      "raw_support_path_count": 4,
      "swap_and_permutation": true
    }
  },
  "ordinary_node_sharing_allowed": "complete22 uses the same support node for both matched routes",
  "member_order": "sorted unique member IDs, unchanged incidence under permutations"
}

04_PARAMETER_AUDIT.json

{
  "state": "PASS",
  "counts": {
    "RAW": 28481,
    "SHARED": 30529,
    "ZERO": 30562,
    "GRAPH": 30562,
    "MULT": 30562,
    "PAIR": 30562,
    "HDP": 30562,
    "SHUFFLE": 30562
  },
  "structural_residual_parameters": 33,
  "all_controls_identical_architecture": true,
  "SHARED_unchanged": true
}

05_BASELINE_REPRODUCTION.json

{
  "state": "PASS",
  "records": [
    {
      "dataset": "cora",
      "seed": 0,
      "SHARED": {
        "dataset": "cora",
        "seed": 0,
        "pass": true,
        "checks": {
          "state_tensor_hash": true,
          "validation_score_hash": true,
          "trajectory_hash": true,
          "validation_metrics": true,
          "history": true,
          "initialization": true,
          "cached_training_trace": true,
          "parameters": true
        },
        "state_sha256": "07b189956a2e03d80265b79241ff9ceb50d21018c206798c884e2089d716c528",
        "historical_state_sha256": "07b189956a2e03d80265b79241ff9ceb50d21018c206798c884e2089d716c528",
        "checkpoint_file_hashes": [
          "c687a1a5876d7b032d7da5605859d6491a5055554b8438fd89a9c6836316e6d5",
          "c687a1a5876d7b032d7da5605859d6491a5055554b8438fd89a9c6836316e6d5"
        ],
        "phase_metadata_same": true,
        "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
      },
      "RAW": {
        "validation": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "weights": true
      },
      "pass": true
    },
    {
      "dataset": "cora",
      "seed": 1,
      "SHARED": {
        "dataset": "cora",
        "seed": 1,
        "pass": true,
        "checks": {
          "state_tensor_hash": true,
          "validation_score_hash": true,
          "trajectory_hash": true,
          "validation_metrics": true,
          "history": true,
          "initialization": true,
          "cached_training_trace": true,
          "parameters": true
        },
        "state_sha256": "bcee6d8ebbe805c040c55739abcccafb072052b049246954fcfb436e48b3ca8d",
        "historical_state_sha256": "bcee6d8ebbe805c040c55739abcccafb072052b049246954fcfb436e48b3ca8d",
        "checkpoint_file_hashes": [
          "c115ce7ba9a58549e1fd0316e44e755e84adfdcc5f86f3745578ab7f97d8e7e6",
          "c115ce7ba9a58549e1fd0316e44e755e84adfdcc5f86f3745578ab7f97d8e7e6"
        ],
        "phase_metadata_same": true,
        "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
      },
      "RAW": {
        "validation": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "weights": true
      },
      "pass": true
    },
    {
      "dataset": "cora",
      "seed": 2,
      "SHARED": {
        "dataset": "cora",
        "seed": 2,
        "pass": true,
        "checks": {
          "state_tensor_hash": true,
          "validation_score_hash": true,
          "trajectory_hash": true,
          "validation_metrics": true,
          "history": true,
          "initialization": true,
          "cached_training_trace": true,
          "parameters": true
        },
        "state_sha256": "5353a246a0fa508f96e672752f65b33a8b1837bd4e65feaeff990e9309c66ae0",
        "historical_state_sha256": "5353a246a0fa508f96e672752f65b33a8b1837bd4e65feaeff990e9309c66ae0",
        "checkpoint_file_hashes": [
          "2e35a7f5c0097f0dc74509c53bec0be75aea37079deae27f6ebb5a8ddb8b79d3",
          "2e35a7f5c0097f0dc74509c53bec0be75aea37079deae27f6ebb5a8ddb8b79d3"
        ],
        "phase_metadata_same": true,
        "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
      },
      "RAW": {
        "validation": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "weights": true
      },
      "pass": true
    },
    {
      "dataset": "pubmed",
      "seed": 0,
      "SHARED": {
        "dataset": "pubmed",
        "seed": 0,
        "pass": true,
        "checks": {
          "state_tensor_hash": true,
          "validation_score_hash": true,
          "trajectory_hash": true,
          "validation_metrics": true,
          "history": true,
          "initialization": true,
          "cached_training_trace": true,
          "parameters": true
        },
        "state_sha256": "656fcdf986162817d6ff82058a0754d531cb51277b00a465df796d1569a81c66",
        "historical_state_sha256": "656fcdf986162817d6ff82058a0754d531cb51277b00a465df796d1569a81c66",
        "checkpoint_file_hashes": [
          "e16d0f0f274a666fa0a170608ebfbe8088335b4fb91bba7301e6a1ffb2c14a5e",
          "9d4488ec89f77bbebe45728f6030027a469f172313481737f28ed3e8815bcd8c"
        ],
        "phase_metadata_same": false,
        "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
      },
      "RAW": {
        "validation": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "weights": true
      },
      "pass": true
    },
    {
      "dataset": "pubmed",
      "seed": 1,
      "SHARED": {
        "dataset": "pubmed",
        "seed": 1,
        "pass": true,
        "checks": {
          "state_tensor_hash": true,
          "validation_score_hash": true,
          "trajectory_hash": true,
          "validation_metrics": true,
          "history": true,
          "initialization": true,
          "cached_training_trace": true,
          "parameters": true
        },
        "state_sha256": "37a52bb6a6aa7710e27f53c351055407a7e36da7497c88d544636df2c8815708",
        "historical_state_sha256": "37a52bb6a6aa7710e27f53c351055407a7e36da7497c88d544636df2c8815708",
        "checkpoint_file_hashes": [
          "760ba5b2618f826daa08ef63b04caf73800955b91dd013294d3a14f7769a97c6",
          "760ba5b2618f826daa08ef63b04caf73800955b91dd013294d3a14f7769a97c6"
        ],
        "phase_metadata_same": true,
        "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
      },
      "RAW": {
        "validation": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "weights": true
      },
      "pass": true
    },
    {
      "dataset": "pubmed",
      "seed": 2,
      "SHARED": {
        "dataset": "pubmed",
        "seed": 2,
        "pass": true,
        "checks": {
          "state_tensor_hash": true,
          "validation_score_hash": true,
          "trajectory_hash": true,
          "validation_metrics": true,
          "history": true,
          "initialization": true,
          "cached_training_trace": true,
          "parameters": true
        },
        "state_sha256": "fe0469bcaaa26b15e90b9fb49b0915d22e197052aedd021f2e44eea6ad0b02d9",
        "historical_state_sha256": "fe0469bcaaa26b15e90b9fb49b0915d22e197052aedd021f2e44eea6ad0b02d9",
        "checkpoint_file_hashes": [
          "5bb3f06a5098cce30d43c7c813c8e4cb330e7d5a4d4a5fc0242379802428f8fd",
          "5bb3f06a5098cce30d43c7c813c8e4cb330e7d5a4d4a5fc0242379802428f8fd"
        ],
        "phase_metadata_same": true,
        "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
      },
      "RAW": {
        "validation": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "weights": true
      },
      "pass": true
    }
  ]
}

07_FEATURE_STATISTICS.json

{
  "state": "COMPLETE",
  "datasets": {
    "cora": [
      {
        "seed": 0,
        "splits": {
          "train": {
            "statistics": {
              "n_u": {
                "count": 34560,
                "zero_fraction": 0.04603587962962963,
                "mean": 6.589351851851852,
                "median": 4.0,
                "p75": 6.0,
                "p90": 10.0,
                "p95": 17.0,
                "max": 151.0
              },
              "n_v": {
                "count": 34560,
                "zero_fraction": 0.053009259259259256,
                "mean": 6.3627314814814815,
                "median": 3.0,
                "p75": 5.0,
                "p90": 9.0,
                "p95": 16.0,
                "max": 151.0
              },
              "lambda_H": {
                "count": 34560,
                "zero_fraction": 0.5872685185185185,
                "mean": 0.8008680555555555,
                "median": 0.0,
                "p75": 1.0,
                "p90": 2.0,
                "p95": 3.0,
                "max": 13.0
              },
              "lambda_G": {
                "count": 34560,
                "zero_fraction": 0.5872685185185185,
                "mean": 5.397511574074074,
                "median": 0.0,
                "p75": 4.0,
                "p90": 11.0,
                "p95": 21.0,
                "max": 162.0
              },
              "P_pair": {
                "count": 34560,
                "zero_fraction": 0.5872685185185185,
                "mean": 2.839496527777778,
                "median": 0.0,
                "p75": 3.0,
                "p90": 8.0,
                "p95": 13.0,
                "max": 130.0
              },
              "M_uv": {
                "count": 34560,
                "zero_fraction": 0.5872685185185185,
                "mean": 4.563483796296296,
                "median": 0.0,
                "p75": 4.0,
                "p90": 12.0,
                "p95": 22.0,
                "max": 188.0
              },
              "S_uv": {
                "count": 34560,
                "zero_fraction": 0.5872685185185185,
                "mean": 1.7030960648148148,
                "median": 0.0,
                "p75": 2.0,
                "p90": 5.0,
                "p95": 8.0,
                "max": 44.0
              }
            },
            "bottleneck_fraction": 0.7297453703703703,
            "zero_or_saturated_fraction": 0.7653067129629629,
            "almost_always_zero_or_saturated": false
          },
          "validation": {
            "statistics": {
              "n_u": {
                "count": 5523,
                "zero_fraction": 0.033134166214014125,
                "mean": 4.607097591888467,
                "median": 4.0,
                "p75": 5.0,
                "p90": 7.0,
                "p95": 9.0,
                "max": 151.0
              },
              "n_v": {
                "count": 5523,
                "zero_fraction": 0.035669020459894986,
                "mean": 4.386927394531957,
                "median": 3.0,
                "p75": 5.0,
                "p90": 7.0,
                "p95": 9.0,
                "max": 151.0
              },
              "lambda_H": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.19319210573963425,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 12.0
              },
              "lambda_G": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 1.307441607821836,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 156.0
              },
              "P_pair": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.5102299474923049,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 98.0
              },
              "M_uv": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.7591888466413181,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 4.0,
                "max": 145.0
              },
              "S_uv": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.3445591164222343,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 2.0,
                "max": 38.0
              }
            },
            "bottleneck_fraction": 0.9080210030780373,
            "zero_or_saturated_fraction": 0.9047619047619048,
            "almost_always_zero_or_saturated": false
          }
        }
      },
      {
        "seed": 1,
        "splits": {
          "train": {
            "statistics": {
              "n_u": {
                "count": 34560,
                "zero_fraction": 0.045341435185185186,
                "mean": 6.628385416666666,
                "median": 4.0,
                "p75": 6.0,
                "p90": 10.0,
                "p95": 17.0,
                "max": 151.0
              },
              "n_v": {
                "count": 34560,
                "zero_fraction": 0.05396412037037037,
                "mean": 6.45552662037037,
                "median": 3.0,
                "p75": 5.0,
                "p90": 9.0,
                "p95": 16.0,
                "max": 151.0
              },
              "lambda_H": {
                "count": 34560,
                "zero_fraction": 0.587037037037037,
                "mean": 0.7990162037037037,
                "median": 0.0,
                "p75": 1.0,
                "p90": 2.0,
                "p95": 3.0,
                "max": 13.0
              },
              "lambda_G": {
                "count": 34560,
                "zero_fraction": 0.587037037037037,
                "mean": 5.393605324074074,
                "median": 0.0,
                "p75": 4.0,
                "p90": 11.0,
                "p95": 21.0,
                "max": 162.0
              },
              "P_pair": {
                "count": 34560,
                "zero_fraction": 0.587037037037037,
                "mean": 2.83509837962963,
                "median": 0.0,
                "p75": 3.0,
                "p90": 8.0,
                "p95": 13.0,
                "max": 130.0
              },
              "M_uv": {
                "count": 34560,
                "zero_fraction": 0.587037037037037,
                "mean": 4.539236111111111,
                "median": 0.0,
                "p75": 4.0,
                "p90": 12.0,
                "p95": 22.0,
                "max": 188.0
              },
              "S_uv": {
                "count": 34560,
                "zero_fraction": 0.587037037037037,
                "mean": 1.6914351851851852,
                "median": 0.0,
                "p75": 2.0,
                "p90": 5.0,
                "p95": 8.0,
                "max": 44.0
              }
            },
            "bottleneck_fraction": 0.7279513888888889,
            "zero_or_saturated_fraction": 0.7668113425925925,
            "almost_always_zero_or_saturated": false
          },
          "validation": {
            "statistics": {
              "n_u": {
                "count": 5523,
                "zero_fraction": 0.033134166214014125,
                "mean": 4.607097591888467,
                "median": 4.0,
                "p75": 5.0,
                "p90": 7.0,
                "p95": 9.0,
                "max": 151.0
              },
              "n_v": {
                "count": 5523,
                "zero_fraction": 0.035669020459894986,
                "mean": 4.386927394531957,
                "median": 3.0,
                "p75": 5.0,
                "p90": 7.0,
                "p95": 9.0,
                "max": 151.0
              },
              "lambda_H": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.19319210573963425,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 12.0
              },
              "lambda_G": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 1.307441607821836,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 156.0
              },
              "P_pair": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.5102299474923049,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 98.0
              },
              "M_uv": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.7591888466413181,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 4.0,
                "max": 145.0
              },
              "S_uv": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.3445591164222343,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 2.0,
                "max": 38.0
              }
            },
            "bottleneck_fraction": 0.9080210030780373,
            "zero_or_saturated_fraction": 0.9047619047619048,
            "almost_always_zero_or_saturated": false
          }
        }
      },
      {
        "seed": 2,
        "splits": {
          "train": {
            "statistics": {
              "n_u": {
                "count": 34560,
                "zero_fraction": 0.04568865740740741,
                "mean": 6.625202546296296,
                "median": 4.0,
                "p75": 6.0,
                "p90": 10.0,
                "p95": 17.0,
                "max": 151.0
              },
              "n_v": {
                "count": 34560,
                "zero_fraction": 0.05318287037037037,
                "mean": 6.487094907407408,
                "median": 3.0,
                "p75": 5.0,
                "p90": 10.0,
                "p95": 17.0,
                "max": 151.0
              },
              "lambda_H": {
                "count": 34560,
                "zero_fraction": 0.5867476851851852,
                "mean": 0.8028935185185185,
                "median": 0.0,
                "p75": 1.0,
                "p90": 2.0,
                "p95": 3.0,
                "max": 13.0
              },
              "lambda_G": {
                "count": 34560,
                "zero_fraction": 0.5867476851851852,
                "mean": 5.452112268518518,
                "median": 0.0,
                "p75": 4.0,
                "p90": 12.0,
                "p95": 21.0,
                "max": 162.0
              },
              "P_pair": {
                "count": 34560,
                "zero_fraction": 0.5867476851851852,
                "mean": 2.8517361111111112,
                "median": 0.0,
                "p75": 3.0,
                "p90": 8.0,
                "p95": 13.0,
                "max": 130.0
              },
              "M_uv": {
                "count": 34560,
                "zero_fraction": 0.5867476851851852,
                "mean": 4.569849537037037,
                "median": 0.0,
                "p75": 4.0,
                "p90": 12.0,
                "p95": 22.0,
                "max": 188.0
              },
              "S_uv": {
                "count": 34560,
                "zero_fraction": 0.5867476851851852,
                "mean": 1.6995659722222223,
                "median": 0.0,
                "p75": 2.0,
                "p90": 5.0,
                "p95": 8.0,
                "max": 44.0
              }
            },
            "bottleneck_fraction": 0.7278935185185185,
            "zero_or_saturated_fraction": 0.7671296296296296,
            "almost_always_zero_or_saturated": false
          },
          "validation": {
            "statistics": {
              "n_u": {
                "count": 5523,
                "zero_fraction": 0.033134166214014125,
                "mean": 4.607097591888467,
                "median": 4.0,
                "p75": 5.0,
                "p90": 7.0,
                "p95": 9.0,
                "max": 151.0
              },
              "n_v": {
                "count": 5523,
                "zero_fraction": 0.035669020459894986,
                "mean": 4.386927394531957,
                "median": 3.0,
                "p75": 5.0,
                "p90": 7.0,
                "p95": 9.0,
                "max": 151.0
              },
              "lambda_H": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.19319210573963425,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 12.0
              },
              "lambda_G": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 1.307441607821836,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 156.0
              },
              "P_pair": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.5102299474923049,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 98.0
              },
              "M_uv": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.7591888466413181,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 4.0,
                "max": 145.0
              },
              "S_uv": {
                "count": 5523,
                "zero_fraction": 0.8808618504435995,
                "mean": 0.3445591164222343,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 2.0,
                "max": 38.0
              }
            },
            "bottleneck_fraction": 0.9080210030780373,
            "zero_or_saturated_fraction": 0.9047619047619048,
            "almost_always_zero_or_saturated": false
          }
        }
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "splits": {
          "train": {
            "statistics": {
              "n_u": {
                "count": 368640,
                "zero_fraction": 0.09304741753472222,
                "mean": 9.261971028645833,
                "median": 4.0,
                "p75": 12.0,
                "p90": 22.0,
                "p95": 32.0,
                "max": 153.0
              },
              "n_v": {
                "count": 368640,
                "zero_fraction": 0.09525282118055556,
                "mean": 9.171346028645834,
                "median": 4.0,
                "p75": 12.0,
                "p90": 23.0,
                "p95": 32.0,
                "max": 153.0
              },
              "lambda_H": {
                "count": 368640,
                "zero_fraction": 0.6305691189236111,
                "mean": 1.9503743489583334,
                "median": 0.0,
                "p75": 2.0,
                "p90": 7.0,
                "p95": 11.0,
                "max": 65.0
              },
              "lambda_G": {
                "count": 368640,
                "zero_fraction": 0.6305691189236111,
                "mean": 12.572984483506945,
                "median": 0.0,
                "p75": 6.0,
                "p90": 41.0,
                "p95": 81.0,
                "max": 650.0
              },
              "P_pair": {
                "count": 368640,
                "zero_fraction": 0.6305691189236111,
                "mean": 15.828455946180556,
                "median": 0.0,
                "p75": 6.0,
                "p90": 43.0,
                "p95": 96.0,
                "max": 889.0
              },
              "M_uv": {
                "count": 368640,
                "zero_fraction": 0.6305691189236111,
                "mean": 34.78565266927083,
                "median": 0.0,
                "p75": 9.0,
                "p90": 87.0,
                "p95": 214.0,
                "max": 1785.0
              },
              "S_uv": {
                "count": 368640,
                "zero_fraction": 0.6305691189236111,
                "mean": 7.989515516493055,
                "median": 0.0,
                "p75": 4.0,
                "p90": 26.0,
                "p95": 49.0,
                "max": 258.0
              }
            },
            "bottleneck_fraction": 0.6862901475694444,
            "zero_or_saturated_fraction": 0.7587782118055556,
            "almost_always_zero_or_saturated": false
          },
          "validation": {
            "statistics": {
              "n_u": {
                "count": 46536,
                "zero_fraction": 0.0751246346914217,
                "mean": 5.208182912154031,
                "median": 3.0,
                "p75": 5.0,
                "p90": 13.0,
                "p95": 18.0,
                "max": 153.0
              },
              "n_v": {
                "count": 46536,
                "zero_fraction": 0.07536101083032491,
                "mean": 5.127750558707238,
                "median": 2.0,
                "p75": 5.0,
                "p90": 12.0,
                "p95": 18.0,
                "max": 153.0
              },
              "lambda_H": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 0.2948470001719099,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 40.0
              },
              "lambda_G": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.5345538937596699,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 523.0
              },
              "P_pair": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.8937811586728555,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 759.0
              },
              "M_uv": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 3.977565755544095,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 4.0,
                "max": 1518.0
              },
              "S_uv": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.0330711707065499,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 2.0,
                "max": 237.0
              }
            },
            "bottleneck_fraction": 0.8360838920405708,
            "zero_or_saturated_fraction": 0.9185576757778924,
            "almost_always_zero_or_saturated": false
          }
        }
      },
      {
        "seed": 1,
        "splits": {
          "train": {
            "statistics": {
              "n_u": {
                "count": 368640,
                "zero_fraction": 0.0935329861111111,
                "mean": 9.263750542534723,
                "median": 4.0,
                "p75": 12.0,
                "p90": 22.0,
                "p95": 32.0,
                "max": 153.0
              },
              "n_v": {
                "count": 368640,
                "zero_fraction": 0.09468044704861112,
                "mean": 9.182269965277778,
                "median": 4.0,
                "p75": 12.0,
                "p90": 23.0,
                "p95": 32.0,
                "max": 153.0
              },
              "lambda_H": {
                "count": 368640,
                "zero_fraction": 0.6303195529513889,
                "mean": 1.9484049479166667,
                "median": 0.0,
                "p75": 2.0,
                "p90": 6.0,
                "p95": 11.0,
                "max": 65.0
              },
              "lambda_G": {
                "count": 368640,
                "zero_fraction": 0.6303195529513889,
                "mean": 12.557386610243055,
                "median": 0.0,
                "p75": 6.0,
                "p90": 41.0,
                "p95": 81.0,
                "max": 650.0
              },
              "P_pair": {
                "count": 368640,
                "zero_fraction": 0.6303195529513889,
                "mean": 15.806171332465278,
                "median": 0.0,
                "p75": 6.0,
                "p90": 43.0,
                "p95": 96.0,
                "max": 889.0
              },
              "M_uv": {
                "count": 368640,
                "zero_fraction": 0.6303195529513889,
                "mean": 34.725764973958334,
                "median": 0.0,
                "p75": 9.0,
                "p90": 87.0,
                "p95": 214.0,
                "max": 1785.0
              },
              "S_uv": {
                "count": 368640,
                "zero_fraction": 0.6303195529513889,
                "mean": 7.9779296875,
                "median": 0.0,
                "p75": 4.0,
                "p90": 26.0,
                "p95": 49.0,
                "max": 258.0
              }
            },
            "bottleneck_fraction": 0.6866617838541667,
            "zero_or_saturated_fraction": 0.7583414713541666,
            "almost_always_zero_or_saturated": false
          },
          "validation": {
            "statistics": {
              "n_u": {
                "count": 46536,
                "zero_fraction": 0.0751246346914217,
                "mean": 5.208182912154031,
                "median": 3.0,
                "p75": 5.0,
                "p90": 13.0,
                "p95": 18.0,
                "max": 153.0
              },
              "n_v": {
                "count": 46536,
                "zero_fraction": 0.07536101083032491,
                "mean": 5.127750558707238,
                "median": 2.0,
                "p75": 5.0,
                "p90": 12.0,
                "p95": 18.0,
                "max": 153.0
              },
              "lambda_H": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 0.2948470001719099,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 40.0
              },
              "lambda_G": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.5345538937596699,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 523.0
              },
              "P_pair": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.8937811586728555,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 759.0
              },
              "M_uv": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 3.977565755544095,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 4.0,
                "max": 1518.0
              },
              "S_uv": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.0330711707065499,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 2.0,
                "max": 237.0
              }
            },
            "bottleneck_fraction": 0.8360838920405708,
            "zero_or_saturated_fraction": 0.9185576757778924,
            "almost_always_zero_or_saturated": false
          }
        }
      },
      {
        "seed": 2,
        "splits": {
          "train": {
            "statistics": {
              "n_u": {
                "count": 368640,
                "zero_fraction": 0.09333224826388889,
                "mean": 9.255449761284723,
                "median": 4.0,
                "p75": 12.0,
                "p90": 22.0,
                "p95": 32.0,
                "max": 152.0
              },
              "n_v": {
                "count": 368640,
                "zero_fraction": 0.09517686631944444,
                "mean": 9.176345486111112,
                "median": 4.0,
                "p75": 12.0,
                "p90": 23.0,
                "p95": 32.0,
                "max": 153.0
              },
              "lambda_H": {
                "count": 368640,
                "zero_fraction": 0.6300509982638889,
                "mean": 1.9512152777777778,
                "median": 0.0,
                "p75": 2.0,
                "p90": 7.0,
                "p95": 11.0,
                "max": 65.0
              },
              "lambda_G": {
                "count": 368640,
                "zero_fraction": 0.6300509982638889,
                "mean": 12.579608832465278,
                "median": 0.0,
                "p75": 6.0,
                "p90": 41.0,
                "p95": 81.0,
                "max": 650.0
              },
              "P_pair": {
                "count": 368640,
                "zero_fraction": 0.6300509982638889,
                "mean": 15.831068250868055,
                "median": 0.0,
                "p75": 6.0,
                "p90": 43.0,
                "p95": 96.0,
                "max": 889.0
              },
              "M_uv": {
                "count": 368640,
                "zero_fraction": 0.6300509982638889,
                "mean": 34.77646484375,
                "median": 0.0,
                "p75": 9.0,
                "p90": 87.0,
                "p95": 214.0,
                "max": 1785.0
              },
              "S_uv": {
                "count": 368640,
                "zero_fraction": 0.6300509982638889,
                "mean": 7.989114040798611,
                "median": 0.0,
                "p75": 4.0,
                "p90": 26.0,
                "p95": 49.0,
                "max": 258.0
              }
            },
            "bottleneck_fraction": 0.6861952039930556,
            "zero_or_saturated_fraction": 0.7583062065972223,
            "almost_always_zero_or_saturated": false
          },
          "validation": {
            "statistics": {
              "n_u": {
                "count": 46536,
                "zero_fraction": 0.0751246346914217,
                "mean": 5.208182912154031,
                "median": 3.0,
                "p75": 5.0,
                "p90": 13.0,
                "p95": 18.0,
                "max": 153.0
              },
              "n_v": {
                "count": 46536,
                "zero_fraction": 0.07536101083032491,
                "mean": 5.127750558707238,
                "median": 2.0,
                "p75": 5.0,
                "p90": 12.0,
                "p95": 18.0,
                "max": 153.0
              },
              "lambda_H": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 0.2948470001719099,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 40.0
              },
              "lambda_G": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.5345538937596699,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 523.0
              },
              "P_pair": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.8937811586728555,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 3.0,
                "max": 759.0
              },
              "M_uv": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 3.977565755544095,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 4.0,
                "max": 1518.0
              },
              "S_uv": {
                "count": 46536,
                "zero_fraction": 0.8997550283651367,
                "mean": 1.0330711707065499,
                "median": 0.0,
                "p75": 0.0,
                "p90": 1.0,
                "p95": 2.0,
                "max": 237.0
              }
            },
            "bottleneck_fraction": 0.8360838920405708,
            "zero_or_saturated_fraction": 0.9185576757778924,
            "almost_always_zero_or_saturated": false
          }
        }
      }
    ]
  }
}

08_NONREDUNDANCY_DIAGNOSTICS.json

{
  "state": "COMPLETE",
  "datasets": {
    "cora": [
      {
        "seed": 0,
        "probes": {
          "GRAPH": {
            "R2": 0.6164309569421863,
            "MAE": 0.21852348492044213,
            "correlation": 0.805892370349646,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "MULT": {
            "R2": 0.878792069518075,
            "MAE": 0.05568822429391997,
            "correlation": 0.9378490364808992,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "PAIR": {
            "R2": 0.9056774214755566,
            "MAE": 0.054151091455682136,
            "correlation": 0.9527496090874342,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "COMBINED": {
            "R2": 0.9130803463580188,
            "MAE": 0.04741955045389534,
            "correlation": 0.9555801751059453,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          }
        }
      },
      {
        "seed": 1,
        "probes": {
          "GRAPH": {
            "R2": 0.6167694348743604,
            "MAE": 0.21823114844415267,
            "correlation": 0.8058655364271927,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "MULT": {
            "R2": 0.8790009709170481,
            "MAE": 0.0548545885656374,
            "correlation": 0.9379542290079673,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "PAIR": {
            "R2": 0.9054856261808198,
            "MAE": 0.05470734197858213,
            "correlation": 0.9527485960119376,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "COMBINED": {
            "R2": 0.9135684015957187,
            "MAE": 0.04578392020768641,
            "correlation": 0.9558408411388073,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          }
        }
      },
      {
        "seed": 2,
        "probes": {
          "GRAPH": {
            "R2": 0.6152691418321741,
            "MAE": 0.22037781604979384,
            "correlation": 0.8057788536639041,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "MULT": {
            "R2": 0.8788851896927263,
            "MAE": 0.05418474723480617,
            "correlation": 0.9378007437176633,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "PAIR": {
            "R2": 0.9056967122619319,
            "MAE": 0.053690560967680837,
            "correlation": 0.9527446732933983,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "COMBINED": {
            "R2": 0.913183876706972,
            "MAE": 0.04700993921560523,
            "correlation": 0.9556313987165268,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          }
        }
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "probes": {
          "GRAPH": {
            "R2": 0.693420253600485,
            "MAE": 0.40455197627921735,
            "correlation": 0.8514606138112855,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "MULT": {
            "R2": 0.6954413372803265,
            "MAE": 0.46387040533587215,
            "correlation": 0.8585892507323005,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "PAIR": {
            "R2": 0.7461751055673972,
            "MAE": 0.4271335419730404,
            "correlation": 0.8836324763938651,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "COMBINED": {
            "R2": 0.7397407005504544,
            "MAE": 0.4496417771771484,
            "correlation": 0.8825085072254392,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          }
        }
      },
      {
        "seed": 1,
        "probes": {
          "GRAPH": {
            "R2": 0.6936369044955942,
            "MAE": 0.4042489709684547,
            "correlation": 0.8514858842870282,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "MULT": {
            "R2": 0.6955948105644295,
            "MAE": 0.4636055011707533,
            "correlation": 0.8585937311312823,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "PAIR": {
            "R2": 0.746486377191744,
            "MAE": 0.4263010052082729,
            "correlation": 0.8836513533764179,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "COMBINED": {
            "R2": 0.7398754475795927,
            "MAE": 0.44951712134775423,
            "correlation": 0.8824930714430697,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          }
        }
      },
      {
        "seed": 2,
        "probes": {
          "GRAPH": {
            "R2": 0.6934668475621097,
            "MAE": 0.4047371592198531,
            "correlation": 0.8514944415776361,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "MULT": {
            "R2": 0.6953054665428964,
            "MAE": 0.46418761024028166,
            "correlation": 0.858551673193791,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "PAIR": {
            "R2": 0.7462769850120179,
            "MAE": 0.4268236438308983,
            "correlation": 0.8836309482200736,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          },
          "COMBINED": {
            "R2": 0.7397145736036069,
            "MAE": 0.44990033738127766,
            "correlation": 0.882495782957366,
            "fit": "train5 frozen schedules only, ordinary least squares with intercept",
            "target": "lambda_H"
          }
        }
      }
    ]
  }
}

09_SHUFFLE_VALIDITY_AUDIT.json

{
  "state": "COMPLETE",
  "datasets": {
    "cora": [
      {
        "seed": 0,
        "splits": {
          "train": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 34560,
              "zero_fraction": 0.2671585648148148,
              "mean": 210.4248263888889,
              "median": 90.0,
              "p75": 215.0,
              "p90": 540.1000000000022,
              "p95": 860.0,
              "max": 3990.0
            },
            "accepted_v": {
              "count": 34560,
              "zero_fraction": 0.2977430555555556,
              "mean": 184.65755208333334,
              "median": 80.0,
              "p75": 183.0,
              "p90": 415.0,
              "p95": 740.0,
              "max": 3990.0
            },
            "attempted_u": {
              "count": 34560,
              "zero_fraction": 0.2671585648148148,
              "mean": 760.1429398148148,
              "median": 269.0,
              "p75": 659.0,
              "p90": 1675.1000000000022,
              "p95": 3805.0,
              "max": 9203.0
            },
            "attempted_v": {
              "count": 34560,
              "zero_fraction": 0.2976273148148148,
              "mean": 641.0855902777778,
              "median": 236.0,
              "p75": 583.0,
              "p90": 1356.3000000000065,
              "p95": 2750.0,
              "max": 9684.0
            },
            "changed_incidence_fraction": {
              "count": 34560,
              "zero_fraction": 0.09155092592592592,
              "mean": 0.41728359695272715,
              "median": 0.4358974358974359,
              "p75": 0.5961538461538461,
              "p90": 0.734857612267251,
              "p95": 0.8014705882352942,
              "max": 0.8933500627352572
            },
            "lambda_changed_fraction": 0.07798032407407407,
            "structurally_unshufflable_fraction": 0.0826099537037037,
            "materially_rewired_fraction_among_eligible": 0.951616464280082,
            "material_threshold": 0.1,
            "control_status": "VALID"
          },
          "validation": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 5523,
              "zero_fraction": 0.26869455006337134,
              "mean": 161.54282093065362,
              "median": 90.0,
              "p75": 190.0,
              "p90": 410.0,
              "p95": 655.0,
              "max": 3990.0
            },
            "accepted_v": {
              "count": 5523,
              "zero_fraction": 0.2989317399963788,
              "mean": 136.5297845373891,
              "median": 80.0,
              "p75": 160.0,
              "p90": 320.0,
              "p95": 520.0,
              "max": 3990.0
            },
            "attempted_u": {
              "count": 5523,
              "zero_fraction": 0.26869455006337134,
              "mean": 764.024443237371,
              "median": 262.0,
              "p75": 642.0,
              "p90": 1739.0,
              "p95": 3400.0,
              "max": 9200.0
            },
            "attempted_v": {
              "count": 5523,
              "zero_fraction": 0.2989317399963788,
              "mean": 623.1281912004346,
              "median": 232.0,
              "p75": 550.0,
              "p90": 1324.0,
              "p95": 2323.599999999995,
              "max": 9000.0
            },
            "changed_incidence_fraction": {
              "count": 5523,
              "zero_fraction": 0.08817671555314141,
              "mean": 0.3726533508415309,
              "median": 0.3870967741935484,
              "p75": 0.5333333333333333,
              "p90": 0.6445515394912986,
              "p95": 0.7014367415260147,
              "max": 0.9090909090909091
            },
            "lambda_changed_fraction": 0.016114430563099764,
            "structurally_unshufflable_fraction": 0.08021003078037299,
            "materially_rewired_fraction_among_eligible": 0.9417322834645669,
            "material_threshold": 0.1,
            "control_status": "VALID"
          }
        }
      },
      {
        "seed": 1,
        "splits": {
          "train": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 34560,
              "zero_fraction": 0.2660300925925926,
              "mean": 210.30104166666666,
              "median": 90.0,
              "p75": 215.0,
              "p90": 530.0,
              "p95": 855.0,
              "max": 3990.0
            },
            "accepted_v": {
              "count": 34560,
              "zero_fraction": 0.2986979166666667,
              "mean": 186.60243055555554,
              "median": 80.0,
              "p75": 185.0,
              "p90": 415.0,
              "p95": 740.0,
              "max": 3990.0
            },
            "attempted_u": {
              "count": 34560,
              "zero_fraction": 0.2660300925925926,
              "mean": 752.431886574074,
              "median": 270.0,
              "p75": 660.0,
              "p90": 1654.0,
              "p95": 3644.1999999999825,
              "max": 9400.0
            },
            "attempted_v": {
              "count": 34560,
              "zero_fraction": 0.2986979166666667,
              "mean": 640.4139756944444,
              "median": 232.0,
              "p75": 577.0,
              "p90": 1346.0,
              "p95": 2750.0,
              "max": 9843.0
            },
            "changed_incidence_fraction": {
              "count": 34560,
              "zero_fraction": 0.0894675925925926,
              "mean": 0.4182677895129009,
              "median": 0.4358974358974359,
              "p75": 0.5970149253731343,
              "p90": 0.7348199427544435,
              "p95": 0.8029767939619239,
              "max": 0.9230769230769231
            },
            "lambda_changed_fraction": 0.07847222222222222,
            "structurally_unshufflable_fraction": 0.08058449074074074,
            "materially_rewired_fraction_among_eligible": 0.9511565696302124,
            "material_threshold": 0.1,
            "control_status": "VALID"
          },
          "validation": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 5523,
              "zero_fraction": 0.26869455006337134,
              "mean": 161.58337859858773,
              "median": 90.0,
              "p75": 190.0,
              "p90": 410.0,
              "p95": 665.3999999999978,
              "max": 3990.0
            },
            "accepted_v": {
              "count": 5523,
              "zero_fraction": 0.2989317399963788,
              "mean": 136.58193011044722,
              "median": 80.0,
              "p75": 160.0,
              "p90": 320.0,
              "p95": 520.0,
              "max": 3990.0
            },
            "attempted_u": {
              "count": 5523,
              "zero_fraction": 0.26869455006337134,
              "mean": 764.9130907115698,
              "median": 263.0,
              "p75": 644.0,
              "p90": 1742.8000000000002,
              "p95": 3400.0,
              "max": 9200.0
            },
            "attempted_v": {
              "count": 5523,
              "zero_fraction": 0.2989317399963788,
              "mean": 623.4781821473837,
              "median": 232.0,
              "p75": 550.0,
              "p90": 1339.8000000000002,
              "p95": 2276.499999999998,
              "max": 9000.0
            },
            "changed_incidence_fraction": {
              "count": 5523,
              "zero_fraction": 0.08890095962339309,
              "mean": 0.3720098380637944,
              "median": 0.3888888888888889,
              "p75": 0.5321840781296241,
              "p90": 0.6388034188034188,
              "p95": 0.6955606407322651,
              "max": 0.9090909090909091
            },
            "lambda_changed_fraction": 0.016476552598225603,
            "structurally_unshufflable_fraction": 0.08021003078037299,
            "materially_rewired_fraction_among_eligible": 0.9423228346456692,
            "material_threshold": 0.1,
            "control_status": "VALID"
          }
        }
      },
      {
        "seed": 2,
        "splits": {
          "train": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 34560,
              "zero_fraction": 0.2662037037037037,
              "mean": 211.01195023148148,
              "median": 90.0,
              "p75": 215.0,
              "p90": 530.0,
              "p95": 850.0,
              "max": 3990.0
            },
            "accepted_v": {
              "count": 34560,
              "zero_fraction": 0.2942708333333333,
              "mean": 187.1615451388889,
              "median": 80.0,
              "p75": 185.0,
              "p90": 420.0,
              "p95": 727.1499999999869,
              "max": 3990.0
            },
            "attempted_u": {
              "count": 34560,
              "zero_fraction": 0.2661747685185185,
              "mean": 758.4200520833333,
              "median": 270.0,
              "p75": 658.0,
              "p90": 1674.1000000000022,
              "p95": 3800.0,
              "max": 9400.0
            },
            "attempted_v": {
              "count": 34560,
              "zero_fraction": 0.2942708333333333,
              "mean": 634.5128761574074,
              "median": 236.0,
              "p75": 588.0,
              "p90": 1349.0,
              "p95": 2664.099999999904,
              "max": 9200.0
            },
            "changed_incidence_fraction": {
              "count": 34560,
              "zero_fraction": 0.09059606481481482,
              "mean": 0.4193996746756004,
              "median": 0.4375,
              "p75": 0.6,
              "p90": 0.7380952380952381,
              "p95": 0.8035714285714286,
              "max": 0.9166666666666666
            },
            "lambda_changed_fraction": 0.07575231481481481,
            "structurally_unshufflable_fraction": 0.0816261574074074,
            "materially_rewired_fraction_among_eligible": 0.9523614480607454,
            "material_threshold": 0.1,
            "control_status": "VALID"
          },
          "validation": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 5523,
              "zero_fraction": 0.26869455006337134,
              "mean": 161.58374072062284,
              "median": 90.0,
              "p75": 190.0,
              "p90": 410.0,
              "p95": 659.4999999999982,
              "max": 3990.0
            },
            "accepted_v": {
              "count": 5523,
              "zero_fraction": 0.2989317399963788,
              "mean": 136.51873981531776,
              "median": 80.0,
              "p75": 160.0,
              "p90": 320.0,
              "p95": 520.0,
              "max": 3990.0
            },
            "attempted_u": {
              "count": 5523,
              "zero_fraction": 0.26869455006337134,
              "mean": 765.0195545898968,
              "median": 262.0,
              "p75": 640.0,
              "p90": 1731.0,
              "p95": 3400.0,
              "max": 9200.0
            },
            "attempted_v": {
              "count": 5523,
              "zero_fraction": 0.2989317399963788,
              "mean": 622.877783813145,
              "median": 234.0,
              "p75": 553.0,
              "p90": 1310.8000000000002,
              "p95": 2286.9999999999964,
              "max": 9000.0
            },
            "changed_incidence_fraction": {
              "count": 5523,
              "zero_fraction": 0.08908202064095601,
              "mean": 0.3727207030705922,
              "median": 0.3888888888888889,
              "p75": 0.5333333333333333,
              "p90": 0.6417347226133484,
              "p95": 0.7,
              "max": 0.8914141414141414
            },
            "lambda_changed_fraction": 0.01539018649284809,
            "structurally_unshufflable_fraction": 0.08021003078037299,
            "materially_rewired_fraction_among_eligible": 0.9421259842519685,
            "material_threshold": 0.1,
            "control_status": "VALID"
          }
        }
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "splits": {
          "train": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 368640,
              "zero_fraction": 0.355517578125,
              "mean": 572.4922146267361,
              "median": 190.0,
              "p75": 670.0,
              "p90": 1630.0,
              "p95": 2465.0,
              "max": 14085.0
            },
            "accepted_v": {
              "count": 368640,
              "zero_fraction": 0.36394314236111114,
              "mean": 579.3207275390625,
              "median": 185.0,
              "p75": 645.0,
              "p90": 1655.0,
              "p95": 2605.0,
              "max": 14085.0
            },
            "attempted_u": {
              "count": 368640,
              "zero_fraction": 0.355517578125,
              "mean": 916.8142388237848,
              "median": 419.0,
              "p75": 1178.0,
              "p90": 2658.0,
              "p95": 3684.0499999999884,
              "max": 15105.0
            },
            "attempted_v": {
              "count": 368640,
              "zero_fraction": 0.36394314236111114,
              "mean": 918.9311306423612,
              "median": 409.0,
              "p75": 1141.0,
              "p90": 2711.0,
              "p95": 3803.0,
              "max": 15127.0
            },
            "changed_incidence_fraction": {
              "count": 368640,
              "zero_fraction": 0.14017469618055556,
              "mean": 0.5370958607868375,
              "median": 0.625,
              "p75": 0.7666666666666667,
              "p90": 0.8404255319148937,
              "p95": 0.8709036742800397,
              "max": 0.9713453132588635
            },
            "lambda_changed_fraction": 0.1559380425347222,
            "structurally_unshufflable_fraction": 0.13835177951388888,
            "materially_rewired_fraction_among_eligible": 0.988496338599286,
            "material_threshold": 0.1,
            "control_status": "VALID"
          },
          "validation": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 46536,
              "zero_fraction": 0.4991619391438886,
              "mean": 286.9406266116555,
              "median": 25.0,
              "p75": 300.0,
              "p90": 797.5,
              "p95": 1375.0,
              "max": 14085.0
            },
            "accepted_v": {
              "count": 46536,
              "zero_fraction": 0.5096484442152313,
              "mean": 282.1406867801272,
              "median": 0.0,
              "p75": 295.0,
              "p90": 770.0,
              "p95": 1330.0,
              "max": 14085.0
            },
            "attempted_u": {
              "count": 46536,
              "zero_fraction": 0.4991619391438886,
              "mean": 538.9349750730618,
              "median": 87.5,
              "p75": 671.0,
              "p90": 1535.5,
              "p95": 2448.25,
              "max": 15061.0
            },
            "attempted_v": {
              "count": 46536,
              "zero_fraction": 0.5096484442152313,
              "mean": 530.8271230875022,
              "median": 0.0,
              "p75": 647.0,
              "p90": 1500.0,
              "p95": 2471.5,
              "max": 15083.0
            },
            "changed_incidence_fraction": {
              "count": 46536,
              "zero_fraction": 0.2585740072202166,
              "mean": 0.38958180357124533,
              "median": 0.4222222222222222,
              "p75": 0.6439545454545454,
              "p90": 0.7692307692307693,
              "p95": 0.8175946981336939,
              "max": 0.970112517580872
            },
            "lambda_changed_fraction": 0.02561457796114836,
            "structurally_unshufflable_fraction": 0.2565755544094894,
            "materially_rewired_fraction_among_eligible": 0.97840790842872,
            "material_threshold": 0.1,
            "control_status": "VALID"
          }
        }
      },
      {
        "seed": 1,
        "splits": {
          "train": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 368640,
              "zero_fraction": 0.35426432291666665,
              "mean": 572.4514512803819,
              "median": 192.0,
              "p75": 670.0,
              "p90": 1620.0,
              "p95": 2460.0,
              "max": 14085.0
            },
            "accepted_v": {
              "count": 368640,
              "zero_fraction": 0.363525390625,
              "mean": 579.9189073350694,
              "median": 185.0,
              "p75": 645.0,
              "p90": 1660.0,
              "p95": 2610.0,
              "max": 14085.0
            },
            "attempted_u": {
              "count": 368640,
              "zero_fraction": 0.35426432291666665,
              "mean": 916.92744140625,
              "median": 420.0,
              "p75": 1178.0,
              "p90": 2650.0,
              "p95": 3681.0,
              "max": 15135.0
            },
            "attempted_v": {
              "count": 368640,
              "zero_fraction": 0.363525390625,
              "mean": 919.3816867404514,
              "median": 411.0,
              "p75": 1136.0,
              "p90": 2714.0,
              "p95": 3813.0,
              "max": 15072.0
            },
            "changed_incidence_fraction": {
              "count": 368640,
              "zero_fraction": 0.1386040581597222,
              "mean": 0.5380795918768306,
              "median": 0.6262626262626263,
              "p75": 0.7667731629392971,
              "p90": 0.84,
              "p95": 0.8714788732394366,
              "max": 0.9688274884874247
            },
            "lambda_changed_fraction": 0.1556369357638889,
            "structurally_unshufflable_fraction": 0.13687065972222223,
            "materially_rewired_fraction_among_eligible": 0.9883432227893294,
            "material_threshold": 0.1,
            "control_status": "VALID"
          },
          "validation": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 46536,
              "zero_fraction": 0.4991619391438886,
              "mean": 286.93127900979886,
              "median": 25.0,
              "p75": 300.0,
              "p90": 797.5,
              "p95": 1375.0,
              "max": 14085.0
            },
            "accepted_v": {
              "count": 46536,
              "zero_fraction": 0.5096699329551315,
              "mean": 282.13641052088707,
              "median": 0.0,
              "p75": 295.0,
              "p90": 770.0,
              "p95": 1330.0,
              "max": 14085.0
            },
            "attempted_u": {
              "count": 46536,
              "zero_fraction": 0.4991619391438886,
              "mean": 539.1196493037648,
              "median": 87.5,
              "p75": 668.0,
              "p90": 1542.5,
              "p95": 2447.0,
              "max": 15142.0
            },
            "attempted_v": {
              "count": 46536,
              "zero_fraction": 0.5096484442152313,
              "mean": 530.9818205260443,
              "median": 0.0,
              "p75": 646.0,
              "p90": 1504.0,
              "p95": 2477.0,
              "max": 15179.0
            },
            "changed_incidence_fraction": {
              "count": 46536,
              "zero_fraction": 0.2588533608389204,
              "mean": 0.38976756709430704,
              "median": 0.4230769230769231,
              "p75": 0.6451612903225806,
              "p90": 0.7682665131372344,
              "p95": 0.8181818181818182,
              "max": 0.9668488160291439
            },
            "lambda_changed_fraction": 0.025700532920749527,
            "structurally_unshufflable_fraction": 0.2565755544094894,
            "materially_rewired_fraction_among_eligible": 0.9789860099433461,
            "material_threshold": 0.1,
            "control_status": "VALID"
          }
        }
      },
      {
        "seed": 2,
        "splits": {
          "train": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 368640,
              "zero_fraction": 0.3552056206597222,
              "mean": 572.1295111762153,
              "median": 190.0,
              "p75": 670.0,
              "p90": 1625.0,
              "p95": 2475.0,
              "max": 14070.0
            },
            "accepted_v": {
              "count": 368640,
              "zero_fraction": 0.36382649739583334,
              "mean": 580.2427517361111,
              "median": 185.0,
              "p75": 645.0,
              "p90": 1655.0,
              "p95": 2610.0,
              "max": 14085.0
            },
            "attempted_u": {
              "count": 368640,
              "zero_fraction": 0.3552056206597222,
              "mean": 916.0798638237848,
              "median": 418.0,
              "p75": 1179.0,
              "p90": 2650.0,
              "p95": 3684.0,
              "max": 15054.0
            },
            "attempted_v": {
              "count": 368640,
              "zero_fraction": 0.36382649739583334,
              "mean": 921.0972466362847,
              "median": 410.0,
              "p75": 1141.0,
              "p90": 2716.0,
              "p95": 3813.0,
              "max": 15108.0
            },
            "changed_incidence_fraction": {
              "count": 368640,
              "zero_fraction": 0.13975965711805555,
              "mean": 0.536914483735305,
              "median": 0.625,
              "p75": 0.76657824933687,
              "p90": 0.8402298850574713,
              "p95": 0.8713692946058091,
              "max": 0.9675072744907857
            },
            "lambda_changed_fraction": 0.15530598958333333,
            "structurally_unshufflable_fraction": 0.1378716362847222,
            "materially_rewired_fraction_among_eligible": 0.9883863253779714,
            "material_threshold": 0.1,
            "control_status": "VALID"
          },
          "validation": {
            "row_sums_exact": true,
            "column_sums_exact": true,
            "S_M_exact": true,
            "accepted_u": {
              "count": 46536,
              "zero_fraction": 0.4991619391438886,
              "mean": 286.93598504383704,
              "median": 25.0,
              "p75": 300.0,
              "p90": 797.5,
              "p95": 1375.0,
              "max": 14085.0
            },
            "accepted_v": {
              "count": 46536,
              "zero_fraction": 0.5096484442152313,
              "mean": 282.1397627643115,
              "median": 0.0,
              "p75": 295.0,
              "p90": 770.0,
              "p95": 1330.0,
              "max": 14085.0
            },
            "attempted_u": {
              "count": 46536,
              "zero_fraction": 0.4991619391438886,
              "mean": 539.0921007392127,
              "median": 87.0,
              "p75": 668.0,
              "p90": 1540.0,
              "p95": 2447.0,
              "max": 15073.0
            },
            "attempted_v": {
              "count": 46536,
              "zero_fraction": 0.5096484442152313,
              "mean": 531.0838275743511,
              "median": 0.0,
              "p75": 649.0,
              "p90": 1500.0,
              "p95": 2473.25,
              "max": 15106.0
            },
            "changed_incidence_fraction": {
              "count": 46536,
              "zero_fraction": 0.2586599621798178,
              "mean": 0.39007517811146264,
              "median": 0.42424242424242425,
              "p75": 0.6455193891902753,
              "p90": 0.7685185185185185,
              "p95": 0.8171582181259601,
              "max": 0.9644866385372715
            },
            "lambda_changed_fraction": 0.026065841499054495,
            "structurally_unshufflable_fraction": 0.2565755544094894,
            "materially_rewired_fraction_among_eligible": 0.9790149150190773,
            "material_threshold": 0.1,
            "control_status": "VALID"
          }
        }
      }
    ]
  },
  "definition": "eligible iff some side has an exact binary2-switch; material iff >=10% of original incidence incidences replaced; require majority eligible material in every dataset/split/seed"
}

10_DETERMINISM_PRECHECK.json

{
  "state": "PASS",
  "pairs": [
    {
      "arm": "SHARED",
      "pass": true,
      "checks": {
        "feature_cache_hashes": true,
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      }
    },
    {
      "arm": "PAIR",
      "pass": true,
      "checks": {
        "feature_cache_hashes": true,
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      }
    },
    {
      "arm": "HDP",
      "pass": true,
      "checks": {
        "feature_cache_hashes": true,
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      }
    },
    {
      "arm": "SHUFFLE",
      "pass": true,
      "checks": {
        "feature_cache_hashes": true,
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      }
    }
  ],
  "feature_preprocessing_independently_repeated": true
}

13_BOTTLENECK_DIAGNOSTICS.json

{
  "state": "COMPLETE",
  "datasets": {
    "cora": [
      {
        "seed": 0,
        "splits": {
          "train": {
            "deficiency": {
              "count": 34560,
              "zero_fraction": 0.27025462962962965,
              "mean": 1.9222511574074075,
              "median": 2.0,
              "p75": 3.0,
              "p90": 4.0,
              "p95": 5.0,
              "max": 21.0
            },
            "zero_deficiency_fraction": 0.27025462962962965
          },
          "validation": {
            "deficiency": {
              "count": 5523,
              "zero_fraction": 0.09197899692196271,
              "mean": 2.6295491580662684,
              "median": 2.0,
              "p75": 3.0,
              "p90": 4.0,
              "p95": 5.0,
              "max": 28.0
            },
            "zero_deficiency_fraction": 0.09197899692196271
          }
        }
      },
      {
        "seed": 1,
        "splits": {
          "train": {
            "deficiency": {
              "count": 34560,
              "zero_fraction": 0.2720486111111111,
              "mean": 1.914988425925926,
              "median": 2.0,
              "p75": 3.0,
              "p90": 4.0,
              "p95": 5.0,
              "max": 21.0
            },
            "zero_deficiency_fraction": 0.2720486111111111
          },
          "validation": {
            "deficiency": {
              "count": 5523,
              "zero_fraction": 0.09197899692196271,
              "mean": 2.6295491580662684,
              "median": 2.0,
              "p75": 3.0,
              "p90": 4.0,
              "p95": 5.0,
              "max": 28.0
            },
            "zero_deficiency_fraction": 0.09197899692196271
          }
        }
      },
      {
        "seed": 2,
        "splits": {
          "train": {
            "deficiency": {
              "count": 34560,
              "zero_fraction": 0.2721064814814815,
              "mean": 1.9219328703703704,
              "median": 2.0,
              "p75": 3.0,
              "p90": 4.0,
              "p95": 5.0,
              "max": 19.0
            },
            "zero_deficiency_fraction": 0.2721064814814815
          },
          "validation": {
            "deficiency": {
              "count": 5523,
              "zero_fraction": 0.09197899692196271,
              "mean": 2.6295491580662684,
              "median": 2.0,
              "p75": 3.0,
              "p90": 4.0,
              "p95": 5.0,
              "max": 28.0
            },
            "zero_deficiency_fraction": 0.09197899692196271
          }
        }
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "splits": {
          "train": {
            "deficiency": {
              "count": 368640,
              "zero_fraction": 0.31370985243055555,
              "mean": 2.021259223090278,
              "median": 2.0,
              "p75": 2.0,
              "p90": 4.0,
              "p95": 6.0,
              "max": 80.0
            },
            "zero_deficiency_fraction": 0.31370985243055555
          },
          "validation": {
            "deficiency": {
              "count": 46536,
              "zero_fraction": 0.16391610795942926,
              "mean": 2.175133230187382,
              "median": 2.0,
              "p75": 2.0,
              "p90": 3.0,
              "p95": 5.0,
              "max": 46.0
            },
            "zero_deficiency_fraction": 0.16391610795942926
          }
        }
      },
      {
        "seed": 1,
        "splits": {
          "train": {
            "deficiency": {
              "count": 368640,
              "zero_fraction": 0.31333821614583335,
              "mean": 2.0209282769097223,
              "median": 2.0,
              "p75": 2.0,
              "p90": 4.0,
              "p95": 6.0,
              "max": 80.0
            },
            "zero_deficiency_fraction": 0.31333821614583335
          },
          "validation": {
            "deficiency": {
              "count": 46536,
              "zero_fraction": 0.16391610795942926,
              "mean": 2.175133230187382,
              "median": 2.0,
              "p75": 2.0,
              "p90": 3.0,
              "p95": 5.0,
              "max": 46.0
            },
            "zero_deficiency_fraction": 0.16391610795942926
          }
        }
      },
      {
        "seed": 2,
        "splits": {
          "train": {
            "deficiency": {
              "count": 368640,
              "zero_fraction": 0.31380479600694444,
              "mean": 2.0178629557291665,
              "median": 2.0,
              "p75": 2.0,
              "p90": 4.0,
              "p95": 6.0,
              "max": 80.0
            },
            "zero_deficiency_fraction": 0.31380479600694444
          },
          "validation": {
            "deficiency": {
              "count": 46536,
              "zero_fraction": 0.16391610795942926,
              "mean": 2.175133230187382,
              "median": 2.0,
              "p75": 2.0,
              "p90": 3.0,
              "p95": 5.0,
              "max": 46.0
            },
            "zero_deficiency_fraction": 0.16391610795942926
          }
        }
      }
    ]
  },
  "validation_error_strata": "pending trained models",
  "validation_strata_descriptive_only": {
    "cora": [
      {
        "seed": 0,
        "strata": {
          "lambda0": {
            "candidates": 4865,
            "positive_rate": 0.015827338129496403,
            "model_errors": {
              "SHARED": {
                "CE": 0.33672332763671875,
                "classification_error_at_zero": 0.09044193216855087
              },
              "HDP": {
                "CE": 0.3284265100955963,
                "classification_error_at_zero": 0.08776978417266187
              }
            }
          },
          "lambda1": {
            "candidates": 387,
            "positive_rate": 0.18087855297157623,
            "model_errors": {
              "SHARED": {
                "CE": 0.6089652180671692,
                "classification_error_at_zero": 0.27648578811369506
              },
              "HDP": {
                "CE": 0.6049691438674927,
                "classification_error_at_zero": 0.2739018087855297
              }
            }
          },
          "lambda2plus": {
            "candidates": 271,
            "positive_rate": 0.4280442804428044,
            "model_errors": {
              "SHARED": {
                "CE": 1.2917468547821045,
                "classification_error_at_zero": 0.5424354243542435
              },
              "HDP": {
                "CE": 1.2868000268936157,
                "classification_error_at_zero": 0.5424354243542435
              }
            }
          },
          "deficiency0": {
            "candidates": 508,
            "positive_rate": 0.23818897637795275,
            "model_errors": {
              "SHARED": {
                "CE": 0.4726678431034088,
                "classification_error_at_zero": 0.14566929133858267
              },
              "HDP": {
                "CE": 0.46730849146842957,
                "classification_error_at_zero": 0.14566929133858267
              }
            }
          },
          "deficiency_positive": {
            "candidates": 5015,
            "positive_rate": 0.02831505483549352,
            "model_errors": {
              "SHARED": {
                "CE": 0.3955686092376709,
                "classification_error_at_zero": 0.12362911266201396
              },
              "HDP": {
                "CE": 0.3874872028827667,
                "classification_error_at_zero": 0.12083748753738784
              }
            }
          }
        }
      },
      {
        "seed": 1,
        "strata": {
          "lambda0": {
            "candidates": 4865,
            "positive_rate": 0.015827338129496403,
            "model_errors": {
              "SHARED": {
                "CE": 0.19399240612983704,
                "classification_error_at_zero": 0.09640287769784173
              },
              "HDP": {
                "CE": 0.1914442628622055,
                "classification_error_at_zero": 0.09537512846865365
              }
            }
          },
          "lambda1": {
            "candidates": 387,
            "positive_rate": 0.18087855297157623,
            "model_errors": {
              "SHARED": {
                "CE": 0.620448887348175,
                "classification_error_at_zero": 0.3023255813953488
              },
              "HDP": {
                "CE": 0.6268457174301147,
                "classification_error_at_zero": 0.3049095607235142
              }
            }
          },
          "lambda2plus": {
            "candidates": 271,
            "positive_rate": 0.4280442804428044,
            "model_errors": {
              "SHARED": {
                "CE": 1.0097477436065674,
                "classification_error_at_zero": 0.3874538745387454
              },
              "HDP": {
                "CE": 1.0367326736450195,
                "classification_error_at_zero": 0.3874538745387454
              }
            }
          },
          "deficiency0": {
            "candidates": 508,
            "positive_rate": 0.23818897637795275,
            "model_errors": {
              "SHARED": {
                "CE": 0.3583175539970398,
                "classification_error_at_zero": 0.16338582677165353
              },
              "HDP": {
                "CE": 0.36106279492378235,
                "classification_error_at_zero": 0.16338582677165353
              }
            }
          },
          "deficiency_positive": {
            "candidates": 5015,
            "positive_rate": 0.02831505483549352,
            "model_errors": {
              "SHARED": {
                "CE": 0.2543376088142395,
                "classification_error_at_zero": 0.12123629112662014
              },
              "HDP": {
                "CE": 0.25353944301605225,
                "classification_error_at_zero": 0.12043868394815553
              }
            }
          }
        }
      },
      {
        "seed": 2,
        "strata": {
          "lambda0": {
            "candidates": 4865,
            "positive_rate": 0.015827338129496403,
            "model_errors": {
              "SHARED": {
                "CE": 0.28226324915885925,
                "classification_error_at_zero": 0.10606372045220966
              },
              "HDP": {
                "CE": 0.27725622057914734,
                "classification_error_at_zero": 0.1040082219938335
              }
            }
          },
          "lambda1": {
            "candidates": 387,
            "positive_rate": 0.18087855297157623,
            "model_errors": {
              "SHARED": {
                "CE": 0.6390368342399597,
                "classification_error_at_zero": 0.2997416020671835
              },
              "HDP": {
                "CE": 0.6350588798522949,
                "classification_error_at_zero": 0.2997416020671835
              }
            }
          },
          "lambda2plus": {
            "candidates": 271,
            "positive_rate": 0.4280442804428044,
            "model_errors": {
              "SHARED": {
                "CE": 1.2154018878936768,
                "classification_error_at_zero": 0.44649446494464945
              },
              "HDP": {
                "CE": 1.2202184200286865,
                "classification_error_at_zero": 0.45387453874538747
              }
            }
          },
          "deficiency0": {
            "candidates": 508,
            "positive_rate": 0.23818897637795275,
            "model_errors": {
              "SHARED": {
                "CE": 0.5252458453178406,
                "classification_error_at_zero": 0.2106299212598425
              },
              "HDP": {
                "CE": 0.5229268670082092,
                "classification_error_at_zero": 0.20866141732283464
              }
            }
          },
          "deficiency_positive": {
            "candidates": 5015,
            "positive_rate": 0.02831505483549352,
            "model_errors": {
              "SHARED": {
                "CE": 0.33560657501220703,
                "classification_error_at_zero": 0.1288135593220339
              },
              "HDP": {
                "CE": 0.33093753457069397,
                "classification_error_at_zero": 0.12741774675972084
              }
            }
          }
        }
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "strata": {
          "lambda0": {
            "candidates": 41871,
            "positive_rate": 0.01700460939552435,
            "model_errors": {
              "SHARED": {
                "CE": 0.08330617100000381,
                "classification_error_at_zero": 0.03377039000740369
              },
              "HDP": {
                "CE": 0.08664853870868683,
                "classification_error_at_zero": 0.03568102027656373
              }
            }
          },
          "lambda1": {
            "candidates": 2409,
            "positive_rate": 0.0767953507679535,
            "model_errors": {
              "SHARED": {
                "CE": 0.3026675283908844,
                "classification_error_at_zero": 0.12826899128268993
              },
              "HDP": {
                "CE": 0.3275890052318573,
                "classification_error_at_zero": 0.14072229140722292
              }
            }
          },
          "lambda2plus": {
            "candidates": 2256,
            "positive_rate": 0.5846631205673759,
            "model_errors": {
              "SHARED": {
                "CE": 0.6036955714225769,
                "classification_error_at_zero": 0.22296099290780141
              },
              "HDP": {
                "CE": 0.6367599368095398,
                "classification_error_at_zero": 0.22916666666666666
              }
            }
          },
          "deficiency0": {
            "candidates": 7628,
            "positive_rate": 0.14171473518615627,
            "model_errors": {
              "SHARED": {
                "CE": 0.2102828472852707,
                "classification_error_at_zero": 0.07616675406397483
              },
              "HDP": {
                "CE": 0.2115512490272522,
                "classification_error_at_zero": 0.07577346617724175
              }
            }
          },
          "deficiency_positive": {
            "candidates": 38908,
            "positive_rate": 0.02917137863678421,
            "model_errors": {
              "SHARED": {
                "CE": 0.10216764360666275,
                "classification_error_at_zero": 0.04227922278194716
              },
              "HDP": {
                "CE": 0.10897605866193771,
                "classification_error_at_zero": 0.0455433329906446
              }
            }
          }
        }
      },
      {
        "seed": 1,
        "strata": {
          "lambda0": {
            "candidates": 41871,
            "positive_rate": 0.01700460939552435,
            "model_errors": {
              "SHARED": {
                "CE": 0.0833573117852211,
                "classification_error_at_zero": 0.03455852499343221
              },
              "HDP": {
                "CE": 0.07560496032238007,
                "classification_error_at_zero": 0.03169257958969215
              }
            }
          },
          "lambda1": {
            "candidates": 2409,
            "positive_rate": 0.0767953507679535,
            "model_errors": {
              "SHARED": {
                "CE": 0.32067057490348816,
                "classification_error_at_zero": 0.13034454130344542
              },
              "HDP": {
                "CE": 0.3124820291996002,
                "classification_error_at_zero": 0.1324200913242009
              }
            }
          },
          "lambda2plus": {
            "candidates": 2256,
            "positive_rate": 0.5846631205673759,
            "model_errors": {
              "SHARED": {
                "CE": 0.6029446721076965,
                "classification_error_at_zero": 0.21409574468085107
              },
              "HDP": {
                "CE": 0.6453021168708801,
                "classification_error_at_zero": 0.22739361702127658
              }
            }
          },
          "deficiency0": {
            "candidates": 7628,
            "positive_rate": 0.14171473518615627,
            "model_errors": {
              "SHARED": {
                "CE": 0.2056029886007309,
                "classification_error_at_zero": 0.07564237021499738
              },
              "HDP": {
                "CE": 0.20864693820476532,
                "classification_error_at_zero": 0.076953329837441
              }
            }
          },
          "deficiency_positive": {
            "candidates": 38908,
            "positive_rate": 0.02917137863678421,
            "model_errors": {
              "SHARED": {
                "CE": 0.10421130061149597,
                "classification_error_at_zero": 0.04284465919605222
              },
              "HDP": {
                "CE": 0.09722080081701279,
                "classification_error_at_zero": 0.040403001953325794
              }
            }
          }
        }
      },
      {
        "seed": 2,
        "strata": {
          "lambda0": {
            "candidates": 41871,
            "positive_rate": 0.01700460939552435,
            "model_errors": {
              "SHARED": {
                "CE": 0.09906116127967834,
                "classification_error_at_zero": 0.04091137063838934
              },
              "HDP": {
                "CE": 0.08857610076665878,
                "classification_error_at_zero": 0.037233407370256266
              }
            }
          },
          "lambda1": {
            "candidates": 2409,
            "positive_rate": 0.0767953507679535,
            "model_errors": {
              "SHARED": {
                "CE": 0.3696886897087097,
                "classification_error_at_zero": 0.16064757160647572
              },
              "HDP": {
                "CE": 0.3633580207824707,
                "classification_error_at_zero": 0.16230801162308012
              }
            }
          },
          "lambda2plus": {
            "candidates": 2256,
            "positive_rate": 0.5846631205673759,
            "model_errors": {
              "SHARED": {
                "CE": 0.668345034122467,
                "classification_error_at_zero": 0.23803191489361702
              },
              "HDP": {
                "CE": 0.7036635875701904,
                "classification_error_at_zero": 0.25132978723404253
              }
            }
          },
          "deficiency0": {
            "candidates": 7628,
            "positive_rate": 0.14171473518615627,
            "model_errors": {
              "SHARED": {
                "CE": 0.22678883373737335,
                "classification_error_at_zero": 0.08311484006292606
              },
              "HDP": {
                "CE": 0.2268589437007904,
                "classification_error_at_zero": 0.0840325117986366
              }
            }
          },
          "deficiency_positive": {
            "candidates": 38908,
            "positive_rate": 0.02917137863678421,
            "model_errors": {
              "SHARED": {
                "CE": 0.12378459423780441,
                "classification_error_at_zero": 0.051480415338747816
              },
              "HDP": {
                "CE": 0.11414322257041931,
                "classification_error_at_zero": 0.048216305130050374
              }
            }
          }
        }
      }
    ]
  }
}

14_TRUE_VS_SHUFFLED_DIAGNOSTICS.json

{
  "state": "COMPLETE",
  "datasets": {
    "cora": [
      {
        "seed": 0,
        "splits": {
          "train": {
            "delta_true_minus_shuffle": {
              "count": 34560,
              "zero_fraction": 0.9220196759259259,
              "mean": -0.03423032407407407,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 2.0
            },
            "equal_fraction": 0.9220196759259259,
            "true_greater_fraction": 0.026707175925925926,
            "true_less_fraction": 0.05127314814814815,
            "changed_incidence_fraction": {
              "count": 34560,
              "zero_fraction": 0.09155092592592592,
              "mean": 0.41728359695272715,
              "median": 0.4358974358974359,
              "p75": 0.5961538461538461,
              "p90": 0.734857612267251,
              "p95": 0.8014705882352942,
              "max": 0.8933500627352572
            }
          },
          "validation": {
            "delta_true_minus_shuffle": {
              "count": 5523,
              "zero_fraction": 0.9838855694369002,
              "mean": -0.0076045627376425855,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 1.0
            },
            "equal_fraction": 0.9838855694369002,
            "true_greater_fraction": 0.005069708491761723,
            "true_less_fraction": 0.011044722071338041,
            "changed_incidence_fraction": {
              "count": 5523,
              "zero_fraction": 0.08817671555314141,
              "mean": 0.3726533508415309,
              "median": 0.3870967741935484,
              "p75": 0.5333333333333333,
              "p90": 0.6445515394912986,
              "p95": 0.7014367415260147,
              "max": 0.9090909090909091
            }
          }
        }
      },
      {
        "seed": 1,
        "splits": {
          "train": {
            "delta_true_minus_shuffle": {
              "count": 34560,
              "zero_fraction": 0.9215277777777777,
              "mean": -0.03162615740740741,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 3.0
            },
            "equal_fraction": 0.9215277777777777,
            "true_greater_fraction": 0.02795138888888889,
            "true_less_fraction": 0.050520833333333334,
            "changed_incidence_fraction": {
              "count": 34560,
              "zero_fraction": 0.0894675925925926,
              "mean": 0.4182677895129009,
              "median": 0.4358974358974359,
              "p75": 0.5970149253731343,
              "p90": 0.7348199427544435,
              "p95": 0.8029767939619239,
              "max": 0.9230769230769231
            }
          },
          "validation": {
            "delta_true_minus_shuffle": {
              "count": 5523,
              "zero_fraction": 0.9835234474017744,
              "mean": -0.008871989860583017,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 2.0
            },
            "equal_fraction": 0.9835234474017744,
            "true_greater_fraction": 0.004526525439072967,
            "true_less_fraction": 0.011950027159152634,
            "changed_incidence_fraction": {
              "count": 5523,
              "zero_fraction": 0.08890095962339309,
              "mean": 0.3720098380637944,
              "median": 0.3888888888888889,
              "p75": 0.5321840781296241,
              "p90": 0.6388034188034188,
              "p95": 0.6955606407322651,
              "max": 0.9090909090909091
            }
          }
        }
      },
      {
        "seed": 2,
        "splits": {
          "train": {
            "delta_true_minus_shuffle": {
              "count": 34560,
              "zero_fraction": 0.9242476851851852,
              "mean": -0.030381944444444444,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 2.0
            },
            "equal_fraction": 0.9242476851851852,
            "true_greater_fraction": 0.026938657407407408,
            "true_less_fraction": 0.04881365740740741,
            "changed_incidence_fraction": {
              "count": 34560,
              "zero_fraction": 0.09059606481481482,
              "mean": 0.4193996746756004,
              "median": 0.4375,
              "p75": 0.6,
              "p90": 0.7380952380952381,
              "p95": 0.8035714285714286,
              "max": 0.9166666666666666
            }
          },
          "validation": {
            "delta_true_minus_shuffle": {
              "count": 5523,
              "zero_fraction": 0.9846098135071519,
              "mean": -0.009234111895708854,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 1.0
            },
            "equal_fraction": 0.9846098135071519,
            "true_greater_fraction": 0.003983342386384212,
            "true_less_fraction": 0.011406844106463879,
            "changed_incidence_fraction": {
              "count": 5523,
              "zero_fraction": 0.08908202064095601,
              "mean": 0.3727207030705922,
              "median": 0.3888888888888889,
              "p75": 0.5333333333333333,
              "p90": 0.6417347226133484,
              "p95": 0.7,
              "max": 0.8914141414141414
            }
          }
        }
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "splits": {
          "train": {
            "delta_true_minus_shuffle": {
              "count": 368640,
              "zero_fraction": 0.8440619574652778,
              "mean": -0.24019911024305557,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 5.0
            },
            "equal_fraction": 0.8440619574652778,
            "true_greater_fraction": 0.029630533854166665,
            "true_less_fraction": 0.12630750868055557,
            "changed_incidence_fraction": {
              "count": 368640,
              "zero_fraction": 0.14017469618055556,
              "mean": 0.5370958607868375,
              "median": 0.625,
              "p75": 0.7666666666666667,
              "p90": 0.8404255319148937,
              "p95": 0.8709036742800397,
              "max": 0.9713453132588635
            }
          },
          "validation": {
            "delta_true_minus_shuffle": {
              "count": 46536,
              "zero_fraction": 0.9743854220388516,
              "mean": -0.03403816400206292,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 4.0
            },
            "equal_fraction": 0.9743854220388516,
            "true_greater_fraction": 0.0052647412755716,
            "true_less_fraction": 0.020349836685576758,
            "changed_incidence_fraction": {
              "count": 46536,
              "zero_fraction": 0.2585740072202166,
              "mean": 0.38958180357124533,
              "median": 0.4222222222222222,
              "p75": 0.6439545454545454,
              "p90": 0.7692307692307693,
              "p95": 0.8175946981336939,
              "max": 0.970112517580872
            }
          }
        }
      },
      {
        "seed": 1,
        "splits": {
          "train": {
            "delta_true_minus_shuffle": {
              "count": 368640,
              "zero_fraction": 0.8443630642361111,
              "mean": -0.24012586805555555,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 4.0
            },
            "equal_fraction": 0.8443630642361111,
            "true_greater_fraction": 0.0297119140625,
            "true_less_fraction": 0.1259250217013889,
            "changed_incidence_fraction": {
              "count": 368640,
              "zero_fraction": 0.1386040581597222,
              "mean": 0.5380795918768306,
              "median": 0.6262626262626263,
              "p75": 0.7667731629392971,
              "p90": 0.84,
              "p95": 0.8714788732394366,
              "max": 0.9688274884874247
            }
          },
          "validation": {
            "delta_true_minus_shuffle": {
              "count": 46536,
              "zero_fraction": 0.9742994670792505,
              "mean": -0.03431751762076672,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 2.0
            },
            "equal_fraction": 0.9742994670792505,
            "true_greater_fraction": 0.005006876396768094,
            "true_less_fraction": 0.020693656523981432,
            "changed_incidence_fraction": {
              "count": 46536,
              "zero_fraction": 0.2588533608389204,
              "mean": 0.38976756709430704,
              "median": 0.4230769230769231,
              "p75": 0.6451612903225806,
              "p90": 0.7682665131372344,
              "p95": 0.8181818181818182,
              "max": 0.9668488160291439
            }
          }
        }
      },
      {
        "seed": 2,
        "splits": {
          "train": {
            "delta_true_minus_shuffle": {
              "count": 368640,
              "zero_fraction": 0.8446940104166667,
              "mean": -0.23904351128472223,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 4.0
            },
            "equal_fraction": 0.8446940104166667,
            "true_greater_fraction": 0.029646809895833334,
            "true_less_fraction": 0.1256591796875,
            "changed_incidence_fraction": {
              "count": 368640,
              "zero_fraction": 0.13975965711805555,
              "mean": 0.536914483735305,
              "median": 0.625,
              "p75": 0.76657824933687,
              "p90": 0.8402298850574713,
              "p95": 0.8713692946058091,
              "max": 0.9675072744907857
            }
          },
          "validation": {
            "delta_true_minus_shuffle": {
              "count": 46536,
              "zero_fraction": 0.9739341585009456,
              "mean": -0.03388774282276087,
              "median": 0.0,
              "p75": 0.0,
              "p90": 0.0,
              "p95": 0.0,
              "max": 4.0
            },
            "equal_fraction": 0.9739341585009456,
            "true_greater_fraction": 0.0049853876568678014,
            "true_less_fraction": 0.021080453842186694,
            "changed_incidence_fraction": {
              "count": 46536,
              "zero_fraction": 0.2586599621798178,
              "mean": 0.39007517811146264,
              "median": 0.42424242424242425,
              "p75": 0.6455193891902753,
              "p90": 0.7685185185185185,
              "p95": 0.8171582181259601,
              "max": 0.9644866385372715
            }
          }
        }
      }
    ]
  }
}

16_COMPUTE_AUDIT.json

{
  "cora": {
    "RAW": [
      {
        "training_wall_seconds": 10.01463543670252,
        "peak_GPU_allocated_bytes": 91779072,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 10.341051487717777,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6542768,
          "splits": {
            "train": {
              "unique_candidates": 21730,
              "scheduled_candidates": 34560,
              "seconds": 10.14737327490002,
              "matching_calls": 43460,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10562714608386159,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "68c2f82a1c75a9a10a2c11995b331413dadc268a879ad0ad78ae5fe555d71589",
            "train_ZERO.npy": "ac317b603abea1b5f808a80797ef5885c46e0bd4cdf81bd19144162135375a66",
            "train_GRAPH.npy": "f11c8e34140f92ba4befc11f175c8bb1015f65a7892023b7f9b1f1b1c241d919",
            "train_SHUFFLE.npy": "77fe341791f77490ededc44a9c7adb0c324bcd92882bcc0a572c3e8f4201c283",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "8486c1b196eeffef77225deae14270e3ac00ab6ff6e56d62665f6eedad7d3576",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "f79d0c2cfd382843681d02ac29830643f73c66e7194ae367f8ea9a377f643c6a",
            "train_PAIR.npy": "ba89f27ab9f9f8d2cb697d3e4c509477fc1a0dd1b49170653aec5f4ab42293ea",
            "train_MULT.npy": "f8da848052b27a5ef1894200bb707bc2dfc2a10196e7b18f7796a51aec07a64c",
            "train_stats.npy": "c45521065296466f01b2ca974fe6ddfbac3a819219fb7540569ea9bd9a3c6e20",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "b16f383c00ca5353ead04e823fe820577a52839c49c6119a745b7c2292770cc0",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 13.070585495326668,
        "peak_GPU_allocated_bytes": 93385728,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 8.851434712763876,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6541808,
          "splits": {
            "train": {
              "unique_candidates": 21726,
              "scheduled_candidates": 34560,
              "seconds": 8.712004415690899,
              "matching_calls": 43452,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.06109868409112096,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "edabca4bad94c8936ae07bc58542f8d40a309fac7103f4b4432a5b302a00b959",
            "train_ZERO.npy": "4f2a1ff055792d91c88d73dd58cf92b81568c5e6d1c9faddff74ee0cee60fc02",
            "train_GRAPH.npy": "fe80a9c0151eb27d782e2242d8485cd162e94fc16075b050646eae89f2f4461c",
            "train_SHUFFLE.npy": "58cd926a865f84e939f65bafd40b889bc68332c2a0db19ee12be47e580c7238b",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "4424f43637cb44f006f949f472a9ec69236b471caac6ebc5bd0a68a9f624e801",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "4fb830b121cbc262a8072d4913bfc94fe6e5599c11fbf2f9439e93df1ad6d569",
            "train_PAIR.npy": "425e201cb997b2f08238d2a70a52fd21e58f26f3e87ecc0328c6eaa7ced0384c",
            "train_MULT.npy": "de5773b3c0251839548d97d46489bc5aa34a596391770d875abf4ea9ca602fd2",
            "train_stats.npy": "0893b6ac01bc4306af3691e39e3e418ce462784d9576d52bfbeef709a689b213",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "5f0379311f194a137b637e361af44b8dc1549e6a057a16a9606f9bc0250d1298",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 14.469669939018786,
        "peak_GPU_allocated_bytes": 93426688,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 10.328638210427016,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6539888,
          "splits": {
            "train": {
              "unique_candidates": 21718,
              "scheduled_candidates": 34560,
              "seconds": 10.139683351852,
              "matching_calls": 43436,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10111092682927847,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "9778dc55959c811fa9f5597d8ad17522d32ce0113bbac750ab1bd007928437a5",
            "train_ZERO.npy": "286abfef1c2c063f1d32871cc188a87f85efc5fb5249b9db43f0ca6036cce203",
            "train_GRAPH.npy": "46d75acea9ead8a872c5df2ef526cfad87c09dc3ab9251143c92ba380eff7757",
            "train_SHUFFLE.npy": "817d3fdd736962b1ce838d72a7660b5dfc7188b3674f64414a507395fc8d5a37",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "dfa436f3d4be592c524d785f7440d64ce7ab669de1f9c5eb7ca08788423a72a6",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "9b3d804773e8e7b23f7839918ff9991b1f98cf3dcfc1ca4957323704eb3706c5",
            "train_PAIR.npy": "dc66534f3753ba3a1f1af210edb8b5f5de2251d9a94eca1daa476db4bd9f0b74",
            "train_MULT.npy": "f45c2cdcfccb40e0fb5aa2410ead89e784275f943a858d88a27cef10b479588a",
            "train_stats.npy": "2274764e7f60366fd1fd645b0a272a14e7f17caf1e1250d99f2fa63c6c38e4a6",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "746bc1836d2d72e4249dab4f9f27e2d400fcd62b3d6ced4f217216139d54399a",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      }
    ],
    "SHARED": [
      {
        "training_wall_seconds": 16.543744526803493,
        "peak_GPU_allocated_bytes": 155095552,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 10.341051487717777,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6542768,
          "splits": {
            "train": {
              "unique_candidates": 21730,
              "scheduled_candidates": 34560,
              "seconds": 10.14737327490002,
              "matching_calls": 43460,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10562714608386159,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "68c2f82a1c75a9a10a2c11995b331413dadc268a879ad0ad78ae5fe555d71589",
            "train_ZERO.npy": "ac317b603abea1b5f808a80797ef5885c46e0bd4cdf81bd19144162135375a66",
            "train_GRAPH.npy": "f11c8e34140f92ba4befc11f175c8bb1015f65a7892023b7f9b1f1b1c241d919",
            "train_SHUFFLE.npy": "77fe341791f77490ededc44a9c7adb0c324bcd92882bcc0a572c3e8f4201c283",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "8486c1b196eeffef77225deae14270e3ac00ab6ff6e56d62665f6eedad7d3576",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "f79d0c2cfd382843681d02ac29830643f73c66e7194ae367f8ea9a377f643c6a",
            "train_PAIR.npy": "ba89f27ab9f9f8d2cb697d3e4c509477fc1a0dd1b49170653aec5f4ab42293ea",
            "train_MULT.npy": "f8da848052b27a5ef1894200bb707bc2dfc2a10196e7b18f7796a51aec07a64c",
            "train_stats.npy": "c45521065296466f01b2ca974fe6ddfbac3a819219fb7540569ea9bd9a3c6e20",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "b16f383c00ca5353ead04e823fe820577a52839c49c6119a745b7c2292770cc0",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 17.967852286994457,
        "peak_GPU_allocated_bytes": 156390912,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 8.851434712763876,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6541808,
          "splits": {
            "train": {
              "unique_candidates": 21726,
              "scheduled_candidates": 34560,
              "seconds": 8.712004415690899,
              "matching_calls": 43452,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.06109868409112096,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "edabca4bad94c8936ae07bc58542f8d40a309fac7103f4b4432a5b302a00b959",
            "train_ZERO.npy": "4f2a1ff055792d91c88d73dd58cf92b81568c5e6d1c9faddff74ee0cee60fc02",
            "train_GRAPH.npy": "fe80a9c0151eb27d782e2242d8485cd162e94fc16075b050646eae89f2f4461c",
            "train_SHUFFLE.npy": "58cd926a865f84e939f65bafd40b889bc68332c2a0db19ee12be47e580c7238b",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "4424f43637cb44f006f949f472a9ec69236b471caac6ebc5bd0a68a9f624e801",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "4fb830b121cbc262a8072d4913bfc94fe6e5599c11fbf2f9439e93df1ad6d569",
            "train_PAIR.npy": "425e201cb997b2f08238d2a70a52fd21e58f26f3e87ecc0328c6eaa7ced0384c",
            "train_MULT.npy": "de5773b3c0251839548d97d46489bc5aa34a596391770d875abf4ea9ca602fd2",
            "train_stats.npy": "0893b6ac01bc4306af3691e39e3e418ce462784d9576d52bfbeef709a689b213",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "5f0379311f194a137b637e361af44b8dc1549e6a057a16a9606f9bc0250d1298",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 15.341006047092378,
        "peak_GPU_allocated_bytes": 156812800,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 10.328638210427016,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6539888,
          "splits": {
            "train": {
              "unique_candidates": 21718,
              "scheduled_candidates": 34560,
              "seconds": 10.139683351852,
              "matching_calls": 43436,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10111092682927847,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "9778dc55959c811fa9f5597d8ad17522d32ce0113bbac750ab1bd007928437a5",
            "train_ZERO.npy": "286abfef1c2c063f1d32871cc188a87f85efc5fb5249b9db43f0ca6036cce203",
            "train_GRAPH.npy": "46d75acea9ead8a872c5df2ef526cfad87c09dc3ab9251143c92ba380eff7757",
            "train_SHUFFLE.npy": "817d3fdd736962b1ce838d72a7660b5dfc7188b3674f64414a507395fc8d5a37",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "dfa436f3d4be592c524d785f7440d64ce7ab669de1f9c5eb7ca08788423a72a6",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "9b3d804773e8e7b23f7839918ff9991b1f98cf3dcfc1ca4957323704eb3706c5",
            "train_PAIR.npy": "dc66534f3753ba3a1f1af210edb8b5f5de2251d9a94eca1daa476db4bd9f0b74",
            "train_MULT.npy": "f45c2cdcfccb40e0fb5aa2410ead89e784275f943a858d88a27cef10b479588a",
            "train_stats.npy": "2274764e7f60366fd1fd645b0a272a14e7f17caf1e1250d99f2fa63c6c38e4a6",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "746bc1836d2d72e4249dab4f9f27e2d400fcd62b3d6ced4f217216139d54399a",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      }
    ],
    "ZERO": [
      {
        "training_wall_seconds": 16.478812779299915,
        "peak_GPU_allocated_bytes": 155540992,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 10.341051487717777,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6542768,
          "splits": {
            "train": {
              "unique_candidates": 21730,
              "scheduled_candidates": 34560,
              "seconds": 10.14737327490002,
              "matching_calls": 43460,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10562714608386159,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "68c2f82a1c75a9a10a2c11995b331413dadc268a879ad0ad78ae5fe555d71589",
            "train_ZERO.npy": "ac317b603abea1b5f808a80797ef5885c46e0bd4cdf81bd19144162135375a66",
            "train_GRAPH.npy": "f11c8e34140f92ba4befc11f175c8bb1015f65a7892023b7f9b1f1b1c241d919",
            "train_SHUFFLE.npy": "77fe341791f77490ededc44a9c7adb0c324bcd92882bcc0a572c3e8f4201c283",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "8486c1b196eeffef77225deae14270e3ac00ab6ff6e56d62665f6eedad7d3576",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "f79d0c2cfd382843681d02ac29830643f73c66e7194ae367f8ea9a377f643c6a",
            "train_PAIR.npy": "ba89f27ab9f9f8d2cb697d3e4c509477fc1a0dd1b49170653aec5f4ab42293ea",
            "train_MULT.npy": "f8da848052b27a5ef1894200bb707bc2dfc2a10196e7b18f7796a51aec07a64c",
            "train_stats.npy": "c45521065296466f01b2ca974fe6ddfbac3a819219fb7540569ea9bd9a3c6e20",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "b16f383c00ca5353ead04e823fe820577a52839c49c6119a745b7c2292770cc0",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 17.763499589636922,
        "peak_GPU_allocated_bytes": 156836352,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 8.851434712763876,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6541808,
          "splits": {
            "train": {
              "unique_candidates": 21726,
              "scheduled_candidates": 34560,
              "seconds": 8.712004415690899,
              "matching_calls": 43452,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.06109868409112096,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "edabca4bad94c8936ae07bc58542f8d40a309fac7103f4b4432a5b302a00b959",
            "train_ZERO.npy": "4f2a1ff055792d91c88d73dd58cf92b81568c5e6d1c9faddff74ee0cee60fc02",
            "train_GRAPH.npy": "fe80a9c0151eb27d782e2242d8485cd162e94fc16075b050646eae89f2f4461c",
            "train_SHUFFLE.npy": "58cd926a865f84e939f65bafd40b889bc68332c2a0db19ee12be47e580c7238b",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "4424f43637cb44f006f949f472a9ec69236b471caac6ebc5bd0a68a9f624e801",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "4fb830b121cbc262a8072d4913bfc94fe6e5599c11fbf2f9439e93df1ad6d569",
            "train_PAIR.npy": "425e201cb997b2f08238d2a70a52fd21e58f26f3e87ecc0328c6eaa7ced0384c",
            "train_MULT.npy": "de5773b3c0251839548d97d46489bc5aa34a596391770d875abf4ea9ca602fd2",
            "train_stats.npy": "0893b6ac01bc4306af3691e39e3e418ce462784d9576d52bfbeef709a689b213",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "5f0379311f194a137b637e361af44b8dc1549e6a057a16a9606f9bc0250d1298",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 17.16946966992691,
        "peak_GPU_allocated_bytes": 157258240,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 10.328638210427016,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6539888,
          "splits": {
            "train": {
              "unique_candidates": 21718,
              "scheduled_candidates": 34560,
              "seconds": 10.139683351852,
              "matching_calls": 43436,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10111092682927847,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "9778dc55959c811fa9f5597d8ad17522d32ce0113bbac750ab1bd007928437a5",
            "train_ZERO.npy": "286abfef1c2c063f1d32871cc188a87f85efc5fb5249b9db43f0ca6036cce203",
            "train_GRAPH.npy": "46d75acea9ead8a872c5df2ef526cfad87c09dc3ab9251143c92ba380eff7757",
            "train_SHUFFLE.npy": "817d3fdd736962b1ce838d72a7660b5dfc7188b3674f64414a507395fc8d5a37",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "dfa436f3d4be592c524d785f7440d64ce7ab669de1f9c5eb7ca08788423a72a6",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "9b3d804773e8e7b23f7839918ff9991b1f98cf3dcfc1ca4957323704eb3706c5",
            "train_PAIR.npy": "dc66534f3753ba3a1f1af210edb8b5f5de2251d9a94eca1daa476db4bd9f0b74",
            "train_MULT.npy": "f45c2cdcfccb40e0fb5aa2410ead89e784275f943a858d88a27cef10b479588a",
            "train_stats.npy": "2274764e7f60366fd1fd645b0a272a14e7f17caf1e1250d99f2fa63c6c38e4a6",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "746bc1836d2d72e4249dab4f9f27e2d400fcd62b3d6ced4f217216139d54399a",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      }
    ],
    "GRAPH": [
      {
        "training_wall_seconds": 16.203620503190905,
        "peak_GPU_allocated_bytes": 155540992,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 10.341051487717777,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6542768,
          "splits": {
            "train": {
              "unique_candidates": 21730,
              "scheduled_candidates": 34560,
              "seconds": 10.14737327490002,
              "matching_calls": 43460,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10562714608386159,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "68c2f82a1c75a9a10a2c11995b331413dadc268a879ad0ad78ae5fe555d71589",
            "train_ZERO.npy": "ac317b603abea1b5f808a80797ef5885c46e0bd4cdf81bd19144162135375a66",
            "train_GRAPH.npy": "f11c8e34140f92ba4befc11f175c8bb1015f65a7892023b7f9b1f1b1c241d919",
            "train_SHUFFLE.npy": "77fe341791f77490ededc44a9c7adb0c324bcd92882bcc0a572c3e8f4201c283",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "8486c1b196eeffef77225deae14270e3ac00ab6ff6e56d62665f6eedad7d3576",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "f79d0c2cfd382843681d02ac29830643f73c66e7194ae367f8ea9a377f643c6a",
            "train_PAIR.npy": "ba89f27ab9f9f8d2cb697d3e4c509477fc1a0dd1b49170653aec5f4ab42293ea",
            "train_MULT.npy": "f8da848052b27a5ef1894200bb707bc2dfc2a10196e7b18f7796a51aec07a64c",
            "train_stats.npy": "c45521065296466f01b2ca974fe6ddfbac3a819219fb7540569ea9bd9a3c6e20",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "b16f383c00ca5353ead04e823fe820577a52839c49c6119a745b7c2292770cc0",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 18.074328208807856,
        "peak_GPU_allocated_bytes": 156836352,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 8.851434712763876,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6541808,
          "splits": {
            "train": {
              "unique_candidates": 21726,
              "scheduled_candidates": 34560,
              "seconds": 8.712004415690899,
              "matching_calls": 43452,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.06109868409112096,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "edabca4bad94c8936ae07bc58542f8d40a309fac7103f4b4432a5b302a00b959",
            "train_ZERO.npy": "4f2a1ff055792d91c88d73dd58cf92b81568c5e6d1c9faddff74ee0cee60fc02",
            "train_GRAPH.npy": "fe80a9c0151eb27d782e2242d8485cd162e94fc16075b050646eae89f2f4461c",
            "train_SHUFFLE.npy": "58cd926a865f84e939f65bafd40b889bc68332c2a0db19ee12be47e580c7238b",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "4424f43637cb44f006f949f472a9ec69236b471caac6ebc5bd0a68a9f624e801",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "4fb830b121cbc262a8072d4913bfc94fe6e5599c11fbf2f9439e93df1ad6d569",
            "train_PAIR.npy": "425e201cb997b2f08238d2a70a52fd21e58f26f3e87ecc0328c6eaa7ced0384c",
            "train_MULT.npy": "de5773b3c0251839548d97d46489bc5aa34a596391770d875abf4ea9ca602fd2",
            "train_stats.npy": "0893b6ac01bc4306af3691e39e3e418ce462784d9576d52bfbeef709a689b213",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "5f0379311f194a137b637e361af44b8dc1549e6a057a16a9606f9bc0250d1298",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 17.197828587144613,
        "peak_GPU_allocated_bytes": 157258240,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 10.328638210427016,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6539888,
          "splits": {
            "train": {
              "unique_candidates": 21718,
              "scheduled_candidates": 34560,
              "seconds": 10.139683351852,
              "matching_calls": 43436,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10111092682927847,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "9778dc55959c811fa9f5597d8ad17522d32ce0113bbac750ab1bd007928437a5",
            "train_ZERO.npy": "286abfef1c2c063f1d32871cc188a87f85efc5fb5249b9db43f0ca6036cce203",
            "train_GRAPH.npy": "46d75acea9ead8a872c5df2ef526cfad87c09dc3ab9251143c92ba380eff7757",
            "train_SHUFFLE.npy": "817d3fdd736962b1ce838d72a7660b5dfc7188b3674f64414a507395fc8d5a37",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "dfa436f3d4be592c524d785f7440d64ce7ab669de1f9c5eb7ca08788423a72a6",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "9b3d804773e8e7b23f7839918ff9991b1f98cf3dcfc1ca4957323704eb3706c5",
            "train_PAIR.npy": "dc66534f3753ba3a1f1af210edb8b5f5de2251d9a94eca1daa476db4bd9f0b74",
            "train_MULT.npy": "f45c2cdcfccb40e0fb5aa2410ead89e784275f943a858d88a27cef10b479588a",
            "train_stats.npy": "2274764e7f60366fd1fd645b0a272a14e7f17caf1e1250d99f2fa63c6c38e4a6",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "746bc1836d2d72e4249dab4f9f27e2d400fcd62b3d6ced4f217216139d54399a",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      }
    ],
    "MULT": [
      {
        "training_wall_seconds": 16.930749085731804,
        "peak_GPU_allocated_bytes": 155540992,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 10.341051487717777,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6542768,
          "splits": {
            "train": {
              "unique_candidates": 21730,
              "scheduled_candidates": 34560,
              "seconds": 10.14737327490002,
              "matching_calls": 43460,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10562714608386159,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "68c2f82a1c75a9a10a2c11995b331413dadc268a879ad0ad78ae5fe555d71589",
            "train_ZERO.npy": "ac317b603abea1b5f808a80797ef5885c46e0bd4cdf81bd19144162135375a66",
            "train_GRAPH.npy": "f11c8e34140f92ba4befc11f175c8bb1015f65a7892023b7f9b1f1b1c241d919",
            "train_SHUFFLE.npy": "77fe341791f77490ededc44a9c7adb0c324bcd92882bcc0a572c3e8f4201c283",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "8486c1b196eeffef77225deae14270e3ac00ab6ff6e56d62665f6eedad7d3576",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "f79d0c2cfd382843681d02ac29830643f73c66e7194ae367f8ea9a377f643c6a",
            "train_PAIR.npy": "ba89f27ab9f9f8d2cb697d3e4c509477fc1a0dd1b49170653aec5f4ab42293ea",
            "train_MULT.npy": "f8da848052b27a5ef1894200bb707bc2dfc2a10196e7b18f7796a51aec07a64c",
            "train_stats.npy": "c45521065296466f01b2ca974fe6ddfbac3a819219fb7540569ea9bd9a3c6e20",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "b16f383c00ca5353ead04e823fe820577a52839c49c6119a745b7c2292770cc0",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 17.808557752054185,
        "peak_GPU_allocated_bytes": 156836352,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 8.851434712763876,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6541808,
          "splits": {
            "train": {
              "unique_candidates": 21726,
              "scheduled_candidates": 34560,
              "seconds": 8.712004415690899,
              "matching_calls": 43452,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.06109868409112096,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "edabca4bad94c8936ae07bc58542f8d40a309fac7103f4b4432a5b302a00b959",
            "train_ZERO.npy": "4f2a1ff055792d91c88d73dd58cf92b81568c5e6d1c9faddff74ee0cee60fc02",
            "train_GRAPH.npy": "fe80a9c0151eb27d782e2242d8485cd162e94fc16075b050646eae89f2f4461c",
            "train_SHUFFLE.npy": "58cd926a865f84e939f65bafd40b889bc68332c2a0db19ee12be47e580c7238b",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "4424f43637cb44f006f949f472a9ec69236b471caac6ebc5bd0a68a9f624e801",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "4fb830b121cbc262a8072d4913bfc94fe6e5599c11fbf2f9439e93df1ad6d569",
            "train_PAIR.npy": "425e201cb997b2f08238d2a70a52fd21e58f26f3e87ecc0328c6eaa7ced0384c",
            "train_MULT.npy": "de5773b3c0251839548d97d46489bc5aa34a596391770d875abf4ea9ca602fd2",
            "train_stats.npy": "0893b6ac01bc4306af3691e39e3e418ce462784d9576d52bfbeef709a689b213",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "5f0379311f194a137b637e361af44b8dc1549e6a057a16a9606f9bc0250d1298",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 17.546876203734428,
        "peak_GPU_allocated_bytes": 157258240,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 10.328638210427016,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6539888,
          "splits": {
            "train": {
              "unique_candidates": 21718,
              "scheduled_candidates": 34560,
              "seconds": 10.139683351852,
              "matching_calls": 43436,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10111092682927847,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "9778dc55959c811fa9f5597d8ad17522d32ce0113bbac750ab1bd007928437a5",
            "train_ZERO.npy": "286abfef1c2c063f1d32871cc188a87f85efc5fb5249b9db43f0ca6036cce203",
            "train_GRAPH.npy": "46d75acea9ead8a872c5df2ef526cfad87c09dc3ab9251143c92ba380eff7757",
            "train_SHUFFLE.npy": "817d3fdd736962b1ce838d72a7660b5dfc7188b3674f64414a507395fc8d5a37",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "dfa436f3d4be592c524d785f7440d64ce7ab669de1f9c5eb7ca08788423a72a6",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "9b3d804773e8e7b23f7839918ff9991b1f98cf3dcfc1ca4957323704eb3706c5",
            "train_PAIR.npy": "dc66534f3753ba3a1f1af210edb8b5f5de2251d9a94eca1daa476db4bd9f0b74",
            "train_MULT.npy": "f45c2cdcfccb40e0fb5aa2410ead89e784275f943a858d88a27cef10b479588a",
            "train_stats.npy": "2274764e7f60366fd1fd645b0a272a14e7f17caf1e1250d99f2fa63c6c38e4a6",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "746bc1836d2d72e4249dab4f9f27e2d400fcd62b3d6ced4f217216139d54399a",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      }
    ],
    "PAIR": [
      {
        "training_wall_seconds": 16.1342539251782,
        "peak_GPU_allocated_bytes": 155540992,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 10.341051487717777,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6542768,
          "splits": {
            "train": {
              "unique_candidates": 21730,
              "scheduled_candidates": 34560,
              "seconds": 10.14737327490002,
              "matching_calls": 43460,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10562714608386159,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "68c2f82a1c75a9a10a2c11995b331413dadc268a879ad0ad78ae5fe555d71589",
            "train_ZERO.npy": "ac317b603abea1b5f808a80797ef5885c46e0bd4cdf81bd19144162135375a66",
            "train_GRAPH.npy": "f11c8e34140f92ba4befc11f175c8bb1015f65a7892023b7f9b1f1b1c241d919",
            "train_SHUFFLE.npy": "77fe341791f77490ededc44a9c7adb0c324bcd92882bcc0a572c3e8f4201c283",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "8486c1b196eeffef77225deae14270e3ac00ab6ff6e56d62665f6eedad7d3576",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "f79d0c2cfd382843681d02ac29830643f73c66e7194ae367f8ea9a377f643c6a",
            "train_PAIR.npy": "ba89f27ab9f9f8d2cb697d3e4c509477fc1a0dd1b49170653aec5f4ab42293ea",
            "train_MULT.npy": "f8da848052b27a5ef1894200bb707bc2dfc2a10196e7b18f7796a51aec07a64c",
            "train_stats.npy": "c45521065296466f01b2ca974fe6ddfbac3a819219fb7540569ea9bd9a3c6e20",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "b16f383c00ca5353ead04e823fe820577a52839c49c6119a745b7c2292770cc0",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 17.062574894167483,
        "peak_GPU_allocated_bytes": 156836352,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 8.851434712763876,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6541808,
          "splits": {
            "train": {
              "unique_candidates": 21726,
              "scheduled_candidates": 34560,
              "seconds": 8.712004415690899,
              "matching_calls": 43452,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.06109868409112096,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "edabca4bad94c8936ae07bc58542f8d40a309fac7103f4b4432a5b302a00b959",
            "train_ZERO.npy": "4f2a1ff055792d91c88d73dd58cf92b81568c5e6d1c9faddff74ee0cee60fc02",
            "train_GRAPH.npy": "fe80a9c0151eb27d782e2242d8485cd162e94fc16075b050646eae89f2f4461c",
            "train_SHUFFLE.npy": "58cd926a865f84e939f65bafd40b889bc68332c2a0db19ee12be47e580c7238b",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "4424f43637cb44f006f949f472a9ec69236b471caac6ebc5bd0a68a9f624e801",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "4fb830b121cbc262a8072d4913bfc94fe6e5599c11fbf2f9439e93df1ad6d569",
            "train_PAIR.npy": "425e201cb997b2f08238d2a70a52fd21e58f26f3e87ecc0328c6eaa7ced0384c",
            "train_MULT.npy": "de5773b3c0251839548d97d46489bc5aa34a596391770d875abf4ea9ca602fd2",
            "train_stats.npy": "0893b6ac01bc4306af3691e39e3e418ce462784d9576d52bfbeef709a689b213",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "5f0379311f194a137b637e361af44b8dc1549e6a057a16a9606f9bc0250d1298",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 13.168064911849797,
        "peak_GPU_allocated_bytes": 157258240,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 10.328638210427016,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6539888,
          "splits": {
            "train": {
              "unique_candidates": 21718,
              "scheduled_candidates": 34560,
              "seconds": 10.139683351852,
              "matching_calls": 43436,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10111092682927847,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "9778dc55959c811fa9f5597d8ad17522d32ce0113bbac750ab1bd007928437a5",
            "train_ZERO.npy": "286abfef1c2c063f1d32871cc188a87f85efc5fb5249b9db43f0ca6036cce203",
            "train_GRAPH.npy": "46d75acea9ead8a872c5df2ef526cfad87c09dc3ab9251143c92ba380eff7757",
            "train_SHUFFLE.npy": "817d3fdd736962b1ce838d72a7660b5dfc7188b3674f64414a507395fc8d5a37",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "dfa436f3d4be592c524d785f7440d64ce7ab669de1f9c5eb7ca08788423a72a6",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "9b3d804773e8e7b23f7839918ff9991b1f98cf3dcfc1ca4957323704eb3706c5",
            "train_PAIR.npy": "dc66534f3753ba3a1f1af210edb8b5f5de2251d9a94eca1daa476db4bd9f0b74",
            "train_MULT.npy": "f45c2cdcfccb40e0fb5aa2410ead89e784275f943a858d88a27cef10b479588a",
            "train_stats.npy": "2274764e7f60366fd1fd645b0a272a14e7f17caf1e1250d99f2fa63c6c38e4a6",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "746bc1836d2d72e4249dab4f9f27e2d400fcd62b3d6ced4f217216139d54399a",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      }
    ],
    "HDP": [
      {
        "training_wall_seconds": 8.31495844759047,
        "peak_GPU_allocated_bytes": 155540992,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 10.341051487717777,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6542768,
          "splits": {
            "train": {
              "unique_candidates": 21730,
              "scheduled_candidates": 34560,
              "seconds": 10.14737327490002,
              "matching_calls": 43460,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10562714608386159,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "68c2f82a1c75a9a10a2c11995b331413dadc268a879ad0ad78ae5fe555d71589",
            "train_ZERO.npy": "ac317b603abea1b5f808a80797ef5885c46e0bd4cdf81bd19144162135375a66",
            "train_GRAPH.npy": "f11c8e34140f92ba4befc11f175c8bb1015f65a7892023b7f9b1f1b1c241d919",
            "train_SHUFFLE.npy": "77fe341791f77490ededc44a9c7adb0c324bcd92882bcc0a572c3e8f4201c283",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "8486c1b196eeffef77225deae14270e3ac00ab6ff6e56d62665f6eedad7d3576",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "f79d0c2cfd382843681d02ac29830643f73c66e7194ae367f8ea9a377f643c6a",
            "train_PAIR.npy": "ba89f27ab9f9f8d2cb697d3e4c509477fc1a0dd1b49170653aec5f4ab42293ea",
            "train_MULT.npy": "f8da848052b27a5ef1894200bb707bc2dfc2a10196e7b18f7796a51aec07a64c",
            "train_stats.npy": "c45521065296466f01b2ca974fe6ddfbac3a819219fb7540569ea9bd9a3c6e20",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "b16f383c00ca5353ead04e823fe820577a52839c49c6119a745b7c2292770cc0",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 16.744327286724,
        "peak_GPU_allocated_bytes": 156836352,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 8.851434712763876,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6541808,
          "splits": {
            "train": {
              "unique_candidates": 21726,
              "scheduled_candidates": 34560,
              "seconds": 8.712004415690899,
              "matching_calls": 43452,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.06109868409112096,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "edabca4bad94c8936ae07bc58542f8d40a309fac7103f4b4432a5b302a00b959",
            "train_ZERO.npy": "4f2a1ff055792d91c88d73dd58cf92b81568c5e6d1c9faddff74ee0cee60fc02",
            "train_GRAPH.npy": "fe80a9c0151eb27d782e2242d8485cd162e94fc16075b050646eae89f2f4461c",
            "train_SHUFFLE.npy": "58cd926a865f84e939f65bafd40b889bc68332c2a0db19ee12be47e580c7238b",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "4424f43637cb44f006f949f472a9ec69236b471caac6ebc5bd0a68a9f624e801",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "4fb830b121cbc262a8072d4913bfc94fe6e5599c11fbf2f9439e93df1ad6d569",
            "train_PAIR.npy": "425e201cb997b2f08238d2a70a52fd21e58f26f3e87ecc0328c6eaa7ced0384c",
            "train_MULT.npy": "de5773b3c0251839548d97d46489bc5aa34a596391770d875abf4ea9ca602fd2",
            "train_stats.npy": "0893b6ac01bc4306af3691e39e3e418ce462784d9576d52bfbeef709a689b213",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "5f0379311f194a137b637e361af44b8dc1549e6a057a16a9606f9bc0250d1298",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 15.352207382209599,
        "peak_GPU_allocated_bytes": 157258240,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 10.328638210427016,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6539888,
          "splits": {
            "train": {
              "unique_candidates": 21718,
              "scheduled_candidates": 34560,
              "seconds": 10.139683351852,
              "matching_calls": 43436,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10111092682927847,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "9778dc55959c811fa9f5597d8ad17522d32ce0113bbac750ab1bd007928437a5",
            "train_ZERO.npy": "286abfef1c2c063f1d32871cc188a87f85efc5fb5249b9db43f0ca6036cce203",
            "train_GRAPH.npy": "46d75acea9ead8a872c5df2ef526cfad87c09dc3ab9251143c92ba380eff7757",
            "train_SHUFFLE.npy": "817d3fdd736962b1ce838d72a7660b5dfc7188b3674f64414a507395fc8d5a37",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "dfa436f3d4be592c524d785f7440d64ce7ab669de1f9c5eb7ca08788423a72a6",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "9b3d804773e8e7b23f7839918ff9991b1f98cf3dcfc1ca4957323704eb3706c5",
            "train_PAIR.npy": "dc66534f3753ba3a1f1af210edb8b5f5de2251d9a94eca1daa476db4bd9f0b74",
            "train_MULT.npy": "f45c2cdcfccb40e0fb5aa2410ead89e784275f943a858d88a27cef10b479588a",
            "train_stats.npy": "2274764e7f60366fd1fd645b0a272a14e7f17caf1e1250d99f2fa63c6c38e4a6",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "746bc1836d2d72e4249dab4f9f27e2d400fcd62b3d6ced4f217216139d54399a",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      }
    ],
    "SHUFFLE": [
      {
        "training_wall_seconds": 18.224563198164105,
        "peak_GPU_allocated_bytes": 155540992,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 10.341051487717777,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6542768,
          "splits": {
            "train": {
              "unique_candidates": 21730,
              "scheduled_candidates": 34560,
              "seconds": 10.14737327490002,
              "matching_calls": 43460,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10562714608386159,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "68c2f82a1c75a9a10a2c11995b331413dadc268a879ad0ad78ae5fe555d71589",
            "train_ZERO.npy": "ac317b603abea1b5f808a80797ef5885c46e0bd4cdf81bd19144162135375a66",
            "train_GRAPH.npy": "f11c8e34140f92ba4befc11f175c8bb1015f65a7892023b7f9b1f1b1c241d919",
            "train_SHUFFLE.npy": "77fe341791f77490ededc44a9c7adb0c324bcd92882bcc0a572c3e8f4201c283",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "8486c1b196eeffef77225deae14270e3ac00ab6ff6e56d62665f6eedad7d3576",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "f79d0c2cfd382843681d02ac29830643f73c66e7194ae367f8ea9a377f643c6a",
            "train_PAIR.npy": "ba89f27ab9f9f8d2cb697d3e4c509477fc1a0dd1b49170653aec5f4ab42293ea",
            "train_MULT.npy": "f8da848052b27a5ef1894200bb707bc2dfc2a10196e7b18f7796a51aec07a64c",
            "train_stats.npy": "c45521065296466f01b2ca974fe6ddfbac3a819219fb7540569ea9bd9a3c6e20",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "b16f383c00ca5353ead04e823fe820577a52839c49c6119a745b7c2292770cc0",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 18.37760142190382,
        "peak_GPU_allocated_bytes": 156836352,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 8.851434712763876,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6541808,
          "splits": {
            "train": {
              "unique_candidates": 21726,
              "scheduled_candidates": 34560,
              "seconds": 8.712004415690899,
              "matching_calls": 43452,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.06109868409112096,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "edabca4bad94c8936ae07bc58542f8d40a309fac7103f4b4432a5b302a00b959",
            "train_ZERO.npy": "4f2a1ff055792d91c88d73dd58cf92b81568c5e6d1c9faddff74ee0cee60fc02",
            "train_GRAPH.npy": "fe80a9c0151eb27d782e2242d8485cd162e94fc16075b050646eae89f2f4461c",
            "train_SHUFFLE.npy": "58cd926a865f84e939f65bafd40b889bc68332c2a0db19ee12be47e580c7238b",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "4424f43637cb44f006f949f472a9ec69236b471caac6ebc5bd0a68a9f624e801",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "4fb830b121cbc262a8072d4913bfc94fe6e5599c11fbf2f9439e93df1ad6d569",
            "train_PAIR.npy": "425e201cb997b2f08238d2a70a52fd21e58f26f3e87ecc0328c6eaa7ced0384c",
            "train_MULT.npy": "de5773b3c0251839548d97d46489bc5aa34a596391770d875abf4ea9ca602fd2",
            "train_stats.npy": "0893b6ac01bc4306af3691e39e3e418ce462784d9576d52bfbeef709a689b213",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "5f0379311f194a137b637e361af44b8dc1549e6a057a16a9606f9bc0250d1298",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      },
      {
        "training_wall_seconds": 15.945808311924338,
        "peak_GPU_allocated_bytes": 157258240,
        "peak_RAM_bytes": 1887637504,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "cora",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 10.328638210427016,
          "peak_RAM_bytes": 876556288,
          "cache_bytes": 6539888,
          "splits": {
            "train": {
              "unique_candidates": 21718,
              "scheduled_candidates": 34560,
              "seconds": 10.139683351852,
              "matching_calls": 43436,
              "maximum_compatibility_vertices": 162,
              "maximum_compatibility_edges": 130,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 5523,
              "scheduled_candidates": 5523,
              "seconds": 0.10111092682927847,
              "matching_calls": 11046,
              "maximum_compatibility_vertices": 168,
              "maximum_compatibility_edges": 98,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "9778dc55959c811fa9f5597d8ad17522d32ce0113bbac750ab1bd007928437a5",
            "train_ZERO.npy": "286abfef1c2c063f1d32871cc188a87f85efc5fb5249b9db43f0ca6036cce203",
            "train_GRAPH.npy": "46d75acea9ead8a872c5df2ef526cfad87c09dc3ab9251143c92ba380eff7757",
            "train_SHUFFLE.npy": "817d3fdd736962b1ce838d72a7660b5dfc7188b3674f64414a507395fc8d5a37",
            "validation_keys.npy": "05c1a493cd5e5c64e334b7e1d9a0eb37802bd91066f3eeb6ba247f06f1c85f76",
            "train_HDP.npy": "dfa436f3d4be592c524d785f7440d64ce7ab669de1f9c5eb7ca08788423a72a6",
            "validation_ZERO.npy": "d1d2cb53485e01758e3032d62d65b8a7fa453896ee94de3392aea5af11fb4671",
            "train_keys.npy": "9b3d804773e8e7b23f7839918ff9991b1f98cf3dcfc1ca4957323704eb3706c5",
            "train_PAIR.npy": "dc66534f3753ba3a1f1af210edb8b5f5de2251d9a94eca1daa476db4bd9f0b74",
            "train_MULT.npy": "f45c2cdcfccb40e0fb5aa2410ead89e784275f943a858d88a27cef10b479588a",
            "train_stats.npy": "2274764e7f60366fd1fd645b0a272a14e7f17caf1e1250d99f2fa63c6c38e4a6",
            "validation_PAIR.npy": "9de9c217d680e10bd3fb88ec115b3a084eed51fbe62fd4d383deaca5538035d0",
            "validation_stats.npy": "746bc1836d2d72e4249dab4f9f27e2d400fcd62b3d6ced4f217216139d54399a",
            "validation_HDP.npy": "f6f4974d014838214e69421b16e42fc5d9992c4a4e87b5eb277a9f2add60c064",
            "validation_MULT.npy": "d27ed21fc0811973920e25670e440ff1e71f06a3241575a07d8ddf4cd6ee1b79",
            "validation_GRAPH.npy": "3ca69ebd61aef4af2dfe5f56156501971f7f3aa64bed242f8462492279c57d41"
          }
        }
      }
    ]
  },
  "pubmed": {
    "RAW": [
      {
        "training_wall_seconds": 88.13183809071779,
        "peak_GPU_allocated_bytes": 178194432,
        "peak_RAM_bytes": 2125033472,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 15.795205255970359,
          "peak_RAM_bytes": 902889472,
          "cache_bytes": 64427648,
          "splits": {
            "train": {
              "unique_candidates": 221906,
              "scheduled_candidates": 368640,
              "seconds": 14.183778360951692,
              "matching_calls": 443812,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.841769642662257,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "5934ca9442f47764750218d1a7e727e6ac6bfdefd616b000d69b9b9ee0ed4615",
            "train_ZERO.npy": "3c0b8886779a30c21c794234b696745490afb46b7fd402fcb9dfeac6dcc166d4",
            "train_GRAPH.npy": "27c592b1207e8e5fafb6b2851bd57bdfef759cfb5c53d442897dba1d88264038",
            "train_SHUFFLE.npy": "cf24a677a36ed6c4cdb9753a5ebe12ea47857a0b0e7313fe463e21d8313403c0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "63cbe0705abdffe23ee7418df08679ede75f197423133a21f4f83fb88295900b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "77b859dbcaf6b91813302cd33ff6b8bb4b2f4f6c37d389e43a273e249154cdef",
            "train_PAIR.npy": "749579c99f82fd0149c17f688435d37f53786eed489d152d257cf1603869a01f",
            "train_MULT.npy": "1fff5000e9761d908d628ccbb38379bb5fce7ef1187f5f4fe76a74f1c01ea4b3",
            "train_stats.npy": "84bd68a6b24c661346f2309836eaf41f9dfcbcea86a7a2567b1283edc586e02d",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "bce4e9fa26336817cb23273d233290f4cc637e6e7c73ca2da6dfe4998ae6c298",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 93.26930196210742,
        "peak_GPU_allocated_bytes": 180102144,
        "peak_RAM_bytes": 2115375104,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 16.167618271894753,
          "peak_RAM_bytes": 902516736,
          "cache_bytes": 64433648,
          "splits": {
            "train": {
              "unique_candidates": 221931,
              "scheduled_candidates": 368640,
              "seconds": 14.529059403110296,
              "matching_calls": 443862,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8486464349552989,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "26cabf5448c06e4b85a12ab1f901519eb95f07dcc17aba11a4a11d96d64018a7",
            "train_ZERO.npy": "2cc4ae63c89b837f244a382967bb211ab007b5d88f8129f9dc687bc25bfa2fb8",
            "train_GRAPH.npy": "f25dec1a3ceeed2d7f9fdaf18adbd0735ad94a53c91794fc9849b2787a736ebc",
            "train_SHUFFLE.npy": "82b0f0b9611f4c332e4b39b97ca113aba13622f1ea79a2f7f3e5f0f24c2bffb7",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "9bf0f7cae29fa3bc8efbf594942a2d3a1aa12e5cb14acc8acfaca7acd33be6fd",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee57cfd63a6556f948b2905e7054838a99670bc48cb0c665f09f72e25f81b4ab",
            "train_PAIR.npy": "acefc2253d7b65ec34878f2168d399e3683253a6498bc40b8eef962c5e082128",
            "train_MULT.npy": "31bfb6f7d9527a7948dc00ea29b56d127413267d825185e95a10dfaf08c84d26",
            "train_stats.npy": "5d915f241011a8f7b695f480e9e90ea2a1ac710a8276316192a2a65b911556f8",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "f91f653b4f5da2cf50dc7a766963589b21b3b4e76619749281ff9133d7d56d22",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 90.12956131761894,
        "peak_GPU_allocated_bytes": 176257536,
        "peak_RAM_bytes": 2114240512,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 15.86525362310931,
          "peak_RAM_bytes": 902352896,
          "cache_bytes": 64432208,
          "splits": {
            "train": {
              "unique_candidates": 221925,
              "scheduled_candidates": 368640,
              "seconds": 14.271154765039682,
              "matching_calls": 443850,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8418885841965675,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "dfcf3491c7088d58591e4971bab393e045061bb5fd78eb9c4ac524d20a7fc30e",
            "train_ZERO.npy": "415b8ca12a0f09f8980c9f57e346f2093381b86e63a8f40531a37bd556725499",
            "train_GRAPH.npy": "1141601d820f36e47310ebd31dc47ffbc271f2f9bed8a55b9c64ce6be95e85c3",
            "train_SHUFFLE.npy": "d69422583ca8666747df13db2c2e76279c423469c16db17ddb7b18db70582bd0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "c8d6c052b2146f17b0ed405217cdfffc18201bf5ae6fb11f39ce08184e1e589b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee84125e17391b35f690f8e1d39c3a4134359335ba1410566b58e1c0543649a3",
            "train_PAIR.npy": "26836fb2a20fec8d04a2ef2f1d78aa663cc92e1eb43c2d2cdc94c1f731b4ff09",
            "train_MULT.npy": "d8f020c801b8e4cd50be8d3617916c94c40800645e3e78162b5105a49f85ffd1",
            "train_stats.npy": "a10b1effe2eddae30042fc2518662562b20dc1552963a4ad5dd7efe7196361dd",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "3883cf9146c812eb211cf038429849bbbabf5812e9c3f2b3653c66736ce9d61f",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      }
    ],
    "SHARED": [
      {
        "training_wall_seconds": 153.32047272706404,
        "peak_GPU_allocated_bytes": 615414272,
        "peak_RAM_bytes": 2107011072,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 15.795205255970359,
          "peak_RAM_bytes": 902889472,
          "cache_bytes": 64427648,
          "splits": {
            "train": {
              "unique_candidates": 221906,
              "scheduled_candidates": 368640,
              "seconds": 14.183778360951692,
              "matching_calls": 443812,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.841769642662257,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "5934ca9442f47764750218d1a7e727e6ac6bfdefd616b000d69b9b9ee0ed4615",
            "train_ZERO.npy": "3c0b8886779a30c21c794234b696745490afb46b7fd402fcb9dfeac6dcc166d4",
            "train_GRAPH.npy": "27c592b1207e8e5fafb6b2851bd57bdfef759cfb5c53d442897dba1d88264038",
            "train_SHUFFLE.npy": "cf24a677a36ed6c4cdb9753a5ebe12ea47857a0b0e7313fe463e21d8313403c0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "63cbe0705abdffe23ee7418df08679ede75f197423133a21f4f83fb88295900b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "77b859dbcaf6b91813302cd33ff6b8bb4b2f4f6c37d389e43a273e249154cdef",
            "train_PAIR.npy": "749579c99f82fd0149c17f688435d37f53786eed489d152d257cf1603869a01f",
            "train_MULT.npy": "1fff5000e9761d908d628ccbb38379bb5fce7ef1187f5f4fe76a74f1c01ea4b3",
            "train_stats.npy": "84bd68a6b24c661346f2309836eaf41f9dfcbcea86a7a2567b1283edc586e02d",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "bce4e9fa26336817cb23273d233290f4cc637e6e7c73ca2da6dfe4998ae6c298",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 132.0989282010123,
        "peak_GPU_allocated_bytes": 615153152,
        "peak_RAM_bytes": 2112921600,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 16.167618271894753,
          "peak_RAM_bytes": 902516736,
          "cache_bytes": 64433648,
          "splits": {
            "train": {
              "unique_candidates": 221931,
              "scheduled_candidates": 368640,
              "seconds": 14.529059403110296,
              "matching_calls": 443862,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8486464349552989,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "26cabf5448c06e4b85a12ab1f901519eb95f07dcc17aba11a4a11d96d64018a7",
            "train_ZERO.npy": "2cc4ae63c89b837f244a382967bb211ab007b5d88f8129f9dc687bc25bfa2fb8",
            "train_GRAPH.npy": "f25dec1a3ceeed2d7f9fdaf18adbd0735ad94a53c91794fc9849b2787a736ebc",
            "train_SHUFFLE.npy": "82b0f0b9611f4c332e4b39b97ca113aba13622f1ea79a2f7f3e5f0f24c2bffb7",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "9bf0f7cae29fa3bc8efbf594942a2d3a1aa12e5cb14acc8acfaca7acd33be6fd",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee57cfd63a6556f948b2905e7054838a99670bc48cb0c665f09f72e25f81b4ab",
            "train_PAIR.npy": "acefc2253d7b65ec34878f2168d399e3683253a6498bc40b8eef962c5e082128",
            "train_MULT.npy": "31bfb6f7d9527a7948dc00ea29b56d127413267d825185e95a10dfaf08c84d26",
            "train_stats.npy": "5d915f241011a8f7b695f480e9e90ea2a1ac710a8276316192a2a65b911556f8",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "f91f653b4f5da2cf50dc7a766963589b21b3b4e76619749281ff9133d7d56d22",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 143.82173853321,
        "peak_GPU_allocated_bytes": 614793728,
        "peak_RAM_bytes": 2116026368,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 15.86525362310931,
          "peak_RAM_bytes": 902352896,
          "cache_bytes": 64432208,
          "splits": {
            "train": {
              "unique_candidates": 221925,
              "scheduled_candidates": 368640,
              "seconds": 14.271154765039682,
              "matching_calls": 443850,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8418885841965675,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "dfcf3491c7088d58591e4971bab393e045061bb5fd78eb9c4ac524d20a7fc30e",
            "train_ZERO.npy": "415b8ca12a0f09f8980c9f57e346f2093381b86e63a8f40531a37bd556725499",
            "train_GRAPH.npy": "1141601d820f36e47310ebd31dc47ffbc271f2f9bed8a55b9c64ce6be95e85c3",
            "train_SHUFFLE.npy": "d69422583ca8666747df13db2c2e76279c423469c16db17ddb7b18db70582bd0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "c8d6c052b2146f17b0ed405217cdfffc18201bf5ae6fb11f39ce08184e1e589b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee84125e17391b35f690f8e1d39c3a4134359335ba1410566b58e1c0543649a3",
            "train_PAIR.npy": "26836fb2a20fec8d04a2ef2f1d78aa663cc92e1eb43c2d2cdc94c1f731b4ff09",
            "train_MULT.npy": "d8f020c801b8e4cd50be8d3617916c94c40800645e3e78162b5105a49f85ffd1",
            "train_stats.npy": "a10b1effe2eddae30042fc2518662562b20dc1552963a4ad5dd7efe7196361dd",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "3883cf9146c812eb211cf038429849bbbabf5812e9c3f2b3653c66736ce9d61f",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      }
    ],
    "ZERO": [
      {
        "training_wall_seconds": 128.16082079801708,
        "peak_GPU_allocated_bytes": 619521536,
        "peak_RAM_bytes": 2107981824,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 15.795205255970359,
          "peak_RAM_bytes": 902889472,
          "cache_bytes": 64427648,
          "splits": {
            "train": {
              "unique_candidates": 221906,
              "scheduled_candidates": 368640,
              "seconds": 14.183778360951692,
              "matching_calls": 443812,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.841769642662257,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "5934ca9442f47764750218d1a7e727e6ac6bfdefd616b000d69b9b9ee0ed4615",
            "train_ZERO.npy": "3c0b8886779a30c21c794234b696745490afb46b7fd402fcb9dfeac6dcc166d4",
            "train_GRAPH.npy": "27c592b1207e8e5fafb6b2851bd57bdfef759cfb5c53d442897dba1d88264038",
            "train_SHUFFLE.npy": "cf24a677a36ed6c4cdb9753a5ebe12ea47857a0b0e7313fe463e21d8313403c0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "63cbe0705abdffe23ee7418df08679ede75f197423133a21f4f83fb88295900b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "77b859dbcaf6b91813302cd33ff6b8bb4b2f4f6c37d389e43a273e249154cdef",
            "train_PAIR.npy": "749579c99f82fd0149c17f688435d37f53786eed489d152d257cf1603869a01f",
            "train_MULT.npy": "1fff5000e9761d908d628ccbb38379bb5fce7ef1187f5f4fe76a74f1c01ea4b3",
            "train_stats.npy": "84bd68a6b24c661346f2309836eaf41f9dfcbcea86a7a2567b1283edc586e02d",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "bce4e9fa26336817cb23273d233290f4cc637e6e7c73ca2da6dfe4998ae6c298",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 139.51059186412022,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2115641344,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 16.167618271894753,
          "peak_RAM_bytes": 902516736,
          "cache_bytes": 64433648,
          "splits": {
            "train": {
              "unique_candidates": 221931,
              "scheduled_candidates": 368640,
              "seconds": 14.529059403110296,
              "matching_calls": 443862,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8486464349552989,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "26cabf5448c06e4b85a12ab1f901519eb95f07dcc17aba11a4a11d96d64018a7",
            "train_ZERO.npy": "2cc4ae63c89b837f244a382967bb211ab007b5d88f8129f9dc687bc25bfa2fb8",
            "train_GRAPH.npy": "f25dec1a3ceeed2d7f9fdaf18adbd0735ad94a53c91794fc9849b2787a736ebc",
            "train_SHUFFLE.npy": "82b0f0b9611f4c332e4b39b97ca113aba13622f1ea79a2f7f3e5f0f24c2bffb7",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "9bf0f7cae29fa3bc8efbf594942a2d3a1aa12e5cb14acc8acfaca7acd33be6fd",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee57cfd63a6556f948b2905e7054838a99670bc48cb0c665f09f72e25f81b4ab",
            "train_PAIR.npy": "acefc2253d7b65ec34878f2168d399e3683253a6498bc40b8eef962c5e082128",
            "train_MULT.npy": "31bfb6f7d9527a7948dc00ea29b56d127413267d825185e95a10dfaf08c84d26",
            "train_stats.npy": "5d915f241011a8f7b695f480e9e90ea2a1ac710a8276316192a2a65b911556f8",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "f91f653b4f5da2cf50dc7a766963589b21b3b4e76619749281ff9133d7d56d22",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 142.03926178626716,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2125635584,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 15.86525362310931,
          "peak_RAM_bytes": 902352896,
          "cache_bytes": 64432208,
          "splits": {
            "train": {
              "unique_candidates": 221925,
              "scheduled_candidates": 368640,
              "seconds": 14.271154765039682,
              "matching_calls": 443850,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8418885841965675,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "dfcf3491c7088d58591e4971bab393e045061bb5fd78eb9c4ac524d20a7fc30e",
            "train_ZERO.npy": "415b8ca12a0f09f8980c9f57e346f2093381b86e63a8f40531a37bd556725499",
            "train_GRAPH.npy": "1141601d820f36e47310ebd31dc47ffbc271f2f9bed8a55b9c64ce6be95e85c3",
            "train_SHUFFLE.npy": "d69422583ca8666747df13db2c2e76279c423469c16db17ddb7b18db70582bd0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "c8d6c052b2146f17b0ed405217cdfffc18201bf5ae6fb11f39ce08184e1e589b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee84125e17391b35f690f8e1d39c3a4134359335ba1410566b58e1c0543649a3",
            "train_PAIR.npy": "26836fb2a20fec8d04a2ef2f1d78aa663cc92e1eb43c2d2cdc94c1f731b4ff09",
            "train_MULT.npy": "d8f020c801b8e4cd50be8d3617916c94c40800645e3e78162b5105a49f85ffd1",
            "train_stats.npy": "a10b1effe2eddae30042fc2518662562b20dc1552963a4ad5dd7efe7196361dd",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "3883cf9146c812eb211cf038429849bbbabf5812e9c3f2b3653c66736ce9d61f",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      }
    ],
    "GRAPH": [
      {
        "training_wall_seconds": 128.07373907463625,
        "peak_GPU_allocated_bytes": 619521536,
        "peak_RAM_bytes": 2107592704,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 15.795205255970359,
          "peak_RAM_bytes": 902889472,
          "cache_bytes": 64427648,
          "splits": {
            "train": {
              "unique_candidates": 221906,
              "scheduled_candidates": 368640,
              "seconds": 14.183778360951692,
              "matching_calls": 443812,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.841769642662257,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "5934ca9442f47764750218d1a7e727e6ac6bfdefd616b000d69b9b9ee0ed4615",
            "train_ZERO.npy": "3c0b8886779a30c21c794234b696745490afb46b7fd402fcb9dfeac6dcc166d4",
            "train_GRAPH.npy": "27c592b1207e8e5fafb6b2851bd57bdfef759cfb5c53d442897dba1d88264038",
            "train_SHUFFLE.npy": "cf24a677a36ed6c4cdb9753a5ebe12ea47857a0b0e7313fe463e21d8313403c0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "63cbe0705abdffe23ee7418df08679ede75f197423133a21f4f83fb88295900b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "77b859dbcaf6b91813302cd33ff6b8bb4b2f4f6c37d389e43a273e249154cdef",
            "train_PAIR.npy": "749579c99f82fd0149c17f688435d37f53786eed489d152d257cf1603869a01f",
            "train_MULT.npy": "1fff5000e9761d908d628ccbb38379bb5fce7ef1187f5f4fe76a74f1c01ea4b3",
            "train_stats.npy": "84bd68a6b24c661346f2309836eaf41f9dfcbcea86a7a2567b1283edc586e02d",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "bce4e9fa26336817cb23273d233290f4cc637e6e7c73ca2da6dfe4998ae6c298",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 146.32929383357987,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2124468224,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 16.167618271894753,
          "peak_RAM_bytes": 902516736,
          "cache_bytes": 64433648,
          "splits": {
            "train": {
              "unique_candidates": 221931,
              "scheduled_candidates": 368640,
              "seconds": 14.529059403110296,
              "matching_calls": 443862,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8486464349552989,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "26cabf5448c06e4b85a12ab1f901519eb95f07dcc17aba11a4a11d96d64018a7",
            "train_ZERO.npy": "2cc4ae63c89b837f244a382967bb211ab007b5d88f8129f9dc687bc25bfa2fb8",
            "train_GRAPH.npy": "f25dec1a3ceeed2d7f9fdaf18adbd0735ad94a53c91794fc9849b2787a736ebc",
            "train_SHUFFLE.npy": "82b0f0b9611f4c332e4b39b97ca113aba13622f1ea79a2f7f3e5f0f24c2bffb7",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "9bf0f7cae29fa3bc8efbf594942a2d3a1aa12e5cb14acc8acfaca7acd33be6fd",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee57cfd63a6556f948b2905e7054838a99670bc48cb0c665f09f72e25f81b4ab",
            "train_PAIR.npy": "acefc2253d7b65ec34878f2168d399e3683253a6498bc40b8eef962c5e082128",
            "train_MULT.npy": "31bfb6f7d9527a7948dc00ea29b56d127413267d825185e95a10dfaf08c84d26",
            "train_stats.npy": "5d915f241011a8f7b695f480e9e90ea2a1ac710a8276316192a2a65b911556f8",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "f91f653b4f5da2cf50dc7a766963589b21b3b4e76619749281ff9133d7d56d22",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 141.91578873898834,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2111938560,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 15.86525362310931,
          "peak_RAM_bytes": 902352896,
          "cache_bytes": 64432208,
          "splits": {
            "train": {
              "unique_candidates": 221925,
              "scheduled_candidates": 368640,
              "seconds": 14.271154765039682,
              "matching_calls": 443850,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8418885841965675,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "dfcf3491c7088d58591e4971bab393e045061bb5fd78eb9c4ac524d20a7fc30e",
            "train_ZERO.npy": "415b8ca12a0f09f8980c9f57e346f2093381b86e63a8f40531a37bd556725499",
            "train_GRAPH.npy": "1141601d820f36e47310ebd31dc47ffbc271f2f9bed8a55b9c64ce6be95e85c3",
            "train_SHUFFLE.npy": "d69422583ca8666747df13db2c2e76279c423469c16db17ddb7b18db70582bd0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "c8d6c052b2146f17b0ed405217cdfffc18201bf5ae6fb11f39ce08184e1e589b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee84125e17391b35f690f8e1d39c3a4134359335ba1410566b58e1c0543649a3",
            "train_PAIR.npy": "26836fb2a20fec8d04a2ef2f1d78aa663cc92e1eb43c2d2cdc94c1f731b4ff09",
            "train_MULT.npy": "d8f020c801b8e4cd50be8d3617916c94c40800645e3e78162b5105a49f85ffd1",
            "train_stats.npy": "a10b1effe2eddae30042fc2518662562b20dc1552963a4ad5dd7efe7196361dd",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "3883cf9146c812eb211cf038429849bbbabf5812e9c3f2b3653c66736ce9d61f",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      }
    ],
    "MULT": [
      {
        "training_wall_seconds": 128.11453791195527,
        "peak_GPU_allocated_bytes": 619521536,
        "peak_RAM_bytes": 2108702720,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 15.795205255970359,
          "peak_RAM_bytes": 902889472,
          "cache_bytes": 64427648,
          "splits": {
            "train": {
              "unique_candidates": 221906,
              "scheduled_candidates": 368640,
              "seconds": 14.183778360951692,
              "matching_calls": 443812,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.841769642662257,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "5934ca9442f47764750218d1a7e727e6ac6bfdefd616b000d69b9b9ee0ed4615",
            "train_ZERO.npy": "3c0b8886779a30c21c794234b696745490afb46b7fd402fcb9dfeac6dcc166d4",
            "train_GRAPH.npy": "27c592b1207e8e5fafb6b2851bd57bdfef759cfb5c53d442897dba1d88264038",
            "train_SHUFFLE.npy": "cf24a677a36ed6c4cdb9753a5ebe12ea47857a0b0e7313fe463e21d8313403c0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "63cbe0705abdffe23ee7418df08679ede75f197423133a21f4f83fb88295900b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "77b859dbcaf6b91813302cd33ff6b8bb4b2f4f6c37d389e43a273e249154cdef",
            "train_PAIR.npy": "749579c99f82fd0149c17f688435d37f53786eed489d152d257cf1603869a01f",
            "train_MULT.npy": "1fff5000e9761d908d628ccbb38379bb5fce7ef1187f5f4fe76a74f1c01ea4b3",
            "train_stats.npy": "84bd68a6b24c661346f2309836eaf41f9dfcbcea86a7a2567b1283edc586e02d",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "bce4e9fa26336817cb23273d233290f4cc637e6e7c73ca2da6dfe4998ae6c298",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 146.4132142951712,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2110623744,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 16.167618271894753,
          "peak_RAM_bytes": 902516736,
          "cache_bytes": 64433648,
          "splits": {
            "train": {
              "unique_candidates": 221931,
              "scheduled_candidates": 368640,
              "seconds": 14.529059403110296,
              "matching_calls": 443862,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8486464349552989,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "26cabf5448c06e4b85a12ab1f901519eb95f07dcc17aba11a4a11d96d64018a7",
            "train_ZERO.npy": "2cc4ae63c89b837f244a382967bb211ab007b5d88f8129f9dc687bc25bfa2fb8",
            "train_GRAPH.npy": "f25dec1a3ceeed2d7f9fdaf18adbd0735ad94a53c91794fc9849b2787a736ebc",
            "train_SHUFFLE.npy": "82b0f0b9611f4c332e4b39b97ca113aba13622f1ea79a2f7f3e5f0f24c2bffb7",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "9bf0f7cae29fa3bc8efbf594942a2d3a1aa12e5cb14acc8acfaca7acd33be6fd",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee57cfd63a6556f948b2905e7054838a99670bc48cb0c665f09f72e25f81b4ab",
            "train_PAIR.npy": "acefc2253d7b65ec34878f2168d399e3683253a6498bc40b8eef962c5e082128",
            "train_MULT.npy": "31bfb6f7d9527a7948dc00ea29b56d127413267d825185e95a10dfaf08c84d26",
            "train_stats.npy": "5d915f241011a8f7b695f480e9e90ea2a1ac710a8276316192a2a65b911556f8",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "f91f653b4f5da2cf50dc7a766963589b21b3b4e76619749281ff9133d7d56d22",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 142.01108130440116,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2110316544,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 15.86525362310931,
          "peak_RAM_bytes": 902352896,
          "cache_bytes": 64432208,
          "splits": {
            "train": {
              "unique_candidates": 221925,
              "scheduled_candidates": 368640,
              "seconds": 14.271154765039682,
              "matching_calls": 443850,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8418885841965675,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "dfcf3491c7088d58591e4971bab393e045061bb5fd78eb9c4ac524d20a7fc30e",
            "train_ZERO.npy": "415b8ca12a0f09f8980c9f57e346f2093381b86e63a8f40531a37bd556725499",
            "train_GRAPH.npy": "1141601d820f36e47310ebd31dc47ffbc271f2f9bed8a55b9c64ce6be95e85c3",
            "train_SHUFFLE.npy": "d69422583ca8666747df13db2c2e76279c423469c16db17ddb7b18db70582bd0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "c8d6c052b2146f17b0ed405217cdfffc18201bf5ae6fb11f39ce08184e1e589b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee84125e17391b35f690f8e1d39c3a4134359335ba1410566b58e1c0543649a3",
            "train_PAIR.npy": "26836fb2a20fec8d04a2ef2f1d78aa663cc92e1eb43c2d2cdc94c1f731b4ff09",
            "train_MULT.npy": "d8f020c801b8e4cd50be8d3617916c94c40800645e3e78162b5105a49f85ffd1",
            "train_stats.npy": "a10b1effe2eddae30042fc2518662562b20dc1552963a4ad5dd7efe7196361dd",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "3883cf9146c812eb211cf038429849bbbabf5812e9c3f2b3653c66736ce9d61f",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      }
    ],
    "PAIR": [
      {
        "training_wall_seconds": 153.09366989787668,
        "peak_GPU_allocated_bytes": 619521536,
        "peak_RAM_bytes": 2108325888,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 15.795205255970359,
          "peak_RAM_bytes": 902889472,
          "cache_bytes": 64427648,
          "splits": {
            "train": {
              "unique_candidates": 221906,
              "scheduled_candidates": 368640,
              "seconds": 14.183778360951692,
              "matching_calls": 443812,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.841769642662257,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "5934ca9442f47764750218d1a7e727e6ac6bfdefd616b000d69b9b9ee0ed4615",
            "train_ZERO.npy": "3c0b8886779a30c21c794234b696745490afb46b7fd402fcb9dfeac6dcc166d4",
            "train_GRAPH.npy": "27c592b1207e8e5fafb6b2851bd57bdfef759cfb5c53d442897dba1d88264038",
            "train_SHUFFLE.npy": "cf24a677a36ed6c4cdb9753a5ebe12ea47857a0b0e7313fe463e21d8313403c0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "63cbe0705abdffe23ee7418df08679ede75f197423133a21f4f83fb88295900b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "77b859dbcaf6b91813302cd33ff6b8bb4b2f4f6c37d389e43a273e249154cdef",
            "train_PAIR.npy": "749579c99f82fd0149c17f688435d37f53786eed489d152d257cf1603869a01f",
            "train_MULT.npy": "1fff5000e9761d908d628ccbb38379bb5fce7ef1187f5f4fe76a74f1c01ea4b3",
            "train_stats.npy": "84bd68a6b24c661346f2309836eaf41f9dfcbcea86a7a2567b1283edc586e02d",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "bce4e9fa26336817cb23273d233290f4cc637e6e7c73ca2da6dfe4998ae6c298",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 148.11345415515825,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2110984192,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 16.167618271894753,
          "peak_RAM_bytes": 902516736,
          "cache_bytes": 64433648,
          "splits": {
            "train": {
              "unique_candidates": 221931,
              "scheduled_candidates": 368640,
              "seconds": 14.529059403110296,
              "matching_calls": 443862,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8486464349552989,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "26cabf5448c06e4b85a12ab1f901519eb95f07dcc17aba11a4a11d96d64018a7",
            "train_ZERO.npy": "2cc4ae63c89b837f244a382967bb211ab007b5d88f8129f9dc687bc25bfa2fb8",
            "train_GRAPH.npy": "f25dec1a3ceeed2d7f9fdaf18adbd0735ad94a53c91794fc9849b2787a736ebc",
            "train_SHUFFLE.npy": "82b0f0b9611f4c332e4b39b97ca113aba13622f1ea79a2f7f3e5f0f24c2bffb7",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "9bf0f7cae29fa3bc8efbf594942a2d3a1aa12e5cb14acc8acfaca7acd33be6fd",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee57cfd63a6556f948b2905e7054838a99670bc48cb0c665f09f72e25f81b4ab",
            "train_PAIR.npy": "acefc2253d7b65ec34878f2168d399e3683253a6498bc40b8eef962c5e082128",
            "train_MULT.npy": "31bfb6f7d9527a7948dc00ea29b56d127413267d825185e95a10dfaf08c84d26",
            "train_stats.npy": "5d915f241011a8f7b695f480e9e90ea2a1ac710a8276316192a2a65b911556f8",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "f91f653b4f5da2cf50dc7a766963589b21b3b4e76619749281ff9133d7d56d22",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 133.03515138011426,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2111741952,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 15.86525362310931,
          "peak_RAM_bytes": 902352896,
          "cache_bytes": 64432208,
          "splits": {
            "train": {
              "unique_candidates": 221925,
              "scheduled_candidates": 368640,
              "seconds": 14.271154765039682,
              "matching_calls": 443850,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8418885841965675,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "dfcf3491c7088d58591e4971bab393e045061bb5fd78eb9c4ac524d20a7fc30e",
            "train_ZERO.npy": "415b8ca12a0f09f8980c9f57e346f2093381b86e63a8f40531a37bd556725499",
            "train_GRAPH.npy": "1141601d820f36e47310ebd31dc47ffbc271f2f9bed8a55b9c64ce6be95e85c3",
            "train_SHUFFLE.npy": "d69422583ca8666747df13db2c2e76279c423469c16db17ddb7b18db70582bd0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "c8d6c052b2146f17b0ed405217cdfffc18201bf5ae6fb11f39ce08184e1e589b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee84125e17391b35f690f8e1d39c3a4134359335ba1410566b58e1c0543649a3",
            "train_PAIR.npy": "26836fb2a20fec8d04a2ef2f1d78aa663cc92e1eb43c2d2cdc94c1f731b4ff09",
            "train_MULT.npy": "d8f020c801b8e4cd50be8d3617916c94c40800645e3e78162b5105a49f85ffd1",
            "train_stats.npy": "a10b1effe2eddae30042fc2518662562b20dc1552963a4ad5dd7efe7196361dd",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "3883cf9146c812eb211cf038429849bbbabf5812e9c3f2b3653c66736ce9d61f",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      }
    ],
    "HDP": [
      {
        "training_wall_seconds": 154.42711126618087,
        "peak_GPU_allocated_bytes": 619521536,
        "peak_RAM_bytes": 2122313728,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 15.795205255970359,
          "peak_RAM_bytes": 902889472,
          "cache_bytes": 64427648,
          "splits": {
            "train": {
              "unique_candidates": 221906,
              "scheduled_candidates": 368640,
              "seconds": 14.183778360951692,
              "matching_calls": 443812,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.841769642662257,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "5934ca9442f47764750218d1a7e727e6ac6bfdefd616b000d69b9b9ee0ed4615",
            "train_ZERO.npy": "3c0b8886779a30c21c794234b696745490afb46b7fd402fcb9dfeac6dcc166d4",
            "train_GRAPH.npy": "27c592b1207e8e5fafb6b2851bd57bdfef759cfb5c53d442897dba1d88264038",
            "train_SHUFFLE.npy": "cf24a677a36ed6c4cdb9753a5ebe12ea47857a0b0e7313fe463e21d8313403c0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "63cbe0705abdffe23ee7418df08679ede75f197423133a21f4f83fb88295900b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "77b859dbcaf6b91813302cd33ff6b8bb4b2f4f6c37d389e43a273e249154cdef",
            "train_PAIR.npy": "749579c99f82fd0149c17f688435d37f53786eed489d152d257cf1603869a01f",
            "train_MULT.npy": "1fff5000e9761d908d628ccbb38379bb5fce7ef1187f5f4fe76a74f1c01ea4b3",
            "train_stats.npy": "84bd68a6b24c661346f2309836eaf41f9dfcbcea86a7a2567b1283edc586e02d",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "bce4e9fa26336817cb23273d233290f4cc637e6e7c73ca2da6dfe4998ae6c298",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 122.30299107078463,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2125385728,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 16.167618271894753,
          "peak_RAM_bytes": 902516736,
          "cache_bytes": 64433648,
          "splits": {
            "train": {
              "unique_candidates": 221931,
              "scheduled_candidates": 368640,
              "seconds": 14.529059403110296,
              "matching_calls": 443862,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8486464349552989,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "26cabf5448c06e4b85a12ab1f901519eb95f07dcc17aba11a4a11d96d64018a7",
            "train_ZERO.npy": "2cc4ae63c89b837f244a382967bb211ab007b5d88f8129f9dc687bc25bfa2fb8",
            "train_GRAPH.npy": "f25dec1a3ceeed2d7f9fdaf18adbd0735ad94a53c91794fc9849b2787a736ebc",
            "train_SHUFFLE.npy": "82b0f0b9611f4c332e4b39b97ca113aba13622f1ea79a2f7f3e5f0f24c2bffb7",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "9bf0f7cae29fa3bc8efbf594942a2d3a1aa12e5cb14acc8acfaca7acd33be6fd",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee57cfd63a6556f948b2905e7054838a99670bc48cb0c665f09f72e25f81b4ab",
            "train_PAIR.npy": "acefc2253d7b65ec34878f2168d399e3683253a6498bc40b8eef962c5e082128",
            "train_MULT.npy": "31bfb6f7d9527a7948dc00ea29b56d127413267d825185e95a10dfaf08c84d26",
            "train_stats.npy": "5d915f241011a8f7b695f480e9e90ea2a1ac710a8276316192a2a65b911556f8",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "f91f653b4f5da2cf50dc7a766963589b21b3b4e76619749281ff9133d7d56d22",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 101.9379717069678,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2115977216,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 15.86525362310931,
          "peak_RAM_bytes": 902352896,
          "cache_bytes": 64432208,
          "splits": {
            "train": {
              "unique_candidates": 221925,
              "scheduled_candidates": 368640,
              "seconds": 14.271154765039682,
              "matching_calls": 443850,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8418885841965675,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "dfcf3491c7088d58591e4971bab393e045061bb5fd78eb9c4ac524d20a7fc30e",
            "train_ZERO.npy": "415b8ca12a0f09f8980c9f57e346f2093381b86e63a8f40531a37bd556725499",
            "train_GRAPH.npy": "1141601d820f36e47310ebd31dc47ffbc271f2f9bed8a55b9c64ce6be95e85c3",
            "train_SHUFFLE.npy": "d69422583ca8666747df13db2c2e76279c423469c16db17ddb7b18db70582bd0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "c8d6c052b2146f17b0ed405217cdfffc18201bf5ae6fb11f39ce08184e1e589b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee84125e17391b35f690f8e1d39c3a4134359335ba1410566b58e1c0543649a3",
            "train_PAIR.npy": "26836fb2a20fec8d04a2ef2f1d78aa663cc92e1eb43c2d2cdc94c1f731b4ff09",
            "train_MULT.npy": "d8f020c801b8e4cd50be8d3617916c94c40800645e3e78162b5105a49f85ffd1",
            "train_stats.npy": "a10b1effe2eddae30042fc2518662562b20dc1552963a4ad5dd7efe7196361dd",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "3883cf9146c812eb211cf038429849bbbabf5812e9c3f2b3653c66736ce9d61f",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      }
    ],
    "SHUFFLE": [
      {
        "training_wall_seconds": 67.81559998216107,
        "peak_GPU_allocated_bytes": 619521536,
        "peak_RAM_bytes": 2116931584,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 0,
          "replicate": 1,
          "wall_seconds": 15.795205255970359,
          "peak_RAM_bytes": 902889472,
          "cache_bytes": 64427648,
          "splits": {
            "train": {
              "unique_candidates": 221906,
              "scheduled_candidates": 368640,
              "seconds": 14.183778360951692,
              "matching_calls": 443812,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.841769642662257,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "5934ca9442f47764750218d1a7e727e6ac6bfdefd616b000d69b9b9ee0ed4615",
            "train_ZERO.npy": "3c0b8886779a30c21c794234b696745490afb46b7fd402fcb9dfeac6dcc166d4",
            "train_GRAPH.npy": "27c592b1207e8e5fafb6b2851bd57bdfef759cfb5c53d442897dba1d88264038",
            "train_SHUFFLE.npy": "cf24a677a36ed6c4cdb9753a5ebe12ea47857a0b0e7313fe463e21d8313403c0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "63cbe0705abdffe23ee7418df08679ede75f197423133a21f4f83fb88295900b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "77b859dbcaf6b91813302cd33ff6b8bb4b2f4f6c37d389e43a273e249154cdef",
            "train_PAIR.npy": "749579c99f82fd0149c17f688435d37f53786eed489d152d257cf1603869a01f",
            "train_MULT.npy": "1fff5000e9761d908d628ccbb38379bb5fce7ef1187f5f4fe76a74f1c01ea4b3",
            "train_stats.npy": "84bd68a6b24c661346f2309836eaf41f9dfcbcea86a7a2567b1283edc586e02d",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "bce4e9fa26336817cb23273d233290f4cc637e6e7c73ca2da6dfe4998ae6c298",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 108.38176996307448,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2114891776,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 1,
          "replicate": 1,
          "wall_seconds": 16.167618271894753,
          "peak_RAM_bytes": 902516736,
          "cache_bytes": 64433648,
          "splits": {
            "train": {
              "unique_candidates": 221931,
              "scheduled_candidates": 368640,
              "seconds": 14.529059403110296,
              "matching_calls": 443862,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8486464349552989,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "26cabf5448c06e4b85a12ab1f901519eb95f07dcc17aba11a4a11d96d64018a7",
            "train_ZERO.npy": "2cc4ae63c89b837f244a382967bb211ab007b5d88f8129f9dc687bc25bfa2fb8",
            "train_GRAPH.npy": "f25dec1a3ceeed2d7f9fdaf18adbd0735ad94a53c91794fc9849b2787a736ebc",
            "train_SHUFFLE.npy": "82b0f0b9611f4c332e4b39b97ca113aba13622f1ea79a2f7f3e5f0f24c2bffb7",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "9bf0f7cae29fa3bc8efbf594942a2d3a1aa12e5cb14acc8acfaca7acd33be6fd",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee57cfd63a6556f948b2905e7054838a99670bc48cb0c665f09f72e25f81b4ab",
            "train_PAIR.npy": "acefc2253d7b65ec34878f2168d399e3683253a6498bc40b8eef962c5e082128",
            "train_MULT.npy": "31bfb6f7d9527a7948dc00ea29b56d127413267d825185e95a10dfaf08c84d26",
            "train_stats.npy": "5d915f241011a8f7b695f480e9e90ea2a1ac710a8276316192a2a65b911556f8",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "f91f653b4f5da2cf50dc7a766963589b21b3b4e76619749281ff9133d7d56d22",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      },
      {
        "training_wall_seconds": 60.961363579146564,
        "peak_GPU_allocated_bytes": 619098624,
        "peak_RAM_bytes": 2114859008,
        "feature_preprocessing": {
          "state": "PASS",
          "dataset": "pubmed",
          "seed": 2,
          "replicate": 1,
          "wall_seconds": 15.86525362310931,
          "peak_RAM_bytes": 902352896,
          "cache_bytes": 64432208,
          "splits": {
            "train": {
              "unique_candidates": 221925,
              "scheduled_candidates": 368640,
              "seconds": 14.271154765039682,
              "matching_calls": 443850,
              "maximum_compatibility_vertices": 259,
              "maximum_compatibility_edges": 889,
              "row_column_S_M_preserved_for_every_candidate": true
            },
            "validation": {
              "unique_candidates": 46534,
              "scheduled_candidates": 46536,
              "seconds": 0.8418885841965675,
              "matching_calls": 93068,
              "maximum_compatibility_vertices": 176,
              "maximum_compatibility_edges": 759,
              "row_column_S_M_preserved_for_every_candidate": true
            }
          },
          "hashes": {
            "validation_SHUFFLE.npy": "dfcf3491c7088d58591e4971bab393e045061bb5fd78eb9c4ac524d20a7fc30e",
            "train_ZERO.npy": "415b8ca12a0f09f8980c9f57e346f2093381b86e63a8f40531a37bd556725499",
            "train_GRAPH.npy": "1141601d820f36e47310ebd31dc47ffbc271f2f9bed8a55b9c64ce6be95e85c3",
            "train_SHUFFLE.npy": "d69422583ca8666747df13db2c2e76279c423469c16db17ddb7b18db70582bd0",
            "validation_keys.npy": "af243b8bac654ab5b989f848a31ddb80212948147b46a4182eb2675778fabdac",
            "train_HDP.npy": "c8d6c052b2146f17b0ed405217cdfffc18201bf5ae6fb11f39ce08184e1e589b",
            "validation_ZERO.npy": "abb498b1784171a71c04b8a9d69cf7193faa359f7c76fec519a1b00991e805d3",
            "train_keys.npy": "ee84125e17391b35f690f8e1d39c3a4134359335ba1410566b58e1c0543649a3",
            "train_PAIR.npy": "26836fb2a20fec8d04a2ef2f1d78aa663cc92e1eb43c2d2cdc94c1f731b4ff09",
            "train_MULT.npy": "d8f020c801b8e4cd50be8d3617916c94c40800645e3e78162b5105a49f85ffd1",
            "train_stats.npy": "a10b1effe2eddae30042fc2518662562b20dc1552963a4ad5dd7efe7196361dd",
            "validation_PAIR.npy": "37c7a56ef400727eb77cb4d23f9530ae65941d718bac6e99328b0e3f8667727d",
            "validation_stats.npy": "3883cf9146c812eb211cf038429849bbbabf5812e9c3f2b3653c66736ce9d61f",
            "validation_HDP.npy": "a59c7e4c996ce63c6f48b3a63dcb98f4eb7701d4525a8ce1106af4f1a8c0c035",
            "validation_MULT.npy": "6194d7f875229525b20a7c2c1306a18fcb128552fc0bbb036c688f13c8dc0ad4",
            "validation_GRAPH.npy": "5816b74dd73c6ebcf162e50a7cfd3348eb285a85b96dd5aad1f41a73cdf909e0"
          }
        }
      }
    ]
  }
}

Complete validation metrics

{
  "cora": {
    "RAW": {
      "ce": {
        "mean": 0.3440884921671626,
        "median": 0.3688954941692698,
        "std": 0.06985928801977193,
        "wins": 3,
        "per_seed": [
          0.3981588928973903,
          0.2652110894348278,
          0.3688954941692698
        ]
      },
      "mrr": {
        "mean": 0.7322457553971463,
        "median": 0.7178533371549181,
        "std": 0.029534654559893805,
        "wins": 3,
        "per_seed": [
          0.7126662377713009,
          0.7662176912652198,
          0.7178533371549181
        ]
      },
      "hits10": {
        "mean": 0.9581749049429659,
        "median": 0.9695817490494296,
        "std": 0.023128374639917192,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9290127561961764,
        "median": 0.9321032543480461,
        "std": 0.01710910692691054,
        "wins": 3,
        "per_seed": [
          0.9105690410443984,
          0.944365973196085,
          0.9321032543480461
        ]
      }
    },
    "SHARED": {
      "ce": {
        "mean": 0.3398703706329573,
        "median": 0.3530494067932779,
        "std": 0.0703117963496296,
        "wins": 3,
        "per_seed": [
          0.40266012510826193,
          0.2639015799973318,
          0.3530494067932779
        ]
      },
      "mrr": {
        "mean": 0.7376868077963735,
        "median": 0.7268226473124412,
        "std": 0.03182297907891417,
        "wins": 3,
        "per_seed": [
          0.7127185671487253,
          0.7735192089279542,
          0.7268226473124412
        ]
      },
      "hits10": {
        "mean": 0.9569074778200254,
        "median": 0.9695817490494296,
        "std": 0.02531683695239309,
        "wins": 3,
        "per_seed": [
          0.9277566539923955,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9295650267219902,
        "median": 0.9333942951322125,
        "std": 0.017391063584367837,
        "wins": 3,
        "per_seed": [
          0.9105784383177434,
          0.9447223467160144,
          0.9333942951322125
        ]
      }
    },
    "ZERO": {
      "ce": {
        "mean": 0.3377021028129044,
        "median": 0.35277356330675114,
        "std": 0.06708548287442871,
        "wins": 3,
        "per_seed": [
          0.39596987035623604,
          0.26436287477572623,
          0.35277356330675114
        ]
      },
      "mrr": {
        "mean": 0.7359346168806846,
        "median": 0.7239997414477102,
        "std": 0.030745003520228034,
        "wins": 3,
        "per_seed": [
          0.7129464972245642,
          0.7708576119697794,
          0.7239997414477102
        ]
      },
      "hits10": {
        "mean": 0.9581749049429659,
        "median": 0.9695817490494296,
        "std": 0.023128374639917192,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.929629602856771,
        "median": 0.933100088189796,
        "std": 0.016977587080381554,
        "wins": 3,
        "per_seed": [
          0.9111849238820858,
          0.9446037964984314,
          0.933100088189796
        ]
      }
    },
    "GRAPH": {
      "ce": {
        "mean": 0.3336077870692855,
        "median": 0.3435518002942093,
        "std": 0.06603273266042474,
        "wins": 3,
        "per_seed": [
          0.39410454578304643,
          0.26316701513060087,
          0.3435518002942093
        ]
      },
      "mrr": {
        "mean": 0.7364159831415185,
        "median": 0.7245355174587714,
        "std": 0.032096313412583906,
        "wins": 3,
        "per_seed": [
          0.711953679311594,
          0.7727587526541899,
          0.7245355174587714
        ]
      },
      "hits10": {
        "mean": 0.9581749049429659,
        "median": 0.9695817490494296,
        "std": 0.023128374639917192,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9304346359399923,
        "median": 0.9344829331058712,
        "std": 0.017349284149259216,
        "wins": 3,
        "per_seed": [
          0.9114191328485304,
          0.9454018418655755,
          0.9344829331058712
        ]
      }
    },
    "MULT": {
      "ce": {
        "mean": 0.33362626559785574,
        "median": 0.3441263024533763,
        "std": 0.06651899401127283,
        "wins": 3,
        "per_seed": [
          0.3942707726164198,
          0.26248172172377116,
          0.3441263024533763
        ]
      },
      "mrr": {
        "mean": 0.7351063084478134,
        "median": 0.7249157455956535,
        "std": 0.029594427339763182,
        "wins": 3,
        "per_seed": [
          0.711953679311594,
          0.7684495004361925,
          0.7249157455956535
        ]
      },
      "hits10": {
        "mean": 0.9569074778200254,
        "median": 0.9657794676806084,
        "std": 0.022279335654305406,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.973384030418251,
          0.9657794676806084
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9304989711190466,
        "median": 0.9344814873715104,
        "std": 0.017426777973037696,
        "wins": 3,
        "per_seed": [
          0.9114256386531538,
          0.9455897873324755,
          0.9344814873715104
        ]
      }
    },
    "PAIR": {
      "ce": {
        "mean": 0.33482542587349645,
        "median": 0.34694726778297746,
        "std": 0.06636723595951183,
        "wins": 3,
        "per_seed": [
          0.3942962202972403,
          0.26323278954027163,
          0.34694726778297746
        ]
      },
      "mrr": {
        "mean": 0.737335827977713,
        "median": 0.726534595693591,
        "std": 0.03217263702865218,
        "wins": 3,
        "per_seed": [
          0.711953679311594,
          0.7735192089279542,
          0.726534595693591
        ]
      },
      "hits10": {
        "mean": 0.9581749049429659,
        "median": 0.9695817490494296,
        "std": 0.023128374639917192,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9302476542959996,
        "median": 0.9340282496494094,
        "std": 0.017262402514734324,
        "wins": 3,
        "per_seed": [
          0.9114082898408247,
          0.9453064233977648,
          0.9340282496494094
        ]
      }
    },
    "HDP": {
      "ce": {
        "mean": 0.33561830994037334,
        "median": 0.3485965271101699,
        "std": 0.06665431643292236,
        "wins": 3,
        "per_seed": [
          0.39482906671652696,
          0.26342933599442325,
          0.3485965271101699
        ]
      },
      "mrr": {
        "mean": 0.7374414469046249,
        "median": 0.725900882132121,
        "std": 0.032816979826891565,
        "wins": 3,
        "per_seed": [
          0.711953679311594,
          0.7744697792701596,
          0.725900882132121
        ]
      },
      "hits10": {
        "mean": 0.9581749049429659,
        "median": 0.9695817490494296,
        "std": 0.023128374639917192,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9301030808599228,
        "median": 0.9337412713787968,
        "std": 0.017261824267907833,
        "wins": 3,
        "per_seed": [
          0.9113121485058335,
          0.945255822695138,
          0.9337412713787968
        ]
      }
    },
    "SHUFFLE": {
      "ce": {
        "mean": 0.33554954250266694,
        "median": 0.348619636519068,
        "std": 0.06679795838753823,
        "wins": 3,
        "per_seed": [
          0.3948464537407856,
          0.26318253724814716,
          0.348619636519068
        ]
      },
      "mrr": {
        "mean": 0.7368077333431547,
        "median": 0.7239997414477103,
        "std": 0.033167743076710325,
        "wins": 3,
        "per_seed": [
          0.711953679311594,
          0.7744697792701596,
          0.7239997414477103
        ]
      },
      "hits10": {
        "mean": 0.9581749049429659,
        "median": 0.9695817490494296,
        "std": 0.023128374639917192,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.930115851513443,
        "median": 0.9337463314490595,
        "std": 0.017279797928693337,
        "wins": 3,
        "per_seed": [
          0.9113092570371121,
          0.9452919660541571,
          0.9337463314490595
        ]
      }
    }
  },
  "pubmed": {
    "RAW": {
      "ce": {
        "mean": 0.12894384267341333,
        "median": 0.12355135887695168,
        "std": 0.010073750581323142,
        "wins": 3,
        "per_seed": [
          0.12355135887695168,
          0.12271420704316653,
          0.14056596210012182
        ]
      },
      "mrr": {
        "mean": 0.9205148929990988,
        "median": 0.9237472227431615,
        "std": 0.0056482581330103395,
        "wins": 3,
        "per_seed": [
          0.9238045260495623,
          0.9237472227431615,
          0.9139929302045728
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9886917026292753,
        "median": 0.9890612323485904,
        "std": 0.0007451313890729774,
        "wins": 3,
        "per_seed": [
          0.9890612323485904,
          0.9891798468473458,
          0.9878340286918895
        ]
      }
    },
    "SHARED": {
      "ce": {
        "mean": 0.12712971726507777,
        "median": 0.12083102745006635,
        "std": 0.011734510116958394,
        "wins": 3,
        "per_seed": [
          0.11988947085984637,
          0.12083102745006635,
          0.1406686534853206
        ]
      },
      "mrr": {
        "mean": 0.921859532531915,
        "median": 0.9251679865962356,
        "std": 0.0057755980566050105,
        "wins": 3,
        "per_seed": [
          0.9251679865962356,
          0.9252200967904938,
          0.915190514209016
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9887033321006399,
        "median": 0.98898086121284,
        "std": 0.0007001944196934266,
        "wins": 3,
        "per_seed": [
          0.98898086121284,
          0.9892222189866282,
          0.9879069161024515
        ]
      }
    },
    "ZERO": {
      "ce": {
        "mean": 0.1318200581848542,
        "median": 0.12978700319900588,
        "std": 0.008320366077233538,
        "wins": 3,
        "per_seed": [
          0.12978700319900588,
          0.12470464204617547,
          0.14096852930938122
        ]
      },
      "mrr": {
        "mean": 0.9207207226103886,
        "median": 0.9226776044352759,
        "std": 0.005792683939287857,
        "wins": 3,
        "per_seed": [
          0.9226776044352759,
          0.9252815187720422,
          0.9142030446238478
        ]
      },
      "hits10": {
        "mean": 0.9989470517448856,
        "median": 0.9990974729241877,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9887437543985976,
        "median": 0.9890660433147832,
        "std": 0.0007352843120845011,
        "wins": 3,
        "per_seed": [
          0.9890660433147832,
          0.9892628601962752,
          0.9879023596847346
        ]
      }
    },
    "GRAPH": {
      "ce": {
        "mean": 0.12365056362087486,
        "median": 0.12748024371449565,
        "std": 0.008712592363259131,
        "wins": 3,
        "per_seed": [
          0.12748024371449565,
          0.11367908479143836,
          0.12979236235669053
        ]
      },
      "mrr": {
        "mean": 0.9282782880142989,
        "median": 0.9262275442668043,
        "std": 0.004955220472980074,
        "wins": 3,
        "per_seed": [
          0.9262275442668043,
          0.9339296784242634,
          0.9246776413518292
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9986462093862816,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.989758934447862,
        "median": 0.9895495174168176,
        "std": 0.0005328921174228121,
        "wins": 3,
        "per_seed": [
          0.9895495174168176,
          0.99036472418349,
          0.9893625617432782
        ]
      }
    },
    "MULT": {
      "ce": {
        "mean": 0.12390533944108606,
        "median": 0.1261394025750487,
        "std": 0.010152825901457557,
        "wins": 3,
        "per_seed": [
          0.1261394025750487,
          0.11282153330956235,
          0.13275508243864714
        ]
      },
      "mrr": {
        "mean": 0.9292639553921141,
        "median": 0.9285606566518119,
        "std": 0.005685540448025994,
        "wins": 3,
        "per_seed": [
          0.9285606566518119,
          0.9352684269200514,
          0.9239627826044794
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9986462093862816,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9897444183967817,
        "median": 0.9896486742300826,
        "std": 0.0005253242963883287,
        "wins": 3,
        "per_seed": [
          0.9896486742300826,
          0.9903110297280038,
          0.989273551232259
        ]
      }
    },
    "PAIR": {
      "ce": {
        "mean": 0.12481414951362506,
        "median": 0.1258687757892078,
        "std": 0.009078998766181266,
        "wins": 3,
        "per_seed": [
          0.1258687757892078,
          0.11525389437665873,
          0.13331977837500864
        ]
      },
      "mrr": {
        "mean": 0.927359166856008,
        "median": 0.9280906180161596,
        "std": 0.005319455636791747,
        "wins": 3,
        "per_seed": [
          0.9280906180161596,
          0.9322750454519407,
          0.9217118370999238
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9986462093862816,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9896154658359291,
        "median": 0.9894950593159041,
        "std": 0.0005408877221341201,
        "wins": 3,
        "per_seed": [
          0.9894950593159041,
          0.9902064103044481,
          0.9891449278874349
        ]
      }
    },
    "HDP": {
      "ce": {
        "mean": 0.12463142491718322,
        "median": 0.12578978343449224,
        "std": 0.008625433215036381,
        "wins": 3,
        "per_seed": [
          0.12578978343449224,
          0.1154853470186424,
          0.13261914429841504
        ]
      },
      "mrr": {
        "mean": 0.9258754290568371,
        "median": 0.9244805097129103,
        "std": 0.0048035912983114045,
        "wins": 3,
        "per_seed": [
          0.9244805097129103,
          0.9312220971968266,
          0.921923680260774
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9986462093862816,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9894695976803641,
        "median": 0.9893178681218966,
        "std": 0.0005445371463693219,
        "wins": 3,
        "per_seed": [
          0.9893178681218966,
          0.9900739076408529,
          0.9890170172783432
        ]
      }
    },
    "SHUFFLE": {
      "ce": {
        "mean": 0.1257337375596662,
        "median": 0.12889140642352925,
        "std": 0.009738202054038003,
        "wins": 3,
        "per_seed": [
          0.12889140642352925,
          0.11480854422413417,
          0.13350126203133517
        ]
      },
      "mrr": {
        "mean": 0.9259887767333616,
        "median": 0.9245268895765285,
        "std": 0.0049712349461300855,
        "wins": 3,
        "per_seed": [
          0.9245268895765285,
          0.9315270419512297,
          0.9219123986723264
        ]
      },
      "hits10": {
        "mean": 0.9989470517448856,
        "median": 0.9990974729241877,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9894889535464645,
        "median": 0.9893080578236391,
        "std": 0.0005795800433021051,
        "wins": 3,
        "per_seed": [
          0.9893080578236391,
          0.990137407303627,
          0.9890213955121271
        ]
      }
    }
  }
}

Exact maximum matching is a classical combinatorial object, not a novelty claim. Hyperedges are resources; ordinary support nodes may be shared. Low probeR2 and geometric bottlenecks do not imply predictive success. No test, K3, max-flow, path-GNN or rescue.

TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
HISTORICAL_RESULTS_MODIFIED: NO
