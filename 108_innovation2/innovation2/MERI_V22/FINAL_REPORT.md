# V22 MERI Mixed Endpoint-Role Interaction

FINAL_STATUS: MERI_REJECTED_NO_GAIN
REASON: MERI fails the both-dataset RAW/Z CE gate.

| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR | Mean DeltaHits10 | Mean DeltaAUC |
|---|---|---:|---:|---:|---:|---:|
| cora | MERI_vs_RAW | -0.0002530035417 | 1/3 | 1.160647548e-06 | 0 | -3.349284602e-05 |
| cora | MERI_vs_DUP | -0.004471125076 | 1/3 | -0.005439891752 | 0.001267427123 | -0.0005857633718 |
| cora | MERI_vs_FIRST | -0.0002246294265 | 1/3 | -0.0006406774468 | 0 | -3.42157132e-05 |
| cora | MERI_vs_SHUFFLE | -9.456586919e-05 | 1/3 | -9.601720628e-06 | 0 | -8.192494711e-05 |
| cora | MERI_vs_Z | 0.002064328136 | 3/3 | 0.0001424624523 | 0.001267427123 | 0.001389350721 |
| pubmed | MERI_vs_RAW | -0.000861528062 | 1/3 | -0.0005363231333 | 0 | 3.512768966e-05 |
| pubmed | MERI_vs_DUP | -0.00267565347 | 0/3 | -0.001880962666 | 0 | 2.34982183e-05 |
| pubmed | MERI_vs_FIRST | -0.0003426704016 | 1/3 | -0.0004246321936 | 0 | -1.754178396e-05 |
| pubmed | MERI_vs_SHUFFLE | -0.0008945389164 | 1/3 | -0.001088341228 | 0.0001504211793 | 1.931174436e-06 |
| pubmed | MERI_vs_Z | 0.004213476928 | 1/3 | 0.002445422357 | 0 | 0.0002647813245 |

## Algebra, sources, determinism

{
  "state": "PASS",
  "additive_max_error": 1.7763568394002505e-15,
  "bilinear_cross_term_max_error": 1.4210854715202004e-14,
  "explicit_formula_max_error": 0.0,
  "tolerance": 1e-10,
  "dtype": "float64"
}
{
  "state": "PASS",
  "datasets": {
    "cora": {
      "state": "PASS",
      "canonical_FF_Z_RAW_identity": "BITWISE_EXACT",
      "V21_context_recomputation": {
        "state": "PASS",
        "dataset": "cora",
        "candidate_count": 64,
        "explicit_member_recomputations": 725,
        "descriptor_match": "BITWISE_EXACT",
        "latent_max_error": 0.0,
        "algebra_max_error": 0.0,
        "canonical_Z_RAW_unchanged": "BITWISE_EXACT",
        "empty_context": "ZERO_LATENT_VALID_0",
        "trainable_parameters": {
          "Z": 26385,
          "RAW": 28481,
          "DUP": 32625,
          "CC": 32625,
          "AA": 32625
        },
        "test_opened": false
      },
      "shared_relation_operator": "literal SAME self.relation module for all four evaluations",
      "new_relation_parameters": 0,
      "trainable_parameters": {
        "Z": 26385,
        "RAW": 28481,
        "DUP": 30529,
        "MERI": 30529,
        "FIRST": 30529,
        "SHUFFLE": 30529
      },
      "shuffle_RAW_Z_unchanged": "BITWISE_EXACT",
      "shuffle_valid_token_counts_unchanged": true,
      "test_opened": false
    },
    "pubmed": {
      "state": "PASS",
      "canonical_FF_Z_RAW_identity": "BITWISE_EXACT",
      "V21_context_recomputation": {
        "state": "PASS",
        "dataset": "pubmed",
        "candidate_count": 64,
        "explicit_member_recomputations": 1764,
        "descriptor_match": "BITWISE_EXACT",
        "latent_max_error": 0.0,
        "algebra_max_error": 0.0,
        "canonical_Z_RAW_unchanged": "BITWISE_EXACT",
        "empty_context": "ZERO_LATENT_VALID_0",
        "trainable_parameters": {
          "Z": 26385,
          "RAW": 28481,
          "DUP": 32625,
          "CC": 32625,
          "AA": 32625
        },
        "test_opened": false
      },
      "shared_relation_operator": "literal SAME self.relation module for all four evaluations",
      "new_relation_parameters": 0,
      "trainable_parameters": {
        "Z": 26385,
        "RAW": 28481,
        "DUP": 30529,
        "MERI": 30529,
        "FIRST": 30529,
        "SHUFFLE": 30529
      },
      "shuffle_RAW_Z_unchanged": "BITWISE_EXACT",
      "shuffle_valid_token_counts_unchanged": true,
      "test_opened": false
    }
  },
  "test_opened": false
}
{
  "state": "PASS",
  "pairs": [
    {
      "arm": "MERI",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true,
        "optimizer_steps": true
      },
      "checkpoint_hashes": [
        "edc3286a6f9ba1ed75b560ab7609db03490f8b938855ba4575313def73622030",
        "edc3286a6f9ba1ed75b560ab7609db03490f8b938855ba4575313def73622030"
      ],
      "score_hashes": [
        "fba118061f105ed0ab089edbd82c1ab71a050f2f86138f7829093b1da55a6aea",
        "fba118061f105ed0ab089edbd82c1ab71a050f2f86138f7829093b1da55a6aea"
      ],
      "trajectory_hashes": [
        "8d4c5df4790bb6d47f28ef60de241eead53042f1915c9a60018f8f97a7ee7176",
        "8d4c5df4790bb6d47f28ef60de241eead53042f1915c9a60018f8f97a7ee7176"
      ]
    },
    {
      "arm": "FIRST",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true,
        "optimizer_steps": true
      },
      "checkpoint_hashes": [
        "b3a2358ed9ed45004b0d939b69237f76afda9580c3b304e2d9714633dcc4a8ad",
        "b3a2358ed9ed45004b0d939b69237f76afda9580c3b304e2d9714633dcc4a8ad"
      ],
      "score_hashes": [
        "f01326404b92195da377f699ba39f99254662b271f8d4d6a891f8cada39017b3",
        "f01326404b92195da377f699ba39f99254662b271f8d4d6a891f8cada39017b3"
      ],
      "trajectory_hashes": [
        "c3d6792e68a2c88a75cbf9da5d02735344b3ec437e50bcf564029e88f8e80df2",
        "c3d6792e68a2c88a75cbf9da5d02735344b3ec437e50bcf564029e88f8e80df2"
      ]
    },
    {
      "arm": "SHUFFLE",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true,
        "optimizer_steps": true
      },
      "checkpoint_hashes": [
        "f4a44b50fa8f781aea518b89eeee8c39feeabf93fa8a4f1ba898feb969f202e2",
        "f4a44b50fa8f781aea518b89eeee8c39feeabf93fa8a4f1ba898feb969f202e2"
      ],
      "score_hashes": [
        "7b8e8e3a4af0e468c66c06319f4d65be1e77850b9f74b8000ef425b8fb86d02e",
        "7b8e8e3a4af0e468c66c06319f4d65be1e77850b9f74b8000ef425b8fb86d02e"
      ],
      "trajectory_hashes": [
        "876e00d1cce78f8beb037fa4b3c71353f08a6bfe4860868abe7acc5c6da793aa",
        "876e00d1cce78f8beb037fa4b3c71353f08a6bfe4860868abe7acc5c6da793aa"
      ]
    }
  ],
  "canonical_caches_unchanged": true,
  "candidate_order_and_negatives_unchanged": true,
  "test_opened": false
}

