# V30B predeclared protocol

{
  "task": "PBD_V30B",
  "version": "PBD_EXACT_FINAL5_75X3_V1",
  "workspace": "DCDLP-main",
  "backbone": "Unmodified NCNC jointly trained from scratch; frozen R-HSPE definition with jointly trained weights",
  "settings": {
    "cora": {
      "xdp": 0.7,
      "tdp": 0.3,
      "pt": 0.75,
      "preedp": 0.4,
      "predp": 0.05,
      "gnndp": 0.05,
      "scale": 4.3,
      "offset": 2.8,
      "alpha": 1.0,
      "gnnlr": 0.0043,
      "prelr": 0.0024,
      "batch": 1152,
      "twolayerlin": false
    },
    "citeseer": {
      "xdp": 0.4,
      "tdp": 0.0,
      "pt": 0.75,
      "preedp": 0.0,
      "predp": 0.55,
      "gnndp": 0.75,
      "scale": 6.5,
      "offset": 4.4,
      "alpha": 0.4,
      "gnnlr": 0.0085,
      "prelr": 0.0078,
      "batch": 384,
      "twolayerlin": true
    },
    "pubmed": {
      "xdp": 0.3,
      "tdp": 0.0,
      "pt": 0.5,
      "preedp": 0.0,
      "predp": 0.05,
      "gnndp": 0.1,
      "scale": 5.3,
      "offset": 0.5,
      "alpha": 0.3,
      "gnnlr": 0.0097,
      "prelr": 0.002,
      "batch": 2048,
      "twolayerlin": false
    }
  },
  "layout": {
    "A0": [
      "R"
    ],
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
      "PBDS"
    ]
  },
  "architecture": "Three independently initialized 75parameter templates R/GRAPH/X; 6\u21928 ReLU, mean/max concatenation with two count slots,18\u21921 zero head. R frozen pooling; other slots one 2feature padded token; count slots zero. A0 lower capacity reference75; A1-A4 exactly225 added parameters",
  "architecture_authorization": "User explicitly selected three75parameter slots on 2026-10-06; actual V30A had75+199, so new architecture is authorized correction, not an unchanged V30A three-slot claim",
  "initialization": "PAPER-SPRINT slot rule3100100+100*seed+slot; identical slot weights for A1-A4",
  "epochs": 5,
  "checkpoint": "fixed final, validation once",
  "datasets": [
    "cora",
    "pubmed"
  ],
  "phase_A_seeds": [
    0,
    1,
    2
  ],
  "phase_B_seeds": [
    8,
    9,
    10,
    11,
    12
  ],
  "inner_seeds": [
    13,
    14,
    15
  ],
  "inner_split_seed": 300216,
  "sampler": "official unmodified negative sampler, fixed paired full schedules; no val/test labels filtered",
  "mask": "individual target masked in structural graph; original NCNC batch-positive mask retained",
  "PBD": "log1p((Du+Dv)/2),log1p(abs(Du-Dv)); Du=P3\u00b2/sum(cu\u00b2), zero whenP3=0; all simple exactly3hop paths",
  "static": "log1p(exact simple P3),log1p(exact simple P4), from same masked graph",
  "scalers": "each feature separately standardized on that seed actual train occurrences across5epochs only; shuffled PBD uses REAL scaler",
  "shuffle": "deterministic derangement within exact GRAPH vector,exact P3 and unordered floor(log2(masked endpoint degree+1)) buckets; no labels or frequency strata; singletons unchanged; unique feature marginal preserved, scheduled marginal shift audited",
  "shuffle_power": "VALID iff informative(P3>0) candidate eligible fraction>=.8 and changed fraction among eligible informative>=.1, both train scheduled and validation; otherwise WEAK, never loosened",
  "phase_B_gate": "positive MEAN A3-A1 OR A3-A2 MRR on EITHER dataset; no additional wins gate. If triggered run both datasets, onlyA1-A4, seeds8-12",
  "inner_gate": "same nominated dataset/contrast from PhaseA, independent meanMRR>0 and at least3/5 wins; one10percent originalTRAIN holdout, all qualifying datasets, fixedseeds13-15 A1-A4",
  "performance_reporting": "REPLICATED if same preregistered contrast positive mean and majority independent wins; preserves narrower claim if other comparisons fail. Structural SUPPORTED requires inner MRR gains over A1,A2,A4 plus effective shuffle; prior statistic novelty separate",
  "test_opened": false,
  "innovation1_modified": false,
  "no_sweeps": true,
  "workers": 6,
  "threads_CPU_preprocessing": 24,
  "minimum_disk_free_bytes": 2147483648,
  "repeat_tolerance": 5e-06
}

R definition frozen. Trainable weights jointly learned. Approved three75parameter slots supersede nonexistent V30A three-slot structure. Capacity-sensitive A1-A4 identical shapes and initialization. A0 reference has lower capacity. No test accessed. All new files isolated. Historical SCREEN common/path caches verified then reused read only.
