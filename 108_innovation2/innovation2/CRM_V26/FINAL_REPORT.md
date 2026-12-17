# V26 final report

FINAL_STATUS: CRM_REJECTED_NO_GAIN

{
  "final_status": "CRM_REJECTED_NO_GAIN",
  "gates": {
    "RAW": false,
    "SHARED": false,
    "MEAN": false,
    "CONTEXT": false,
    "CAPACITY": false,
    "SHUFFLE": false
  },
  "ranking_gain_both_datasets": false,
  "surviving_structure": "NONE",
  "meta_conclusion_for_review": "CHRI_DERIVED_STRUCTURAL_SEARCH_EXHAUSTED",
  "no_rescue": true
}

| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|
| cora | SHARED_vs_RAW | 0.004218121534 | 2/3 | 0.005441052399 |
| cora | MOM2_vs_RAW | 0.04525253746 | 2/3 | 0.008272558124 |
| cora | MOM2_vs_SHARED | 0.04103441593 | 2/3 | 0.002831505725 |
| cora | MOM2_vs_MEAN | -0.00281765313 | 1/3 | -0.002882171769 |
| cora | MOM2_vs_CONTEXT | -0.005417826921 | 1/3 | -0.002674378335 |
| cora | MOM2_vs_CAPACITY | -0.004146839651 | 1/3 | -0.003436695625 |
| cora | MOM2_vs_SHUFFLE | -0.01445817094 | 0/3 | 0.002080137026 |
| pubmed | SHARED_vs_RAW | 0.001814125408 | 2/3 | 0.001344639533 |
| pubmed | MOM2_vs_RAW | -0.005812092129 | 0/3 | 8.891508779e-05 |
| pubmed | MOM2_vs_SHARED | -0.007626217538 | 0/3 | -0.001255724445 |
| pubmed | MOM2_vs_MEAN | 0.006999104192 | 3/3 | 0.0001785220479 |
| pubmed | MOM2_vs_CONTEXT | 0.00299976297 | 2/3 | -0.006188115727 |
| pubmed | MOM2_vs_CAPACITY | 0.002568075173 | 2/3 | -0.0004684155011 |
| pubmed | MOM2_vs_SHUFFLE | -0.006093786593 | 0/3 | -0.0004192533913 |

# V26 source precondition audit, before CRM implementation

1. Underlying member representation z_w is the fixed16-dimensional projected and standardized raw attribute vector used by chri_features.build_structure. Projection seed18018; normalization fitted on training-incident nodes only.
2. It is a fixed raw-feature projection, not a learned embedding or GNN output. Frozen NCNC features belong to the separate B branch, not H.
3. Canonical structure caches retain aggregated33d descriptors, not member vectors. Memberships can be reconstructed from the immutable training adjacency and z_w from cached projection/normalization plus x.
4. YES: training raw-star members are sorted unique {center and training neighbors}, with the exact canonical training-visible target masking applied before focal endpoint exclusion.
5. YES: local moments require neither adjacency mutation nor new upstream encoder.
6. Canonical H aggregates mean16, max16 and log1p(actual cardinality), then shared MLP33->32 ReLU->16 ReLU. There is no attention or sum-only feature.
7. NO: no explicit member second raw moment, context variance or covariance is present. MLP nonlinearities are not an explicit second-order member-statistic cache.
8. d=16 in Cora and PubMed.
9. Canonical RAW comparator input is [h_e+h_f,abs(h_e-h_f),h_e*h_f],48d, then48->32 ReLU->16 ReLU. Learned hyperedge latent dimension16 happens to equal member projection dimension16; these vectors are not interchangeable. CRM-CAPACITY duplicates the actual learned-h48d pair feature to96d.
10. YES: CRM uses exactly the original fixed member attributes with no new node encoder. Preserve frozen normalization/projection reconstruction bit identity.

SOURCE_PRECONDITION: PASS. CANONICAL_H_ALREADY_HAS_MOM2: NO.

Parameter constraint requires a user decision before implementation/training: SHARED total30529 includes encoder1616, canonical relation2096 and385->64->32->1 decoder26817. A96->h->16 CRM branch adds113h+16 trainable parameters; even h=1 adds129. Thus unchanged decoder and a positive-width branch cannot satisfy the requirement not to exceed SHARED. Two concrete arithmetic options submitted: decoder385->58->66->1 plus h=4 yields30529 exactly; decoder385->63->32->1 plus h=3 yields30466(-0.206%). No validation or width sweep is used to select dimensions.

Sources inspected: CHRI_V18/scripts/chri_features.py, CHRI_V18_1R/scripts/deterministic_aggregation.py, ERDR_V21/scripts/erdr21.py, MERI_V22/scripts/meri22.py and completed V18.1C through V25 reports. V24 primary classification remains unset by user instruction, with its multipath/multistage structural gates failed. RER_V25 ended RER_REJECTED_DUP_BASELINE. Innovation1 remains FINAL_FROZEN.


# V26 leakage audit

Canonical x/train/validation candidates only; test arrays never loaded. Node projection, normalization, membership and H/RAW caches immutable. No new upstream node encoder. Canonical membership masking uses training-visible edge keys, not supplied labels. Remove focal endpoint after masking. Same moment logic for positive/negative candidates. Local statistics do not mutate global adjacency. Learned H and canonical phi remain trained by original optimizer.

Shuffle eligible contexts originate from training-visible hyperedges of candidates in the same dataset/seed/split. Matching uses actual context cardinality and optional mean member incidence-degree bin only. Different sorted composition hash required, no arbitrary-size fallback. Keep original endpoint anchor, Z and RAW unchanged. A donor member set may include an original anchor node as a foreign member; the original anchor representation and exact donor cardinality remain unchanged, and no label is consulted. Exact-size control coverage and optional degree-bucket mismatches reported explicitly.

Train-only linear probes, validation-only evaluation; moments/collision diagnostics use no tuning. All prior results/source and Innovation1 frozen. No causal or novelty claims from moment identities.


02_CONTEXT_VALIDITY.json

