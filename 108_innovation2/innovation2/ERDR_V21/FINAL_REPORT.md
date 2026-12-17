# V21 ERDR source-level validation

FINAL_STATUS: ERDR_REJECTED_SOURCE_RELATION
REASON: CC fails the preregistered both-dataset source-level gate; stop without rescue.

| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR | Mean DeltaHits10 | Mean DeltaAUC |
|---|---|---:|---:|---:|---:|---:|
| cora | CC_vs_Z | 0.002077314801 | 2/3 | 0.004318493434 | 3.700743415e-17 | 0.001481154853 |
| cora | CC_vs_RAW | -0.0002400168765 | 2/3 | 0.00417719163 | -0.001267427123 | 5.831128588e-05 |
| cora | CC_vs_DUP | -0.0005158100306 | 0/3 | 0.0006337135615 | 0 | -5.39740828e-05 |
| cora | CC_vs_AA | -0.0008880028093 | 1/3 | 0.0001459461536 | -0.001267427123 | -0.000129634181 |
| cora | AA_vs_RAW | 0.0006479859328 | 2/3 | 0.004031245476 | 0 | 0.0001879454669 |
| pubmed | CC_vs_Z | 0.006378933367 | 3/3 | 0.003049825308 | 0 | 0.0003594326298 |
| pubmed | CC_vs_RAW | 0.001303928378 | 3/3 | 6.807981763e-05 | 0 | 0.0001297789949 |
| pubmed | CC_vs_DUP | 0.003176973767 | 2/3 | -0.0002086327899 | -0.0001504211793 | 0.0001096068767 |
| pubmed | CC_vs_AA | 0.002958964414 | 2/3 | 0.001130101096 | 0 | -5.603460447e-06 |
| pubmed | AA_vs_RAW | -0.001655036037 | 2/3 | -0.001062021279 | 0 | 0.0001353824554 |

