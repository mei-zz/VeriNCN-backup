# Degree-sequence counterexample

{
  "two_K22_edges": [
    [
      2,
      6
    ],
    [
      2,
      7
    ],
    [
      3,
      6
    ],
    [
      3,
      7
    ],
    [
      4,
      8
    ],
    [
      4,
      9
    ],
    [
      5,
      8
    ],
    [
      5,
      9
    ]
  ],
  "eight_cycle_edges": [
    [
      2,
      6
    ],
    [
      2,
      7
    ],
    [
      3,
      6
    ],
    [
      3,
      8
    ],
    [
      4,
      7
    ],
    [
      4,
      9
    ],
    [
      5,
      8
    ],
    [
      5,
      9
    ]
  ],
  "P3": 8,
  "left_degrees": [
    2,
    2,
    2,
    2
  ],
  "right_degrees": [
    2,
    2,
    2,
    2
  ],
  "PBD": [
    1.6094379124341003,
    0.0
  ],
  "BCR": [
    0.14285714285714285,
    0.0
  ],
  "C4": [
    2,
    0
  ]
}

Attach u to all four left vertices and v to all four right vertices, all eight branch vertices disjoint from u,v. Same8 legal simple3hop paths; both sides have degrees2,2,2,2; Dmean4 and BCRmean1/7. Two K2,2 blocks give C4=2; an8-cycle gives C4=0. This proves C4 is not determined by the full degree sequences, hence also not by P3/PBD/BCR. Endpoint reversal transposes the binary cross matrix. Disallowing every diagonal by underlying node ID ensures a K2,2 contains four distinct underlying vertices. Target-edge removal is inherited from exact3hop path construction and independently checked by DFS.
