# V30C preregistered protocol

{
  "id": "BCR_V30C_NEW_INNER_FINAL5_V1",
  "workspace": "DCDLP-main",
  "datasets": [
    "cora",
    "pubmed"
  ],
  "new_inner_split_seed": 300330,
  "inner_fraction": 0.1,
  "primary_seeds": [
    0,
    1,
    2
  ],
  "replication_seeds": [
    3,
    4,
    5,
    6,
    7
  ],
  "epochs": 5,
  "checkpoint": "fixed final5 only",
  "backbone_settings": {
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
      "BCR"
    ],
    "A5": [
      "R",
      "G",
      "BCRS"
    ],
    "A6": [
      "R",
      "G",
      "TRANS"
    ]
  },
  "capacity": "Three unchanged75parameter templates,225 added params each arm. All branches initialized with3100100+100*seed+slot, head zero. R definition unchanged, weights jointly trained",
  "BCR": "mean/absolute difference of finite distinct-path first/last-branch collision fractions; P3<2 zero",
  "precheck_gate": {
    "scope": "PER_DATASET; failed datasets stop before any neural training, passing datasets continue; all failed => STRUCTURAL_INFORMATION_INSUFFICIENT",
    "information_population": "actual used train candidate occurrences from seeds0-2 all5epochs, weighted by scheduled occurrences; no link labels",
    "minimum_P3_ge2_weight_fraction": 0.005,
    "minimum_exact_GRAPH_P3_conditional_RMS": 0.02,
    "minimum_informative_weight_in_strata_with_RMS_ge_002": 0.1,
    "stratum_RMS": "sqrt(var(Cmean)+var(Cbalance)); condition on exactP3 and both exact float32GRAPH coordinates",
    "validation_diagnostics": "pooled structural candidates only; not used for gate thresholds or input design"
  },
  "probes": {
    "input_sets": [
      "log1pP3",
      "GRAPH",
      "GRAPH+log1pP3",
      "GRAPH+log1pP3+log1p(sorted masked endpoint degrees)"
    ],
    "models": "weighted linearRidge alpha1 all occupied train rows and fixed nonlinear ExtraTrees32 max_depth12 min_samples_leaf16 random_state300331",
    "forest_train_cap": 100000,
    "forest_subsample": "fixed RNG300331 selecting only train candidates, no validation outcome use",
    "targets": "two structural BCR coordinates, no link labels",
    "probe_result_is_not_gate": true
  },
  "static": "log1p(exact simple P3/P4)",
  "A6_transform": "t/(1+t) coordinatewise for t=log1p(P3/P4), inverse t=y/(1-y), fixed constant1, no fit",
  "feature_scaling": "separate actual train occurrence standardization for each seed; shuffledBCR uses realBCR train scaler",
  "shuffle": "deterministic cycles within exactGRAPH/P3 and unordered log2(degree+1) buckets; then unmatched singletons may cycle within exactGRAPH/P3. No P3-only fallback. Entire BCR vector moves; candidate/R/GRAPH unchanged; labels never used",
  "shuffle_power": "IDENTIFIABLE iff eligible informative(P3>=2) mass>=.8 and changed fraction among eligible informative>=.1 in train scheduled AND validation unique. Otherwise SHUFFLE_NOT_IDENTIFIABLE; training allowed, mechanism inference limited",
  "replication_gate": "A4-A1 or A4-A3 positive mean MRR and at least2/3 wins on either passing dataset; run all6arms seeds3-7 on same predeclared inner split for passing datasets; no hyperparameter tuning",
  "replication_report": "new seeds only, positive mean plus>=3/5 wins on nominated contrast; no broad cross-split generalization claim",
  "conditional_structure_gate": "requires replicated A4 gains over A1/A2/A3/A5/A6 and identifiable shuffle; scientific interpretation still limited by exact(P3,PBD) equivalence",
  "workers_GPU": 6,
  "threads_CPU_preprocessing": 24,
  "minimum_disk_free_bytes": 2147483648,
  "test_opened": false,
  "innovation1_modified": false,
  "stop_after": "Stable server startup; supervisor writes final reports automatically and terminates after finite protocol"
}
