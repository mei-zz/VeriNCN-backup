# Method Dependency Map

| Component | Structural input | Dependency / relation | Interpretation |
|---|---|---|---|
| NCN/NCNC | Training-visible graph and common-neighbor structure | Candidate-pair predictor with common-neighbor completion | Strong host; used for V34A |
| R-HSPE (I1) | Raw-star hyperedge-pair rank tokens for a candidate | Under the raw-star assumptions, H=I+A and HHᵀ=I+2A+A²; graph-derived | Frozen; evaluate encoding bias beyond simpler controls, not independent observations |
| GRAPH | Classical graph/common-neighbor statistics | Deterministic function of visible graph | V28 signal replicated; not a novel mechanism by itself |
| PBD/BCR/BPI | Length-three paths, branch concentration/collision, C4 | Functions of visible graph; BCR algebraically linked to PBD; BPI failed feasibility | Historical controls/failures; no acronym-only rerun |
| DSR (I2) | Candidate router over R/G/P branch representations | Candidate-conditioned mixture/residual routing | Frozen; generic candidate MoE overlaps Link-MoE |
| I3-A (rejected at precheck) | R-HSPE tokens grouped by shared support | Exact flat-signature/group distinction appears only in two Cora training contexts and nowhere in discovery/confirmation | No training; coverage gate failed |

| I3-E1 (rejected at precheck) | Maximum packing of internally vertex-disjoint exclusive 3-hop paths | Exact toy witness exists, but real validation coverage and conditional rewiring controls failed | No training; high path/connectivity prior-art risk |

| I3-E2 (rejected at precheck) | Cross-support raw-star center co-incidence | CSIC varies under incidence rewiring, but no exact-control variation bucket in discovery/confirmation and sparse coverage | No training; treated as higher-order motif-like statistic |

Information flow: training-positive split → visible graph → NCNC and graph-derived features → candidate score. Candidate statistics are computed from this visible graph. Validation labels evaluate a frozen model only; they must not fit feature transforms. Confirmation is sealed until the predeclared gate.