## Parameter counts and complete metrics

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
          "mean": 0.3438126990131292,
          "median": 0.36371632631760586,
          "std": 0.07178158573385751,
          "wins": 3,
          "per_seed": [
            0.4035421616520189,
            0.26417960906976307,
            0.36371632631760586
          ]
        },
        "mrr": {
          "mean": 0.7357892334653391,
          "median": 0.7242933483477811,
          "std": 0.03330112045735661,
          "wins": 3,
          "per_seed": [
            0.7097590688945501,
            0.7733152831536863,
            0.7242933483477811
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
          "mean": 0.929125041564863,
          "median": 0.9326526334051382,
          "std": 0.01749330188860901,
          "wins": 3,
          "per_seed": [
            0.9101367664705288,
            0.9445857248189218,
            0.9326526334051382
          ]
        }
      },
      "CC": {
        "ce": {
          "mean": 0.34432850904368567,
          "median": 0.3647871255821843,
          "std": 0.07208593434484796,
          "wins": 3,
          "per_seed": [
            0.4039738434380502,
            0.2642245581108224,
            0.3647871255821843
          ]
        },
        "mrr": {
          "mean": 0.7364229470268094,
          "median": 0.7242933483477811,
          "std": 0.03256811934180288,
          "wins": 3,
          "per_seed": [
            0.7116602095789608,
            0.7733152831536863,
            0.7242933483477811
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
          "mean": 0.9290710674820608,
          "median": 0.9326909453656985,
          "std": 0.01758460521302798,
          "wins": 3,
          "per_seed": [
            0.9099582182769737,
            0.9445640388035101,
            0.9326909453656985
          ]
        }
      },
      "AA": {
        "ce": {
          "mean": 0.3434405062343706,
          "median": 0.36753040424538336,
          "std": 0.07088981141028591,
          "wins": 3,
          "per_seed": [
            0.39914600351632534,
            0.2636451109414031,
            0.36753040424538336
          ]
        },
        "mrr": {
          "mean": 0.7362770008732586,
          "median": 0.7236099379685532,
          "std": 0.031890463125033706,
          "wins": 3,
          "per_seed": [
            0.7126662377713009,
            0.7725548268799219,
            0.7236099379685532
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
          "mean": 0.9292007016630764,
          "median": 0.932415532969972,
          "std": 0.017171217737150322,
          "wins": 3,
          "per_seed": [
            0.9106492793014213,
            0.9445372927178362,
            0.932415532969972
          ]
        }
      }
    },
    "gates": {
      "RAW_mean": false,
      "RAW_wins": true,
      "DUP_mean": false,
      "Z_mean": true
    },
    "parameters": {
      "Z": 26385,
      "RAW": 28481,
      "DUP": 32625,
      "CC": 32625,
      "AA": 32625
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
          "mean": 0.13081688806310962,
          "median": 0.131125083656742,
          "std": 0.00859777479051233,
          "wins": 3,
          "per_seed": [
            0.131125083656742,
            0.12206915931334822,
            0.1392564212192387
          ]
        },
        "mrr": {
          "mean": 0.9207916056065876,
          "median": 0.9232432679634845,
          "std": 0.005753317935673244,
          "wins": 3,
          "per_seed": [
            0.9232432679634845,
            0.9249129868827523,
            0.9142185619735259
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
          "mean": 0.9887118747474878,
          "median": 0.9890869570175552,
          "std": 0.0007535010339650691,
          "wins": 3,
          "per_seed": [
            0.9890869570175552,
            0.9892042224093888,
            0.9878444448155195
          ]
        }
      },
      "CC": {
        "ce": {
          "mean": 0.12763991429576416,
          "median": 0.12177802918592748,
          "std": 0.010452270053303793,
          "wins": 3,
          "per_seed": [
            0.12143419025468058,
            0.12177802918592748,
            0.13970752344668444
          ]
        },
        "mrr": {
          "mean": 0.9205829728167272,
          "median": 0.9231292423981954,
          "std": 0.006019427612531315,
          "wins": 3,
          "per_seed": [
            0.9249108104590955,
            0.9231292423981954,
            0.9137088655928909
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
          "mean": 0.9888214816241795,
          "median": 0.9892580950488082,
          "std": 0.0007621522054412783,
          "wins": 3,
          "per_seed": [
            0.9892580950488082,
            0.9892649169479596,
            0.9879414328757706
          ]
        }
      },
      "AA": {
        "ce": {
          "mean": 0.13059887871003692,
          "median": 0.13035646766176864,
          "std": 0.008855254495933221,
          "wins": 3,
          "per_seed": [
            0.13035646766176864,
            0.12186731857306245,
            0.13957284989527965
          ]
        },
        "mrr": {
          "mean": 0.9194528717204711,
          "median": 0.922613333567756,
          "std": 0.005932682447224041,
          "wins": 3,
          "per_seed": [
            0.922613333567756,
            0.9231362262386631,
            0.912609055354994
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
          "mean": 0.9888270850846267,
          "median": 0.9891879822166325,
          "std": 0.0007152130932668809,
          "wins": 3,
          "per_seed": [
            0.9891879822166325,
            0.9892899441541009,
            0.988003328883147
          ]
        }
      }
    },
    "gates": {
      "RAW_mean": true,
      "RAW_wins": true,
      "DUP_mean": true,
      "Z_mean": true
    },
    "parameters": {
      "Z": 26385,
      "RAW": 28481,
      "DUP": 32625,
      "CC": 32625,
      "AA": 32625
    }
  }
}

## Representation diagnostics

