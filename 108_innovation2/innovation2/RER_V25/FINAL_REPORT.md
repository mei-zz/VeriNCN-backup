# V25 final report

FINAL_STATUS: RER_REJECTED_DUP_BASELINE

SURVIVING_STRUCTURE: NONE

| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|
| cora | SHARED_vs_RAW | 0.004218121534 | 2/3 | 0.005441052399 |
| cora | BI_vs_RAW | 0.004188394428 | 2/3 | 0.005224533599 |
| cora | BI_vs_SHARED | -2.972710631e-05 | 1/3 | -0.0002165188002 |
| cora | BI_vs_SHUFFLE | 0.0001788665887 | 1/3 | 0.0001152206475 |
| cora | BI_vs_ONE | 0.0001160209666 | 2/3 | 0.0002059569075 |
| cora | ONE_vs_RAW | 0.004072373461 | 2/3 | 0.005018576692 |
| cora | ONE_vs_SHARED | -0.0001457480729 | 0/3 | -0.0004224757076 |
| cora | ONE_vs_SHUFFLE | 6.284562213e-05 | 1/3 | -9.073625994e-05 |
| cora | U_vs_SHARED | -0.0004426461451 | 0/3 | -0.0004224757076 |
| cora | V_vs_SHARED | 0.000324803538 | 3/3 | -0.0002112378538 |
| cora | U_vs_V | -0.000767449683 | 0/3 | -0.0002112378538 |
| pubmed | SHARED_vs_RAW | 0.001814125408 | 2/3 | 0.001344639533 |
| pubmed | BI_vs_RAW | 0.0005718667337 | 2/3 | -0.0003826465018 |
| pubmed | BI_vs_SHARED | -0.001242258675 | 0/3 | -0.001727286035 |
| pubmed | BI_vs_SHUFFLE | 0.002020414945 | 2/3 | -0.0002855201524 |
| pubmed | BI_vs_ONE | -2.286417098e-05 | 2/3 | -0.0006707563228 |
| pubmed | ONE_vs_RAW | 0.0005947309047 | 2/3 | 0.0002881098211 |
| pubmed | ONE_vs_SHARED | -0.001219394504 | 0/3 | -0.001056529712 |
| pubmed | ONE_vs_SHUFFLE | 0.002043279116 | 1/3 | 0.0003852361704 |
| pubmed | U_vs_SHARED | -0.001500236373 | 0/3 | -0.0003374779887 |
| pubmed | V_vs_SHARED | -0.0002440692969 | 1/3 | -0.0006849389747 |
| pubmed | U_vs_V | -0.001256167076 | 0/3 | 0.000347460986 |

# V25 mandatory source audit, completed before implementation

1. h_e = encoder33->32 ReLU->16 ReLU applied to [mean16,max16,log1p(size)] of training-graph raw-star membership. Node attributes are the frozen random projection18018 of x, standardized using training-incident nodes.
2. All33 descriptor coordinates depend on membership; learned H parameters are shared across hyperedges. H is local descriptor construction plus the canonical encoder.
3. YES: evaluate a sorted unique virtual membership with the same fixed node attributes and descriptor rule, then the same encoder. No learned replacement encoder is needed.
4. No hyperedge-ID embedding, separate cardinality embedding, global message-passing state or stochastic operation in H. log1p(actual size) is metadata and mean divides by actual set size. Existing raw/masked descriptor caches retain fixed membership aggregates. Frozen NCNC features are separate and remain unchanged.
5. YES: local H((e minus focal) union counterpart) needs no adjacency mutation.
6. YES: the original encoder33->32->16 parameters are reused.
7. NO global graph/message-passing change; only auxiliary local descriptors differ.
8. phi=48->32 ReLU->16 ReLU applied to [h_e+h_f,abs(h_e-h_f),h_e*h_f]. Canonical deterministic candidate-contiguous relation pooling uses mean16/max16.
9. YES: exact shared phi accepts substituted16d states.
10. Historical V22 DUP sends [Z321,R_RAW32,R_RAW32] into385->64 ReLU->32 ReLU->1, plus frozen NCNC logit. Both relation slots merge linearly before the first ReLU.
11. YES: replacing the second32d slot preserves every trainable parameter and decoder shape. SHARED/RER all30529; RAW28481; Z26385.

Target masking is determined from training adjacency, never supplied labels. For a training-visible candidate target, opposite-centered incident stars are removed; the focal star loses the opposite endpoint and disappears if degree1. All virtual memberships begin from these already masked incident memberships. SET collision shrinks size by1; noncollision preserves size. Recompute log1p(actual size), mean and maximum accordingly. Candidate sorting follows canonical Structure.tokens; U/V name the lower/higher indexed endpoint, not a semantic direction.

Source: CHRI_V18/scripts/chri_features.py Structure.tokens and RelationPredictor; CHRI_V18_1R/scripts/deterministic_aggregation.py; ERDR_V21/scripts/erdr21.py prepare_context reconstruction; MERI_V22/scripts/meri22.py MERIPredictor DUP decoder/forward. Historical checkout on server is named lchr_v2; source hashes identify DCDLP-main.

SOURCE_PRECONDITION: PASS. Local virtual encoding objects only, with no label or global graph mutation.


# V25 leakage audit

Inputs restricted to canonical x/train/valid_pos/valid_neg; never read test. Training structure/normalization/projection/negative caches are immutable. Memberships first apply exact canonical training-visible target masking; replacement then operates on those local sets. Train-edge membership detection is structural, not target-label branching. Identical computation for all positive/negative candidates. Counterpart identity is already known input; labels are only consumed by unchanged trainer/evaluator and descriptive final validation population diagnostics.

Shuffle donors are other unlabeled candidates from the same dataset, seed and split. Training donor pool comprises the frozen5 training schedules; validation uses validation candidates only. Fixed node incidence degree bins: floor(log2(max(degree,1))) clipped at3; additionally training-node incidence-count quartiles where available. Matching does not use positive/negative labels. Original Z/RAW/contexts/counts remain untouched; only virtual substitution endpoint changes. Virtual descriptors are local auxiliary caches and never registered as global hyperedges.

Node attributes reconstruct with original4 BLAS threads and require bit-exact projected-node hash and all original raw descriptors. Set memberships sorted/unique, actual cardinality used. Test sealed; no validation-based tuning.