## Complete validation metrics and gates

{
  "cora": {
    "metrics": {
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
      "DUP": {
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
      "MERI": {
        "ce": {
          "mean": 0.34434149570885353,
          "median": 0.3691981989596886,
          "std": 0.07037170041188281,
          "wins": 3,
          "per_seed": [
            0.39891153545580205,
            0.26491475271106996,
            0.3691981989596886
          ]
        },
        "mrr": {
          "mean": 0.7322469160446947,
          "median": 0.7178777107534362,
          "std": 0.029535649421315393,
          "wins": 3,
          "per_seed": [
            0.7126453461154282,
            0.7662176912652198,
            0.7178777107534362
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
          "mean": 0.928979263350152,
          "median": 0.93212927756654,
          "std": 0.017177549956157244,
          "wins": 3,
          "per_seed": [
            0.9104447078893724,
            0.9443638045945438,
            0.93212927756654
          ]
        }
      },
      "FIRST": {
        "ce": {
          "mean": 0.34411686628236887,
          "median": 0.368099561362188,
          "std": 0.0704127600100712,
          "wins": 3,
          "per_seed": [
            0.3994053784685854,
            0.26484565901633333,
            0.368099561362188
          ]
        },
        "mrr": {
          "mean": 0.7328875934914558,
          "median": 0.7197788514378469,
          "std": 0.029082965486670727,
          "wins": 3,
          "per_seed": [
            0.7126662377713009,
            0.7662176912652198,
            0.7197788514378469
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
          "mean": 0.9290134790633569,
          "median": 0.9321936127455941,
          "std": 0.017219886185131785,
          "wins": 3,
          "per_seed": [
            0.910425190475502,
            0.9444216339689745,
            0.9321936127455941
          ]
        }
      },
      "SHUFFLE": {
        "ce": {
          "mean": 0.3442469298396651,
          "median": 0.36907279017529326,
          "std": 0.06999783165611824,
          "wins": 3,
          "per_seed": [
            0.39844821685185833,
            0.2652197824918437,
            0.36907279017529326
          ]
        },
        "mrr": {
          "mean": 0.7322565177653231,
          "median": 0.7179065159153212,
          "std": 0.029528646363038594,
          "wins": 3,
          "per_seed": [
            0.7126453461154282,
            0.7662176912652198,
            0.7179065159153212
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
          "mean": 0.9290611882972623,
          "median": 0.932234816174876,
          "std": 0.017104463308923398,
          "wins": 3,
          "per_seed": [
            0.9105921727941709,
            0.94435657592274,
            0.932234816174876
          ]
        }
      }
    },
    "gates": {
      "RAW_mean": false,
      "RAW_wins": false,
      "DUP_mean": false,
      "FIRST_mean": false,
      "SHUFFLE_mean": false,
      "Z_mean": true
    },
    "parameters": {
      "Z": 26385,
      "RAW": 28481,
      "DUP": 30529,
      "MERI": 30529,
      "FIRST": 30529,
      "SHUFFLE": 30529
    }
  },
  "pubmed": {
    "metrics": {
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
      "DUP": {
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
      "MERI": {
        "ce": {
          "mean": 0.12980537073543208,
          "median": 0.12488011599484466,
          "std": 0.011637823717614784,
          "wins": 3,
          "per_seed": [
            0.12488011599484466,
            0.12144000936415804,
            0.14309598684729355
          ]
        },
        "mrr": {
          "mean": 0.9199785698657541,
          "median": 0.9237105128124984,
          "std": 0.006758351402266561,
          "wins": 3,
          "per_seed": [
            0.9237105128124984,
            0.9240480651017656,
            0.9121771316829982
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
          "mean": 0.9887268303189364,
          "median": 0.9890926079937181,
          "std": 0.0007214946260792667,
          "wins": 3,
          "per_seed": [
            0.9890926079937181,
            0.9891921771755138,
            0.987895705787577
          ]
        }
      },
      "FIRST": {
        "ce": {
          "mean": 0.12946270033378462,
          "median": 0.12355838134397813,
          "std": 0.011072152316459674,
          "wins": 3,
          "per_seed": [
            0.12355838134397813,
            0.12259412564692525,
            0.14223559401045052
          ]
        },
        "mrr": {
          "mean": 0.9204032020593392,
          "median": 0.9225814586035704,
          "std": 0.006358136217306097,
          "wins": 3,
          "per_seed": [
            0.9253859182333911,
            0.9225814586035704,
            0.9132422293410561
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
          "mean": 0.9887443721028991,
          "median": 0.9891186839395797,
          "std": 0.0007728601338368145,
          "wins": 3,
          "per_seed": [
            0.9891186839395797,
            0.9892588077845405,
            0.9878556245845771
          ]
        }
      },
      "SHUFFLE": {
        "ce": {
          "mean": 0.12891083181906787,
          "median": 0.12406859035581837,
          "std": 0.01021337709083979,
          "wins": 3,
          "per_seed": [
            0.12406859035581837,
            0.12201918739697049,
            0.14064471770441478
          ]
        },
        "mrr": {
          "mean": 0.921066911093987,
          "median": 0.9241601534245939,
          "std": 0.005640058726681431,
          "wins": 3,
          "per_seed": [
            0.9241601534245939,
            0.9244835702304114,
            0.9145570096269554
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
          "mean": 0.9887248991444998,
          "median": 0.9890579181274354,
          "std": 0.0007225719668698042,
          "wins": 3,
          "per_seed": [
            0.9890579181274354,
            0.9892209106074626,
            0.9878958686986016
          ]
        }
      }
    },
    "gates": {
      "RAW_mean": false,
      "RAW_wins": false,
      "DUP_mean": false,
      "FIRST_mean": false,
      "SHUFFLE_mean": false,
      "Z_mean": true
    },
    "parameters": {
      "Z": 26385,
      "RAW": 28481,
      "DUP": 30529,
      "MERI": 30529,
      "FIRST": 30529,
      "SHUFFLE": 30529
    }
  }
}

## Magnitude, correspondence and nonredundancy

{
  "cora": [
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 0,
      "test_opened": false,
      "train": {
        "candidate_count": 6912,
        "valid_MERI_token_candidate_percentage": 90.45138888888889,
        "valid_token_count": 278479,
        "total_RAW_token_count": 278479
      },
      "validation": {
        "candidate_count": 5523,
        "valid_MERI_token_candidate_percentage": 93.19210573963426,
        "valid_token_count": 117917,
        "total_RAW_token_count": 117917,
        "token_distributions": {
          "norm_FF": {
            "count": 117917,
            "mean": 1.3781309127807617,
            "quantiles": [
              0.7851198315620422,
              1.213073968887329,
              1.3361209630966187,
              1.4925999641418457,
              1.852103853225708,
              2.5925440788269043
            ]
          },
          "norm_FC": {
            "count": 117917,
            "mean": 1.351571798324585,
            "quantiles": [
              0.755023717880249,
              1.1804304122924805,
              1.3088680505752563,
              1.470170259475708,
              1.8387114763259884,
              2.593853235244751
            ]
          },
          "norm_CF": {
            "count": 117917,
            "mean": 1.3513456583023071,
            "quantiles": [
              0.7154476046562195,
              1.1823115348815918,
              1.3079994916915894,
              1.4687541723251343,
              1.8378712177276606,
              2.5952541828155518
            ]
          },
          "norm_CC": {
            "count": 117917,
            "mean": 1.3217904567718506,
            "quantiles": [
              0.676505446434021,
              1.1453279256820679,
              1.2780109643936157,
              1.446671485900879,
              1.8249116897583006,
              2.596564292907715
            ]
          },
          "norm_MERI": {
            "count": 117917,
            "mean": 0.015362408943474293,
            "quantiles": [
              6.199335302881082e-07,
              0.0031923865899443626,
              0.009645137935876846,
              0.021146882325410843,
              0.04982129260897636,
              0.2860356271266937
            ]
          },
          "norm_MERI_over_FF": {
            "count": 117917,
            "mean": 0.012394220568239689,
            "quantiles": [
              2.5881541887429194e-07,
              0.0022350684739649296,
              0.007340154144912958,
              0.016837315633893013,
              0.041912549734115595,
              0.21351532638072968
            ]
          },
          "cos_MERI_FF": {
            "count": 117917,
            "mean": -0.05220978334546089,
            "quantiles": [
              -0.9817895889282227,
              -0.43663179874420166,
              -0.058418333530426025,
              0.3015228807926178,
              0.7124678134918212,
              0.9795663952827454
            ]
          },
          "cos_MERI_dU": {
            "count": 117917,
            "mean": 0.13702671229839325,
            "quantiles": [
              -0.9774542450904846,
              -0.15521694719791412,
              0.15895138680934906,
              0.44896459579467773,
              0.7481128931045531,
              0.9809560179710388
            ]
          },
          "cos_MERI_dV": {
            "count": 117917,
            "mean": 0.13118992745876312,
            "quantiles": [
              -0.9622336030006409,
              -0.16119755804538727,
              0.1535608470439911,
              0.44384896755218506,
              0.7429844379425049,
              0.9823189377784729
            ]
          }
        },
        "candidate_magnitude": {
          "positive": {
            "valid_candidates": 234,
            "mean_token_norm": {
              "count": 234,
              "mean": 0.01789114624261856,
              "quantiles": [
                0.0015291196759790182,
                0.009704746305942535,
                0.016011899337172508,
                0.023352290503680706,
                0.038757201097905626,
                0.06699220836162567
              ]
            },
            "max_token_norm": {
              "count": 234,
              "mean": 0.05893898010253906,
              "quantiles": [
                0.009641961194574833,
                0.03687710873782635,
                0.05232885666191578,
                0.07556348852813244,
                0.11024535335600376,
                0.2233263999223709
              ]
            }
          },
          "negative": {
            "valid_candidates": 4913,
            "mean_token_norm": {
              "count": 4913,
              "mean": 0.017725445330142975,
              "quantiles": [
                0.000755377346649766,
                0.00893432553857565,
                0.014364124275743961,
                0.02292780764400959,
                0.041352941095828974,
                0.2860356271266937
              ]
            },
            "max_token_norm": {
              "count": 4913,
              "mean": 0.04697437211871147,
              "quantiles": [
                0.001996368868276477,
                0.02700258046388626,
                0.04119657725095749,
                0.06041269749403,
                0.0998669385910034,
                0.2860356271266937
              ]
            }
          }
        },
        "label_use": "descriptive only; invalid candidate zero omitted from magnitude populations"
      },
      "MERI_from_RAW": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.06764964421107711,
        "MSE": 3.0044713603922402e-05,
        "cosine": {
          "count": 5523,
          "mean": 0.715403192863607,
          "quantiles": [
            -0.19643094330032956,
            0.6710951482834535,
            0.7906292129103714,
            0.861715405194537,
            0.9267886082453806,
            0.983534951118232
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "MERI_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.09128527423787336,
        "MSE": 2.9283062438569998e-05,
        "cosine": {
          "count": 5523,
          "mean": 0.7030706843743583,
          "quantiles": [
            -0.3275671584271263,
            0.6528483043390256,
            0.7805295892136498,
            0.8545349302185195,
            0.9225612411796424,
            0.9837630663248491
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "shuffle_audit": {
        "state": "PASS",
        "contexts_original": "a22aec2fb0199017d435981744b74cadf56e7f6f4c88b9ad66d85709dc2de044",
        "contexts_shuffle_recovered": "a22aec2fb0199017d435981744b74cadf56e7f6f4c88b9ad66d85709dc2de044",
        "raw_original": "2d18e2f5c3ed31154de491b6c0c87d7bbb14ff526cb847c6de62529054245ec1",
        "raw_shuffle": "2d18e2f5c3ed31154de491b6c0c87d7bbb14ff526cb847c6de62529054245ec1",
        "candidate_count": 12435,
        "shuffle_eligible_candidates": 11860,
        "checked_token_count": 396396,
        "shuffle_eligible_candidate_percentage": 95.37595496582227,
        "singleton_groups": "unchanged, unshufflable; not treated as positive correspondence evidence"
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 1,
      "test_opened": false,
      "train": {
        "candidate_count": 6912,
        "valid_MERI_token_candidate_percentage": 90.42245370370371,
        "valid_token_count": 267073,
        "total_RAW_token_count": 267073
      },
      "validation": {
        "candidate_count": 5523,
        "valid_MERI_token_candidate_percentage": 93.19210573963426,
        "valid_token_count": 117917,
        "total_RAW_token_count": 117917,
        "token_distributions": {
          "norm_FF": {
            "count": 117917,
            "mean": 1.1137861013412476,
            "quantiles": [
              0.7172755002975464,
              1.0135360956192017,
              1.0959556102752686,
              1.1926202774047852,
              1.374744176864624,
              1.7259540557861328
            ]
          },
          "norm_FC": {
            "count": 117917,
            "mean": 1.1044563055038452,
            "quantiles": [
              0.6798983812332153,
              1.0036392211914062,
              1.0850673913955688,
              1.1829228401184082,
              1.3727832317352293,
              1.810279369354248
            ]
          },
          "norm_CF": {
            "count": 117917,
            "mean": 1.1052141189575195,
            "quantiles": [
              0.7146652340888977,
              1.003912329673767,
              1.0876120328903198,
              1.1850121021270752,
              1.3691761255264283,
              1.7275900840759277
            ]
          },
          "norm_CC": {
            "count": 117917,
            "mean": 1.0944368839263916,
            "quantiles": [
              0.6544424295425415,
              0.9915501475334167,
              1.0750834941864014,
              1.1748563051223755,
              1.3652379512786863,
              1.8102988004684448
            ]
          },
          "norm_MERI": {
            "count": 117917,
            "mean": 0.01321252342313528,
            "quantiles": [
              3.541965440945205e-07,
              0.0023237220011651516,
              0.007790760137140751,
              0.018184255808591843,
              0.04514825493097304,
              0.23017995059490204
            ]
          },
          "norm_MERI_over_FF": {
            "count": 117917,
            "mean": 0.0126163549721241,
            "quantiles": [
              2.1115431536600227e-07,
              0.0020481394603848457,
              0.007202311884611845,
              0.01722048968076706,
              0.04374595880508422,
              0.2781141400337219
            ]
          },
          "cos_MERI_FF": {
            "count": 117917,
            "mean": -0.03297659382224083,
            "quantiles": [
              -0.9601698517799377,
              -0.3057229816913605,
              -0.03732312470674515,
              0.24889452755451202,
              0.6075894594192505,
              0.9537819027900696
            ]
          },
          "cos_MERI_dU": {
            "count": 117917,
            "mean": 0.14620539546012878,
            "quantiles": [
              -0.9331178069114685,
              -0.1180163323879242,
              0.16307854652404785,
              0.42790690064430237,
              0.715195381641388,
              0.9755439162254333
            ]
          },
          "cos_MERI_dV": {
            "count": 117917,
            "mean": 0.13212209939956665,
            "quantiles": [
              -0.977728009223938,
              -0.13409088551998138,
              0.14938406646251678,
              0.41581103205680847,
              0.7050791263580322,
              0.9767255783081055
            ]
          }
        },
        "candidate_magnitude": {
          "positive": {
            "valid_candidates": 234,
            "mean_token_norm": {
              "count": 234,
              "mean": 0.016486583277583122,
              "quantiles": [
                0.0010960078798234463,
                0.009035947965458035,
                0.013293598778545856,
                0.021886588539928198,
                0.03968860879540443,
                0.07027247548103333
              ]
            },
            "max_token_norm": {
              "count": 234,
              "mean": 0.05495675280690193,
              "quantiles": [
                0.0034592128358781338,
                0.031132998876273632,
                0.04880008473992348,
                0.07375617139041424,
                0.11377384774386878,
                0.19044747948646545
              ]
            }
          },
          "negative": {
            "valid_candidates": 4913,
            "mean_token_norm": {
              "count": 4913,
              "mean": 0.015735754743218422,
              "quantiles": [
                0.000556459475774318,
                0.007701290771365166,
                0.012710549868643284,
                0.020372940227389336,
                0.03826577216386792,
                0.12494513392448425
              ]
            },
            "max_token_norm": {
              "count": 4913,
              "mean": 0.043301090598106384,
              "quantiles": [
                0.0028735208325088024,
                0.02441551350057125,
                0.03770722448825836,
                0.05560431256890297,
                0.09333979189395904,
                0.23017995059490204
              ]
            }
          }
        },
        "label_use": "descriptive only; invalid candidate zero omitted from magnitude populations"
      },
      "MERI_from_RAW": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.09058834779379288,
        "MSE": 2.6464131868747346e-05,
        "cosine": {
          "count": 5523,
          "mean": 0.7218829134169227,
          "quantiles": [
            -0.2702393603265406,
            0.6829449519795581,
            0.8008217365808888,
            0.8745662367949794,
            0.9333135909193759,
            0.9835953289779076
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "MERI_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.04480139092838753,
        "MSE": 2.7796545040950665e-05,
        "cosine": {
          "count": 5523,
          "mean": 0.6980023750437456,
          "quantiles": [
            -0.6152851082000443,
            0.6450294721485765,
            0.7797583826074964,
            0.8611196790229337,
            0.9262585973131886,
            0.9843863284112689
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "shuffle_audit": {
        "state": "PASS",
        "contexts_original": "8ff41e2d884802f17a6facd722fc5fed414aa1f46c598fbd779fa00d61d06939",
        "contexts_shuffle_recovered": "8ff41e2d884802f17a6facd722fc5fed414aa1f46c598fbd779fa00d61d06939",
        "raw_original": "6cd78c4586c6e142e848e12ec2db9b5ad54e9ceb10c96d2b12c2b871c888159a",
        "raw_shuffle": "6cd78c4586c6e142e848e12ec2db9b5ad54e9ceb10c96d2b12c2b871c888159a",
        "candidate_count": 12435,
        "shuffle_eligible_candidates": 11853,
        "checked_token_count": 384990,
        "shuffle_eligible_candidate_percentage": 95.31966224366707,
        "singleton_groups": "unchanged, unshufflable; not treated as positive correspondence evidence"
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 2,
      "test_opened": false,
      "train": {
        "candidate_count": 6912,
        "valid_MERI_token_candidate_percentage": 91.11689814814815,
        "valid_token_count": 280455,
        "total_RAW_token_count": 280455
      },
      "validation": {
        "candidate_count": 5523,
        "valid_MERI_token_candidate_percentage": 93.19210573963426,
        "valid_token_count": 117917,
        "total_RAW_token_count": 117917,
        "token_distributions": {
          "norm_FF": {
            "count": 117917,
            "mean": 5.8431196212768555,
            "quantiles": [
              1.6443226337432861,
              4.6470255851745605,
              5.550750732421875,
              6.649275302886963,
              9.283619308471678,
              15.57174015045166
            ]
          },
          "norm_FC": {
            "count": 117917,
            "mean": 5.608465194702148,
            "quantiles": [
              1.4900341033935547,
              4.381742477416992,
              5.29783296585083,
              6.438923358917236,
              9.119513130187986,
              15.577433586120605
            ]
          },
          "norm_CF": {
            "count": 117917,
            "mean": 5.631106376647949,
            "quantiles": [
              1.5051647424697876,
              4.399744987487793,
              5.335246562957764,
              6.476882457733154,
              9.164170455932616,
              15.580873489379883
            ]
          },
          "norm_CC": {
            "count": 117917,
            "mean": 5.38743782043457,
            "quantiles": [
              1.2883031368255615,
              4.120141506195068,
              5.0792107582092285,
              6.265594959259033,
              8.995113563537597,
              15.584512710571289
            ]
          },
          "norm_MERI": {
            "count": 117917,
            "mean": 0.04078342765569687,
            "quantiles": [
              2.69476277026115e-06,
              0.006563685368746519,
              0.02132052555680275,
              0.05135805159807205,
              0.14793895781040187,
              0.8721173405647278
            ]
          },
          "norm_MERI_over_FF": {
            "count": 117917,
            "mean": 0.008701440878212452,
            "quantiles": [
              1.9014395036265341e-07,
              0.0010707363253459334,
              0.003966988995671272,
              0.010476666502654552,
              0.03354643359780311,
              0.3006231188774109
            ]
          },
          "cos_MERI_FF": {
            "count": 117917,
            "mean": 0.049853064119815826,
            "quantiles": [
              -0.987186849117279,
              -0.533954381942749,
              0.06589043140411377,
              0.6269447803497314,
              0.8953353762626648,
              0.9914830327033997
            ]
          },
          "cos_MERI_dU": {
            "count": 117917,
            "mean": 0.13630348443984985,
            "quantiles": [
              -0.9806821346282959,
              -0.3102555274963379,
              0.1766192615032196,
              0.5968353748321533,
              0.8751821398735046,
              0.9914668202400208
            ]
          },
          "cos_MERI_dV": {
            "count": 117917,
            "mean": 0.1332760453224182,
            "quantiles": [
              -0.9817515015602112,
              -0.3175181746482849,
              0.17723697423934937,
              0.5986675024032593,
              0.8758284926414489,
              0.9903885722160339
            ]
          }
        },
        "candidate_magnitude": {
          "positive": {
            "valid_candidates": 234,
            "mean_token_norm": {
              "count": 234,
              "mean": 0.05470640957355499,
              "quantiles": [
                0.0038967030122876167,
                0.024474769830703735,
                0.042332397773861885,
                0.072945985943079,
                0.12599774338304995,
                0.2925231456756592
              ]
            },
            "max_token_norm": {
              "count": 234,
              "mean": 0.20018696784973145,
              "quantiles": [
                0.011195750907063484,
                0.10853412188589573,
                0.16597426682710648,
                0.25535958260297775,
                0.4715948045253751,
                0.8721173405647278
              ]
            }
          },
          "negative": {
            "valid_candidates": 4913,
            "mean_token_norm": {
              "count": 4913,
              "mean": 0.04909263551235199,
              "quantiles": [
                0.00040862130117602646,
                0.021595368161797523,
                0.03690461441874504,
                0.062178727239370346,
                0.12816972732543927,
                0.4731568694114685
              ]
            },
            "max_token_norm": {
              "count": 4913,
              "mean": 0.14320972561836243,
              "quantiles": [
                0.0015320946695283055,
                0.06788481771945953,
                0.11442498117685318,
                0.1847866177558899,
                0.35347688794136034,
                0.853744626045227
              ]
            }
          }
        },
        "label_use": "descriptive only; invalid candidate zero omitted from magnitude populations"
      },
      "MERI_from_RAW": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.09680109440433171,
        "MSE": 0.00020395996631142923,
        "cosine": {
          "count": 5523,
          "mean": 0.7208370289654293,
          "quantiles": [
            -0.2125238154213463,
            0.6855908407977473,
            0.7957825534660128,
            0.8630203600802311,
            0.9253824150359344,
            0.9873548341792059
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "MERI_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": -0.0020360764983282653,
        "MSE": 0.00022627933131810912,
        "cosine": {
          "count": 5523,
          "mean": 0.70563243138794,
          "quantiles": [
            -0.16953162707541025,
            0.6621317572994045,
            0.7808539845591878,
            0.8525245618875975,
            0.921791228800302,
            0.9864091074221393
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "shuffle_audit": {
        "state": "PASS",
        "contexts_original": "b92a1f3ab1caa0c9e7852adf5af66bf0632965ab1d02478d55af9c9a17c72a5c",
        "contexts_shuffle_recovered": "b92a1f3ab1caa0c9e7852adf5af66bf0632965ab1d02478d55af9c9a17c72a5c",
        "raw_original": "e9d33e75554dcde250b49c651b04472355aa3b1eb77c14d8b609a5931c44be5e",
        "raw_shuffle": "e9d33e75554dcde250b49c651b04472355aa3b1eb77c14d8b609a5931c44be5e",
        "candidate_count": 12435,
        "shuffle_eligible_candidates": 11888,
        "checked_token_count": 398372,
        "shuffle_eligible_candidate_percentage": 95.6011258544431,
        "singleton_groups": "unchanged, unshufflable; not treated as positive correspondence evidence"
      }
    }
  ],
  "pubmed": [
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 0,
      "test_opened": false,
      "train": {
        "candidate_count": 73728,
        "valid_MERI_token_candidate_percentage": 81.49685329861111,
        "valid_token_count": 7933952,
        "total_RAW_token_count": 7933952
      },
      "validation": {
        "candidate_count": 46536,
        "valid_MERI_token_candidate_percentage": 85.48865394533264,
        "valid_token_count": 1444916,
        "total_RAW_token_count": 1444916,
        "token_distributions": {
          "norm_FF": {
            "count": 1444916,
            "mean": 3.368401050567627,
            "quantiles": [
              1.5718281269073486,
              2.770332455635071,
              3.2021939754486084,
              3.805111885070801,
              4.851519465446472,
              12.118450164794922
            ]
          },
          "norm_FC": {
            "count": 1444916,
            "mean": 3.595088481903076,
            "quantiles": [
              1.650642991065979,
              2.80287629365921,
              3.3080732822418213,
              4.149378180503845,
              5.6487181186676025,
              16.058313369750977
            ]
          },
          "norm_CF": {
            "count": 1444916,
            "mean": 3.5982840061187744,
            "quantiles": [
              1.6867715120315552,
              2.8059155344963074,
              3.314859986305237,
              4.148515462875366,
              5.662978172302246,
              16.19358253479004
            ]
          },
          "norm_CC": {
            "count": 1444916,
            "mean": 3.817521810531616,
            "quantiles": [
              1.6898008584976196,
              2.8421695232391357,
              3.4653395414352417,
              4.573859333992004,
              6.170642733573914,
              18.073293685913086
            ]
          },
          "norm_MERI": {
            "count": 1444916,
            "mean": 0.03475652635097504,
            "quantiles": [
              2.3132822946081433e-07,
              0.0007658461399842054,
              0.006028635893017054,
              0.027187179308384657,
              0.17204814031720161,
              3.1707160472869873
            ]
          },
          "norm_MERI_over_FF": {
            "count": 1444916,
            "mean": 0.009434151463210583,
            "quantiles": [
              6.970891064383977e-08,
              0.0002395201227045618,
              0.0018528224318288267,
              0.008039068663492799,
              0.04514429159462452,
              0.6573483347892761
            ]
          },
          "cos_MERI_FF": {
            "count": 1444916,
            "mean": -0.07175259292125702,
            "quantiles": [
              -0.9939652681350708,
              -0.6299235373735428,
              -0.1376291587948799,
              0.49647000432014465,
              0.8490464836359024,
              0.9950546026229858
            ]
          },
          "cos_MERI_dU": {
            "count": 1444916,
            "mean": 0.11263692378997803,
            "quantiles": [
              -0.9978389143943787,
              -0.4311402216553688,
              0.1712704747915268,
              0.6843156963586807,
              0.9262146800756454,
              0.9984181523323059
            ]
          },
          "cos_MERI_dV": {
            "count": 1444916,
            "mean": 0.11899466812610626,
            "quantiles": [
              -0.9973540902137756,
              -0.4217195212841034,
              0.1789902225136757,
              0.6899599879980087,
              0.9267551600933075,
              0.997836172580719
            ]
          }
        },
        "candidate_magnitude": {
          "positive": {
            "valid_candidates": 1708,
            "mean_token_norm": {
              "count": 1708,
              "mean": 0.03970056399703026,
              "quantiles": [
                0.0007002105703577399,
                0.009771304437890649,
                0.020553702488541603,
                0.05127918906509876,
                0.13626626804471015,
                0.574934720993042
              ]
            },
            "max_token_norm": {
              "count": 1708,
              "mean": 0.3096744120121002,
              "quantiles": [
                0.0058359201066195965,
                0.11483853496611118,
                0.21374642103910446,
                0.4163353145122528,
                0.8772502750158309,
                1.8649088144302368
              ]
            }
          },
          "negative": {
            "valid_candidates": 38075,
            "mean_token_norm": {
              "count": 38075,
              "mean": 0.056306324899196625,
              "quantiles": [
                0.0003008506610058248,
                0.018689113669097424,
                0.039879489690065384,
                0.0754896029829979,
                0.16233482509851455,
                1.0145059823989868
              ]
            },
            "max_token_norm": {
              "count": 38075,
              "mean": 0.24289998412132263,
              "quantiles": [
                0.0022231300827115774,
                0.09274429455399513,
                0.17897869646549225,
                0.3234570324420929,
                0.6742615818977351,
                3.1707160472869873
              ]
            }
          }
        },
        "label_use": "descriptive only; invalid candidate zero omitted from magnitude populations"
      },
      "MERI_from_RAW": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.1401002958105767,
        "MSE": 0.0006672013108942167,
        "cosine": {
          "count": 46536,
          "mean": 0.6270197173626852,
          "quantiles": [
            -0.8192257015113651,
            0.5162680740182503,
            0.7275232732228809,
            0.8570490662322223,
            0.9457867618416222,
            0.9929551680876066
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "MERI_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.172824469859867,
        "MSE": 0.0006418104290073596,
        "cosine": {
          "count": 46536,
          "mean": 0.6112795154314989,
          "quantiles": [
            -0.949177571529578,
            0.5042749727407683,
            0.70690158759538,
            0.8492881197257214,
            0.9434176359526094,
            0.9959277393716214
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "shuffle_audit": {
        "state": "PASS",
        "contexts_original": "63f7477f15b3da00afd6342acaf264ed855f8b5eb7bef93ee9474dc45d657093",
        "contexts_shuffle_recovered": "63f7477f15b3da00afd6342acaf264ed855f8b5eb7bef93ee9474dc45d657093",
        "raw_original": "71f05714877eeb3bcd17952858f0362757537f898b3d848994720391a0088381",
        "raw_shuffle": "71f05714877eeb3bcd17952858f0362757537f898b3d848994720391a0088381",
        "candidate_count": 120264,
        "shuffle_eligible_candidates": 109816,
        "checked_token_count": 9378868,
        "shuffle_eligible_candidate_percentage": 91.3124459522384,
        "singleton_groups": "unchanged, unshufflable; not treated as positive correspondence evidence"
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 1,
      "test_opened": false,
      "train": {
        "candidate_count": 73728,
        "valid_MERI_token_candidate_percentage": 81.396484375,
        "valid_token_count": 7939353,
        "total_RAW_token_count": 7939353
      },
      "validation": {
        "candidate_count": 46536,
        "valid_MERI_token_candidate_percentage": 85.48865394533264,
        "valid_token_count": 1444916,
        "total_RAW_token_count": 1444916,
        "token_distributions": {
          "norm_FF": {
            "count": 1444916,
            "mean": 2.3867380619049072,
            "quantiles": [
              1.0349715948104858,
              1.5647000074386597,
              2.133818745613098,
              2.9632574319839478,
              4.347980618476868,
              12.594091415405273
            ]
          },
          "norm_FC": {
            "count": 1444916,
            "mean": 2.6618926525115967,
            "quantiles": [
              1.0405770540237427,
              1.5917514264583588,
              2.2665385007858276,
              3.377104103565216,
              5.339668273925781,
              17.820127487182617
            ]
          },
          "norm_CF": {
            "count": 1444916,
            "mean": 2.673187494277954,
            "quantiles": [
              1.0379934310913086,
              1.5931369364261627,
              2.276662230491638,
              3.376087725162506,
              5.396085858345032,
              18.069316864013672
            ]
          },
          "norm_CC": {
            "count": 1444916,
            "mean": 2.9349911212921143,
            "quantiles": [
              1.0431803464889526,
              1.6239813268184662,
              2.4671273231506348,
              3.8799617886543274,
              6.0362759828567505,
              18.57244300842285
            ]
          },
          "norm_MERI": {
            "count": 1444916,
            "mean": 0.02806887775659561,
            "quantiles": [
              8.568167686462402e-08,
              0.00023310086180572398,
              0.0023737404262647033,
              0.014755636220797896,
              0.13859420642256737,
              3.1961171627044678
            ]
          },
          "norm_MERI_over_FF": {
            "count": 1444916,
            "mean": 0.009459979832172394,
            "quantiles": [
              7.116434375120662e-08,
              0.00011126137360406574,
              0.0010894848383031785,
              0.006060670712031424,
              0.04487293399870396,
              1.7084479331970215
            ]
          },
          "cos_MERI_FF": {
            "count": 1444916,
            "mean": -0.0643979012966156,
            "quantiles": [
              -0.9969834089279175,
              -0.7907471805810928,
              -0.14800655841827393,
              0.6842867732048035,
              0.9303793609142303,
              0.9963904023170471
            ]
          },
          "cos_MERI_dU": {
            "count": 1444916,
            "mean": 0.12234355509281158,
            "quantiles": [
              -0.9957668781280518,
              -0.4766714572906494,
              0.18732769042253494,
              0.7485081851482391,
              0.9510422646999359,
              0.9983083009719849
            ]
          },
          "cos_MERI_dV": {
            "count": 1444916,
            "mean": 0.12297976016998291,
            "quantiles": [
              -0.995474100112915,
              -0.4737464413046837,
              0.18767226487398148,
              0.7469730228185654,
              0.9513246864080429,
              0.9986773729324341
            ]
          }
        },
        "candidate_magnitude": {
          "positive": {
            "valid_candidates": 1708,
            "mean_token_norm": {
              "count": 1708,
              "mean": 0.03185975179076195,
              "quantiles": [
                0.00026963927666656673,
                0.005825466359965503,
                0.014919495210051537,
                0.03826587740331888,
                0.11175685934722417,
                0.7159862518310547
              ]
            },
            "max_token_norm": {
              "count": 1708,
              "mean": 0.31761395931243896,
              "quantiles": [
                0.0062607452273368835,
                0.09129943884909153,
                0.1962718591094017,
                0.4356004372239113,
                1.009049534797668,
                2.8727123737335205
              ]
            }
          },
          "negative": {
            "valid_candidates": 38075,
            "mean_token_norm": {
              "count": 38075,
              "mean": 0.04975561052560806,
              "quantiles": [
                6.405046588042751e-05,
                0.011960478965193033,
                0.02902877889573574,
                0.06346344575285912,
                0.16787159293889964,
                0.9517226815223694
              ]
            },
            "max_token_norm": {
              "count": 38075,
              "mean": 0.24706017971038818,
              "quantiles": [
                0.00043864798499271274,
                0.06576838344335556,
                0.14717067778110504,
                0.322118878364563,
                0.8239211976528166,
                3.1961171627044678
              ]
            }
          }
        },
        "label_use": "descriptive only; invalid candidate zero omitted from magnitude populations"
      },
      "MERI_from_RAW": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.13190407939831328,
        "MSE": 0.00039523813845288003,
        "cosine": {
          "count": 46536,
          "mean": 0.6195673785884752,
          "quantiles": [
            -0.8548876225031726,
            0.47037808973225537,
            0.7144741300914969,
            0.8757368403409246,
            0.9595803153228883,
            0.9963279132201005
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "MERI_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.14541106733993325,
        "MSE": 0.0003890884991751707,
        "cosine": {
          "count": 46536,
          "mean": 0.5908806761646491,
          "quantiles": [
            -0.9702060676382189,
            0.42263538491359376,
            0.7043100437697412,
            0.883946528722005,
            0.9625424862081093,
            0.9956307850188714
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "shuffle_audit": {
        "state": "PASS",
        "contexts_original": "feb70ca8913d8f17ea7333562c7ac27d95de058550c617352ac2a434f9baff5a",
        "contexts_shuffle_recovered": "feb70ca8913d8f17ea7333562c7ac27d95de058550c617352ac2a434f9baff5a",
        "raw_original": "b19dfcda4d13b2dddf78511d838afb4cda95117b81bdc6af54cd3a8a9600d65d",
        "raw_shuffle": "b19dfcda4d13b2dddf78511d838afb4cda95117b81bdc6af54cd3a8a9600d65d",
        "candidate_count": 120264,
        "shuffle_eligible_candidates": 109755,
        "checked_token_count": 9384269,
        "shuffle_eligible_candidate_percentage": 91.26172420674516,
        "singleton_groups": "unchanged, unshufflable; not treated as positive correspondence evidence"
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 2,
      "test_opened": false,
      "train": {
        "candidate_count": 73728,
        "valid_MERI_token_candidate_percentage": 81.50363498263889,
        "valid_token_count": 7969809,
        "total_RAW_token_count": 7969809
      },
      "validation": {
        "candidate_count": 46536,
        "valid_MERI_token_candidate_percentage": 85.48865394533264,
        "valid_token_count": 1444916,
        "total_RAW_token_count": 1444916,
        "token_distributions": {
          "norm_FF": {
            "count": 1444916,
            "mean": 4.087681770324707,
            "quantiles": [
              1.2725296020507812,
              2.988478422164917,
              3.817832350730896,
              4.927970051765442,
              6.699884295463562,
              17.29496955871582
            ]
          },
          "norm_FC": {
            "count": 1444916,
            "mean": 4.416759014129639,
            "quantiles": [
              1.3355892896652222,
              3.044517993927002,
              4.0242414474487305,
              5.456995368003845,
              7.682734251022339,
              21.165254592895508
            ]
          },
          "norm_CF": {
            "count": 1444916,
            "mean": 4.425395488739014,
            "quantiles": [
              1.295559048652649,
              3.044990837574005,
              4.0284202098846436,
              5.4641653299331665,
              7.715035676956177,
              21.14141845703125
            ]
          },
          "norm_CC": {
            "count": 1444916,
            "mean": 4.729958534240723,
            "quantiles": [
              1.343143343925476,
              3.108810305595398,
              4.305053472518921,
              6.017701864242554,
              8.317727088928223,
              21.819419860839844
            ]
          },
          "norm_MERI": {
            "count": 1444916,
            "mean": 0.0624973438680172,
            "quantiles": [
              4.729211582343851e-07,
              0.002785762830171734,
              0.012751013040542603,
              0.04892426449805498,
              0.29025232791900635,
              5.137023448944092
            ]
          },
          "norm_MERI_over_FF": {
            "count": 1444916,
            "mean": 0.014314822852611542,
            "quantiles": [
              1.4213887311598228e-07,
              0.0007398278248729184,
              0.0033278384944424033,
              0.01203899597749114,
              0.0642671100795269,
              1.5439198017120361
            ]
          },
          "cos_MERI_FF": {
            "count": 1444916,
            "mean": -0.1086871549487114,
            "quantiles": [
              -0.9936535954475403,
              -0.7530530095100403,
              -0.24941756576299667,
              0.5831221789121628,
              0.8938175141811371,
              0.9946906566619873
            ]
          },
          "cos_MERI_dU": {
            "count": 1444916,
            "mean": 0.13068456947803497,
            "quantiles": [
              -0.9945093393325806,
              -0.5241282880306244,
              0.22785823792219162,
              0.7852934151887894,
              0.9443425089120865,
              0.9976845979690552
            ]
          },
          "cos_MERI_dV": {
            "count": 1444916,
            "mean": 0.13748452067375183,
            "quantiles": [
              -0.9947187304496765,
              -0.5155138671398163,
              0.24177534133195877,
              0.789829671382904,
              0.9457446336746216,
              0.9984642267227173
            ]
          }
        },
        "candidate_magnitude": {
          "positive": {
            "valid_candidates": 1708,
            "mean_token_norm": {
              "count": 1708,
              "mean": 0.07047911733388901,
              "quantiles": [
                0.0009829342598095536,
                0.017639199271798134,
                0.037029631435871124,
                0.08499310165643692,
                0.23743451386690131,
                1.4166264533996582
              ]
            },
            "max_token_norm": {
              "count": 1708,
              "mean": 0.5377693176269531,
              "quantiles": [
                0.010163487866520882,
                0.19438939914107323,
                0.36590442061424255,
                0.7032976299524307,
                1.5381567955017081,
                3.8789713382720947
              ]
            }
          },
          "negative": {
            "valid_candidates": 38075,
            "mean_token_norm": {
              "count": 38075,
              "mean": 0.09652310609817505,
              "quantiles": [
                0.0005354569875635207,
                0.030838348902761936,
                0.062896728515625,
                0.12262551486492157,
                0.29585320949554406,
                1.9015343189239502
              ]
            },
            "max_token_norm": {
              "count": 38075,
              "mean": 0.40852388739585876,
              "quantiles": [
                0.003365742042660713,
                0.13916724175214767,
                0.27535030245780945,
                0.5298697650432587,
                1.22775386571884,
                5.137023448944092
              ]
            }
          }
        },
        "label_use": "descriptive only; invalid candidate zero omitted from magnitude populations"
      },
      "MERI_from_RAW": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.11599458094837889,
        "MSE": 0.001704691570761978,
        "cosine": {
          "count": 46536,
          "mean": 0.6260275622778035,
          "quantiles": [
            -0.8841839649948202,
            0.5157345451112101,
            0.724145617812292,
            0.8582140963444947,
            0.9477608418463327,
            0.9955141680735762
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "MERI_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.14459297181360453,
        "MSE": 0.0016495432257466183,
        "cosine": {
          "count": 46536,
          "mean": 0.612149664496613,
          "quantiles": [
            -0.9464082198910598,
            0.49893269909011884,
            0.7164234955968616,
            0.8568222299383849,
            0.9469979690890994,
            0.9936946063662664
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "shuffle_audit": {
        "state": "PASS",
        "contexts_original": "b22942cdb15abe03c1334aded020ff46c52a29e20003ad169f7f7e13a34a794a",
        "contexts_shuffle_recovered": "b22942cdb15abe03c1334aded020ff46c52a29e20003ad169f7f7e13a34a794a",
        "raw_original": "5cd92d61036f32217fcb325eeec3b76cde861f265e18afc1d1f1bed2d4c31c06",
        "raw_shuffle": "5cd92d61036f32217fcb325eeec3b76cde861f265e18afc1d1f1bed2d4c31c06",
        "candidate_count": 120264,
        "shuffle_eligible_candidates": 109799,
        "checked_token_count": 9414725,
        "shuffle_eligible_candidate_percentage": 91.29831038382225,
        "singleton_groups": "unchanged, unshufflable; not treated as positive correspondence evidence"
      }
    }
  ]
}

FIRST is the fixed symmetric average of the two first-order differences, not their separate concatenation. DUP repeats full/full relation pooling using the SAME phi. SHUFFLE power excludes right-context singleton sets; multiset and RAW hash preservation is audited with the same model weights. All magnitude population comparisons are descriptive, not tuned. No causal or novelty claim.
TEST_OPENED: NO
PHASE_B: NOT_RUN
INNOVATION_1_MODIFIED: NO
HISTORICAL_RESULTS_MODIFIED: NO