{
  "state": "PASS",
  "datasets": {
    "cora": [
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 0,
        "splits": {
          "train": {
            "scheduled_candidates": 34560,
            "incident_hyperedges": 471084,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998496918683301,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 5523,
            "incident_hyperedges": 50104,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9995613650320203,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      },
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 1,
        "splits": {
          "train": {
            "scheduled_candidates": 34560,
            "incident_hyperedges": 475574,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998497069285106,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 5523,
            "incident_hyperedges": 50104,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9995613650320203,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      },
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 2,
        "splits": {
          "train": {
            "scheduled_candidates": 34560,
            "incident_hyperedges": 476777,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998496466696737,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 5523,
            "incident_hyperedges": 50104,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9995613650320203,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      }
    ],
    "pubmed": [
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 0,
        "splits": {
          "train": {
            "scheduled_candidates": 368640,
            "incident_hyperedges": 7022272,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9999375971144906,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 46536,
            "incident_hyperedges": 484151,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998924233785513,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      },
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 1,
        "splits": {
          "train": {
            "scheduled_candidates": 368640,
            "incident_hyperedges": 7026763,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9999375971144906,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 46536,
            "incident_hyperedges": 484151,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998924233785513,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      },
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 2,
        "splits": {
          "train": {
            "scheduled_candidates": 368640,
            "incident_hyperedges": 7022021,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9999375971144906,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 46536,
            "incident_hyperedges": 484151,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998924233785513,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      }
    ]
  }
}

03_MOMENT_SANITY.json

{
  "state": "PASS",
  "datasets": {
    "cora": {
      "state": "PASS",
      "dataset": "cora",
      "seconds": 1.3745346157811582,
      "contexts": 20572,
      "valid_contexts": 19965,
      "sanity_samples": 301,
      "float64_max_error": 5.329070518200751e-15,
      "float32_q_max_error": 3.887264867330487e-06,
      "float64_tolerance": 1e-10,
      "float32_abs_relative_tolerance": 1e-05,
      "member_order_bit_identity": "canonical sorted member IDs before aggregation",
      "identical_member_zero_case": true,
      "empty_moments_zero": true,
      "statistics": "float64 sums/squared sums; float32 cached means and centered second moments; nonnegative clamp only floating roundoff",
      "bytes": 11931484,
      "node_and_full_RAW_reconstruction_bit_exact": true
    },
    "pubmed": {
      "state": "PASS",
      "dataset": "pubmed",
      "seconds": 11.863450833130628,
      "contexts": 168995,
      "valid_contexts": 160249,
      "sanity_samples": 2481,
      "float64_max_error": 1.0658141036401503e-14,
      "float32_q_max_error": 3.67963082226197e-06,
      "float64_tolerance": 1e-10,
      "float32_abs_relative_tolerance": 1e-05,
      "member_order_bit_identity": "canonical sorted member IDs before aggregation",
      "identical_member_zero_case": true,
      "empty_moments_zero": true,
      "statistics": "float64 sums/squared sums; float32 cached means and centered second moments; nonnegative clamp only floating roundoff",
      "bytes": 95118419,
      "node_and_full_RAW_reconstruction_bit_exact": true
    }
  },
  "same_member_zero_case": "direct zero displacements, exact zero mu/q",
  "permutation": "sorted unique member IDs ensure exact order-invariant aggregation"
}

04_BASELINE_REPRODUCTION.json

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

05_PARAMETER_AUDIT.json

{
  "state": "PASS",
  "counts": {
    "Z": 26385,
    "RAW": 28481,
    "SHARED": 30529,
    "CAPACITY": 30529,
    "MEAN": 30529,
    "MOM2": 30529,
    "CONTEXT": 30529,
    "SHUFFLE": 30529
  },
  "psi": [
    96,
    4,
    16
  ],
  "CRM_decoder": [
    385,
    58,
    66,
    1
  ],
  "historical_SHARED_decoder": [
    385,
    64,
    32,
    1
  ],
  "user_approved_exact_matching": true,
  "canonical_encoder_relation_unchanged": true
}

07_SWAP_INVARIANCE.json

{
  "state": "PASS",
  "datasets": {
    "cora": {
      "state": "PASS",
      "checks": {
        "pooled_max_error": 0.0,
        "logit_max_error": 0.0,
        "shared_CRM_initial_state": true,
        "shuffle_preserves_Z": true,
        "shuffle_preserves_RAW": true
      },
      "tolerance": 1e-06
    },
    "pubmed": {
      "state": "PASS",
      "checks": {
        "pooled_max_error": 0.0,
        "logit_max_error": 0.0,
        "shared_CRM_initial_state": true,
        "shuffle_preserves_Z": true,
        "shuffle_preserves_RAW": true
      },
      "tolerance": 1e-06
    }
  }
}

08_DETERMINISM_PRECHECK.json

{
  "state": "PASS",
  "pairs": [
    {
      "arm": "SHARED",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      }
    },
    {
      "arm": "CAPACITY",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      }
    },
    {
      "arm": "MOM2",
      "pass": true,
      "checks": {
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
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      }
    }
  ]
}

11_MOMENT_DIAGNOSTICS.json

{
  "cora": [
    {
      "seed": 0,
      "moments": {
        "train": {
          "incident_hyperedges": {
            "mu": {
              "count": 93522,
              "mean": 4.223780155181885,
              "quantiles": [
                0.8492395877838135,
                3.5617659091949463,
                4.210579872131348,
                4.851253509521484,
                5.931052207946777,
                9.178152084350586
              ]
            },
            "q": {
              "count": 93522,
              "mean": 9.76522445678711,
              "quantiles": [
                0.29788967967033386,
                7.225950241088867,
                9.247457504272461,
                11.721084594726562,
                16.230783462524414,
                41.21816635131836
              ]
            },
            "m": {
              "count": 93522,
              "mean": 2.354937791824341,
              "quantiles": [
                0.5887659788131714,
                1.758644938468933,
                2.21504282951355,
                2.7896058559417725,
                4.054477691650391,
                7.130290508270264
              ]
            },
            "var": {
              "count": 93522,
              "mean": 2.9956600666046143,
              "quantiles": [
                0.0,
                2.3641417026519775,
                3.163271188735962,
                3.8545353412628174,
                4.9163947105407715,
                11.253714561462402
              ]
            },
            "q_mu_ratio": {
              "count": 93522,
              "mean": 2.260707378387451,
              "quantiles": [
                0.35077226161956787,
                2.0093841552734375,
                2.235588550567627,
                2.485903739929199,
                2.960238456726074,
                5.107466220855713
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 6912,
              "mean": 4.194657376432723,
              "quantiles": [
                0.0,
                3.737314283847809,
                4.221573352813721,
                4.677811145782471,
                5.422860646247864,
                7.931934833526611
              ]
            },
            "max_mu": {
              "count": 6912,
              "mean": 5.467515519182025,
              "quantiles": [
                0.0,
                4.8547210693359375,
                5.460777759552002,
                6.072229981422424,
                7.242982387542725,
                9.178152084350586
              ]
            },
            "mean_q": {
              "count": 6912,
              "mean": 9.570369641037864,
              "quantiles": [
                0.0,
                7.8662049770355225,
                9.36799144744873,
                11.04423189163208,
                14.152471399307249,
                33.276126861572266
              ]
            },
            "max_q": {
              "count": 6912,
              "mean": 14.414905949047318,
              "quantiles": [
                0.0,
                11.12786054611206,
                13.614954471588135,
                16.61890983581543,
                23.707740783691406,
                41.21816635131836
              ]
            }
          }
        },
        "validation": {
          "incident_hyperedges": {
            "mu": {
              "count": 50104,
              "mean": 4.180723190307617,
              "quantiles": [
                0.8492395877838135,
                3.4680964946746826,
                4.159931659698486,
                4.849177718162537,
                5.944000720977783,
                8.861458778381348
              ]
            },
            "q": {
              "count": 50104,
              "mean": 9.5635986328125,
              "quantiles": [
                0.29788967967033386,
                6.962642192840576,
                9.006671905517578,
                11.52529239654541,
                16.330947875976562,
                41.21816635131836
              ]
            },
            "m": {
              "count": 50104,
              "mean": 2.35151743888855,
              "quantiles": [
                0.5887659788131714,
                1.732596755027771,
                2.215521216392517,
                2.819228768348694,
                4.081960678100586,
                6.796320915222168
              ]
            },
            "var": {
              "count": 50104,
              "mean": 2.995007038116455,
              "quantiles": [
                0.0,
                2.366699457168579,
                3.201017141342163,
                3.871537685394287,
                4.945865154266357,
                11.171392440795898
              ]
            },
            "q_mu_ratio": {
              "count": 50104,
              "mean": 2.23302960395813,
              "quantiles": [
                0.35077226161956787,
                1.9837533235549927,
                2.2147371768951416,
                2.460622549057007,
                2.9352777004241943,
                4.883639812469482
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 5523,
              "mean": 4.223294873740953,
              "quantiles": [
                0.0,
                3.7420151233673096,
                4.222309112548828,
                4.693638324737549,
                5.418247175216674,
                7.9548258781433105
              ]
            },
            "max_mu": {
              "count": 5523,
              "mean": 5.4261138664301205,
              "quantiles": [
                0.0,
                4.794483184814453,
                5.403725624084473,
                5.995566129684448,
                7.155611991882324,
                8.861458778381348
              ]
            },
            "mean_q": {
              "count": 5523,
              "mean": 9.634966504286753,
              "quantiles": [
                0.0,
                7.8951780796051025,
                9.358867645263672,
                11.100795269012451,
                14.288030815124502,
                25.393484115600586
              ]
            },
            "max_q": {
              "count": 5523,
              "mean": 14.071055772359358,
              "quantiles": [
                0.0,
                10.90623950958252,
                13.304024696350098,
                16.30817985534668,
                23.06130027770996,
                41.21816635131836
              ]
            }
          }
        }
      }
    },
    {
      "seed": 1,
      "moments": {
        "train": {
          "incident_hyperedges": {
            "mu": {
              "count": 93772,
              "mean": 4.222991466522217,
              "quantiles": [
                0.8492395877838135,
                3.5628139972686768,
                4.211782932281494,
                4.850039005279541,
                5.940323829650879,
                9.178152084350586
              ]
            },
            "q": {
              "count": 93772,
              "mean": 9.775362968444824,
              "quantiles": [
                0.29788967967033386,
                7.21718168258667,
                9.265480041503906,
                11.762421607971191,
                16.272482109069824,
                41.21816635131836
              ]
            },
            "m": {
              "count": 93772,
              "mean": 2.356671094894409,
              "quantiles": [
                0.5887659788131714,
                1.7618186473846436,
                2.2165138721466064,
                2.795529365539551,
                4.044059753417969,
                7.130290508270264
              ]
            },
            "var": {
              "count": 93772,
              "mean": 2.9946441650390625,
              "quantiles": [
                0.0,
                2.36020565032959,
                3.1595847606658936,
                3.8645827174186707,
                4.923903465270996,
                11.253714561462402
              ]
            },
            "q_mu_ratio": {
              "count": 93772,
              "mean": 2.262559413909912,
              "quantiles": [
                0.35077226161956787,
                2.0115862488746643,
                2.239272952079773,
                2.489645481109619,
                2.960238456726074,
                4.883639812469482
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 6912,
              "mean": 4.179577585827145,
              "quantiles": [
                0.0,
                3.7411113381385803,
                4.209043741226196,
                4.6521220207214355,
                5.385588836669922,
                7.931934833526611
              ]
            },
            "max_mu": {
              "count": 6912,
              "mean": 5.4627951747668835,
              "quantiles": [
                0.0,
                4.846434593200684,
                5.4535722732543945,
                6.071818828582764,
                7.296257090568543,
                9.178152084350586
              ]
            },
            "mean_q": {
              "count": 6912,
              "mean": 9.534462276190796,
              "quantiles": [
                0.0,
                7.837431788444519,
                9.37801742553711,
                11.017326593399048,
                14.157478141784667,
                33.276126861572266
              ]
            },
            "max_q": {
              "count": 6912,
              "mean": 14.431018860665736,
              "quantiles": [
                0.0,
                11.129996299743652,
                13.651148796081543,
                16.613155364990234,
                23.76658821105957,
                41.21816635131836
              ]
            }
          }
        },
        "validation": {
          "incident_hyperedges": {
            "mu": {
              "count": 50104,
              "mean": 4.180723190307617,
              "quantiles": [
                0.8492395877838135,
                3.4680964946746826,
                4.159931659698486,
                4.849177718162537,
                5.944000720977783,
                8.861458778381348
              ]
            },
            "q": {
              "count": 50104,
              "mean": 9.5635986328125,
              "quantiles": [
                0.29788967967033386,
                6.962642192840576,
                9.006671905517578,
                11.52529239654541,
                16.330947875976562,
                41.21816635131836
              ]
            },
            "m": {
              "count": 50104,
              "mean": 2.35151743888855,
              "quantiles": [
                0.5887659788131714,
                1.732596755027771,
                2.215521216392517,
                2.819228768348694,
                4.081960678100586,
                6.796320915222168
              ]
            },
            "var": {
              "count": 50104,
              "mean": 2.995007038116455,
              "quantiles": [
                0.0,
                2.366699457168579,
                3.201017141342163,
                3.871537685394287,
                4.945865154266357,
                11.171392440795898
              ]
            },
            "q_mu_ratio": {
              "count": 50104,
              "mean": 2.23302960395813,
              "quantiles": [
                0.35077226161956787,
                1.9837533235549927,
                2.2147371768951416,
                2.460622549057007,
                2.9352777004241943,
                4.883639812469482
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 5523,
              "mean": 4.223294873740953,
              "quantiles": [
                0.0,
                3.7420151233673096,
                4.222309112548828,
                4.693638324737549,
                5.418247175216674,
                7.9548258781433105
              ]
            },
            "max_mu": {
              "count": 5523,
              "mean": 5.4261138664301205,
              "quantiles": [
                0.0,
                4.794483184814453,
                5.403725624084473,
                5.995566129684448,
                7.155611991882324,
                8.861458778381348
              ]
            },
            "mean_q": {
              "count": 5523,
              "mean": 9.634966504286753,
              "quantiles": [
                0.0,
                7.8951780796051025,
                9.358867645263672,
                11.100795269012451,
                14.288030815124502,
                25.393484115600586
              ]
            },
            "max_q": {
              "count": 5523,
              "mean": 14.071055772359358,
              "quantiles": [
                0.0,
                10.90623950958252,
                13.304024696350098,
                16.30817985534668,
                23.06130027770996,
                41.21816635131836
              ]
            }
          }
        }
      }
    },
    {
      "seed": 2,
      "moments": {
        "train": {
          "incident_hyperedges": {
            "mu": {
              "count": 95440,
              "mean": 4.237602710723877,
              "quantiles": [
                0.8492395877838135,
                3.583725929260254,
                4.22150182723999,
                4.856727242469788,
                5.9387593269348145,
                9.178152084350586
              ]
            },
            "q": {
              "count": 95440,
              "mean": 9.83243179321289,
              "quantiles": [
                0.29788967967033386,
                7.273619651794434,
                9.326591491699219,
                11.804835319519043,
                16.318620491027836,
                41.21816635131836
              ]
            },
            "m": {
              "count": 95440,
              "mean": 2.356982469558716,
              "quantiles": [
                0.5887659788131714,
                1.7618186473846436,
                2.217522621154785,
                2.7919795513153076,
                4.036164283752441,
                7.130290508270264
              ]
            },
            "var": {
              "count": 95440,
              "mean": 2.996549129486084,
              "quantiles": [
                0.0,
                2.36020565032959,
                3.1637156009674072,
                3.8636115193367004,
                4.965851783752441,
                11.253714561462402
              ]
            },
            "q_mu_ratio": {
              "count": 95440,
              "mean": 2.2697253227233887,
              "quantiles": [
                0.35077226161956787,
                2.0171902179718018,
                2.246711492538452,
                2.495884418487549,
                2.9646217823028564,
                4.883639812469482
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 6912,
              "mean": 4.202405238489586,
              "quantiles": [
                0.0,
                3.7526771426200867,
                4.233927011489868,
                4.679127812385559,
                5.391053342819213,
                7.931934833526611
              ]
            },
            "max_mu": {
              "count": 6912,
              "mean": 5.470268437552646,
              "quantiles": [
                0.0,
                4.8603856563568115,
                5.460948467254639,
                6.073568820953369,
                7.179801487922667,
                9.178152084350586
              ]
            },
            "mean_q": {
              "count": 6912,
              "mean": 9.604370567050797,
              "quantiles": [
                0.0,
                7.896260499954224,
                9.407594680786133,
                11.116492509841919,
                14.146845769882201,
                33.276126861572266
              ]
            },
            "max_q": {
              "count": 6912,
              "mean": 14.437666076390693,
              "quantiles": [
                0.0,
                11.198636054992676,
                13.656296730041504,
                16.643685817718506,
                23.609535217285156,
                41.21816635131836
              ]
            }
          }
        },
        "validation": {
          "incident_hyperedges": {
            "mu": {
              "count": 50104,
              "mean": 4.180723190307617,
              "quantiles": [
                0.8492395877838135,
                3.4680964946746826,
                4.159931659698486,
                4.849177718162537,
                5.944000720977783,
                8.861458778381348
              ]
            },
            "q": {
              "count": 50104,
              "mean": 9.5635986328125,
              "quantiles": [
                0.29788967967033386,
                6.962642192840576,
                9.006671905517578,
                11.52529239654541,
                16.330947875976562,
                41.21816635131836
              ]
            },
            "m": {
              "count": 50104,
              "mean": 2.35151743888855,
              "quantiles": [
                0.5887659788131714,
                1.732596755027771,
                2.215521216392517,
                2.819228768348694,
                4.081960678100586,
                6.796320915222168
              ]
            },
            "var": {
              "count": 50104,
              "mean": 2.995007038116455,
              "quantiles": [
                0.0,
                2.366699457168579,
                3.201017141342163,
                3.871537685394287,
                4.945865154266357,
                11.171392440795898
              ]
            },
            "q_mu_ratio": {
              "count": 50104,
              "mean": 2.23302960395813,
              "quantiles": [
                0.35077226161956787,
                1.9837533235549927,
                2.2147371768951416,
                2.460622549057007,
                2.9352777004241943,
                4.883639812469482
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 5523,
              "mean": 4.223294873740953,
              "quantiles": [
                0.0,
                3.7420151233673096,
                4.222309112548828,
                4.693638324737549,
                5.418247175216674,
                7.9548258781433105
              ]
            },
            "max_mu": {
              "count": 5523,
              "mean": 5.4261138664301205,
              "quantiles": [
                0.0,
                4.794483184814453,
                5.403725624084473,
                5.995566129684448,
                7.155611991882324,
                8.861458778381348
              ]
            },
            "mean_q": {
              "count": 5523,
              "mean": 9.634966504286753,
              "quantiles": [
                0.0,
                7.8951780796051025,
                9.358867645263672,
                11.100795269012451,
                14.288030815124502,
                25.393484115600586
              ]
            },
            "max_q": {
              "count": 5523,
              "mean": 14.071055772359358,
              "quantiles": [
                0.0,
                10.90623950958252,
                13.304024696350098,
                16.30817985534668,
                23.06130027770996,
                41.21816635131836
              ]
            }
          }
        }
      }
    }
  ],
  "pubmed": [
    {
      "seed": 0,
      "moments": {
        "train": {
          "incident_hyperedges": {
            "mu": {
              "count": 1403832,
              "mean": 3.977372646331787,
              "quantiles": [
                0.9498332142829895,
                3.0528459548950195,
                3.7861201763153076,
                4.695443034172058,
                6.337382793426514,
                18.174121856689453
              ]
            },
            "q": {
              "count": 1403832,
              "mean": 9.125587463378906,
              "quantiles": [
                0.8833141922950745,
                5.818222999572754,
                7.905956268310547,
                11.020236015319824,
                18.239139556884766,
                124.80848693847656
              ]
            },
            "m": {
              "count": 1403832,
              "mean": 2.3264548778533936,
              "quantiles": [
                0.613696277141571,
                1.6165517568588257,
                2.099968671798706,
                2.7498953342437744,
                4.31959342956543,
                15.94720458984375
              ]
            },
            "var": {
              "count": 1403832,
              "mean": 2.8420121669769287,
              "quantiles": [
                0.0,
                1.9483397006988525,
                2.9043571949005127,
                3.9317574501037598,
                5.404616832733154,
                31.576051712036133
              ]
            },
            "q_mu_ratio": {
              "count": 1403832,
              "mean": 2.1936914920806885,
              "quantiles": [
                0.5790671706199646,
                1.851646065711975,
                2.156689167022705,
                2.4829970002174377,
                3.057230234146118,
                7.711329460144043
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 73728,
              "mean": 4.003928883937381,
              "quantiles": [
                0.0,
                3.3571743965148926,
                3.8785624504089355,
                4.506684064865112,
                5.738839817047118,
                15.864357948303223
              ]
            },
            "max_mu": {
              "count": 73728,
              "mean": 5.765798509457252,
              "quantiles": [
                0.0,
                4.6933934688568115,
                5.536144256591797,
                6.588079929351807,
                8.544628143310547,
                18.174121856689453
              ]
            },
            "mean_q": {
              "count": 73728,
              "mean": 9.088310633721347,
              "quantiles": [
                0.0,
                6.580587863922119,
                8.27630090713501,
                10.54180908203125,
                16.069870376586913,
                102.65909576416016
              ]
            },
            "max_q": {
              "count": 73728,
              "mean": 16.02281075778107,
              "quantiles": [
                0.0,
                10.42732286453247,
                13.955513000488281,
                18.96867561340332,
                31.606266021728516,
                124.80848693847656
              ]
            }
          }
        },
        "validation": {
          "incident_hyperedges": {
            "mu": {
              "count": 484151,
              "mean": 3.9731736183166504,
              "quantiles": [
                0.9498332142829895,
                3.0432627201080322,
                3.7642886638641357,
                4.673764228820801,
                6.3599958419799805,
                18.174121856689453
              ]
            },
            "q": {
              "count": 484151,
              "mean": 9.047809600830078,
              "quantiles": [
                0.8833141922950745,
                5.715512752532959,
                7.765598297119141,
                10.838181495666504,
                18.272945404052734,
                121.14482116699219
              ]
            },
            "m": {
              "count": 484151,
              "mean": 2.3824048042297363,
              "quantiles": [
                0.613696277141571,
                1.6228150129318237,
                2.1299214363098145,
                2.8497427701950073,
                4.501969337463379,
                15.94720458984375
              ]
            },
            "var": {
              "count": 484151,
              "mean": 2.7374706268310547,
              "quantiles": [
                0.0,
                1.7714916467666626,
                2.819974422454834,
                3.8483316898345947,
                5.395371913909912,
                31.576051712036133
              ]
            },
            "q_mu_ratio": {
              "count": 484151,
              "mean": 2.171279191970825,
              "quantiles": [
                0.5790671706199646,
                1.825126051902771,
                2.129873275756836,
                2.4599769115448,
                3.064075231552124,
                7.2173590660095215
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 46536,
              "mean": 3.9885275060570646,
              "quantiles": [
                0.0,
                3.361536741256714,
                3.8799102306365967,
                4.4969329833984375,
                5.679965615272522,
                14.242463111877441
              ]
            },
            "max_mu": {
              "count": 46536,
              "mean": 5.499244557350019,
              "quantiles": [
                0.0,
                4.4748854637146,
                5.2987847328186035,
                6.270388126373291,
                8.213147163391113,
                18.174121856689453
              ]
            },
            "mean_q": {
              "count": 46536,
              "mean": 8.989599617046652,
              "quantiles": [
                0.0,
                6.529699921607971,
                8.205721378326416,
                10.466080665588379,
                15.839494228363037,
                88.84275817871094
              ]
            },
            "max_q": {
              "count": 46536,
              "mean": 14.618107391936643,
              "quantiles": [
                0.0,
                9.53785514831543,
                12.734156608581543,
                17.362030029296875,
                28.698495864868164,
                121.14482116699219
              ]
            }
          }
        }
      }
    },
    {
      "seed": 1,
      "moments": {
        "train": {
          "incident_hyperedges": {
            "mu": {
              "count": 1405149,
              "mean": 3.974170684814453,
              "quantiles": [
                0.9498332142829895,
                3.0505099296569824,
                3.7845699787139893,
                4.692091464996338,
                6.331183433532715,
                18.174121856689453
              ]
            },
            "q": {
              "count": 1405149,
              "mean": 9.114401817321777,
              "quantiles": [
                0.8833141922950745,
                5.811596870422363,
                7.901159286499023,
                11.012429237365723,
                18.22698974609375,
                124.80848693847656
              ]
            },
            "m": {
              "count": 1405149,
              "mean": 2.3266756534576416,
              "quantiles": [
                0.613696277141571,
                1.6161441802978516,
                2.098989248275757,
                2.749833822250366,
                4.321763038635254,
                15.94720458984375
              ]
            },
            "var": {
              "count": 1405149,
              "mean": 2.8437137603759766,
              "quantiles": [
                0.0,
                1.9475607872009277,
                2.9037232398986816,
                3.9356141090393066,
                5.406986236572266,
                31.576051712036133
              ]
            },
            "q_mu_ratio": {
              "count": 1405149,
              "mean": 2.1932363510131836,
              "quantiles": [
                0.5790671706199646,
                1.850834608078003,
                2.156182289123535,
                2.4827046394348145,
                3.05692720413208,
                7.711329460144043
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 73728,
              "mean": 3.995288616667191,
              "quantiles": [
                0.0,
                3.353248119354248,
                3.872859239578247,
                4.494464755058289,
                5.72614221572876,
                15.618090629577637
              ]
            },
            "max_mu": {
              "count": 73728,
              "mean": 5.753419251244243,
              "quantiles": [
                0.0,
                4.687807202339172,
                5.522647857666016,
                6.577443599700928,
                8.544628143310547,
                18.174121856689453
              ]
            },
            "mean_q": {
              "count": 73728,
              "mean": 9.055417753067255,
              "quantiles": [
                0.0,
                6.562674641609192,
                8.259063720703125,
                10.508870363235474,
                16.117643260955784,
                100.70512390136719
              ]
            },
            "max_q": {
              "count": 73728,
              "mean": 15.982499510518714,
              "quantiles": [
                0.0,
                10.400497436523438,
                13.920105934143066,
                18.94038963317871,
                31.606266021728516,
                124.80848693847656
              ]
            }
          }
        },
        "validation": {
          "incident_hyperedges": {
            "mu": {
              "count": 484151,
              "mean": 3.9731736183166504,
              "quantiles": [
                0.9498332142829895,
                3.0432627201080322,
                3.7642886638641357,
                4.673764228820801,
                6.3599958419799805,
                18.174121856689453
              ]
            },
            "q": {
              "count": 484151,
              "mean": 9.047809600830078,
              "quantiles": [
                0.8833141922950745,
                5.715512752532959,
                7.765598297119141,
                10.838181495666504,
                18.272945404052734,
                121.14482116699219
              ]
            },
            "m": {
              "count": 484151,
              "mean": 2.3824048042297363,
              "quantiles": [
                0.613696277141571,
                1.6228150129318237,
                2.1299214363098145,
                2.8497427701950073,
                4.501969337463379,
                15.94720458984375
              ]
            },
            "var": {
              "count": 484151,
              "mean": 2.7374706268310547,
              "quantiles": [
                0.0,
                1.7714916467666626,
                2.819974422454834,
                3.8483316898345947,
                5.395371913909912,
                31.576051712036133
              ]
            },
            "q_mu_ratio": {
              "count": 484151,
              "mean": 2.171279191970825,
              "quantiles": [
                0.5790671706199646,
                1.825126051902771,
                2.129873275756836,
                2.4599769115448,
                3.064075231552124,
                7.2173590660095215
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 46536,
              "mean": 3.9885275060570646,
              "quantiles": [
                0.0,
                3.361536741256714,
                3.8799102306365967,
                4.4969329833984375,
                5.679965615272522,
                14.242463111877441
              ]
            },
            "max_mu": {
              "count": 46536,
              "mean": 5.499244557350019,
              "quantiles": [
                0.0,
                4.4748854637146,
                5.2987847328186035,
                6.270388126373291,
                8.213147163391113,
                18.174121856689453
              ]
            },
            "mean_q": {
              "count": 46536,
              "mean": 8.989599617046652,
              "quantiles": [
                0.0,
                6.529699921607971,
                8.205721378326416,
                10.466080665588379,
                15.839494228363037,
                88.84275817871094
              ]
            },
            "max_q": {
              "count": 46536,
              "mean": 14.618107391936643,
              "quantiles": [
                0.0,
                9.53785514831543,
                12.734156608581543,
                17.362030029296875,
                28.698495864868164,
                121.14482116699219
              ]
            }
          }
        }
      }
    },
    {
      "seed": 2,
      "moments": {
        "train": {
          "incident_hyperedges": {
            "mu": {
              "count": 1406120,
              "mean": 3.9735050201416016,
              "quantiles": [
                0.9498332142829895,
                3.0514941215515137,
                3.7843618392944336,
                4.690667152404785,
                6.326080322265625,
                18.174121856689453
              ]
            },
            "q": {
              "count": 1406120,
              "mean": 9.110867500305176,
              "quantiles": [
                0.8833141922950745,
                5.815123200416565,
                7.902499675750732,
                11.009516716003418,
                18.204544067382812,
                124.80848693847656
              ]
            },
            "m": {
              "count": 1406120,
              "mean": 2.326014280319214,
              "quantiles": [
                0.613696277141571,
                1.6167289018630981,
                2.0990078449249268,
                2.7492899894714355,
                4.31959342956543,
                15.94720458984375
              ]
            },
            "var": {
              "count": 1406120,
              "mean": 2.8453071117401123,
              "quantiles": [
                0.0,
                1.949220895767212,
                2.9047415256500244,
                3.9384374022483826,
                5.407829284667969,
                31.576051712036133
              ]
            },
            "q_mu_ratio": {
              "count": 1406120,
              "mean": 2.1931116580963135,
              "quantiles": [
                0.5790671706199646,
                1.8508800268173218,
                2.156644344329834,
                2.4829533100128174,
                3.0565202236175537,
                7.711329460144043
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 73728,
              "mean": 3.99866574894016,
              "quantiles": [
                0.0,
                3.3586313128471375,
                3.875109553337097,
                4.501520752906799,
                5.721497917175292,
                15.864357948303223
              ]
            },
            "max_mu": {
              "count": 73728,
              "mean": 5.761551210077919,
              "quantiles": [
                0.0,
                4.69430410861969,
                5.531065464019775,
                6.585748195648193,
                8.544628143310547,
                18.174121856689453
              ]
            },
            "mean_q": {
              "count": 73728,
              "mean": 9.066922917716308,
              "quantiles": [
                0.0,
                6.577464818954468,
                8.274900436401367,
                10.527591466903687,
                16.048571491241436,
                102.65909576416016
              ]
            },
            "max_q": {
              "count": 73728,
              "mean": 16.00981540659753,
              "quantiles": [
                0.0,
                10.427799701690674,
                13.96894359588623,
                18.94038963317871,
                31.606266021728516,
                124.80848693847656
              ]
            }
          }
        },
        "validation": {
          "incident_hyperedges": {
            "mu": {
              "count": 484151,
              "mean": 3.9731736183166504,
              "quantiles": [
                0.9498332142829895,
                3.0432627201080322,
                3.7642886638641357,
                4.673764228820801,
                6.3599958419799805,
                18.174121856689453
              ]
            },
            "q": {
              "count": 484151,
              "mean": 9.047809600830078,
              "quantiles": [
                0.8833141922950745,
                5.715512752532959,
                7.765598297119141,
                10.838181495666504,
                18.272945404052734,
                121.14482116699219
              ]
            },
            "m": {
              "count": 484151,
              "mean": 2.3824048042297363,
              "quantiles": [
                0.613696277141571,
                1.6228150129318237,
                2.1299214363098145,
                2.8497427701950073,
                4.501969337463379,
                15.94720458984375
              ]
            },
            "var": {
              "count": 484151,
              "mean": 2.7374706268310547,
              "quantiles": [
                0.0,
                1.7714916467666626,
                2.819974422454834,
                3.8483316898345947,
                5.395371913909912,
                31.576051712036133
              ]
            },
            "q_mu_ratio": {
              "count": 484151,
              "mean": 2.171279191970825,
              "quantiles": [
                0.5790671706199646,
                1.825126051902771,
                2.129873275756836,
                2.4599769115448,
                3.064075231552124,
                7.2173590660095215
              ]
            }
          },
          "candidate": {
            "mean_mu": {
              "count": 46536,
              "mean": 3.9885275060570646,
              "quantiles": [
                0.0,
                3.361536741256714,
                3.8799102306365967,
                4.4969329833984375,
                5.679965615272522,
                14.242463111877441
              ]
            },
            "max_mu": {
              "count": 46536,
              "mean": 5.499244557350019,
              "quantiles": [
                0.0,
                4.4748854637146,
                5.2987847328186035,
                6.270388126373291,
                8.213147163391113,
                18.174121856689453
              ]
            },
            "mean_q": {
              "count": 46536,
              "mean": 8.989599617046652,
              "quantiles": [
                0.0,
                6.529699921607971,
                8.205721378326416,
                10.466080665588379,
                15.839494228363037,
                88.84275817871094
              ]
            },
            "max_q": {
              "count": 46536,
              "mean": 14.618107391936643,
              "quantiles": [
                0.0,
                9.53785514831543,
                12.734156608581543,
                17.362030029296875,
                28.698495864868164,
                121.14482116699219
              ]
            }
          }
        }
      }
    }
  ]
}

12_NONREDUNDANCY_PROBES.json

{
  "cora": [
    {
      "seed": 0,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.21434126705628154,
          "MSE": 0.9499352974050863,
          "cosine": {
            "count": 5523,
            "mean": 0.8829715574975459,
            "quantiles": [
              0.0,
              0.929871850187945,
              0.9612376264505232,
              0.9759788427302679,
              0.9880258758814178,
              0.9969731145125554
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.27982863499258825,
          "MSE": 0.8707549106438177,
          "cosine": {
            "count": 5523,
            "mean": 0.884207390148405,
            "quantiles": [
              0.0,
              0.9299656329783279,
              0.9623766708779445,
              0.9780989775213651,
              0.9896781588939658,
              0.9974870519287797
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "mean": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.33461312151161704,
          "MSE": 0.8045153140957748,
          "cosine": {
            "count": 5523,
            "mean": 0.887750868830433,
            "quantiles": [
              0.0,
              0.936021075965402,
              0.9670734104816772,
              0.9804982175003027,
              0.9903226480449073,
              0.997693003608155
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "context": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.24126277207757174,
          "MSE": 0.9173846659328542,
          "cosine": {
            "count": 5523,
            "mean": 0.8844361435420159,
            "quantiles": [
              0.0,
              0.931445929309838,
              0.9631302268648101,
              0.9774381652728854,
              0.9888924889389852,
              0.9971715966545686
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      }
    },
    {
      "seed": 1,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.19547419547596845,
          "MSE": 0.689824833194299,
          "cosine": {
            "count": 5523,
            "mean": 0.8739545760568141,
            "quantiles": [
              0.0,
              0.9112129774293374,
              0.9570696869677471,
              0.9774497565024223,
              0.9905881613722296,
              0.9984802036586017
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.1717686661685346,
          "MSE": 0.7101506732212172,
          "cosine": {
            "count": 5523,
            "mean": 0.8716260802497472,
            "quantiles": [
              0.0,
              0.9078765663079285,
              0.9565391273351128,
              0.9769891893075939,
              0.9905813838829687,
              0.9977949990664944
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "mean": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.29233876378802437,
          "MSE": 0.6067702135630081,
          "cosine": {
            "count": 5523,
            "mean": 0.8788870700091994,
            "quantiles": [
              0.0,
              0.9180164200241505,
              0.9623589126381806,
              0.9811879856678871,
              0.9921322376252769,
              0.9991224412296797
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "context": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.20955058140925864,
          "MSE": 0.6777553128336,
          "cosine": {
            "count": 5523,
            "mean": 0.8750412996180441,
            "quantiles": [
              0.0,
              0.9120422185028207,
              0.9587419435020051,
              0.9786856873144654,
              0.991000599976029,
              0.9980802846428427
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      }
    },
    {
      "seed": 2,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.17278329201440856,
          "MSE": 0.7665357668240016,
          "cosine": {
            "count": 5523,
            "mean": 0.8681787042771594,
            "quantiles": [
              -0.07072145897526179,
              0.8986804149007794,
              0.9538342674397421,
              0.9761165452939412,
              0.9895940801187204,
              0.997940174777611
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.1806875235906661,
          "MSE": 0.7592113545460927,
          "cosine": {
            "count": 5523,
            "mean": 0.8700187964108195,
            "quantiles": [
              -0.7683180863486246,
              0.9011572666961668,
              0.956478805914747,
              0.9779270246391543,
              0.9909797541829816,
              0.9980716602399494
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "mean": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.2908426833364458,
          "MSE": 0.6571366877384411,
          "cosine": {
            "count": 5523,
            "mean": 0.8749346905884634,
            "quantiles": [
              -0.03628156197040088,
              0.9116377036972922,
              0.9601374426289261,
              0.9804393651672536,
              0.9917467322799383,
              0.9983724649441829
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "context": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.18470705976008395,
          "MSE": 0.7554866736853729,
          "cosine": {
            "count": 5523,
            "mean": 0.8696207576636966,
            "quantiles": [
              -0.07679637984642095,
              0.900700311037642,
              0.9570809702212981,
              0.9777162917337741,
              0.9905523502510187,
              0.9987959821184105
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      }
    }
  ],
  "pubmed": [
    {
      "seed": 0,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.4278274064573656,
          "MSE": 1.0317448983844513,
          "cosine": {
            "count": 46536,
            "mean": 0.8272301172972966,
            "quantiles": [
              0.0,
              0.9423352110663498,
              0.9714468168282718,
              0.9840091567206312,
              0.9924186330068775,
              0.9991257957137045
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.4624592568211545,
          "MSE": 0.9692965474188427,
          "cosine": {
            "count": 46536,
            "mean": 0.8285673323782639,
            "quantiles": [
              0.0,
              0.9439765281557478,
              0.9733458897687335,
              0.9850752434574709,
              0.9931328266581646,
              0.9993905983819742
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "mean": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.5679431801562824,
          "MSE": 0.7790873325930274,
          "cosine": {
            "count": 46536,
            "mean": 0.831700175688368,
            "quantiles": [
              0.0,
              0.9505902649863445,
              0.977558409225756,
              0.9879592831782865,
              0.9946906143032908,
              0.9991526545167281
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "context": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.4550498524084472,
          "MSE": 0.9826572279008385,
          "cosine": {
            "count": 46536,
            "mean": 0.8291809797706537,
            "quantiles": [
              0.0,
              0.9453775566185026,
              0.9744497972696149,
              0.9858617631913198,
              0.9933508036893809,
              0.9991805095886005
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      }
    },
    {
      "seed": 1,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.3449937199629137,
          "MSE": 0.7994886465287693,
          "cosine": {
            "count": 46536,
            "mean": 0.8096408352939788,
            "quantiles": [
              0.0,
              0.9034388974212114,
              0.9582211837945984,
              0.9770423649360943,
              0.9896494516668214,
              0.9989553656262479
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.3596427600748757,
          "MSE": 0.7816082969672429,
          "cosine": {
            "count": 46536,
            "mean": 0.8127331491638576,
            "quantiles": [
              0.0,
              0.9089305536960539,
              0.961591000423917,
              0.9792319742014666,
              0.990787273960481,
              0.9988702275223914
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "mean": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.46223324938586696,
          "MSE": 0.6563882281744297,
          "cosine": {
            "count": 46536,
            "mean": 0.8157944889029712,
            "quantiles": [
              -0.16989567875566958,
              0.913075029229816,
              0.9656939788280173,
              0.9829959588161092,
              0.9930710504953525,
              0.9989717669561168
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "context": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.3865274061118634,
          "MSE": 0.7487933913280185,
          "cosine": {
            "count": 46536,
            "mean": 0.8136117338313449,
            "quantiles": [
              0.0,
              0.9107351878889847,
              0.9629897495709923,
              0.9800440210791213,
              0.991179397462226,
              0.9986975445177847
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      }
    },
    {
      "seed": 2,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.21896395212166875,
          "MSE": 0.6742587569187181,
          "cosine": {
            "count": 46536,
            "mean": 0.7559531229033781,
            "quantiles": [
              -0.10653561398255133,
              0.797128106645377,
              0.8945989633777303,
              0.9405753703911632,
              0.973814886851984,
              0.9963273387502855
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.26189720214179746,
          "MSE": 0.6371950133595193,
          "cosine": {
            "count": 46536,
            "mean": 0.7646317599524375,
            "quantiles": [
              -0.15252363312032624,
              0.812046287474807,
              0.9075315398743884,
              0.9488899464282321,
              0.9776353467886634,
              0.9982954972416995
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "mean": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.3616343790919099,
          "MSE": 0.5510931424770618,
          "cosine": {
            "count": 46536,
            "mean": 0.77217525339746,
            "quantiles": [
              -0.5259962888601311,
              0.823481906586544,
              0.9211880921917044,
              0.9575329082649363,
              0.9816106026906105,
              0.9970475580674858
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "context": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.26265953283337307,
          "MSE": 0.6365369027052684,
          "cosine": {
            "count": 46536,
            "mean": 0.766659972913824,
            "quantiles": [
              -0.24525358290877472,
              0.8176647051704323,
              0.9117561446165965,
              0.9506590834417027,
              0.9781418979840305,
              0.9974245459590605
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      }
    }
  ]
}

13_RAW_COLLISION_DIAGNOSTIC.json

{
  "cora": [
    {
      "seed": 0,
      "raw_collision": {
        "train": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.08893435448408127,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              0.2011534906923771,
              0.3275696858763695,
              0.6470695734024048
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.901447296142578,
            "quantiles": [
              0.0,
              4.997158885002136,
              6.009007692337036,
              7.117391109466553,
              8.920851707458496,
              14.42679500579834
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 7.092331886291504,
            "quantiles": [
              0.0,
              4.7382858991622925,
              6.6269025802612305,
              8.868677854537964,
              13.734606504440308,
              40.900962829589844
            ]
          },
          "spearman_h_q_distance": 0.3255833375484606,
          "descriptive_only": true
        },
        "validation": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.05798441171646118,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              1.932847766283885e-07,
              0.3255188912153244,
              0.6018385291099548
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 6.1973114013671875,
            "quantiles": [
              0.0,
              5.156022548675537,
              6.15025520324707,
              7.302241086959839,
              9.604762077331543,
              14.868889808654785
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 6.755853652954102,
            "quantiles": [
              0.0,
              4.603278636932373,
              6.322024345397949,
              8.547091484069824,
              13.118510007858276,
              41.34163284301758
            ]
          },
          "spearman_h_q_distance": 0.30475714868517956,
          "descriptive_only": true
        }
      }
    },
    {
      "seed": 1,
      "raw_collision": {
        "train": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.05988795682787895,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              0.13017046824097633,
              0.21304034441709518,
              0.42341116070747375
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.986943244934082,
            "quantiles": [
              0.0,
              5.020340919494629,
              6.062366724014282,
              7.165615558624268,
              8.886388301849365,
              15.468392372131348
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 7.282416820526123,
            "quantiles": [
              0.0,
              4.8977261781692505,
              6.694210529327393,
              8.954912185668945,
              14.030782222747803,
              36.3298225402832
            ]
          },
          "spearman_h_q_distance": 0.33766466238446047,
          "descriptive_only": true
        },
        "validation": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.037506863474845886,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              1.0892841473264525e-07,
              0.20990703999996185,
              0.4414580464363098
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 6.196321487426758,
            "quantiles": [
              0.0,
              5.166003108024597,
              6.153381824493408,
              7.292543172836304,
              9.566370010375977,
              14.868889808654785
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 6.732665061950684,
            "quantiles": [
              0.0,
              4.558330535888672,
              6.322540283203125,
              8.610764026641846,
              12.713204383850098,
              36.3298225402832
            ]
          },
          "spearman_h_q_distance": 0.30112459977745903,
          "descriptive_only": true
        }
      }
    },
    {
      "seed": 2,
      "raw_collision": {
        "train": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.1145561933517456,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              0.2608209699392319,
              0.4110449254512787,
              0.7485973238945007
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.994534492492676,
            "quantiles": [
              0.0,
              5.0211979150772095,
              6.1576011180877686,
              7.2622833251953125,
              8.882673263549805,
              15.848525047302246
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 7.278775215148926,
            "quantiles": [
              0.0,
              4.8342283964157104,
              6.749330997467041,
              9.065801858901978,
              14.078749656677246,
              40.29315185546875
            ]
          },
          "spearman_h_q_distance": 0.32083384522365144,
          "descriptive_only": true
        },
        "validation": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.07298217713832855,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              2.3213642563746362e-07,
              0.40486614406108856,
              0.7782775163650513
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 6.194717884063721,
            "quantiles": [
              0.0,
              5.170393466949463,
              6.156310796737671,
              7.284899950027466,
              9.631003379821777,
              14.868889808654785
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 6.732491493225098,
            "quantiles": [
              0.0,
              4.58023738861084,
              6.318901300430298,
              8.603583812713623,
              12.94007396697998,
              40.29315185546875
            ]
          },
          "spearman_h_q_distance": 0.28656431856237774,
          "descriptive_only": true
        }
      }
    }
  ],
  "pubmed": [
    {
      "seed": 0,
      "raw_collision": {
        "train": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.16724637150764465,
            "quantiles": [
              0.0,
              0.0,
              0.16686682403087616,
              0.26612286269664764,
              0.4340275377035141,
              1.2536379098892212
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.555747032165527,
            "quantiles": [
              0.0,
              4.383502960205078,
              5.454615592956543,
              6.66283655166626,
              8.785347938537598,
              15.55794620513916
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 8.728557586669922,
            "quantiles": [
              0.0,
              5.427020072937012,
              7.677682638168335,
              10.83393907546997,
              17.587649822235107,
              113.76949310302734
            ]
          },
          "spearman_h_q_distance": 0.19414112473853146,
          "descriptive_only": true
        },
        "validation": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.16360224783420563,
            "quantiles": [
              0.0,
              0.0,
              0.15452777594327927,
              0.270201213657856,
              0.44292379170656204,
              1.0377732515335083
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.263064384460449,
            "quantiles": [
              0.451693058013916,
              4.177576661109924,
              5.17759108543396,
              6.296933650970459,
              8.223264932632446,
              12.317181587219238
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 7.65727424621582,
            "quantiles": [
              0.0,
              4.792558550834656,
              6.869818210601807,
              9.498106956481934,
              15.370929479598999,
              59.45026779174805
            ]
          },
          "spearman_h_q_distance": 0.28162769924298314,
          "descriptive_only": true
        }
      }
    },
    {
      "seed": 1,
      "raw_collision": {
        "train": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.09764133393764496,
            "quantiles": [
              0.0,
              0.0,
              0.05174330808222294,
              0.1660761758685112,
              0.3307911902666092,
              0.7209641933441162
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.260103702545166,
            "quantiles": [
              0.0,
              4.103656768798828,
              5.16778039932251,
              6.3651158809661865,
              8.266634941101074,
              12.904263496398926
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 7.639700889587402,
            "quantiles": [
              0.0,
              4.642284870147705,
              6.6967785358428955,
              9.534586906433105,
              15.464413404464722,
              57.43215560913086
            ]
          },
          "spearman_h_q_distance": 0.3072649045742474,
          "descriptive_only": true
        },
        "validation": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.09794329851865768,
            "quantiles": [
              0.0,
              0.0,
              0.054601604118943214,
              0.16791924461722374,
              0.32267238199710846,
              0.8593568801879883
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.3555908203125,
            "quantiles": [
              0.47621792554855347,
              4.279195785522461,
              5.282252311706543,
              6.308556437492371,
              8.106643438339233,
              13.94887638092041
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 7.825412750244141,
            "quantiles": [
              0.0,
              4.899875164031982,
              7.024396657943726,
              9.71803092956543,
              15.615445852279663,
              60.19912338256836
            ]
          },
          "spearman_h_q_distance": 0.2946506436919647,
          "descriptive_only": true
        }
      }
    },
    {
      "seed": 2,
      "raw_collision": {
        "train": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.2323845624923706,
            "quantiles": [
              0.0,
              0.0,
              0.26782773435115814,
              0.38097191601991653,
              0.5773637294769287,
              1.5244781970977783
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.524438858032227,
            "quantiles": [
              0.044190339744091034,
              4.368135571479797,
              5.444515228271484,
              6.724966645240784,
              8.634453058242798,
              17.398130416870117
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 8.46011734008789,
            "quantiles": [
              0.08994640409946442,
              5.130268573760986,
              7.471206188201904,
              10.765730857849121,
              17.252251625061035,
              73.15042114257812
            ]
          },
          "spearman_h_q_distance": 0.19493734074112706,
          "descriptive_only": true
        },
        "validation": {
          "label_free": true,
          "sample_size": 4096,
          "selection": "first4096 distinct hyperedge/focal-context IDs within this split, nearest other context under canonical h_e; no labels",
          "h_distance": {
            "count": 4096,
            "mean": 0.24082082509994507,
            "quantiles": [
              0.0,
              0.0,
              0.27991870045661926,
              0.39126838743686676,
              0.5675342231988907,
              1.3746862411499023
            ]
          },
          "mu_distance": {
            "count": 4096,
            "mean": 5.197007179260254,
            "quantiles": [
              0.451693058013916,
              4.1386799812316895,
              5.126543760299683,
              6.234519958496094,
              8.047899961471558,
              13.949978828430176
            ]
          },
          "q_distance": {
            "count": 4096,
            "mean": 7.625828266143799,
            "quantiles": [
              0.0,
              4.765170574188232,
              6.8598268032073975,
              9.572877883911133,
              15.081592082977295,
              57.931373596191406
            ]
          },
          "spearman_h_q_distance": 0.30594238817883707,
          "descriptive_only": true
        }
      }
    }
  ]
}

14_SHUFFLE_CONTROL_AUDIT.json

{
  "state": "PASS",
  "datasets": {
    "cora": [
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 0,
        "splits": {
          "train": {
            "scheduled_candidates": 34560,
            "incident_hyperedges": 471084,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998496918683301,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 5523,
            "incident_hyperedges": 50104,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9995613650320203,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      },
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 1,
        "splits": {
          "train": {
            "scheduled_candidates": 34560,
            "incident_hyperedges": 475574,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998497069285106,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 5523,
            "incident_hyperedges": 50104,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9995613650320203,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      },
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 2,
        "splits": {
          "train": {
            "scheduled_candidates": 34560,
            "incident_hyperedges": 476777,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998496466696737,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 5523,
            "incident_hyperedges": 50104,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9995613650320203,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      }
    ],
    "pubmed": [
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 0,
        "splits": {
          "train": {
            "scheduled_candidates": 368640,
            "incident_hyperedges": 7022272,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9999375971144906,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 46536,
            "incident_hyperedges": 484151,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998924233785513,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      },
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 1,
        "splits": {
          "train": {
            "scheduled_candidates": 368640,
            "incident_hyperedges": 7026763,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9999375971144906,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 46536,
            "incident_hyperedges": 484151,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998924233785513,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      },
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 2,
        "splits": {
          "train": {
            "scheduled_candidates": 368640,
            "incident_hyperedges": 7022021,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9999375971144906,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          },
          "validation": {
            "scheduled_candidates": 46536,
            "incident_hyperedges": 484151,
            "valid_context_fraction": 1.0,
            "both_contexts_valid_relation_pair_fraction": 1.0,
            "exact_cardinality_match": true,
            "degree_bucket_match_fraction": 0.9998924233785513,
            "changed_member_composition_fraction": 1.0,
            "uncovered_context_ids": [],
            "uncovered_scheduled_hyperedges": 0,
            "donors_same_split": true,
            "label_matching": false,
            "matching_fallback": "only exact cardinality retained when optional mean-member degree bucket has no different composition donor; explicitly counted",
            "member_order_shuffle_is_not_used": true
          }
        }
      }
    ]
  },
  "same_endpoints_Z_RAW_counts_parameters_split": true,
  "composition_changed": true,
  "exact_size_required": true
}

16_COMPUTE_AUDIT.json

{
  "cora": {
    "RAW": [
      {
        "wall_seconds": 12.765755916945636,
        "peak_GPU_allocated_bytes": 91779072,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      },
      {
        "wall_seconds": 11.90503237908706,
        "peak_GPU_allocated_bytes": 93385728,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      },
      {
        "wall_seconds": 13.470821911934763,
        "peak_GPU_allocated_bytes": 93426688,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      }
    ],
    "SHARED": [
      {
        "wall_seconds": 15.515451107174158,
        "peak_GPU_allocated_bytes": 155095552,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      },
      {
        "wall_seconds": 15.863035832066089,
        "peak_GPU_allocated_bytes": 156390912,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      },
      {
        "wall_seconds": 17.364563744980842,
        "peak_GPU_allocated_bytes": 156812800,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      }
    ],
    "MOM2": [
      {
        "wall_seconds": 15.961921252775937,
        "peak_GPU_allocated_bytes": 139704320,
        "moment_cache_bytes": 13673036,
        "preprocessing_seconds": 1.3745346157811582
      },
      {
        "wall_seconds": 17.33018719404936,
        "peak_GPU_allocated_bytes": 141909504,
        "moment_cache_bytes": 13673036,
        "preprocessing_seconds": 1.3745346157811582
      },
      {
        "wall_seconds": 18.96029475564137,
        "peak_GPU_allocated_bytes": 144549888,
        "moment_cache_bytes": 13673036,
        "preprocessing_seconds": 1.3745346157811582
      }
    ]
  },
  "pubmed": {
    "RAW": [
      {
        "wall_seconds": 76.13378674304113,
        "peak_GPU_allocated_bytes": 178194432,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      },
      {
        "wall_seconds": 93.74888583086431,
        "peak_GPU_allocated_bytes": 180102144,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      },
      {
        "wall_seconds": 91.55151430005208,
        "peak_GPU_allocated_bytes": 176257536,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      }
    ],
    "SHARED": [
      {
        "wall_seconds": 149.0618959455751,
        "peak_GPU_allocated_bytes": 615414272,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      },
      {
        "wall_seconds": 130.92071625590324,
        "peak_GPU_allocated_bytes": 615153152,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      },
      {
        "wall_seconds": 136.125446296297,
        "peak_GPU_allocated_bytes": 614793728,
        "moment_cache_bytes": 0,
        "preprocessing_seconds": 0
      }
    ],
    "MOM2": [
      {
        "wall_seconds": 173.51646508928388,
        "peak_GPU_allocated_bytes": 375615488,
        "moment_cache_bytes": 109308659,
        "preprocessing_seconds": 11.863450833130628
      },
      {
        "wall_seconds": 159.18076701415703,
        "peak_GPU_allocated_bytes": 370854400,
        "moment_cache_bytes": 109308659,
        "preprocessing_seconds": 11.863450833130628
      },
      {
        "wall_seconds": 159.0112352911383,
        "peak_GPU_allocated_bytes": 360039936,
        "moment_cache_bytes": 109308659,
        "preprocessing_seconds": 11.863450833130628
      }
    ]
  }
}

Complete validation metrics

{
  "cora": {
    "Z": {
      "ce": {
        "mean": 0.3464058238446466,
        "median": 0.3719628856389891,
        "std": 0.06973737196407541,
        "wins": 3,
        "per_seed": [
          0.3997591951791965,
          0.2674953907157541,
          0.3719628856389891
        ]
      },
      "mrr": {
        "mean": 0.7321044535923463,
        "median": 0.7227126993812005,
        "std": 0.032515163659426284,
        "wins": 3,
        "per_seed": [
          0.7053188745304014,
          0.768281786865437,
          0.7227126993812005
        ]
      },
      "hits10": {
        "mean": 0.9569074778200252,
        "median": 0.9695817490494296,
        "std": 0.021952481718236716,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.9695817490494296,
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
        "mean": 0.9275899126294535,
        "median": 0.9299086295883995,
        "std": 0.017608620823631776,
        "wins": 3,
        "per_seed": [
          0.9089368069510908,
          0.9439243013488702,
          0.9299086295883995
        ]
      }
    },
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
    "CAPACITY": {
      "ce": {
        "mean": 0.2946891150541846,
        "median": 0.2838622314005116,
        "std": 0.02757241066949594,
        "wins": 3,
        "per_seed": [
          0.2838622314005116,
          0.27417338850080303,
          0.3260317252612393
        ]
      },
      "mrr": {
        "mean": 0.7439550091460356,
        "median": 0.7373407620963507,
        "std": 0.030150588842734912,
        "wins": 3,
        "per_seed": [
          0.7373407620963507,
          0.7768635990118881,
          0.7176606663298679
        ]
      },
      "hits10": {
        "mean": 0.9645120405576679,
        "median": 0.9695817490494296,
        "std": 0.008780992687294636,
        "wins": 3,
        "per_seed": [
          0.9543726235741445,
          0.9695817490494296,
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
        "mean": 0.9359498715705975,
        "median": 0.9356742182191444,
        "std": 0.009802817540343444,
        "wins": 3,
        "per_seed": [
          0.9262877878818546,
          0.9458876086107939,
          0.9356742182191444
        ]
      }
    },
    "MEAN": {
      "ce": {
        "mean": 0.29601830157539655,
        "median": 0.2876596217362533,
        "std": 0.027613501674736567,
        "wins": 3,
        "per_seed": [
          0.2876596217362533,
          0.2735498493115488,
          0.3268454336783875
        ]
      },
      "mrr": {
        "mean": 0.7434004852906194,
        "median": 0.7397059353383147,
        "std": 0.03088412464836089,
        "wins": 3,
        "per_seed": [
          0.7397059353383147,
          0.7759657009657009,
          0.7145298195678423
        ]
      },
      "hits10": {
        "mean": 0.9670468948035488,
        "median": 0.9695817490494296,
        "std": 0.007915079845878836,
        "wins": 3,
        "per_seed": [
          0.9581749049429658,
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
        "mean": 0.9361580573185483,
        "median": 0.9354494065260448,
        "std": 0.009566972936285929,
        "wins": 3,
        "per_seed": [
          0.9269651144298747,
          0.9460596509997253,
          0.9354494065260448
        ]
      }
    },
    "MOM2": {
      "ce": {
        "mean": 0.29883595470568214,
        "median": 0.29898391167715294,
        "std": 0.014189143724498952,
        "wins": 3,
        "per_seed": [
          0.29898391167715294,
          0.2845734110639687,
          0.3129505413759247
        ]
      },
      "mrr": {
        "mean": 0.7405183135215272,
        "median": 0.7300259270891649,
        "std": 0.02981980346153562,
        "wins": 3,
        "per_seed": [
          0.7300259270891649,
          0.7741661448718037,
          0.7173628686036131
        ]
      },
      "hits10": {
        "mean": 0.9670468948035488,
        "median": 0.9695817490494296,
        "std": 0.007915079845878836,
        "wins": 3,
        "per_seed": [
          0.9581749049429658,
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
        "mean": 0.9349559291975691,
        "median": 0.9353641081987596,
        "std": 0.009851072506054812,
        "wins": 3,
        "per_seed": [
          0.9249071115673205,
          0.9445965678266274,
          0.9353641081987596
        ]
      }
    },
    "CONTEXT": {
      "ce": {
        "mean": 0.29341812778480847,
        "median": 0.2859272446567197,
        "std": 0.029758120718367472,
        "wins": 3,
        "per_seed": [
          0.2859272446567197,
          0.26812117359437154,
          0.32620596510333427
        ]
      },
      "mrr": {
        "mean": 0.7431926918563018,
        "median": 0.7387761229798805,
        "std": 0.03161038517079804,
        "wins": 3,
        "per_seed": [
          0.7387761229798805,
          0.7767791038703586,
          0.7140228487186663
        ]
      },
      "hits10": {
        "mean": 0.9670468948035488,
        "median": 0.9695817490494296,
        "std": 0.007915079845878836,
        "wins": 3,
        "per_seed": [
          0.9581749049429658,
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
        "mean": 0.9363096184707022,
        "median": 0.9354132631670257,
        "std": 0.00893949123679208,
        "wins": 3,
        "per_seed": [
          0.9278520724602062,
          0.9456635197848747,
          0.9354132631670257
        ]
      }
    },
    "SHUFFLE": {
      "ce": {
        "mean": 0.2843777837648574,
        "median": 0.2859191740233988,
        "std": 0.0053743002857053355,
        "wins": 3,
        "per_seed": [
          0.2888129690235795,
          0.27840120824759396,
          0.2859191740233988
        ]
      },
      "mrr": {
        "mean": 0.7384381764960112,
        "median": 0.7385892552292392,
        "std": 0.035332267030499645,
        "wins": 3,
        "per_seed": [
          0.7385892552292392,
          0.7736946619075897,
          0.7030306123512048
        ]
      },
      "hits10": {
        "mean": 0.9657794676806084,
        "median": 0.9695817490494296,
        "std": 0.010059890916595362,
        "wins": 3,
        "per_seed": [
          0.9543726235741445,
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
        "mean": 0.9345306423397765,
        "median": 0.9334152582804435,
        "std": 0.010203914691317968,
        "wins": 3,
        "per_seed": [
          0.9249302433170928,
          0.9452464254217929,
          0.9334152582804435
        ]
      }
    }
  },
  "pubmed": {
    "Z": {
      "ce": {
        "mean": 0.1340188476631221,
        "median": 0.1354396383464225,
        "std": 0.009247704771066456,
        "wins": 3,
        "per_seed": [
          0.1241429703969635,
          0.1354396383464225,
          0.14247393424598032
        ]
      },
      "mrr": {
        "mean": 0.9175331475083279,
        "median": 0.9205738292493707,
        "std": 0.005856895929356741,
        "wins": 3,
        "per_seed": [
          0.9205738292493707,
          0.9212443380426233,
          0.91078127523299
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
        "mean": 0.9884620489944046,
        "median": 0.988830850705079,
        "std": 0.0006907929442324631,
        "wins": 3,
        "per_seed": [
          0.988830850705079,
          0.9888901706818803,
          0.9876651255962544
        ]
      }
    },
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
    "CAPACITY": {
      "ce": {
        "mean": 0.1373240099752825,
        "median": 0.14043418755861153,
        "std": 0.013529129272019661,
        "wins": 3,
        "per_seed": [
          0.12251062433186746,
          0.14043418755861153,
          0.14902721803536848
        ]
      },
      "mrr": {
        "mean": 0.921072223588018,
        "median": 0.9224398119930611,
        "std": 0.0054401021650764304,
        "wins": 3,
        "per_seed": [
          0.925698042180443,
          0.9224398119930611,
          0.9150788165905495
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
        "mean": 0.9888395342020836,
        "median": 0.9891962703150049,
        "std": 0.0007422059985755683,
        "wins": 3,
        "per_seed": [
          0.9891962703150049,
          0.9893360174282214,
          0.9879863148630244
        ]
      }
    },
    "MEAN": {
      "ce": {
        "mean": 0.1417550389946307,
        "median": 0.143781710520057,
        "std": 0.009599935252557553,
        "wins": 3,
        "per_seed": [
          0.13130357795465425,
          0.143781710520057,
          0.1501798285091809
        ]
      },
      "mrr": {
        "mean": 0.9204252860390044,
        "median": 0.9221776330869291,
        "std": 0.004869318814506298,
        "wins": 3,
        "per_seed": [
          0.9241759068248236,
          0.9221776330869291,
          0.9149223182052605
        ]
      },
      "hits10": {
        "mean": 0.9990974729241877,
        "median": 0.9990974729241877,
        "std": 0.0004512635379061436,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9995487364620939,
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
        "mean": 0.9888603681463333,
        "median": 0.9891992638050802,
        "std": 0.0008015906406126761,
        "wins": 3,
        "per_seed": [
          0.9891992638050802,
          0.9894368491704569,
          0.9879449914634625
        ]
      }
    },
    "MOM2": {
      "ce": {
        "mean": 0.13475593480261572,
        "median": 0.13423914476792517,
        "std": 0.009125073431328555,
        "wins": 3,
        "per_seed": [
          0.12590023846798457,
          0.13423914476792517,
          0.14412842117193744
        ]
      },
      "mrr": {
        "mean": 0.9206038080868857,
        "median": 0.9236820402321305,
        "std": 0.005425281372721661,
        "wins": 3,
        "per_seed": [
          0.923789842077297,
          0.9236820402321305,
          0.9143395419512297
        ]
      },
      "hits10": {
        "mean": 0.9990974729241877,
        "median": 0.9990974729241877,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9990974729241877,
          0.9990974729241877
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
        "mean": 0.9888907968711309,
        "median": 0.9892628907420923,
        "std": 0.0007432995901835308,
        "wins": 3,
        "per_seed": [
          0.9892628907420923,
          0.9893745662493972,
          0.9880349336219031
        ]
      }
    },
    "CONTEXT": {
      "ce": {
        "mean": 0.13775569777218274,
        "median": 0.1398045456613073,
        "std": 0.00898872574643637,
        "wins": 3,
        "per_seed": [
          0.12791941492668077,
          0.1455431327285602,
          0.1398045456613073
        ]
      },
      "mrr": {
        "mean": 0.9267919238135844,
        "median": 0.9267966540078453,
        "std": 0.0013857830835594422,
        "wins": 3,
        "per_seed": [
          0.9267966540078453,
          0.9281753357452815,
          0.9254037816876264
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
        "mean": 0.9895208637433912,
        "median": 0.9894641978586974,
        "std": 0.0005207056321170863,
        "wins": 3,
        "per_seed": [
          0.9894641978586974,
          0.9900675846567139,
          0.9890308087147623
        ]
      }
    },
    "SHUFFLE": {
      "ce": {
        "mean": 0.12866214820916078,
        "median": 0.1288911448374651,
        "std": 0.00429594315783929,
        "wins": 3,
        "per_seed": [
          0.12425628670558324,
          0.132839013084434,
          0.1288911448374651
        ]
      },
      "mrr": {
        "mean": 0.921023061478174,
        "median": 0.9227827364673032,
        "std": 0.004468552984272634,
        "wins": 3,
        "per_seed": [
          0.9243438934210594,
          0.9227827364673032,
          0.9159425545461594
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
        "mean": 0.9889042200607551,
        "median": 0.9892775934620548,
        "std": 0.0007590788971265306,
        "wins": 3,
        "per_seed": [
          0.9892775934620548,
          0.9894042975113712,
          0.988030769208839
        ]
      }
    }
  }
}

q is endpoint-relative second raw moment, not variance. Low probeR2 or geometric separation is not predictive success. No novelty/causal claims. No test, PhaseB, rescue or automatic V26.1.

TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
HISTORICAL_RESULTS_MODIFIED: NO