{
  "cora": [
    {
      "seed": 0,
      "train_validity": {
        "candidate_count": 6912,
        "complement_hyperedge_count": 93522,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 90.45138888888889,
        "candidates_all_CC_valid_percentage": 90.45138888888889
      },
      "validation_validity": {
        "candidate_count": 5523,
        "complement_hyperedge_count": 50104,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 93.19210573963426,
        "candidates_all_CC_valid_percentage": 93.19210573963426
      },
      "RCC_from_RRAW": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.9552079683709338,
        "MSE": 0.0009274063138311903,
        "cosine": {
          "count": 5523,
          "mean": 0.9304852192707576,
          "quantiles": [
            0.0,
            0.9978328213167895,
            0.9988137163750174,
            0.9993131026108457,
            0.9996785664492585,
            0.9999416048589936
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RCC_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.9160821738797631,
        "MSE": 0.001737494794417704,
        "cosine": {
          "count": 5523,
          "mean": 0.930558520313669,
          "quantiles": [
            0.0,
            0.9980316020202059,
            0.9989547262203908,
            0.9994029547911143,
            0.9997094812267188,
            0.99994382669
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RRAW_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.8876113730828066,
        "MSE": 0.0012307918526854812,
        "cosine": {
          "count": 5523,
          "mean": 0.9309209454712664,
          "quantiles": [
            0.0,
            0.9985502582744064,
            0.9990994564598417,
            0.9994123060361589,
            0.9996786521878315,
            0.9998868191556265
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      }
    },
    {
      "seed": 1,
      "train_validity": {
        "candidate_count": 6912,
        "complement_hyperedge_count": 93772,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 90.42245370370371,
        "candidates_all_CC_valid_percentage": 90.42245370370371
      },
      "validation_validity": {
        "candidate_count": 5523,
        "complement_hyperedge_count": 50104,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 93.19210573963426,
        "candidates_all_CC_valid_percentage": 93.19210573963426
      },
      "RCC_from_RRAW": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.9426544195502278,
        "MSE": 0.00031861401708675264,
        "cosine": {
          "count": 5523,
          "mean": 0.9302641878974215,
          "quantiles": [
            0.0,
            0.9975700497963018,
            0.9986303410855757,
            0.9991300415504606,
            0.9995360564688713,
            0.9998990962852029
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RCC_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.8199756697638246,
        "MSE": 0.0010002213698078947,
        "cosine": {
          "count": 5523,
          "mean": 0.9300528328496842,
          "quantiles": [
            0.0,
            0.9972291176860277,
            0.9983957023923395,
            0.999003074672214,
            0.9994533787487979,
            0.9998267609399258
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RRAW_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.8369520994169326,
        "MSE": 0.0012410132210214028,
        "cosine": {
          "count": 5523,
          "mean": 0.9308265757587421,
          "quantiles": [
            0.0,
            0.998368912659567,
            0.9989748511687425,
            0.9993044571651226,
            0.9995967342521132,
            0.9998685050045406
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      }
    },
    {
      "seed": 2,
      "train_validity": {
        "candidate_count": 6912,
        "complement_hyperedge_count": 95440,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 91.11689814814815,
        "candidates_all_CC_valid_percentage": 91.11689814814815
      },
      "validation_validity": {
        "candidate_count": 5523,
        "complement_hyperedge_count": 50104,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 93.19210573963426,
        "candidates_all_CC_valid_percentage": 93.19210573963426
      },
      "RCC_from_RRAW": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.9756622559656827,
        "MSE": 0.0020635720832641803,
        "cosine": {
          "count": 5523,
          "mean": 0.9309295010397343,
          "quantiles": [
            0.0,
            0.9984747036301662,
            0.9992144927083993,
            0.9995513716705019,
            0.9997943666463048,
            0.9999360023146794
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RCC_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.9179243702227243,
        "MSE": 0.0069591075526924204,
        "cosine": {
          "count": 5523,
          "mean": 0.9300514285197209,
          "quantiles": [
            0.0,
            0.9973200319542586,
            0.9986649662786449,
            0.9992708672604634,
            0.9996565775694505,
            0.9999209978215342
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RRAW_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 6912,
        "validation_candidates": 5523,
        "R2": 0.9428117082358267,
        "MSE": 0.022455129803814165,
        "cosine": {
          "count": 5523,
          "mean": 0.9312659133306777,
          "quantiles": [
            0.0,
            0.9990340856804748,
            0.9995015903665335,
            0.999730063741247,
            0.9998784478170668,
            0.9999704332618693
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      }
    }
  ],
  "pubmed": [
    {
      "seed": 0,
      "train_validity": {
        "candidate_count": 73728,
        "complement_hyperedge_count": 1403832,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 81.49685329861111,
        "candidates_all_CC_valid_percentage": 81.49685329861111
      },
      "validation_validity": {
        "candidate_count": 46536,
        "complement_hyperedge_count": 484151,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 85.48865394533264,
        "candidates_all_CC_valid_percentage": 85.48865394533264
      },
      "RCC_from_RRAW": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.840233227995171,
        "MSE": 0.02244029552397761,
        "cosine": {
          "count": 46536,
          "mean": 0.8504479831142724,
          "quantiles": [
            0.0,
            0.9901902918906426,
            0.9958541629287585,
            0.997797981971015,
            0.9989814764870044,
            0.999781863053518
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RCC_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.7776512311173703,
        "MSE": 0.031230349217846086,
        "cosine": {
          "count": 46536,
          "mean": 0.8499684652725901,
          "quantiles": [
            0.0,
            0.9892098211708187,
            0.9955258831440617,
            0.9976124544477185,
            0.9988932970067503,
            0.9997973985129923
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RRAW_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.8882397540351664,
        "MSE": 0.011973437041280023,
        "cosine": {
          "count": 46536,
          "mean": 0.8528922647949381,
          "quantiles": [
            0.0,
            0.995844909643265,
            0.9980179032978787,
            0.9988501619480585,
            0.9994140527647166,
            0.9999067447711922
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      }
    },
    {
      "seed": 1,
      "train_validity": {
        "candidate_count": 73728,
        "complement_hyperedge_count": 1405149,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 81.396484375,
        "candidates_all_CC_valid_percentage": 81.396484375
      },
      "validation_validity": {
        "candidate_count": 46536,
        "complement_hyperedge_count": 484151,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 85.48865394533264,
        "candidates_all_CC_valid_percentage": 85.48865394533264
      },
      "RCC_from_RRAW": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.7988182532023408,
        "MSE": 0.01725046515001411,
        "cosine": {
          "count": 46536,
          "mean": 0.8525291969265983,
          "quantiles": [
            0.0,
            0.9948812462289315,
            0.997717899684843,
            0.9987388674086123,
            0.9994088269248786,
            0.999921337759461
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RCC_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.703093473817999,
        "MSE": 0.02545845119769062,
        "cosine": {
          "count": 46536,
          "mean": 0.852694395920835,
          "quantiles": [
            0.0,
            0.9954183385245643,
            0.9979167985023514,
            0.9988297323761528,
            0.9994472696292287,
            0.9999033842085204
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RRAW_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.8514817640910636,
        "MSE": 0.008294297969919357,
        "cosine": {
          "count": 46536,
          "mean": 0.8541103564273761,
          "quantiles": [
            0.0,
            0.9983370500144103,
            0.9992151055083416,
            0.9995584766625243,
            0.9997853582993617,
            0.9999496648892818
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      }
    },
    {
      "seed": 2,
      "train_validity": {
        "candidate_count": 73728,
        "complement_hyperedge_count": 1406120,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 81.50363498263889,
        "candidates_all_CC_valid_percentage": 81.50363498263889
      },
      "validation_validity": {
        "candidate_count": 46536,
        "complement_hyperedge_count": 484151,
        "valid_complement_percentage": 100.0,
        "candidates_with_some_valid_CC_percentage": 85.48865394533264,
        "candidates_all_CC_valid_percentage": 85.48865394533264
      },
      "RCC_from_RRAW": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.8021809408336475,
        "MSE": 0.02512860137578143,
        "cosine": {
          "count": 46536,
          "mean": 0.8485435894811155,
          "quantiles": [
            0.0,
            0.9855459680262508,
            0.9944709393251372,
            0.9971347373700058,
            0.9986122590087031,
            0.9997362532138445
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RCC_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.7335879844515254,
        "MSE": 0.03384184197745289,
        "cosine": {
          "count": 46536,
          "mean": 0.8491717997863534,
          "quantiles": [
            0.0,
            0.9876945974460709,
            0.9950980322722021,
            0.9973302807827114,
            0.9986809929888965,
            0.999727229200165
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      },
      "RRAW_from_Z": {
        "state": "COMPLETE",
        "train_candidates": 73728,
        "validation_candidates": 46536,
        "R2": 0.8230762683000779,
        "MSE": 0.03490248642331837,
        "cosine": {
          "count": 46536,
          "mean": 0.8517449900668531,
          "quantiles": [
            0.0,
            0.9933376589078199,
            0.9971763201449702,
            0.9984483034569327,
            0.9992483252938767,
            0.9998294079847359
          ]
        },
        "fit": "ordinary least squares float64 with intercept; training only"
      }
    }
  ]
}

Full cosine/norm distributions are in 07_ROLE_REPRESENTATION_DIAGNOSTICS.json. Imprint h-c is an operational representation difference, not a causal or orthogonal endpoint attribution. No novelty claim.
TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
HISTORICAL_RESULTS_MODIFIED: NO
