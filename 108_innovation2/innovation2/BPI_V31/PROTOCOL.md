# V31 preregistered protocol

{
  "task": "BPI_V31",
  "workspace": "DCDLP-main",
  "stage": "STRUCTURAL_PRECHECK",
  "populations": "V30B original sealed SCREEN train-scheduled candidate union (seeds0-2) and canonical validation scoring candidates; no link labels used by motifs or controls",
  "validation_gate_denominator": "All validation scoring occurrences, positive and negative candidates pooled before analysis; also report unique-candidate rate",
  "gate": "At least one dataset validation occurrence fraction (C4>0 OR final rewired C4!=C4) >=0.05; otherwise STOP without training",
  "feature": [
    "log1p(C4)",
    "log1p(C4)/(1+log1p(P3))"
  ],
  "C4": "All binary K2,2 patterns with four distinct underlying graph vertices; cross edges correspond exactly to target-masked simple three-hop paths",
  "rewiring": "Canonical endpoint orientation; fixed key-seeded binary double-edge swaps, min(2000,max(32,10*P3)) attempted when P3>=4, no self-labelled cross edge or duplicate edge; final realization, not maximizing C4 change; no mixing claim",
  "preserves": [
    "P3",
    "every labeled left/right branch degree including isolated vertices",
    "PBD",
    "BCR"
  ],
  "model": "Verified V30B R/GRAPH/X three75parameter slots,225 added; identical paired initialization3100100+100*seed+slot; settings unchanged",
  "layout": {
    "A1": [
      "R",
      "G",
      "G"
    ],
    "A2": [
      "R",
      "G",
      "PATH"
    ],
    "A3": [
      "R",
      "G",
      "PBD"
    ],
    "A4": [
      "R",
      "G",
      "BPI"
    ],
    "A5": [
      "R",
      "G",
      "BPI_REWIRED"
    ]
  },
  "phase_A": {
    "datasets": [
      "cora",
      "pubmed"
    ],
    "seeds": [
      0,
      1,
      2
    ],
    "epochs": 5,
    "checkpoint": "final"
  },
  "phase_B_gate": "A4-A1 or A4-A3 meanMRR>0 and>=2/3 wins; if triggered both datasets all5arms seeds3-7 on same original protocol",
  "replication_gate": "Same nominated contrast meanMRR>0 and>=3/5 wins on new seeds; then one new10% originalTRAIN-derived split seed310031/310032, both controls and BPI, seeds0-2 for qualifying datasets",
  "mechanism_reporting": "Requires original, independent-seed and new-inner comparisons favorable to A4 over A1/A2/A3/A5; report actual rewiring change coverage, weak controls yield unresolved mechanism",
  "test_opened": false,
  "innovation1_modified": false,
  "no_tuning": true
}