03_SUBSTITUTION_COLLISION_AUDIT.json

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
            "unique_candidates": 21730,
            "scheduled_candidates": 34560,
            "scheduled_hyperedges": 471084,
            "hyperedge_collision_rate": 0.04980003566242963,
            "candidate_collision_rate": 0.2282986111111111,
            "unique_hyperedge_collision_rate": 0.02724619992866137,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 43460,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 5523,
            "scheduled_candidates": 5523,
            "scheduled_hyperedges": 50104,
            "hyperedge_collision_rate": 0.008582149129809995,
            "candidate_collision_rate": 0.028969762810066992,
            "unique_hyperedge_collision_rate": 0.008582149129809995,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 11046,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      },
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 1,
        "splits": {
          "train": {
            "unique_candidates": 21726,
            "scheduled_candidates": 34560,
            "scheduled_hyperedges": 475574,
            "hyperedge_collision_rate": 0.0491910827757615,
            "candidate_collision_rate": 0.2275462962962963,
            "unique_hyperedge_collision_rate": 0.027260073859890287,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 43452,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 5523,
            "scheduled_candidates": 5523,
            "scheduled_hyperedges": 50104,
            "hyperedge_collision_rate": 0.008582149129809995,
            "candidate_collision_rate": 0.028969762810066992,
            "unique_hyperedge_collision_rate": 0.008582149129809995,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 11046,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      },
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 2,
        "splits": {
          "train": {
            "unique_candidates": 21718,
            "scheduled_candidates": 34560,
            "scheduled_hyperedges": 476777,
            "hyperedge_collision_rate": 0.049532590708024925,
            "candidate_collision_rate": 0.2286747685185185,
            "unique_hyperedge_collision_rate": 0.027349588033370804,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 43436,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 5523,
            "scheduled_candidates": 5523,
            "scheduled_hyperedges": 50104,
            "hyperedge_collision_rate": 0.008582149129809995,
            "candidate_collision_rate": 0.028969762810066992,
            "unique_hyperedge_collision_rate": 0.008582149129809995,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 11046,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      }
    ],
    "pubmed": [
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 0,
        "splits": {
          "train": {
            "unique_candidates": 221906,
            "scheduled_candidates": 368640,
            "scheduled_hyperedges": 7022272,
            "hyperedge_collision_rate": 0.03232771387949655,
            "candidate_collision_rate": 0.14488389756944445,
            "unique_hyperedge_collision_rate": 0.016685987830142572,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 443812,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 46534,
            "scheduled_candidates": 46536,
            "scheduled_hyperedges": 484151,
            "hyperedge_collision_rate": 0.006522758395624505,
            "candidate_collision_rate": 0.016395908543922984,
            "unique_hyperedge_collision_rate": 0.006523068279463282,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 93068,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      },
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 1,
        "splits": {
          "train": {
            "unique_candidates": 221931,
            "scheduled_candidates": 368640,
            "scheduled_hyperedges": 7026763,
            "hyperedge_collision_rate": 0.03227972823332735,
            "candidate_collision_rate": 0.14463433159722222,
            "unique_hyperedge_collision_rate": 0.0166708707728419,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 443862,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 46534,
            "scheduled_candidates": 46536,
            "scheduled_hyperedges": 484151,
            "hyperedge_collision_rate": 0.006522758395624505,
            "candidate_collision_rate": 0.016395908543922984,
            "unique_hyperedge_collision_rate": 0.006523068279463282,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 93068,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      },
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 2,
        "splits": {
          "train": {
            "unique_candidates": 221925,
            "scheduled_candidates": 368640,
            "scheduled_hyperedges": 7022021,
            "hyperedge_collision_rate": 0.032373016258424744,
            "candidate_collision_rate": 0.1447781032986111,
            "unique_hyperedge_collision_rate": 0.016695370204842373,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 443850,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 46534,
            "scheduled_candidates": 46536,
            "scheduled_hyperedges": 484151,
            "hyperedge_collision_rate": 0.006522758395624505,
            "candidate_collision_rate": 0.016395908543922984,
            "unique_hyperedge_collision_rate": 0.006523068279463282,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 93068,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      }
    ]
  },
  "train_frequency": "all5 frozen schedules weighted by occurrences",
  "validation_frequency": "exact frozen candidate list"
}

04_SUBSTITUTION_SANITY.json

{
  "state": "PASS",
  "datasets": {
    "cora": {
      "state": "PASS",
      "self": {
        "self_relation_max_error": 0.0,
        "self_hyperedge_u_max_error": 0.0,
        "self_hyperedge_v_max_error": 0.0,
        "self_shared_logit_max_error": 0.0
      },
      "swap": {
        "pooled_max_error": 0.0,
        "logits_max_error": 0.0,
        "orientation": "canonical sorted candidate order on both inputs"
      },
      "shuffle": {
        "same_Z": true,
        "same_RAW": true,
        "same_parameters": true,
        "token_counts_unchanged": true
      },
      "test_opened": false
    },
    "pubmed": {
      "state": "PASS",
      "self": {
        "self_relation_max_error": 0.0,
        "self_hyperedge_u_max_error": 0.0,
        "self_hyperedge_v_max_error": 0.0,
        "self_shared_logit_max_error": 0.0
      },
      "swap": {
        "pooled_max_error": 0.0,
        "logits_max_error": 0.0,
        "orientation": "canonical sorted candidate order on both inputs"
      },
      "shuffle": {
        "same_Z": true,
        "same_RAW": true,
        "same_parameters": true,
        "token_counts_unchanged": true
      },
      "test_opened": false
    }
  },
  "self_descriptor_all_cached_tokens_bit_identical": true,
  "tolerance": 1e-06
}

05_PARAMETER_AUDIT.json

{
  "state": "PASS",
  "counts": {
    "Z": 26385,
    "RAW": 28481,
    "SHARED": 30529,
    "U": 30529,
    "V": 30529,
    "ONE": 30529,
    "BI": 30529,
    "SHUFFLE": 30529
  }
}

06_ENDPOINT_SWAP_INVARIANCE.json

{
  "state": "PASS",
  "datasets": {
    "cora": {
      "state": "PASS",
      "self": {
        "self_relation_max_error": 0.0,
        "self_hyperedge_u_max_error": 0.0,
        "self_hyperedge_v_max_error": 0.0,
        "self_shared_logit_max_error": 0.0
      },
      "swap": {
        "pooled_max_error": 0.0,
        "logits_max_error": 0.0,
        "orientation": "canonical sorted candidate order on both inputs"
      },
      "shuffle": {
        "same_Z": true,
        "same_RAW": true,
        "same_parameters": true,
        "token_counts_unchanged": true
      },
      "test_opened": false
    },
    "pubmed": {
      "state": "PASS",
      "self": {
        "self_relation_max_error": 0.0,
        "self_hyperedge_u_max_error": 0.0,
        "self_hyperedge_v_max_error": 0.0,
        "self_shared_logit_max_error": 0.0
      },
      "swap": {
        "pooled_max_error": 0.0,
        "logits_max_error": 0.0,
        "orientation": "canonical sorted candidate order on both inputs"
      },
      "shuffle": {
        "same_Z": true,
        "same_RAW": true,
        "same_parameters": true,
        "token_counts_unchanged": true
      },
      "test_opened": false
    }
  },
  "tolerance": 1e-06
}

07_DETERMINISM_PRECHECK.json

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
      "arm": "ONE",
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
      "arm": "BI",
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

10_SHUFFLE_CONTROL_AUDIT.json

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
            "unique_candidates": 21730,
            "scheduled_candidates": 34560,
            "scheduled_hyperedges": 471084,
            "hyperedge_collision_rate": 0.04980003566242963,
            "candidate_collision_rate": 0.2282986111111111,
            "unique_hyperedge_collision_rate": 0.02724619992866137,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 43460,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 5523,
            "scheduled_candidates": 5523,
            "scheduled_hyperedges": 50104,
            "hyperedge_collision_rate": 0.008582149129809995,
            "candidate_collision_rate": 0.028969762810066992,
            "unique_hyperedge_collision_rate": 0.008582149129809995,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 11046,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      },
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 1,
        "splits": {
          "train": {
            "unique_candidates": 21726,
            "scheduled_candidates": 34560,
            "scheduled_hyperedges": 475574,
            "hyperedge_collision_rate": 0.0491910827757615,
            "candidate_collision_rate": 0.2275462962962963,
            "unique_hyperedge_collision_rate": 0.027260073859890287,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 43452,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 5523,
            "scheduled_candidates": 5523,
            "scheduled_hyperedges": 50104,
            "hyperedge_collision_rate": 0.008582149129809995,
            "candidate_collision_rate": 0.028969762810066992,
            "unique_hyperedge_collision_rate": 0.008582149129809995,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 11046,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      },
      {
        "state": "PASS",
        "dataset": "cora",
        "seed": 2,
        "splits": {
          "train": {
            "unique_candidates": 21718,
            "scheduled_candidates": 34560,
            "scheduled_hyperedges": 476777,
            "hyperedge_collision_rate": 0.049532590708024925,
            "candidate_collision_rate": 0.2286747685185185,
            "unique_hyperedge_collision_rate": 0.027349588033370804,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 43436,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 5523,
            "scheduled_candidates": 5523,
            "scheduled_hyperedges": 50104,
            "hyperedge_collision_rate": 0.008582149129809995,
            "candidate_collision_rate": 0.028969762810066992,
            "unique_hyperedge_collision_rate": 0.008582149129809995,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 11046,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      }
    ],
    "pubmed": [
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 0,
        "splits": {
          "train": {
            "unique_candidates": 221906,
            "scheduled_candidates": 368640,
            "scheduled_hyperedges": 7022272,
            "hyperedge_collision_rate": 0.03232771387949655,
            "candidate_collision_rate": 0.14488389756944445,
            "unique_hyperedge_collision_rate": 0.016685987830142572,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 443812,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 46534,
            "scheduled_candidates": 46536,
            "scheduled_hyperedges": 484151,
            "hyperedge_collision_rate": 0.006522758395624505,
            "candidate_collision_rate": 0.016395908543922984,
            "unique_hyperedge_collision_rate": 0.006523068279463282,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 93068,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      },
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 1,
        "splits": {
          "train": {
            "unique_candidates": 221931,
            "scheduled_candidates": 368640,
            "scheduled_hyperedges": 7026763,
            "hyperedge_collision_rate": 0.03227972823332735,
            "candidate_collision_rate": 0.14463433159722222,
            "unique_hyperedge_collision_rate": 0.0166708707728419,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 443862,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 46534,
            "scheduled_candidates": 46536,
            "scheduled_hyperedges": 484151,
            "hyperedge_collision_rate": 0.006522758395624505,
            "candidate_collision_rate": 0.016395908543922984,
            "unique_hyperedge_collision_rate": 0.006523068279463282,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 93068,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      },
      {
        "state": "PASS",
        "dataset": "pubmed",
        "seed": 2,
        "splits": {
          "train": {
            "unique_candidates": 221925,
            "scheduled_candidates": 368640,
            "scheduled_hyperedges": 7022021,
            "hyperedge_collision_rate": 0.032373016258424744,
            "candidate_collision_rate": 0.1447781032986111,
            "unique_hyperedge_collision_rate": 0.016695370204842373,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 443850,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          },
          "validation": {
            "unique_candidates": 46534,
            "scheduled_candidates": 46536,
            "scheduled_hyperedges": 484151,
            "hyperedge_collision_rate": 0.006522758395624505,
            "candidate_collision_rate": 0.016395908543922984,
            "unique_hyperedge_collision_rate": 0.006523068279463282,
            "cardinality_change": "-1 iff counterpart already belongs to context, otherwise0",
            "matching_degree_and_incidence_bucket_agreement": 1.0,
            "changed_counterparts": 93068,
            "donors_same_split": true,
            "label_matching": false,
            "self_descriptor_bit_identity": true
          }
        },
        "projection_and_full_descriptor_bit_identity": true
      }
    ]
  },
  "changed_only": "local substitution endpoint identities",
  "same_RAW_Z_parameters_contexts_counts_order": true,
  "matching": "log2 incidence-degree bin clipped3 and incidence-count training-node quartile, no labels",
  "optional_random": "NOT_RUN"
}

11_SUBSTITUTION_DIAGNOSTICS.json

{
  "cora": [
    {
      "seed": 0,
      "substitution": {
        "train": {
          "mean_norm": {
            "count": 6912,
            "mean": 0.34255853295326233,
            "quantiles": [
              0.0,
              0.24838067591190338,
              0.3257274478673935,
              0.41658538579940796,
              0.5929313391447067,
              1.1812522411346436
            ]
          },
          "max_norm": {
            "count": 6912,
            "mean": 0.5899662971496582,
            "quantiles": [
              0.0,
              0.44756659120321274,
              0.5713830888271332,
              0.7082853019237518,
              0.9665327429771423,
              1.5227938890457153
            ]
          },
          "relation_change": {
            "count": 6912,
            "mean": 0.08123160898685455,
            "quantiles": [
              0.0,
              0.050788805820047855,
              0.07581648230552673,
              0.10785142704844475,
              0.1684395134449005,
              0.430538147687912
            ]
          },
          "u_norm": {
            "count": 47795,
            "mean": 0.3450934588909149,
            "quantiles": [
              0.0018528448417782784,
              0.1992613971233368,
              0.32030820846557617,
              0.4640386998653412,
              0.7140595912933343,
              1.5227938890457153
            ]
          },
          "v_norm": {
            "count": 45727,
            "mean": 0.3506288230419159,
            "quantiles": [
              0.0017333775758743286,
              0.20509061962366104,
              0.32763102650642395,
              0.46795764565467834,
              0.711099690198898,
              1.4609211683273315
            ]
          },
          "u_cos": {
            "count": 47795,
            "mean": 0.9765691161155701,
            "quantiles": [
              0.5312199592590332,
              0.9705070555210114,
              0.9877126216888428,
              0.9959982335567474,
              0.9997957289218903,
              0.9999999403953552
            ]
          },
          "v_cos": {
            "count": 45727,
            "mean": 0.9761418700218201,
            "quantiles": [
              0.607506275177002,
              0.9696812629699707,
              0.9871842861175537,
              0.9956628084182739,
              0.9997492253780365,
              1.0
            ]
          }
        },
        "validation": {
          "mean_norm": {
            "count": 5523,
            "mean": 0.3585997521877289,
            "quantiles": [
              0.0,
              0.2601489722728729,
              0.34030064940452576,
              0.4355405122041702,
              0.6167874813079829,
              1.0929292440414429
            ]
          },
          "max_norm": {
            "count": 5523,
            "mean": 0.5989702939987183,
            "quantiles": [
              0.0,
              0.45252081751823425,
              0.5776466727256775,
              0.7237079441547394,
              0.9629664897918698,
              1.5200985670089722
            ]
          },
          "relation_change": {
            "count": 5523,
            "mean": 0.0924982875585556,
            "quantiles": [
              0.0,
              0.05972127430140972,
              0.08700856566429138,
              0.11993162333965302,
              0.18763519376516338,
              0.42673632502555847
            ]
          },
          "u_norm": {
            "count": 25660,
            "mean": 0.342446893453598,
            "quantiles": [
              0.0017572271171957254,
              0.1939876787364483,
              0.31646591424942017,
              0.46119294315576553,
              0.7230942904949188,
              1.5200985670089722
            ]
          },
          "v_norm": {
            "count": 24444,
            "mean": 0.3539947271347046,
            "quantiles": [
              0.0017572271171957254,
              0.20582792907953262,
              0.3286576420068741,
              0.47577448189258575,
              0.7264809787273406,
              1.483013391494751
            ]
          },
          "u_cos": {
            "count": 25660,
            "mean": 0.9758208394050598,
            "quantiles": [
              0.5101093053817749,
              0.969714343547821,
              0.9878481924533844,
              0.9962894171476364,
              0.9998694837093354,
              0.9999998807907104
            ]
          },
          "v_cos": {
            "count": 24444,
            "mean": 0.9752426743507385,
            "quantiles": [
              0.6379780769348145,
              0.9682488590478897,
              0.98691126704216,
              0.9957000017166138,
              0.9997914850711822,
              0.9999998807907104
            ]
          }
        },
        "validation_populations": {
          "positive": {
            "mean_norm": {
              "count": 263,
              "mean": 0.31975993514060974,
              "quantiles": [
                0.0,
                0.23436149209737778,
                0.3065396845340729,
                0.3958807587623596,
                0.5193593561649322,
                0.8169637322425842
              ]
            },
            "max_norm": {
              "count": 263,
              "mean": 0.5622484087944031,
              "quantiles": [
                0.0,
                0.43145883083343506,
                0.5473105311393738,
                0.7011573314666748,
                0.915743494033813,
                1.2809114456176758
              ]
            },
            "relation_change": {
              "count": 263,
              "mean": 0.06836257874965668,
              "quantiles": [
                0.0,
                0.04455388896167278,
                0.06244746968150139,
                0.09073253348469734,
                0.14150882959365843,
                0.22534656524658203
              ]
            }
          },
          "negative": {
            "mean_norm": {
              "count": 5260,
              "mean": 0.36054176092147827,
              "quantiles": [
                0.0,
                0.26172611117362976,
                0.34201779961586,
                0.4382306933403015,
                0.6194378703832627,
                1.0929292440414429
              ]
            },
            "max_norm": {
              "count": 5260,
              "mean": 0.6008063554763794,
              "quantiles": [
                0.0,
                0.4542234316468239,
                0.579418957233429,
                0.7253155410289764,
                0.9671388387680053,
                1.5200985670089722
              ]
            },
            "relation_change": {
              "count": 5260,
              "mean": 0.09370507299900055,
              "quantiles": [
                0.0,
                0.061177884228527546,
                0.08840156346559525,
                0.1208551749587059,
                0.18878546953201295,
                0.42673632502555847
              ]
            }
          }
        }
      }
    },
    {
      "seed": 1,
      "substitution": {
        "train": {
          "mean_norm": {
            "count": 6912,
            "mean": 0.2747255563735962,
            "quantiles": [
              0.0,
              0.1941561959683895,
              0.2592902332544327,
              0.34152016043663025,
              0.4786953255534172,
              0.9603214263916016
            ]
          },
          "max_norm": {
            "count": 6912,
            "mean": 0.4904959201812744,
            "quantiles": [
              0.0,
              0.3620409443974495,
              0.4687269330024719,
              0.5979902446269989,
              0.8249543726444244,
              1.2828398942947388
            ]
          },
          "relation_change": {
            "count": 6912,
            "mean": 0.0730661079287529,
            "quantiles": [
              0.0,
              0.046009644865989685,
              0.068900465965271,
              0.09620113112032413,
              0.15400119721889496,
              0.3389255702495575
            ]
          },
          "u_norm": {
            "count": 47222,
            "mean": 0.28113532066345215,
            "quantiles": [
              0.0009275975171476603,
              0.1497233584523201,
              0.253528356552124,
              0.3849535509943962,
              0.6110866844654081,
              1.2428960800170898
            ]
          },
          "v_norm": {
            "count": 46550,
            "mean": 0.29820871353149414,
            "quantiles": [
              0.001053973101079464,
              0.1624527983367443,
              0.27198654413223267,
              0.4068598523736,
              0.6379519522190091,
              1.2828398942947388
            ]
          },
          "u_cos": {
            "count": 47222,
            "mean": 0.9780293703079224,
            "quantiles": [
              0.5807903409004211,
              0.9731538742780685,
              0.9896738231182098,
              0.9969052076339722,
              0.9998382896184921,
              1.0
            ]
          },
          "v_cos": {
            "count": 46550,
            "mean": 0.9766902327537537,
            "quantiles": [
              0.5444030165672302,
              0.9708599150180817,
              0.9881725609302521,
              0.9963147044181824,
              0.9997850358486176,
              1.0
            ]
          }
        },
        "validation": {
          "mean_norm": {
            "count": 5523,
            "mean": 0.29222571849823,
            "quantiles": [
              0.0,
              0.20676413923501968,
              0.2742501497268677,
              0.3568299859762192,
              0.5129740715026855,
              1.2505202293395996
            ]
          },
          "max_norm": {
            "count": 5523,
            "mean": 0.505678117275238,
            "quantiles": [
              0.0,
              0.374294713139534,
              0.48131537437438965,
              0.614063024520874,
              0.8330083787441249,
              1.5011433362960815
            ]
          },
          "relation_change": {
            "count": 5523,
            "mean": 0.08448191732168198,
            "quantiles": [
              0.0,
              0.05443495512008667,
              0.07836564630270004,
              0.11054185405373573,
              0.17158380299806592,
              0.38967034220695496
            ]
          },
          "u_norm": {
            "count": 25660,
            "mean": 0.2776981294155121,
            "quantiles": [
              0.0009275975171476603,
              0.1497233770787716,
              0.25049568712711334,
              0.37590231001377106,
              0.6079730749130249,
              1.4590717554092407
            ]
          },
          "v_norm": {
            "count": 24444,
            "mean": 0.2864827811717987,
            "quantiles": [
              0.001394506311044097,
              0.15720299631357193,
              0.25787240266799927,
              0.38671234250068665,
              0.6177564710378646,
              1.5011433362960815
            ]
          },
          "u_cos": {
            "count": 25660,
            "mean": 0.9758808612823486,
            "quantiles": [
              0.42267829179763794,
              0.971038207411766,
              0.9891724586486816,
              0.9968721270561218,
              0.9998899221420288,
              1.0
            ]
          },
          "v_cos": {
            "count": 24444,
            "mean": 0.9743125438690186,
            "quantiles": [
              0.5450313091278076,
              0.9694042056798935,
              0.9883182644844055,
              0.996576726436615,
              0.9998267203569412,
              0.9999998807907104
            ]
          }
        },
        "validation_populations": {
          "positive": {
            "mean_norm": {
              "count": 263,
              "mean": 0.2588369846343994,
              "quantiles": [
                0.0,
                0.18628548085689545,
                0.24070000648498535,
                0.3105064928531647,
                0.4698511868715284,
                0.6095559597015381
              ]
            },
            "max_norm": {
              "count": 263,
              "mean": 0.48228320479393005,
              "quantiles": [
                0.0,
                0.3401098996400833,
                0.4417247772216797,
                0.5923985540866852,
                0.8467557370662689,
                1.046220064163208
              ]
            },
            "relation_change": {
              "count": 263,
              "mean": 0.06531038880348206,
              "quantiles": [
                0.0,
                0.04185314476490021,
                0.06210268661379814,
                0.08342185616493225,
                0.13899815678596492,
                0.25363701581954956
              ]
            }
          },
          "negative": {
            "mean_norm": {
              "count": 5260,
              "mean": 0.2938951551914215,
              "quantiles": [
                0.0,
                0.20769894123077393,
                0.27592095732688904,
                0.3584215119481087,
                0.5148054897785187,
                1.2505202293395996
              ]
            },
            "max_norm": {
              "count": 5260,
              "mean": 0.5068479180335999,
              "quantiles": [
                0.0,
                0.37575050443410873,
                0.482525959610939,
                0.6145243048667908,
                0.8316220581531525,
                1.5011433362960815
              ]
            },
            "relation_change": {
              "count": 5260,
              "mean": 0.0854405015707016,
              "quantiles": [
                0.0,
                0.05527765117585659,
                0.07929056882858276,
                0.11147839389741421,
                0.17278369143605235,
                0.38967034220695496
              ]
            }
          }
        }
      }
    },
    {
      "seed": 2,
      "substitution": {
        "train": {
          "mean_norm": {
            "count": 6912,
            "mean": 0.5299538373947144,
            "quantiles": [
              0.0,
              0.36989016830921173,
              0.49660734832286835,
              0.6533506661653519,
              0.9578772813081741,
              2.038292646408081
            ]
          },
          "max_norm": {
            "count": 6912,
            "mean": 0.9186528325080872,
            "quantiles": [
              0.0,
              0.6758532375097275,
              0.8785378634929657,
              1.1166682243347168,
              1.5688837826251982,
              2.841243267059326
            ]
          },
          "relation_change": {
            "count": 6912,
            "mean": 0.2685030698776245,
            "quantiles": [
              0.0,
              0.13344020396471024,
              0.23275205492973328,
              0.35970961302518845,
              0.6490185558795928,
              1.9146161079406738
            ]
          },
          "u_norm": {
            "count": 48368,
            "mean": 0.5091155171394348,
            "quantiles": [
              0.002843138761818409,
              0.28534018993377686,
              0.46472081542015076,
              0.6808159947395325,
              1.0839410543441772,
              2.841243267059326
            ]
          },
          "v_norm": {
            "count": 47072,
            "mean": 0.5333294868469238,
            "quantiles": [
              0.002212368417531252,
              0.30706335604190826,
              0.4900529235601425,
              0.7078189551830292,
              1.119142121076584,
              2.7115073204040527
            ]
          },
          "u_cos": {
            "count": 48368,
            "mean": 0.9828949570655823,
            "quantiles": [
              0.5916794538497925,
              0.9800339937210083,
              0.9927600026130676,
              0.9979009926319122,
              0.9999005138874054,
              1.0
            ]
          },
          "v_cos": {
            "count": 47072,
            "mean": 0.9810456037521362,
            "quantiles": [
              0.5367650985717773,
              0.9775004833936691,
              0.9917952120304108,
              0.9974991381168365,
              0.9998658239841461,
              1.0
            ]
          }
        },
        "validation": {
          "mean_norm": {
            "count": 5523,
            "mean": 0.5618282556533813,
            "quantiles": [
              0.0,
              0.3910873234272003,
              0.5202754139900208,
              0.6885026097297668,
              1.0176345944404597,
              2.223203420639038
            ]
          },
          "max_norm": {
            "count": 5523,
            "mean": 0.9423410892486572,
            "quantiles": [
              0.0,
              0.6885403394699097,
              0.8901667594909668,
              1.1401110291481018,
              1.6095278739929197,
              2.6371123790740967
            ]
          },
          "relation_change": {
            "count": 5523,
            "mean": 0.3061060309410095,
            "quantiles": [
              0.0,
              0.16755636781454086,
              0.2673155665397644,
              0.4051073044538498,
              0.7098304450511932,
              2.4913172721862793
            ]
          },
          "u_norm": {
            "count": 25660,
            "mean": 0.5274867415428162,
            "quantiles": [
              0.002255932195112109,
              0.28488506376743317,
              0.47529231011867523,
              0.7127296626567841,
              1.1580261409282682,
              2.5596628189086914
            ]
          },
          "v_norm": {
            "count": 24444,
            "mean": 0.5552201867103577,
            "quantiles": [
              0.0022230586037039757,
              0.3033422976732254,
              0.5012495219707489,
              0.7456630766391754,
              1.2089975237846373,
              2.6371123790740967
            ]
          },
          "u_cos": {
            "count": 25660,
            "mean": 0.9823940992355347,
            "quantiles": [
              0.54658043384552,
              0.9799069315195084,
              0.9930764138698578,
              0.9980689287185669,
              0.9999428987503052,
              0.9999999403953552
            ]
          },
          "v_cos": {
            "count": 24444,
            "mean": 0.9801177382469177,
            "quantiles": [
              0.6129761934280396,
              0.9778668433427811,
              0.9921324253082275,
              0.9977758526802063,
              0.9999061465263367,
              1.0
            ]
          }
        },
        "validation_populations": {
          "positive": {
            "mean_norm": {
              "count": 263,
              "mean": 0.5113117098808289,
              "quantiles": [
                0.0,
                0.3500840663909912,
                0.48369401693344116,
                0.6207467615604401,
                0.9003242731094357,
                1.9250069856643677
              ]
            },
            "max_norm": {
              "count": 263,
              "mean": 0.908999502658844,
              "quantiles": [
                0.0,
                0.6656965911388397,
                0.8687964677810669,
                1.102171778678894,
                1.5509297966957087,
                2.290351152420044
              ]
            },
            "relation_change": {
              "count": 263,
              "mean": 0.2251681387424469,
              "quantiles": [
                0.0,
                0.11268798261880875,
                0.1788400560617447,
                0.2974615842103958,
                0.5761029601097106,
                1.4014813899993896
              ]
            }
          },
          "negative": {
            "mean_norm": {
              "count": 5260,
              "mean": 0.5643540024757385,
              "quantiles": [
                0.0,
                0.39274949580430984,
                0.5223669111728668,
                0.6905962824821472,
                1.0206576943397523,
                2.223203420639038
              ]
            },
            "max_norm": {
              "count": 5260,
              "mean": 0.9440080523490906,
              "quantiles": [
                0.0,
                0.6895921528339386,
                0.8908270299434662,
                1.141031414270401,
                1.6111091613769535,
                2.6371123790740967
              ]
            },
            "relation_change": {
              "count": 5260,
              "mean": 0.31015291810035706,
              "quantiles": [
                0.0,
                0.17200303077697754,
                0.27111218869686127,
                0.40880826860666275,
                0.7158104181289673,
                2.4913172721862793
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
      "substitution": {
        "train": {
          "mean_norm": {
            "count": 73728,
            "mean": 0.38760656118392944,
            "quantiles": [
              0.0,
              0.22401992604136467,
              0.3363405913114548,
              0.4889299124479294,
              0.8217173278331749,
              3.7865283489227295
            ]
          },
          "max_norm": {
            "count": 73728,
            "mean": 0.8865878582000732,
            "quantiles": [
              0.0,
              0.6180702745914459,
              0.8229104280471802,
              1.078927606344223,
              1.5951115250587455,
              5.168005466461182
            ]
          },
          "relation_change": {
            "count": 73728,
            "mean": 0.4061550498008728,
            "quantiles": [
              0.0,
              0.14658410474658012,
              0.3065858781337738,
              0.546352744102478,
              1.180734235048294,
              7.310070037841797
            ]
          },
          "u_norm": {
            "count": 705517,
            "mean": 0.3507838845252991,
            "quantiles": [
              0.0008338242769241333,
              0.0856059193611145,
              0.22727824747562408,
              0.49758169054985046,
              1.0509036779403684,
              5.168005466461182
            ]
          },
          "v_norm": {
            "count": 698315,
            "mean": 0.3290186822414398,
            "quantiles": [
              0.0007620436372235417,
              0.08048903569579124,
              0.2155030518770218,
              0.47606533765792847,
              0.991428256034851,
              5.0318169593811035
            ]
          },
          "u_cos": {
            "count": 705517,
            "mean": 0.9761015772819519,
            "quantiles": [
              0.33631452918052673,
              0.9751953482627869,
              0.9965991973876953,
              0.9996179938316345,
              0.9999839067459106,
              1.0000001192092896
            ]
          },
          "v_cos": {
            "count": 698315,
            "mean": 0.9772252440452576,
            "quantiles": [
              0.434897780418396,
              0.9768327474594116,
              0.9969559907913208,
              0.9996597170829773,
              0.9999850988388062,
              1.0000001192092896
            ]
          }
        },
        "validation": {
          "mean_norm": {
            "count": 46536,
            "mean": 0.41904595494270325,
            "quantiles": [
              0.0,
              0.25272858887910843,
              0.3715176582336426,
              0.5278088748455048,
              0.8652024269104004,
              3.2641406059265137
            ]
          },
          "max_norm": {
            "count": 46536,
            "mean": 0.8899871110916138,
            "quantiles": [
              0.0,
              0.6174755096435547,
              0.8273569643497467,
              1.0883374512195587,
              1.6192058324813843,
              5.068560600280762
            ]
          },
          "relation_change": {
            "count": 46536,
            "mean": 0.48523882031440735,
            "quantiles": [
              0.0,
              0.19349811971187592,
              0.36797352135181427,
              0.6518385410308838,
              1.3567458093166351,
              6.371054649353027
            ]
          },
          "u_norm": {
            "count": 243947,
            "mean": 0.38608232140541077,
            "quantiles": [
              0.0009353437926620245,
              0.10277373716235161,
              0.26396703720092773,
              0.5611916184425354,
              1.1171661019325254,
              5.068560600280762
            ]
          },
          "v_norm": {
            "count": 240204,
            "mean": 0.38175487518310547,
            "quantiles": [
              0.0006407495820894837,
              0.10137864574790001,
              0.26209060847759247,
              0.5586616545915604,
              1.1068456828594204,
              5.019711017608643
            ]
          },
          "u_cos": {
            "count": 243947,
            "mean": 0.9708961844444275,
            "quantiles": [
              0.4271417260169983,
              0.9662137627601624,
              0.9952607154846191,
              0.9994436502456665,
              0.999977707862854,
              1.0
            ]
          },
          "v_cos": {
            "count": 240204,
            "mean": 0.9709486961364746,
            "quantiles": [
              0.42083507776260376,
              0.9664204865694046,
              0.9952867031097412,
              0.9994540363550186,
              0.9999778270721436,
              1.0000001192092896
            ]
          }
        },
        "validation_populations": {
          "positive": {
            "mean_norm": {
              "count": 2216,
              "mean": 0.3472610116004944,
              "quantiles": [
                0.0,
                0.1972770318388939,
                0.29442328214645386,
                0.4374072030186653,
                0.7630269974470139,
                2.496875286102295
              ]
            },
            "max_norm": {
              "count": 2216,
              "mean": 0.8643091320991516,
              "quantiles": [
                0.0,
                0.60348080098629,
                0.8037170171737671,
                1.0560936033725739,
                1.5628398060798645,
                3.46024751663208
              ]
            },
            "relation_change": {
              "count": 2216,
              "mean": 0.3128095269203186,
              "quantiles": [
                0.0,
                0.09811197966337204,
                0.2449033334851265,
                0.44133831560611725,
                0.9066438525915146,
                2.6610496044158936
              ]
            }
          },
          "negative": {
            "mean_norm": {
              "count": 44320,
              "mean": 0.42263519763946533,
              "quantiles": [
                0.0,
                0.2566593587398529,
                0.3751756548881531,
                0.53151935338974,
                0.8693671911954877,
                3.2641406059265137
              ]
            },
            "max_norm": {
              "count": 44320,
              "mean": 0.8912710547447205,
              "quantiles": [
                0.0,
                0.6180764436721802,
                0.8287346661090851,
                1.0902288556098938,
                1.6211160778999325,
                5.068560600280762
              ]
            },
            "relation_change": {
              "count": 44320,
              "mean": 0.49386030435562134,
              "quantiles": [
                0.0,
                0.19915244728326797,
                0.37508146464824677,
                0.6634764522314072,
                1.3714138150215147,
                6.371054649353027
              ]
            }
          }
        }
      }
    },
    {
      "seed": 1,
      "substitution": {
        "train": {
          "mean_norm": {
            "count": 73728,
            "mean": 0.26148009300231934,
            "quantiles": [
              0.0,
              0.14617960527539253,
              0.2300327941775322,
              0.3420218378305435,
              0.562143239378929,
              2.8787355422973633
            ]
          },
          "max_norm": {
            "count": 73728,
            "mean": 0.6728075742721558,
            "quantiles": [
              0.0,
              0.46232009679079056,
              0.629100501537323,
              0.8354476541280746,
              1.2225390553474407,
              3.625272274017334
            ]
          },
          "relation_change": {
            "count": 73728,
            "mean": 0.36772722005844116,
            "quantiles": [
              0.0,
              0.11294636875391006,
              0.26851098239421844,
              0.5159116387367249,
              1.097501116991043,
              4.058467388153076
            ]
          },
          "u_norm": {
            "count": 705435,
            "mean": 0.21989083290100098,
            "quantiles": [
              0.0001413547870470211,
              0.040113894268870354,
              0.12389220297336578,
              0.3250804990530014,
              0.7243813574314105,
              3.625272274017334
            ]
          },
          "v_norm": {
            "count": 699714,
            "mean": 0.21524018049240112,
            "quantiles": [
              0.00015263768727891147,
              0.037901234813034534,
              0.11666861176490784,
              0.31504008173942566,
              0.7247617065906522,
              3.4880878925323486
            ]
          },
          "u_cos": {
            "count": 705435,
            "mean": 0.9407182931900024,
            "quantiles": [
              0.0159487035125494,
              0.922883003950119,
              0.9843072891235352,
              0.9984476268291473,
              0.9999558329582214,
              1.0000001192092896
            ]
          },
          "v_cos": {
            "count": 699714,
            "mean": 0.9425532221794128,
            "quantiles": [
              0.034413792192935944,
              0.9271090626716614,
              0.9858554601669312,
              0.9986038208007812,
              0.9999593496322632,
              1.0000001192092896
            ]
          }
        },
        "validation": {
          "mean_norm": {
            "count": 46536,
            "mean": 0.2862984836101532,
            "quantiles": [
              0.0,
              0.16849829256534576,
              0.2566148489713669,
              0.36954689025878906,
              0.5931728780269623,
              2.627723455429077
            ]
          },
          "max_norm": {
            "count": 46536,
            "mean": 0.675645649433136,
            "quantiles": [
              0.0,
              0.459771953523159,
              0.6311751306056976,
              0.8428739607334137,
              1.2394645512104034,
              3.842026948928833
            ]
          },
          "relation_change": {
            "count": 46536,
            "mean": 0.43653061985969543,
            "quantiles": [
              0.0,
              0.1493135616183281,
              0.32526570558547974,
              0.6126074343919754,
              1.2450166642665863,
              4.779839038848877
            ]
          },
          "u_norm": {
            "count": 243947,
            "mean": 0.2527010142803192,
            "quantiles": [
              0.0002493632782716304,
              0.050148675218224525,
              0.14932233095169067,
              0.37935782968997955,
              0.8028409123420708,
              3.842026948928833
            ]
          },
          "v_norm": {
            "count": 240204,
            "mean": 0.253571093082428,
            "quantiles": [
              0.0002665175125002861,
              0.04942433349788189,
              0.14770196378231049,
              0.3806248679757118,
              0.8106738120317458,
              3.8276753425598145
            ]
          },
          "u_cos": {
            "count": 243947,
            "mean": 0.9289114475250244,
            "quantiles": [
              0.07180996239185333,
              0.9011654555797577,
              0.977566123008728,
              0.9975573420524597,
              0.9999332249164581,
              1.0000001192092896
            ]
          },
          "v_cos": {
            "count": 240204,
            "mean": 0.929186224937439,
            "quantiles": [
              0.08072295784950256,
              0.901649609208107,
              0.9778378009796143,
              0.9976004660129547,
              0.9999359250068665,
              1.0000001192092896
            ]
          }
        },
        "validation_populations": {
          "positive": {
            "mean_norm": {
              "count": 2216,
              "mean": 0.22995221614837646,
              "quantiles": [
                0.0,
                0.12456032447516918,
                0.1981434002518654,
                0.30410903692245483,
                0.5048646628856659,
                1.359205961227417
              ]
            },
            "max_norm": {
              "count": 2216,
              "mean": 0.6565308570861816,
              "quantiles": [
                0.0,
                0.45372315496206284,
                0.6255707442760468,
                0.8151928186416626,
                1.1585366129875183,
                2.1552438735961914
              ]
            },
            "relation_change": {
              "count": 2216,
              "mean": 0.29315420985221863,
              "quantiles": [
                0.0,
                0.07291902229189873,
                0.21638793498277664,
                0.42401108890771866,
                0.8906709551811218,
                2.2365739345550537
              ]
            }
          },
          "negative": {
            "mean_norm": {
              "count": 44320,
              "mean": 0.2891157865524292,
              "quantiles": [
                0.0,
                0.17149289324879646,
                0.25955651700496674,
                0.3722152039408684,
                0.5968707203865049,
                2.627723455429077
              ]
            },
            "max_norm": {
              "count": 44320,
              "mean": 0.6766013503074646,
              "quantiles": [
                0.0,
                0.4600222110748291,
                0.6316202878952026,
                0.8438508212566376,
                1.243686348199844,
                3.842026948928833
              ]
            },
            "relation_change": {
              "count": 44320,
              "mean": 0.443699449300766,
              "quantiles": [
                0.0,
                0.15289758145809174,
                0.3316373825073242,
                0.6236955523490906,
                1.2603942215442654,
                4.779839038848877
              ]
            }
          }
        }
      }
    },
    {
      "seed": 2,
      "substitution": {
        "train": {
          "mean_norm": {
            "count": 73728,
            "mean": 0.510314404964447,
            "quantiles": [
              0.0,
              0.30005987733602524,
              0.44741030037403107,
              0.6472675502300262,
              1.0835384666919705,
              4.580605506896973
            ]
          },
          "max_norm": {
            "count": 73728,
            "mean": 1.1078766584396362,
            "quantiles": [
              0.0,
              0.777809277176857,
              1.0371128916740417,
              1.3581662774085999,
              1.978471106290817,
              6.11606502532959
            ]
          },
          "relation_change": {
            "count": 73728,
            "mean": 0.602440595626831,
            "quantiles": [
              0.0,
              0.24258915334939957,
              0.49347852170467377,
              0.838883563876152,
              1.6456281244754787,
              6.121732711791992
            ]
          },
          "u_norm": {
            "count": 707013,
            "mean": 0.4515676200389862,
            "quantiles": [
              0.001546889659948647,
              0.1268899142742157,
              0.31896889209747314,
              0.6550619006156921,
              1.302158308029175,
              6.11606502532959
            ]
          },
          "v_norm": {
            "count": 699107,
            "mean": 0.4371829032897949,
            "quantiles": [
              0.0016466424567624927,
              0.11973640322685242,
              0.30238640308380127,
              0.6321806013584137,
              1.2803949952125533,
              5.504184246063232
            ]
          },
          "u_cos": {
            "count": 707013,
            "mean": 0.9715895652770996,
            "quantiles": [
              0.3158455193042755,
              0.971517026424408,
              0.9958854913711548,
              0.9995070695877075,
              0.9999780654907227,
              1.0
            ]
          },
          "v_cos": {
            "count": 699107,
            "mean": 0.9728662967681885,
            "quantiles": [
              0.31852155923843384,
              0.973570317029953,
              0.9963357448577881,
              0.9995629191398621,
              0.9999796748161316,
              1.0
            ]
          }
        },
        "validation": {
          "mean_norm": {
            "count": 46536,
            "mean": 0.5529906153678894,
            "quantiles": [
              0.0,
              0.340119443833828,
              0.4940866380929947,
              0.6964176595211029,
              1.132992684841156,
              3.9278411865234375
            ]
          },
          "max_norm": {
            "count": 46536,
            "mean": 1.1251616477966309,
            "quantiles": [
              0.0,
              0.790011391043663,
              1.0527507662773132,
              1.3806605339050293,
              2.017431318759918,
              5.3334269523620605
            ]
          },
          "relation_change": {
            "count": 46536,
            "mean": 0.7134473919868469,
            "quantiles": [
              0.0,
              0.3219292536377907,
              0.5867444574832916,
              0.9817106127738953,
              1.8736548721790314,
              8.128849983215332
            ]
          },
          "u_norm": {
            "count": 243947,
            "mean": 0.5055286288261414,
            "quantiles": [
              0.0015198354376479983,
              0.15339289605617523,
              0.37300148606300354,
              0.7394972145557404,
              1.3988648295402524,
              5.3334269523620605
            ]
          },
          "v_norm": {
            "count": 240204,
            "mean": 0.5074335336685181,
            "quantiles": [
              0.0022692037746310234,
              0.15229960530996323,
              0.37119999527931213,
              0.7397177517414093,
              1.4215816318988799,
              5.08599853515625
            ]
          },
          "u_cos": {
            "count": 243947,
            "mean": 0.9655518531799316,
            "quantiles": [
              0.30379095673561096,
              0.961389034986496,
              0.9942352771759033,
              0.9992752969264984,
              0.9999688863754272,
              1.0
            ]
          },
          "v_cos": {
            "count": 240204,
            "mean": 0.9652162194252014,
            "quantiles": [
              0.2751828134059906,
              0.9613848477602005,
              0.9942579567432404,
              0.9992800503969193,
              0.9999688863754272,
              1.0
            ]
          }
        },
        "validation_populations": {
          "positive": {
            "mean_norm": {
              "count": 2216,
              "mean": 0.46155354380607605,
              "quantiles": [
                0.0,
                0.26517070829868317,
                0.396821990609169,
                0.5843520611524582,
                1.005491316318512,
                2.54874324798584
              ]
            },
            "max_norm": {
              "count": 2216,
              "mean": 1.095011830329895,
              "quantiles": [
                0.0,
                0.7748437523841858,
                1.0192276239395142,
                1.347662627696991,
                1.9483267068862915,
                3.499887704849243
              ]
            },
            "relation_change": {
              "count": 2216,
              "mean": 0.49380284547805786,
              "quantiles": [
                0.0,
                0.1427408903837204,
                0.407645583152771,
                0.7021899074316025,
                1.3819762766361237,
                3.8350727558135986
              ]
            }
          },
          "negative": {
            "mean_norm": {
              "count": 44320,
              "mean": 0.5575624704360962,
              "quantiles": [
                0.0,
                0.34441567212343216,
                0.49890531599521637,
                0.7010921090841293,
                1.1371107757091516,
                3.9278411865234375
              ]
            },
            "max_norm": {
              "count": 44320,
              "mean": 1.12666916847229,
              "quantiles": [
                0.0,
                0.790776938199997,
                1.0541128516197205,
                1.3823972642421722,
                2.0203932046890243,
                5.3334269523620605
              ]
            },
            "relation_change": {
              "count": 44320,
              "mean": 0.7244296669960022,
              "quantiles": [
                0.0,
                0.33046480268239975,
                0.5969088971614838,
                0.995887815952301,
                1.8918920874595642,
                8.128849983215332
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
          "R2": 0.9810608501101221,
          "MSE": 0.00030853649047456265,
          "cosine": {
            "count": 5523,
            "mean": 0.9312299635416912,
            "quantiles": [
              0.0,
              0.9989561019652151,
              0.9994712328089912,
              0.9997256188904463,
              0.9998885049458534,
              0.9999793926612519
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.8833440309432201,
          "MSE": 0.0019004349981370829,
          "cosine": {
            "count": 5523,
            "mean": 0.9308993895906015,
            "quantiles": [
              0.0,
              0.9985732714234663,
              0.9991349235897763,
              0.9994327545920478,
              0.999685799576568,
              0.9998893956840808
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "one": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9937090269798242,
          "MSE": 0.00010248584274379576,
          "cosine": {
            "count": 5523,
            "mean": 0.931677518736164,
            "quantiles": [
              0.0,
              0.9996217667417366,
              0.9998195662499659,
              0.9999119766127558,
              0.9999677623490865,
              0.9999959392556018
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "train_only": true
    },
    {
      "seed": 1,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9763679937645835,
          "MSE": 0.0002315443416379916,
          "cosine": {
            "count": 5523,
            "mean": 0.9311463463314845,
            "quantiles": [
              0.0,
              0.9987916403011232,
              0.9993780840053057,
              0.9996596583570163,
              0.9998537067525267,
              0.9999691594679161
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.845173742583815,
          "MSE": 0.001516974203738103,
          "cosine": {
            "count": 5523,
            "mean": 0.9307397919545628,
            "quantiles": [
              0.0,
              0.9982349375168986,
              0.9989305384996078,
              0.9993123595201837,
              0.9996283406444938,
              0.9998950470621047
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "one": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9915181720060005,
          "MSE": 8.310421295565093e-05,
          "cosine": {
            "count": 5523,
            "mean": 0.9316244983997352,
            "quantiles": [
              0.0,
              0.9995249989268278,
              0.9997732452042556,
              0.9998882544189764,
              0.9999573379205802,
              0.999993041630026
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "train_only": true
    },
    {
      "seed": 2,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9894628147008027,
          "MSE": 0.003847018286836011,
          "cosine": {
            "count": 5523,
            "mean": 0.931593730470911,
            "quantiles": [
              0.0,
              0.9994765083599373,
              0.9997674619984074,
              0.9998952023158894,
              0.9999659085041893,
              0.9999946258904686
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.930569338984279,
          "MSE": 0.025348422278854497,
          "cosine": {
            "count": 5523,
            "mean": 0.9312123926208387,
            "quantiles": [
              0.0,
              0.9989141560753909,
              0.9994404853912711,
              0.9996955650936782,
              0.9998671873270826,
              0.9999782558209146
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "one": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9968587075165307,
          "MSE": 0.0011468536696538356,
          "cosine": {
            "count": 5523,
            "mean": 0.9318072357514666,
            "quantiles": [
              0.0,
              0.999820243809754,
              0.9999277452728353,
              0.9999697298898829,
              0.9999918890512661,
              0.9999994068616582
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "train_only": true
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
          "R2": 0.9357950019956027,
          "MSE": 0.007716291773727478,
          "cosine": {
            "count": 46536,
            "mean": 0.8533147676401044,
            "quantiles": [
              0.0,
              0.9966591822453288,
              0.998609927874928,
              0.9992739428523372,
              0.999675464226047,
              0.9999329594064992
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.8476637999162387,
          "MSE": 0.01830808510369745,
          "cosine": {
            "count": 46536,
            "mean": 0.8526045794569643,
            "quantiles": [
              0.0,
              0.9951373535875809,
              0.997837748885877,
              0.9988002196812207,
              0.9994205530433214,
              0.9999083966231335
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "one": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.9718680987634597,
          "MSE": 0.0033809510916262757,
          "cosine": {
            "count": 46536,
            "mean": 0.854191712500814,
            "quantiles": [
              0.0,
              0.998484902415212,
              0.9994294170358271,
              0.9997339501608717,
              0.9998991894588803,
              0.9999872314536832
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "train_only": true
    },
    {
      "seed": 1,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.8583552347495995,
          "MSE": 0.00572428457741623,
          "cosine": {
            "count": 46536,
            "mean": 0.8530759715782729,
            "quantiles": [
              0.0,
              0.9960184428515764,
              0.9981996024495563,
              0.9990310804356186,
              0.9995573967645361,
              0.9999479132637743
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.6294771285910923,
          "MSE": 0.014973926884177528,
          "cosine": {
            "count": 46536,
            "mean": 0.8531727674909971,
            "quantiles": [
              0.0,
              0.9964375680696503,
              0.9982253643460866,
              0.9989840151394509,
              0.9995051352260569,
              0.9999365973394377
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "one": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.9363596224355979,
          "MSE": 0.0025718961879660635,
          "cosine": {
            "count": 46536,
            "mean": 0.8540450440226917,
            "quantiles": [
              0.0,
              0.9981004359700026,
              0.9992163308903306,
              0.9996030772584101,
              0.9998378635257082,
              0.99997631792185
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "train_only": true
    },
    {
      "seed": 2,
      "probes": {
        "raw": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.9126500346311122,
          "MSE": 0.015708798968014765,
          "cosine": {
            "count": 46536,
            "mean": 0.8518943494729961,
            "quantiles": [
              0.0,
              0.9934934934108951,
              0.9972234014271726,
              0.998556510957888,
              0.9993471682719798,
              0.9998854201198671
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "z": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.8093099833669083,
          "MSE": 0.034293214929694345,
          "cosine": {
            "count": 46536,
            "mean": 0.8506278297900373,
            "quantiles": [
              0.0,
              0.9910020426808631,
              0.9958304805194178,
              0.9976210650495696,
              0.9988126129335032,
              0.9997298483220847
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        },
        "one": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.962197289946634,
          "MSE": 0.006798344683557128,
          "cosine": {
            "count": 46536,
            "mean": 0.8536100375881811,
            "quantiles": [
              0.0,
              0.9971331926360075,
              0.9988829088830011,
              0.9994811253178455,
              0.9998066358705157,
              0.9999776681201493
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "train_only": true
    }
  ]
}

14_COMPUTE_AUDIT.json

{
  "cora": {
    "RAW": [
      {
        "training_and_reporting_wall_seconds": 12.665005835704505,
        "peak_GPU_allocated_bytes": 91779072,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 47828098
      },
      {
        "training_and_reporting_wall_seconds": 11.937822319101542,
        "peak_GPU_allocated_bytes": 93385728,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 47828385
      },
      {
        "training_and_reporting_wall_seconds": 14.192672525998205,
        "peak_GPU_allocated_bytes": 93426688,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 47828416
      }
    ],
    "SHARED": [
      {
        "training_and_reporting_wall_seconds": 15.760082353837788,
        "peak_GPU_allocated_bytes": 155095552,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 47828098
      },
      {
        "training_and_reporting_wall_seconds": 16.021335417870432,
        "peak_GPU_allocated_bytes": 156390912,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 47828385
      },
      {
        "training_and_reporting_wall_seconds": 17.46077566500753,
        "peak_GPU_allocated_bytes": 156812800,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 47828416
      }
    ],
    "BI": [
      {
        "training_and_reporting_wall_seconds": 10.649008866865188,
        "peak_GPU_allocated_bytes": 106508800,
        "virtual_hyperedge_recomputation_count": 721604,
        "local_descriptor_cache_bytes": 113646942,
        "canonical_feature_cache_bytes": 47828098
      },
      {
        "training_and_reporting_wall_seconds": 15.701367073692381,
        "peak_GPU_allocated_bytes": 108380160,
        "virtual_hyperedge_recomputation_count": 726094,
        "local_descriptor_cache_bytes": 113395246,
        "canonical_feature_cache_bytes": 47828385
      },
      {
        "training_and_reporting_wall_seconds": 16.883745200000703,
        "peak_GPU_allocated_bytes": 108678656,
        "virtual_hyperedge_recomputation_count": 727297,
        "local_descriptor_cache_bytes": 113441890,
        "canonical_feature_cache_bytes": 47828416
      }
    ]
  },
  "pubmed": {
    "RAW": [
      {
        "training_and_reporting_wall_seconds": 77.01625723578036,
        "peak_GPU_allocated_bytes": 178194432,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 493816403
      },
      {
        "training_and_reporting_wall_seconds": 92.09642467508093,
        "peak_GPU_allocated_bytes": 180102144,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 493816432
      },
      {
        "training_and_reporting_wall_seconds": 92.74371301103383,
        "peak_GPU_allocated_bytes": 176257536,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 493816476
      }
    ],
    "SHARED": [
      {
        "training_and_reporting_wall_seconds": 164.8308113887906,
        "peak_GPU_allocated_bytes": 615414272,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 493816403
      },
      {
        "training_and_reporting_wall_seconds": 141.94509154837579,
        "peak_GPU_allocated_bytes": 615153152,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 493816432
      },
      {
        "training_and_reporting_wall_seconds": 140.36505360156298,
        "peak_GPU_allocated_bytes": 614793728,
        "virtual_hyperedge_recomputation_count": 0,
        "local_descriptor_cache_bytes": 0,
        "canonical_feature_cache_bytes": 493816476
      }
    ],
    "BI": [
      {
        "training_and_reporting_wall_seconds": 165.59204038372263,
        "peak_GPU_allocated_bytes": 224251392,
        "virtual_hyperedge_recomputation_count": 9443027,
        "local_descriptor_cache_bytes": 1328825676,
        "canonical_feature_cache_bytes": 493816403
      },
      {
        "training_and_reporting_wall_seconds": 144.091921872925,
        "peak_GPU_allocated_bytes": 223239680,
        "virtual_hyperedge_recomputation_count": 9447518,
        "local_descriptor_cache_bytes": 1329990428,
        "canonical_feature_cache_bytes": 493816432
      },
      {
        "training_and_reporting_wall_seconds": 129.01064388407394,
        "peak_GPU_allocated_bytes": 213721088,
        "virtual_hyperedge_recomputation_count": 9442776,
        "local_descriptor_cache_bytes": 1327717210,
        "canonical_feature_cache_bytes": 493816476
      }
    ]
  }
}

All validation metrics and per-seed values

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
    "U": {
      "ce": {
        "mean": 0.3403130167780142,
        "median": 0.35312587836861675,
        "std": 0.07069004367885287,
        "wins": 3,
        "per_seed": [
          0.4037203038948336,
          0.26409286807059207,
          0.35312587836861675
        ]
      },
      "mrr": {
        "mean": 0.7372643320887268,
        "median": 0.7258720769702358,
        "std": 0.032111910019031756,
        "wins": 3,
        "per_seed": [
          0.71240171036799,
          0.7735192089279542,
          0.7258720769702358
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
        "mean": 0.9294884028008693,
        "median": 0.9334318842255923,
        "std": 0.017521494847628803,
        "wins": 3,
        "per_seed": [
          0.9103312177420521,
          0.9447021064349638,
          0.9334318842255923
        ]
      }
    },
    "V": {
      "ce": {
        "mean": 0.3395455670949949,
        "median": 0.35265938678563213,
        "std": 0.07014805502497946,
        "wins": 3,
        "per_seed": [
          0.40221127222215936,
          0.2637660422771932,
          0.35265938678563213
        ]
      },
      "mrr": {
        "mean": 0.7374755699425503,
        "median": 0.726188933750971,
        "std": 0.031933064800960274,
        "wins": 3,
        "per_seed": [
          0.7127185671487253,
          0.7735192089279542,
          0.726188933750971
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
        "mean": 0.9296515298279093,
        "median": 0.9334759791235958,
        "std": 0.017353368660511948,
        "wins": 3,
        "per_seed": [
          0.9107049400743107,
          0.9447736702858217,
          0.9334759791235958
        ]
      }
    },
    "ONE": {
      "ce": {
        "mean": 0.3400161187058464,
        "median": 0.35312495604627375,
        "std": 0.07045144824230883,
        "wins": 3,
        "per_seed": [
          0.40299245112553106,
          0.2639309489457346,
          0.35312495604627375
        ]
      },
      "mrr": {
        "mean": 0.7372643320887268,
        "median": 0.7258720769702358,
        "std": 0.032111910019031756,
        "wins": 3,
        "per_seed": [
          0.71240171036799,
          0.7735192089279542,
          0.7258720769702358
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
        "mean": 0.9295676772349849,
        "median": 0.9334651361158901,
        "std": 0.017446744540403254,
        "wins": 3,
        "per_seed": [
          0.9105018143966227,
          0.9447360811924418,
          0.9334651361158901
        ]
      }
    },
    "BI": {
      "ce": {
        "mean": 0.3399000977392714,
        "median": 0.35280567753160597,
        "std": 0.07029751524782804,
        "wins": 3,
        "per_seed": [
          0.4028506590423536,
          0.26404395664385444,
          0.35280567753160597
        ]
      },
      "mrr": {
        "mean": 0.7374702889962045,
        "median": 0.726217738912856,
        "std": 0.03194530066600295,
        "wins": 3,
        "per_seed": [
          0.7126739191478035,
          0.7735192089279542,
          0.726217738912856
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
        "mean": 0.9295726168273841,
        "median": 0.9334983880061877,
        "std": 0.017466217018491607,
        "wins": 3,
        "per_seed": [
          0.91047759834608,
          0.9447418641298847,
          0.9334983880061877
        ]
      }
    },
    "SHUFFLE": {
      "ce": {
        "mean": 0.34007896432797485,
        "median": 0.3527553810925566,
        "std": 0.07072611809852139,
        "wins": 3,
        "per_seed": [
          0.4036096698115368,
          0.26387184207983105,
          0.3527553810925566
        ]
      },
      "mrr": {
        "mean": 0.7373550683486645,
        "median": 0.726188933750971,
        "std": 0.03207357111975805,
        "wins": 3,
        "per_seed": [
          0.7123570623670683,
          0.7735192089279542,
          0.726188933750971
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
        "mean": 0.9294799693504315,
        "median": 0.9334340528271335,
        "std": 0.01758284094942554,
        "wins": 3,
        "per_seed": [
          0.9102567624224724,
          0.9447490928016886,
          0.9334340528271335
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
    "U": {
      "ce": {
        "mean": 0.12862995363791244,
        "median": 0.1219824340415776,
        "std": 0.011813267166188626,
        "wins": 3,
        "per_seed": [
          0.12163813572312515,
          0.1219824340415776,
          0.1422692911490346
        ]
      },
      "mrr": {
        "mean": 0.921522054543264,
        "median": 0.9245806277056277,
        "std": 0.005457818447933695,
        "wins": 3,
        "per_seed": [
          0.9245806277056277,
          0.9247647308567887,
          0.9152208050673755
        ]
      },
      "hits10": {
        "mean": 0.9986462093862816,
        "median": 0.9986462093862816,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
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
        "mean": 0.9886662342057763,
        "median": 0.9889881005714919,
        "std": 0.0007154786792781569,
        "wins": 3,
        "per_seed": [
          0.9889881005714919,
          0.9891642481167485,
          0.987846353929088
        ]
      }
    },
    "V": {
      "ce": {
        "mean": 0.12737378656198514,
        "median": 0.12191271925613449,
        "std": 0.010338215818784609,
        "wins": 3,
        "per_seed": [
          0.12091131938675344,
          0.12191271925613449,
          0.13929732104306744
        ]
      },
      "mrr": {
        "mean": 0.9211745935572649,
        "median": 0.9233405483405484,
        "std": 0.005608013412058225,
        "wins": 3,
        "per_seed": [
          0.9253766227254493,
          0.9233405483405484,
          0.9148066096057973
        ]
      },
      "hits10": {
        "mean": 0.9986462093862816,
        "median": 0.9986462093862816,
        "std": 0.0004512635379061436,
        "wins": 3,
        "per_seed": [
          0.9981949458483754,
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
        "mean": 0.9886574641622897,
        "median": 0.9890049618625292,
        "std": 0.0007202128376810441,
        "wins": 3,
        "per_seed": [
          0.9890049618625292,
          0.9891380398056798,
          0.9878293908186603
        ]
      }
    },
    "ONE": {
      "ce": {
        "mean": 0.12834911176874333,
        "median": 0.12248096546426471,
        "std": 0.011434285119390188,
        "wins": 3,
        "per_seed": [
          0.12104030835219434,
          0.12248096546426471,
          0.141526061489771
        ]
      },
      "mrr": {
        "mean": 0.9208030028201509,
        "median": 0.9236324370575273,
        "std": 0.005132113126484636,
        "wins": 3,
        "per_seed": [
          0.9236324370575273,
          0.9238976439224634,
          0.9148789274804618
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
        "mean": 0.9886777397968826,
        "median": 0.9889851885369286,
        "std": 0.0007188051207050341,
        "wins": 3,
        "per_seed": [
          0.9889851885369286,
          0.9891916884424403,
          0.9878563424112786
        ]
      }
    },
    "BI": {
      "ce": {
        "mean": 0.12837197593972277,
        "median": 0.12217733597565893,
        "std": 0.012111612005054345,
        "wins": 3,
        "per_seed": [
          0.12061061404282972,
          0.12217733597565893,
          0.14232797780067968
        ]
      },
      "mrr": {
        "mean": 0.9201322464973187,
        "median": 0.9229258319398211,
        "std": 0.0053924010321754635,
        "wins": 3,
        "per_seed": [
          0.9235546756192062,
          0.9229258319398211,
          0.9139162319329287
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
        "mean": 0.9886479321703657,
        "median": 0.9889842925262937,
        "std": 0.000719514216666281,
        "wins": 3,
        "per_seed": [
          0.9889842925262937,
          0.9891376630739355,
          0.987821840910868
        ]
      }
    },
    "SHUFFLE": {
      "ce": {
        "mean": 0.13039239088475,
        "median": 0.12891939560813345,
        "std": 0.009003828132804093,
        "wins": 3,
        "per_seed": [
          0.12891939560813345,
          0.1222158848356713,
          0.14004189221044522
        ]
      },
      "mrr": {
        "mean": 0.9204177666497161,
        "median": 0.9229490675790315,
        "std": 0.005070874310125404,
        "wins": 3,
        "per_seed": [
          0.9229490675790315,
          0.9237246595662659,
          0.9145795728038508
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
        "mean": 0.988748390574837,
        "median": 0.9890551282761406,
        "std": 0.0006752779505780517,
        "wins": 3,
        "per_seed": [
          0.9890551282761406,
          0.9892158552747331,
          0.987974188173637
        ]
      }
    }
  }
}

No causal claim. No novel method claim before targeted novelty audit. No rescue, test, PhaseB or Innovation1 combination. U/V follow canonical sorted IDs; not semantic endpoint roles.

TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
HISTORICAL_RESULTS_MODIFIED: NO
