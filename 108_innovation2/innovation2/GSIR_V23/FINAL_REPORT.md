# V23 amended GSIR final report

FINAL_STATUS: GSIR_REJECTED_NO_GAIN
REASON: Full GSIR fails the both-dataset RAW mean/win gate; EVEN does not independently survive.
SURVIVING_STRUCTURE: NONE
ODD_CHANNEL: NOT_SUPPORTED

| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|
| cora | GSIR_vs_RAW | 0.0004619201415 | 2/3 | 0.003665099863 |
| cora | GSIR_vs_SHARED | -0.003756201393 | 1/3 | -0.001775952536 |
| cora | GSIR_vs_INDEP | -0.0006820710855 | 1/3 | -0.000373909642 |
| cora | GSIR_vs_WIDE | -0.0002806368468 | 1/3 | 0.001266795801 |
| cora | GSIR_vs_EVEN | 0.0001493546309 | 1/3 | 4.064728399e-05 |
| cora | GSIR_vs_COORDSWAP | 0.0007879729209 | 3/3 | 0.001257825402 |
| cora | INDEP_vs_SHARED | -0.003074130307 | 0/3 | -0.001402042894 |
| cora | EVEN_vs_RAW | 0.0003125655106 | 2/3 | 0.003624452579 |
| cora | EVEN_vs_SHARED | -0.003905556024 | 1/3 | -0.00181659982 |
| cora | EVEN_vs_INDEP | -0.0008314257164 | 1/3 | -0.000414556926 |
| cora | EVEN_vs_WIDE | -0.0004299914777 | 2/3 | 0.001226148517 |
| pubmed | GSIR_vs_RAW | -0.001180783297 | 1/3 | 0.0005942738569 |
| pubmed | GSIR_vs_SHARED | -0.002994908706 | 0/3 | -0.0007503656759 |
| pubmed | GSIR_vs_INDEP | -0.001861734017 | 1/3 | -0.0008414127322 |
| pubmed | GSIR_vs_WIDE | -0.002440028293 | 0/3 | -0.001368966723 |
| pubmed | GSIR_vs_EVEN | -0.00166679432 | 2/3 | 0.0002151169796 |
| pubmed | GSIR_vs_COORDSWAP | -0.001157021004 | 1/3 | 0.0003261421357 |
| pubmed | INDEP_vs_SHARED | -0.001133174689 | 1/3 | 9.10470563e-05 |
| pubmed | EVEN_vs_RAW | 0.0004860110227 | 2/3 | 0.0003791568774 |
| pubmed | EVEN_vs_SHARED | -0.001328114386 | 0/3 | -0.0009654826555 |
| pubmed | EVEN_vs_INDEP | -0.0001949396968 | 1/3 | -0.001056529712 |
| pubmed | EVEN_vs_WIDE | -0.0007732339732 | 1/3 | -0.001584083703 |

## Historical control correction
V22 DUP is shared phi plus duplicated representation/decoder slots. It is NOT an independent relation basis. Amendment occurred BEFORE all V23 training. Original audits are retained unchanged. SHARED-DUP is reproduced exactly in state weights, trajectory, prediction vectors and metrics; phase metadata difference is explicitly documented.

{
  "state": "PASS",
  "datasets": [
    {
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
    {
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
    {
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
    {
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
    {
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
    {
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
    }
  ],
  "historical_V22_modified": false
}

## Complete metrics and parameter counts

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
    "INDEP": {
      "ce": {
        "mean": 0.34294450094017986,
        "median": 0.3608220959200915,
        "std": 0.07132712397301047,
        "wins": 3,
        "per_seed": [
          0.40363222363155915,
          0.2643791832688887,
          0.3608220959200915
        ]
      },
      "mrr": {
        "mean": 0.7362847649019352,
        "median": 0.7248824139083294,
        "std": 0.03289908333062053,
        "wins": 3,
        "per_seed": [
          0.7106037881803341,
          0.773368092617142,
          0.7248824139083294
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
        "mean": 0.9294512956189429,
        "median": 0.932934551605488,
        "std": 0.017215419508739588,
        "wins": 3,
        "per_seed": [
          0.9107606008472002,
          0.9446587344041405,
          0.932934551605488
        ]
      }
    },
    "WIDE": {
      "ce": {
        "mean": 0.3433459351788375,
        "median": 0.36556903231752436,
        "std": 0.07020466607268791,
        "wins": 3,
        "per_seed": [
          0.3997495375280174,
          0.2647192356909707,
          0.36556903231752436
        ]
      },
      "mrr": {
        "mean": 0.7346440594589484,
        "median": 0.7211192252592092,
        "std": 0.031035337611524876,
        "wins": 3,
        "per_seed": [
          0.7126662377713009,
          0.7701467153463352,
          0.7211192252592092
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
        "mean": 0.9294093693224806,
        "median": 0.9329974410501813,
        "std": 0.017292352575702465,
        "wins": 3,
        "per_seed": [
          0.9106044615362372,
          0.9446262053810233,
          0.9329974410501813
        ]
      }
    },
    "EVEN": {
      "ce": {
        "mean": 0.3437759266565797,
        "median": 0.3652394461713878,
        "std": 0.07087629893975113,
        "wins": 3,
        "per_seed": [
          0.40143961812895446,
          0.2646487156693968,
          0.3652394461713878
        ]
      },
      "mrr": {
        "mean": 0.7358702079759715,
        "median": 0.7242724566919084,
        "std": 0.030725432042071812,
        "wins": 3,
        "per_seed": [
          0.7126316715770388,
          0.7707064956589672,
          0.7242724566919084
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
        "mean": 0.9293457570106068,
        "median": 0.9326258873194639,
        "std": 0.017078895143289443,
        "wins": 3,
        "per_seed": [
          0.9108646937211756,
          0.944546689991181,
          0.9326258873194639
        ]
      }
    },
    "GSIR": {
      "ce": {
        "mean": 0.34362657202565067,
        "median": 0.36691086604927464,
        "std": 0.06979983798421803,
        "wins": 3,
        "per_seed": [
          0.3988080632078877,
          0.2651607868197898,
          0.36691086604927464
        ]
      },
      "mrr": {
        "mean": 0.7359108552599647,
        "median": 0.7242436515300233,
        "std": 0.03074378619384071,
        "wins": 3,
        "per_seed": [
          0.7127084853420654,
          0.7707804289078054,
          0.7242436515300233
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
        "mean": 0.9292737112482952,
        "median": 0.9324480619930893,
        "std": 0.017028583876492826,
        "wins": 3,
        "per_seed": [
          0.9108813196663245,
          0.944491752085472,
          0.9324480619930893
        ]
      }
    },
    "COORDSWAP": {
      "ce": {
        "mean": 0.34441454494654494,
        "median": 0.3672267587224052,
        "std": 0.07041733782484708,
        "wins": 3,
        "per_seed": [
          0.40059766533132424,
          0.26541921078590525,
          0.3672267587224052
        ]
      },
      "mrr": {
        "mean": 0.7346530298576527,
        "median": 0.7204701753230871,
        "std": 0.031527015073379634,
        "wins": 3,
        "per_seed": [
          0.7127084853420654,
          0.7707804289078054,
          0.7204701753230871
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
        "mean": 0.929289734804127,
        "median": 0.9324495077274502,
        "std": 0.016969296875994893,
        "wins": 3,
        "per_seed": [
          0.9109626422241177,
          0.9444570544608133,
          0.9324495077274502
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
    "INDEP": {
      "ce": {
        "mean": 0.12826289195386673,
        "median": 0.12305757559892562,
        "std": 0.010077506937558343,
        "wins": 3,
        "per_seed": [
          0.12305757559892562,
          0.12185252304215832,
          0.13987857722051622
        ]
      },
      "mrr": {
        "mean": 0.921950579588215,
        "median": 0.9253592363813484,
        "std": 0.0062668836180769264,
        "wins": 3,
        "per_seed": [
          0.925774327207089,
          0.9253592363813484,
          0.9147181751762077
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
        "mean": 0.9887386142163762,
        "median": 0.9891018633762985,
        "std": 0.0007056099779653118,
        "wins": 3,
        "per_seed": [
          0.9891018633762985,
          0.9891885931329745,
          0.9879253861398557
        ]
      }
    },
    "WIDE": {
      "ce": {
        "mean": 0.12768459767744655,
        "median": 0.12156685497012504,
        "std": 0.01098986440705951,
        "wins": 3,
        "per_seed": [
          0.12111501963305704,
          0.12156685497012504,
          0.14037191842915756
        ]
      },
      "mrr": {
        "mean": 0.9224781335792166,
        "median": 0.9255112529367945,
        "std": 0.006499808444039533,
        "wins": 3,
        "per_seed": [
          0.9269069628726668,
          0.9255112529367945,
          0.9150161849281886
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
        "mean": 0.9887155945492143,
        "median": 0.989035976048821,
        "std": 0.0007006495724463115,
        "wins": 3,
        "per_seed": [
          0.989035976048821,
          0.9891987750720067,
          0.9879120325268151
        ]
      }
    },
    "EVEN": {
      "ce": {
        "mean": 0.12845783165066968,
        "median": 0.12202209181913326,
        "std": 0.012480892919106434,
        "wins": 3,
        "per_seed": [
          0.12050839984785863,
          0.12202209181913326,
          0.14284300328501712
        ]
      },
      "mrr": {
        "mean": 0.9208940498764506,
        "median": 0.9242686828314085,
        "std": 0.005878875931800591,
        "wins": 3,
        "per_seed": [
          0.924307720708894,
          0.9242686828314085,
          0.9141057460890494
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
        "mean": 0.9887041873835186,
        "median": 0.989076576530712,
        "std": 0.0007395872329855819,
        "wins": 3,
        "per_seed": [
          0.989076576530712,
          0.9891835632550926,
          0.9878524223647512
        ]
      }
    },
    "GSIR": {
      "ce": {
        "mean": 0.13012462597061494,
        "median": 0.12784972225247956,
        "std": 0.00979214966987734,
        "wins": 3,
        "per_seed": [
          0.12784972225247956,
          0.12167016431035872,
          0.14085399134900659
        ]
      },
      "mrr": {
        "mean": 0.9211091668560081,
        "median": 0.9240822517334251,
        "std": 0.005571305302798083,
        "wins": 3,
        "per_seed": [
          0.9245632739202233,
          0.9240822517334251,
          0.9146819749143756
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
        "mean": 0.9887049425439969,
        "median": 0.9890834137027721,
        "std": 0.0007333842046928173,
        "wins": 3,
        "per_seed": [
          0.9890834137027721,
          0.9891717725696934,
          0.9878596413595251
        ]
      }
    },
    "COORDSWAP": {
      "ce": {
        "mean": 0.12896760496668278,
        "median": 0.1254855874189273,
        "std": 0.009463613939554395,
        "wins": 3,
        "per_seed": [
          0.1254855874189273,
          0.12173829300243912,
          0.13967893447868188
        ]
      },
      "mrr": {
        "mean": 0.9207830247202992,
        "median": 0.9237422087038514,
        "std": 0.0058491553028363,
        "wins": 3,
        "per_seed": [
          0.9245612878397175,
          0.9237422087038514,
          0.9140455776173285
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
        "mean": 0.9887047100563889,
        "median": 0.9891119333140012,
        "std": 0.0007440185366609893,
        "wins": 3,
        "per_seed": [
          0.9891119333140012,
          0.9891562247487911,
          0.9878459721063745
        ]
      }
    }
  }
}
{
  "state": "REGISTERED",
  "created_at": 1791211711.8508449,
  "workspace": "DCDLP-main",
  "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
  "amendment_approved_before_training": true,
  "historical_V22_modified": false,
  "precheck": {
    "dataset": "pubmed",
    "seed": 0,
    "variants": [
      "SHARED",
      "INDEP",
      "GSIR",
      "COORDSWAP"
    ],
    "replicates": 2,
    "epochs": 5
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
    "variants": [
      "Z",
      "RAW",
      "SHARED",
      "INDEP",
      "WIDE",
      "EVEN",
      "GSIR",
      "COORDSWAP"
    ],
    "epochs": 5
  },
  "trainable_parameters": {
    "Z": 26385,
    "RAW": 28481,
    "SHARED": 30529,
    "INDEP": 32625,
    "WIDE": 32555,
    "EVEN": 32651,
    "GSIR": 32654,
    "COORDSWAP": 32654
  },
  "architecture": {
    "INDEP": [
      48,
      32,
      16
    ],
    "WIDE": [
      48,
      36,
      14
    ],
    "EVEN": [
      64,
      26,
      16
    ],
    "GSIR": [
      64,
      29,
      8
    ]
  },
  "initialization_extra_encoder": 23002,
  "initialization_decoder": 21002,
  "shared_dup": "exact V22 MERIPredictor DUP, historical full FF shared relation + same decoder",
  "coord_mask": "SHA256(dataset,seed,sorted candidate id) RNG rows indexed by relation token; firstfalse,lasttrue, fixed across epochs",
  "allowed_parameter_error": "0.5%; GSIR0.0889%, EVEN0.0797%, WIDE0.2146% vsINDEP",
  "test_opened": false,
  "citeseer_run": false,
  "phase_B_run": false,
  "workers": 6,
  "threads_per_worker": 2
}

## Preflight and determinism

{
  "03_EXPRESSIVITY_WITNESS.json": {
    "state": "PASS",
    "maximum_GSIR_channel_difference": 0.12723679840564728,
    "RAW_feature_error": 0,
    "psi": [
      64,
      29,
      8
    ],
    "seed": 23003,
    "empirical_success": false
  },
  "04_COORDSWAP_AUDIT.json": {
    "state": "PASS",
    "datasets": {
      "cora": {
        "state": "PASS",
        "sum_max_error": 0.0,
        "abs_difference_max_error": 0.0,
        "product_max_error": 0.0,
        "ordered_concat_L2": {
          "count": 8449,
          "mean": 0.5684047341346741,
          "quantiles": [
            0.0,
            0.3904883861541748,
            0.5416081547737122,
            0.719764769077301,
            1.0283800840377808,
            1.7352010011672974
          ]
        },
        "changed_coordinate_fraction": 0.3244836628437042,
        "all_masks_mixed": true
      },
      "pubmed": {
        "state": "PASS",
        "sum_max_error": 0.0,
        "abs_difference_max_error": 0.0,
        "product_max_error": 0.0,
        "ordered_concat_L2": {
          "count": 17073,
          "mean": 0.6416987180709839,
          "quantiles": [
            0.0,
            0.4181448221206665,
            0.5913266539573669,
            0.8080675601959229,
            1.2293594121932983,
            2.615487813949585
          ]
        },
        "changed_coordinate_fraction": 0.3319202959537506,
        "all_masks_mixed": true
      }
    }
  },
  "05_GLOBAL_SWAP_INVARIANCE.json": {
    "state": "PASS",
    "synthetic_errors": {
      "even": 0.0,
      "odd": 0.0
    },
    "real": {
      "cora": {
        "state": "PASS",
        "errors": {
          "even": 0.0,
          "odd": 0.0,
          "pooled": 0.0,
          "pooled_transposed_enumeration": 2.384185791015625e-07
        },
        "canonical_RAW_source_identity": "BITWISE_EXACT",
        "tokens": 8449
      },
      "pubmed": {
        "state": "PASS",
        "errors": {
          "even": 0.0,
          "odd": 0.0,
          "pooled": 0.0,
          "pooled_transposed_enumeration": 2.2351741790771484e-07
        },
        "canonical_RAW_source_identity": "BITWISE_EXACT",
        "tokens": 17073
      }
    },
    "tolerance": 1e-06,
    "pooled_exchange": "same complete interaction multiset; exact channel invariantization, segment mean/max invariant within floating summation tolerance"
  },
  "06_DETERMINISM_PRECHECK.json": {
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
        },
        "hashes": {
          "checkpoint_sha256": [
            "e16d0f0f274a666fa0a170608ebfbe8088335b4fb91bba7301e6a1ffb2c14a5e",
            "e16d0f0f274a666fa0a170608ebfbe8088335b4fb91bba7301e6a1ffb2c14a5e"
          ],
          "score_vector_sha256": [
            "72e808cf44a325f5635eb7e22fc08cad0093cab8301ffca0766fadd412eba8a4",
            "72e808cf44a325f5635eb7e22fc08cad0093cab8301ffca0766fadd412eba8a4"
          ],
          "training_trajectory_sha256": [
            "7efd94d300efdce321ef41f48b5144c551dec25823137ce286d808da843e2d02",
            "7efd94d300efdce321ef41f48b5144c551dec25823137ce286d808da843e2d02"
          ]
        }
      },
      {
        "arm": "INDEP",
        "pass": true,
        "checks": {
          "checkpoint_sha256": true,
          "score_vector_sha256": true,
          "training_trajectory_sha256": true,
          "history": true,
          "training_trace": true
        },
        "hashes": {
          "checkpoint_sha256": [
            "9cc22797e6a481caeee0f514c4199768aad059c656f0f4edf285a7eef3932d48",
            "9cc22797e6a481caeee0f514c4199768aad059c656f0f4edf285a7eef3932d48"
          ],
          "score_vector_sha256": [
            "3539cc74fa1b60fb6fbc2e7d50a0eb8fed650caa14dbc834d1e7943671bc8dfb",
            "3539cc74fa1b60fb6fbc2e7d50a0eb8fed650caa14dbc834d1e7943671bc8dfb"
          ],
          "training_trajectory_sha256": [
            "e887ccb2bf39caaea1aa236710b64e587eac88dcc47971250dcd6b021afeef65",
            "e887ccb2bf39caaea1aa236710b64e587eac88dcc47971250dcd6b021afeef65"
          ]
        }
      },
      {
        "arm": "GSIR",
        "pass": true,
        "checks": {
          "checkpoint_sha256": true,
          "score_vector_sha256": true,
          "training_trajectory_sha256": true,
          "history": true,
          "training_trace": true
        },
        "hashes": {
          "checkpoint_sha256": [
            "da6c7860562be4378884b5beeb43cdb6d8beb5167dc4f2134138eec9cbe16225",
            "da6c7860562be4378884b5beeb43cdb6d8beb5167dc4f2134138eec9cbe16225"
          ],
          "score_vector_sha256": [
            "b0c405edf6dbdf91b57a35019ed25b396cf0bf5bc6752020c37800ee00717e1d",
            "b0c405edf6dbdf91b57a35019ed25b396cf0bf5bc6752020c37800ee00717e1d"
          ],
          "training_trajectory_sha256": [
            "5eb03e84a9d261288380d50cfa60b32ccf6f1f69a4751c570e9c50b4c487c86f",
            "5eb03e84a9d261288380d50cfa60b32ccf6f1f69a4751c570e9c50b4c487c86f"
          ]
        }
      },
      {
        "arm": "COORDSWAP",
        "pass": true,
        "checks": {
          "checkpoint_sha256": true,
          "score_vector_sha256": true,
          "training_trajectory_sha256": true,
          "history": true,
          "training_trace": true
        },
        "hashes": {
          "checkpoint_sha256": [
            "4665228cd9062cc2737dd881220abc5e62f3bb8237b95cdffbfcff99f93f9d6e",
            "4665228cd9062cc2737dd881220abc5e62f3bb8237b95cdffbfcff99f93f9d6e"
          ],
          "score_vector_sha256": [
            "3567a39ce3c79882f26ec54c7dbb56a01075a3ec7b97279ca371cda9b445165f",
            "3567a39ce3c79882f26ec54c7dbb56a01075a3ec7b97279ca371cda9b445165f"
          ],
          "training_trajectory_sha256": [
            "af2ea4debbec84963e5480b20771e08c01a1b993d27be77bc19a99e80fc926b5",
            "af2ea4debbec84963e5480b20771e08c01a1b993d27be77bc19a99e80fc926b5"
          ]
        }
      }
    ],
    "canonical_caches_unchanged": true,
    "candidate_order_negatives_permutations_unchanged": true,
    "test_opened": false
  }
}

## Independent diversity and global-pair distance diagnostics

{
  "cora": [
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 0,
      "test_opened": false,
      "independent_branch_diversity": {
        "train": {
          "token_cosine": {
            "count": 278479,
            "mean": 0.29657772183418274,
            "quantiles": [
              0.17475689947605133,
              0.2697390019893646,
              0.29428327083587646,
              0.3211829364299774,
              0.3628911703824997,
              0.5304408073425293
            ]
          },
          "pooled_cosine": {
            "count": 6912,
            "mean": 0.2916692793369293,
            "quantiles": [
              0.0,
              0.29329022765159607,
              0.3193410336971283,
              0.33994779735803604,
              0.36865559667348863,
              0.45117223262786865
            ]
          }
        },
        "validation": {
          "token_cosine": {
            "count": 117917,
            "mean": 0.29801520705223083,
            "quantiles": [
              0.17011965811252594,
              0.2718713581562042,
              0.297252357006073,
              0.32318320870399475,
              0.36293214559555054,
              0.4849834740161896
            ]
          },
          "pooled_cosine": {
            "count": 5523,
            "mean": 0.2965901792049408,
            "quantiles": [
              0.0,
              0.2935931980609894,
              0.31562501192092896,
              0.3357832282781601,
              0.36509929597377777,
              0.4444218575954437
            ]
          },
          "cross_statistics": {
            "cross_covariance": [
              [
                -0.0015439406065890604,
                0.0,
                0.0030886122841192265,
                0.0024040134684135883,
                0.0009325692644408784,
                -1.4178575299758044e-06,
                0.0022610688190910643,
                0.00314031792345963,
                0.004574061458408386,
                0.0006016891982936656,
                0.0,
                0.0,
                0.005460617458771942,
                0.004753797533896572,
                -0.0001587112943739187,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0005644493127623525,
                0.0,
                -0.0003234002635649759,
                -0.0005187535897623417,
                -0.000804566879044183,
                1.4500668240670503e-06,
                -0.0007466375446197259,
                -0.0007331791935080247,
                -0.0014496346705975653,
                -0.000565731093583392,
                0.0,
                0.0,
                -0.000472583811851708,
                -0.0007797759409172755,
                2.519908364875903e-05,
                0.0
              ],
              [
                -0.000833862844690986,
                0.0,
                0.0022081281689162384,
                0.0015469195674620627,
                0.00037524991888476827,
                -2.4594036403208334e-06,
                0.0015674440271080234,
                0.0020317556271767863,
                0.0033069553208844513,
                0.0004192382522100582,
                0.0,
                0.0,
                0.004743949244992918,
                0.004038119229610469,
                -0.00010966965294496739,
                0.0
              ],
              [
                -0.001771332396388832,
                0.0,
                0.0030327726667393863,
                0.0026018908029943368,
                0.0011775538642119121,
                -5.971232917715315e-06,
                0.0027557713120046215,
                0.003181447815745335,
                0.006020310765563563,
                0.0012458816991497397,
                0.0,
                0.0,
                0.008260997656803866,
                0.006146976461516984,
                -0.0001659608285658469,
                0.0
              ],
              [
                -0.0014683802352976403,
                0.0,
                0.0032170795337263716,
                0.002242170086755059,
                0.000755809237262308,
                -1.7826773879295449e-06,
                0.002053688419844459,
                0.0024112925720173144,
                0.004198759451767752,
                0.0009530544310976227,
                0.0,
                0.0,
                0.005915261226350895,
                0.005005711124873212,
                -0.00013293231033706287,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.0010488929671874164,
                0.0,
                0.0025221321260066945,
                0.0023385669062724146,
                0.0009542484714354696,
                -3.632173019610263e-06,
                0.002688175480989072,
                0.0025891743685552055,
                0.004304290162755685,
                0.0009998953200392178,
                0.0,
                0.0,
                0.00550269412358403,
                0.0041213981260442584,
                -0.00012291384979921775,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.002378534908870112,
                0.0,
                0.0029883698704380192,
                0.002561123829510585,
                0.001902102131207343,
                -4.963054707921584e-06,
                0.002793912569742344,
                0.003284866236030332,
                0.006218247223083367,
                0.0015641511043581293,
                0.0,
                0.0,
                0.006543971208213741,
                0.005597457046033867,
                -0.00015860004131103037,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0002001160212844573,
                0.0,
                -0.00029565767520537924,
                -0.00019561070068306518,
                -0.0001328772384686377,
                4.96893097649709e-08,
                -0.00026632095570840354,
                -0.0004115113557381157,
                -0.00048686110217398206,
                -2.3389105025295883e-05,
                0.0,
                0.0,
                -0.00037549694437651537,
                -0.00043274760350190306,
                4.2127378562076494e-05,
                0.0
              ],
              [
                0.00019463900061057328,
                0.0,
                7.859365846269135e-05,
                -2.910852908550851e-05,
                -0.00012911809994992795,
                2.5391998529193317e-07,
                9.56193009036085e-05,
                0.0002504840028234075,
                0.000131606372767706,
                -0.0003778982196943197,
                0.0,
                0.0,
                0.0005169726711997992,
                0.0004316761099518195,
                -1.4970753434414002e-05,
                0.0
              ],
              [
                -0.0028970824809976723,
                0.0,
                0.0022387838667436467,
                0.0016053055400168223,
                0.0021863918625413615,
                -5.406759239765673e-06,
                0.0018142807018937143,
                0.0027118140897243606,
                0.005909488312556516,
                0.0012064481366940263,
                0.0,
                0.0,
                0.004823161404141229,
                0.004750830904774347,
                -0.000143004599732365,
                0.0
              ],
              [
                -0.0020158443053565466,
                0.0,
                0.004298915317192223,
                0.0028648627430081916,
                0.0011180999718779288,
                -4.002480153811336e-06,
                0.003048418053163847,
                0.004333051444683105,
                0.006668240886879712,
                0.0005195260844262891,
                0.0,
                0.0,
                0.009012780051922284,
                0.007268151294391507,
                -0.00023243778021722736,
                0.0
              ]
            ],
            "cross_correlation": [
              [
                -0.34612648704208215,
                0.0,
                0.7374183059365818,
                0.723576281770696,
                0.24994657322397143,
                -0.020630907273713577,
                0.5833236296507968,
                0.6639967300137165,
                0.7319473024080574,
                0.17910334113756332,
                0.0,
                0.0,
                0.7005662366240702,
                0.7899083840466394,
                -0.23323215438151237,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.36196402360751845,
                0.0,
                -0.2208651035222172,
                -0.4466267745498809,
                -0.6168285302168893,
                0.06035454263163943,
                -0.5509876019599382,
                -0.4434438825952105,
                -0.6635483901786002,
                -0.4817012077390375,
                0.0,
                0.0,
                -0.17342931318232188,
                -0.37063129528889927,
                0.10592575108098058,
                0.0
              ],
              [
                -0.2521079104116897,
                0.0,
                0.7109882163261833,
                0.6279177559283723,
                0.1356357898875871,
                -0.04826175931535352,
                0.5453501470704561,
                0.5793638570140307,
                0.7136639363828872,
                0.16829839690336462,
                0.0,
                0.0,
                0.8207957298185019,
                0.9049045772968768,
                -0.2173475075715749,
                0.0
              ],
              [
                -0.30798533969725095,
                0.0,
                0.5615857911179283,
                0.6073824314429852,
                0.24477812548338915,
                -0.06738690010178522,
                0.5513973783478401,
                0.5217264567177963,
                0.747175224026982,
                0.2876298883904032,
                0.0,
                0.0,
                0.8219883876607745,
                0.792179001283678,
                -0.18915242713842112,
                0.0
              ],
              [
                -0.2960457461387588,
                0.0,
                0.69076188793256,
                0.6069208121874452,
                0.18217733068374883,
                -0.023327840585078398,
                0.47648188334967445,
                0.4585199969785863,
                0.6042475014962835,
                0.2551321726576551,
                0.0,
                0.0,
                0.6824917846247986,
                0.7480280361844354,
                -0.17568197012166542,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.25107476106006626,
                0.0,
                0.642963017767434,
                0.75156208965673,
                0.2730833372332775,
                -0.05643127993684215,
                0.7404931469580592,
                0.5845494568239293,
                0.7354395798074574,
                0.317799820721361,
                0.0,
                0.0,
                0.7537901562408974,
                0.731220319479876,
                -0.19286305924816313,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.4539325349738282,
                0.0,
                0.6073826830246754,
                0.6562291826176118,
                0.43398773669160223,
                -0.061476952686987996,
                0.6136011099821608,
                0.5912723201330126,
                0.8470778780160305,
                0.39635807889891006,
                0.0,
                0.0,
                0.7147042522564404,
                0.7917796736606884,
                -0.19840902500113708,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.26459470216418907,
                0.0,
                -0.4163271345423866,
                -0.3472442592093867,
                -0.21004469752072402,
                0.004264260590831096,
                -0.4052249420165381,
                -0.5131793666843876,
                -0.4594919809446563,
                -0.04106200166712048,
                0.0,
                0.0,
                -0.28412463874221155,
                -0.42409754022200286,
                0.3651237350085782,
                0.0
              ],
              [
                0.09142882055202972,
                0.0,
                0.03931760286046322,
                -0.018357633393497098,
                -0.0725107207262704,
                0.00774161596525493,
                0.05168807508823937,
                0.11097402135187227,
                0.044126933156769646,
                -0.23569768929224963,
                0.0,
                0.0,
                0.13897095483718414,
                0.15029449139373768,
                -0.04609706283221048,
                0.0
              ],
              [
                -0.5936133264389108,
                0.0,
                0.48854123498663105,
                0.44161484903877074,
                0.5355902082546895,
                -0.07190536604258366,
                0.42779805611963234,
                0.524071777737655,
                0.8643034254420332,
                0.32823029786783003,
                0.0,
                0.0,
                0.5655588235840983,
                0.7215129869074616,
                -0.19207424481203475,
                0.0
              ],
              [
                -0.3276416653419267,
                0.0,
                0.7441274129296483,
                0.625157058753281,
                0.21726242323551012,
                -0.04222336230522337,
                0.5701750469118888,
                0.6642385264525028,
                0.7736187597731069,
                0.11211835669174565,
                0.0,
                0.0,
                0.8383089751349597,
                0.8755841574951078,
                -0.24764251340816718,
                0.0
              ]
            ],
            "mean_abs_correlation": 0.21880188217829963,
            "max_abs_correlation": 0.9049045772968768
          }
        }
      },
      "independent_probe": {
        "branch2_from_branch1": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9480943028136353,
          "MSE": 0.0003350372093829816,
          "cosine": {
            "count": 5523,
            "mean": 0.9297942613831569,
            "quantiles": [
              0.0,
              0.996843979714689,
              0.9980736014355559,
              0.9987233423916211,
              0.9993022760298106,
              0.9998106609814874
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "GSIR_channels": {
        "train": {
          "even_odd_cosine": {
            "count": 278479,
            "mean": 0.8268960118293762,
            "quantiles": [
              0.0,
              0.7565788924694061,
              0.8697770237922668,
              0.9306412935256958,
              0.9754275858402252,
              0.9999170899391174
            ]
          },
          "odd_over_even_norm": {
            "count": 278479,
            "mean": 0.13974326848983765,
            "quantiles": [
              0.0,
              0.0810471922159195,
              0.1232786476612091,
              0.18148821592330933,
              0.2944515913724897,
              0.6868460178375244
            ]
          }
        },
        "validation": {
          "even_odd_cosine": {
            "count": 117917,
            "mean": 0.8302027583122253,
            "quantiles": [
              0.0,
              0.7591596245765686,
              0.8694934844970703,
              0.9299724102020264,
              0.9749621033668519,
              0.9998815059661865
            ]
          },
          "odd_over_even_norm": {
            "count": 117917,
            "mean": 0.15348416566848755,
            "quantiles": [
              0.0,
              0.08997465670108795,
              0.1359698623418808,
              0.19916370511054993,
              0.3181551098823547,
              0.6909125447273254
            ]
          }
        }
      },
      "collision_distances": {
        "train": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.3869196727044155,
            "exact_collision_fraction": 0.046875,
            "near_collision_fraction": 0.046875,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.8955534010019355,
            "exact_collision_fraction": 0.046875,
            "near_collision_fraction": 0.046875,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.18057719511908538,
            "exact_collision_fraction": 0.046875,
            "near_collision_fraction": 0.046875,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.819912715267403,
            "ordered_vs_gsir": 0.6735838686112582,
            "symmetric_vs_gsir": 0.8157357107921391
          }
        },
        "validation": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.2515677946678538,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.6700164459916844,
            "exact_collision_fraction": 0.0078125,
            "near_collision_fraction": 0.0078125,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.1458826903661378,
            "exact_collision_fraction": 0.0078125,
            "near_collision_fraction": 0.0078125,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.8200877304305545,
            "ordered_vs_gsir": 0.6376753042558769,
            "symmetric_vs_gsir": 0.7653070725849698
          }
        }
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 1,
      "test_opened": false,
      "independent_branch_diversity": {
        "train": {
          "token_cosine": {
            "count": 267073,
            "mean": 0.5120559334754944,
            "quantiles": [
              0.3796081840991974,
              0.4862912595272064,
              0.5105863809585571,
              0.5360102653503418,
              0.5777685403823852,
              0.6709723472595215
            ]
          },
          "pooled_cosine": {
            "count": 6912,
            "mean": 0.486206978559494,
            "quantiles": [
              0.0,
              0.5061380416154861,
              0.5343579947948456,
              0.5571667551994324,
              0.586421063542366,
              0.6337127685546875
            ]
          }
        },
        "validation": {
          "token_cosine": {
            "count": 117917,
            "mean": 0.5044673681259155,
            "quantiles": [
              0.37684744596481323,
              0.4797419011592865,
              0.5030670166015625,
              0.5273610949516296,
              0.565956425666809,
              0.6654311418533325
            ]
          },
          "pooled_cosine": {
            "count": 5523,
            "mean": 0.4968438148498535,
            "quantiles": [
              0.0,
              0.5073795318603516,
              0.5313131213188171,
              0.5519876778125763,
              0.5793522000312805,
              0.6416393518447876
            ]
          },
          "cross_statistics": {
            "cross_covariance": [
              [
                0.0,
                2.6931684103921667e-05,
                -3.3067499261360634e-05,
                0.00013937605034102272,
                1.54257266702166e-05,
                0.00010575900449542836,
                -0.00018439889684484563,
                -0.00011237509131363089,
                -4.5737772311932796e-05,
                -0.00012676723516715787,
                0.0,
                0.00019868494736479536,
                -7.127395011694478e-05,
                -0.00010597807068476695,
                -0.00016858164114404593,
                4.804124817632367e-06
              ],
              [
                0.0,
                0.000514105140881444,
                0.0026616131077639,
                0.0013040147718185817,
                0.00025180847043787053,
                0.0006668645337984229,
                0.004036714776191596,
                0.0005906023783733597,
                0.0014008884008263015,
                0.001070277771489086,
                0.0,
                0.0006053652439330888,
                0.0007027806992728186,
                -0.001028542513004611,
                0.003717516006820851,
                -0.00014548514160115663
              ],
              [
                0.0,
                -0.0002078175049765377,
                0.0005661635293375735,
                -3.593370978435466e-07,
                0.0004079234824462808,
                0.0002757437534028115,
                0.00021066258974934,
                0.0004637013245200051,
                0.0008684703882211643,
                0.0012883244274787477,
                0.0,
                -0.0003229760515489381,
                0.0006766230101712868,
                -4.538006352471539e-05,
                0.000998161988738559,
                -0.00015419826875994383
              ],
              [
                0.0,
                -0.00020524054310908522,
                0.0018077453065085743,
                0.0017242669267735688,
                0.0009673678703400439,
                0.0011420568358504958,
                0.0021261506012519578,
                0.0004383311856276367,
                0.002229941882958932,
                0.0024009384113329287,
                0.0,
                2.165133861348877e-05,
                0.0010924140549675627,
                -0.0006202625329291332,
                0.0029912660802599573,
                -0.0006580468655227287
              ],
              [
                0.0,
                0.00017235372106593922,
                0.002338594089720423,
                0.0009441967261757557,
                0.0002689465528593214,
                0.0005250957460262417,
                0.0033474069762575265,
                0.0009190862659555501,
                0.001568746152765971,
                0.0017449268077028182,
                0.0,
                9.234827193175586e-05,
                0.0008740719169823724,
                -0.0004923755573707824,
                0.003377092259958648,
                -0.0004929956455856721
              ],
              [
                0.0,
                0.00010106847554774208,
                0.002755054959069034,
                0.0016759741628215258,
                0.000387111924070949,
                0.0006531500150050496,
                0.004106675622359693,
                0.0009804627055422165,
                0.0017243897494246105,
                0.0016447803944242554,
                0.0,
                0.0006311379412849077,
                0.000595574487627274,
                -0.000826043897671801,
                0.004087127707660017,
                -0.0006772702064651013
              ],
              [
                0.0,
                0.000195288381768513,
                0.001334709793224774,
                0.0008048673929002683,
                0.0001581489505274491,
                0.000508981151503268,
                0.0021917931380193195,
                0.0003902639632031859,
                0.0009935332870504624,
                0.0008515514728837694,
                0.0,
                -1.5158339235042285e-05,
                0.00042622888303500467,
                -0.0004401744085938764,
                0.0020280181013661814,
                -0.0004186310908481562
              ],
              [
                0.0,
                -0.00019560503440157437,
                0.0009267892120931603,
                0.00017389116691037148,
                -9.795026857156107e-06,
                1.4808710403851906e-05,
                0.0007423190476860395,
                0.0006584478786571227,
                0.0005621397361464672,
                0.0007102942006704684,
                0.0,
                0.00043509917467764734,
                0.00014963241027050707,
                -0.0001789358473410287,
                0.0011163289255185069,
                -0.0001856378526257576
              ],
              [
                0.0,
                0.0002480097859687699,
                0.0025852006899180027,
                0.0015418172300271033,
                0.0006982623164184069,
                0.0008967679849274947,
                0.0036929861488910606,
                0.0006721058224534727,
                0.0019126309156126797,
                0.001904336641926229,
                0.0,
                0.00031507847314429744,
                0.0010022545293862993,
                -0.0008256876251394625,
                0.004008841654401622,
                -0.0003555298965747918
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0,
                5.3028690732882676e-05,
                0.0026734147842519228,
                0.0018338068381407095,
                0.0005795616505328842,
                0.0010035265632967001,
                0.003758286902026311,
                0.0006877220011295193,
                0.0019855244761962537,
                0.0018095219287336353,
                0.0,
                0.0006808241183672683,
                0.0008306756733441281,
                -0.0008997179945711396,
                0.003999915626763388,
                -0.00038492972560543224
              ],
              [
                0.0,
                -0.00021635688795381276,
                -0.0004807810482200987,
                -1.2656884780500885e-05,
                3.112533022456857e-08,
                -0.0002230639406420916,
                -0.0009646190442207783,
                -4.649044042564569e-06,
                -0.0001986279655061654,
                -0.00011681222267474195,
                0.0,
                7.267337816436372e-05,
                -0.00031527536189142715,
                0.00014930569488914793,
                -0.000710448754790872,
                -8.433756683674429e-05
              ],
              [
                0.0,
                -9.710742433169831e-05,
                0.001170671491093796,
                0.0017667540345700963,
                0.0004198403357800431,
                0.0008871075232821164,
                0.00221219392954153,
                3.393891183490309e-05,
                0.0012178076828159524,
                0.0008693400796633388,
                0.0,
                0.00036756515344826834,
                0.00018286290285457517,
                -0.0005141486386160278,
                0.002019904046122412,
                -0.0007261565396225049
              ],
              [
                0.0,
                -0.0001459516625622941,
                0.0012026474029350617,
                0.0010854932922586922,
                0.0004753207951810019,
                0.00033886345925457335,
                0.0010267899456388372,
                0.00045032875941927844,
                0.0008383951009007115,
                0.0010449814160217532,
                0.0,
                0.0006684865088249078,
                0.00025492869745927883,
                -0.000434531302234832,
                0.0015587973829452072,
                -0.0004071809656908583
              ],
              [
                0.0,
                9.109493508229627e-05,
                0.0014777689137771299,
                0.0006488086618733442,
                0.00034365594862149256,
                0.000603858130099134,
                0.0022533490526870535,
                0.00041490199479617156,
                0.0011963072449538397,
                0.0011348290722702744,
                0.0,
                2.6466945992662135e-05,
                0.0007737194429495582,
                -0.00036900170489991615,
                0.0024076975120631908,
                -9.153980803707206e-06
              ],
              [
                0.0,
                -4.496013766580434e-05,
                -0.0008030684730854527,
                -0.0004773166070270282,
                -0.00019821990773481065,
                -0.0007852754295451627,
                -0.0012995756443364315,
                -9.037350339909168e-05,
                -0.0010792370060534093,
                -0.0008043131814256325,
                0.0,
                9.094898863870066e-05,
                -0.0006099555176021119,
                0.0002897541758475628,
                -0.0014348940819096866,
                5.465116183191372e-05
              ]
            ],
            "cross_correlation": [
              [
                0.0,
                0.08745672551032714,
                -0.03725803955225804,
                0.15239713833577054,
                0.042723650410504126,
                0.173501935390562,
                -0.1378522748640765,
                -0.2630448877301287,
                -0.058968716200543156,
                -0.1664214080836207,
                0.0,
                0.26568115284194466,
                -0.1426646096445865,
                -0.2477139695655051,
                -0.145707285963006,
                0.008330546761370442
              ],
              [
                0.0,
                0.43412958578144406,
                0.7798324622424877,
                0.3707736873306224,
                0.1813555255024997,
                0.2844869350298299,
                0.7847321020976649,
                0.35949490178728916,
                0.46966472210619326,
                0.3653729702493658,
                0.0,
                0.21049946705501488,
                0.36579939731798666,
                -0.6251647369539505,
                0.835529089538851,
                -0.06560177666234979
              ],
              [
                0.0,
                -0.2749693576388116,
                0.25991599619440947,
                -0.00016008962464351487,
                0.4603348970770742,
                0.1843168857911291,
                0.0641675576071207,
                0.4422528253736823,
                0.4562198227878943,
                0.6891279853857539,
                0.0,
                -0.17596997566181632,
                0.5518291756013285,
                -0.043218735988073034,
                0.3515155085254921,
                -0.1089459758973261
              ],
              [
                0.0,
                -0.1568996548196447,
                0.4794960362364298,
                0.4438357581317524,
                0.6307300340977959,
                0.44106624166822284,
                0.3741784522108172,
                0.24154125036832086,
                0.6768140118496091,
                0.7420143862508687,
                0.0,
                0.0068156874331902085,
                0.5147564945166465,
                -0.34130226473493386,
                0.6086325425192198,
                -0.2686242282431171
              ],
              [
                0.0,
                0.15931765290762534,
                0.7500444972596079,
                0.29387638138878974,
                0.2120324041729402,
                0.2452104667226154,
                0.7123241526669624,
                0.6123921556474536,
                0.5757220630867234,
                0.6520680531558882,
                0.0,
                0.03515103273541679,
                0.4980192446111853,
                -0.32760046523010666,
                0.830859234989201,
                -0.24334131016040367
              ],
              [
                0.0,
                0.0764993749767198,
                0.7235380654472438,
                0.42713823488961433,
                0.24990315587565756,
                0.24975395906993028,
                0.7155804873951935,
                0.5349378865680303,
                0.5181966105022536,
                0.5032949412404253,
                0.0,
                0.1967127641512478,
                0.2778650856379848,
                -0.450038934504743,
                0.8233825716634448,
                -0.27373710248821836
              ],
              [
                0.0,
                0.2712148063901439,
                0.6431507514753212,
                0.3763745763737391,
                0.18732525080764306,
                0.35710502128154503,
                0.7007489716913661,
                0.3906839285365305,
                0.5478180962897587,
                0.47810178576587314,
                0.0,
                -0.008668714322981845,
                0.36486784120112237,
                -0.4400140729699002,
                0.7496354326616889,
                -0.31045452261599
              ],
              [
                0.0,
                -0.30129784772972723,
                0.4953200600116663,
                0.09018877346093228,
                -0.012868106665163689,
                0.011523661953567021,
                0.26322826627553025,
                0.7310843899053014,
                0.3437773426885505,
                0.4423099842216542,
                0.0,
                0.2759753806348035,
                0.1420683692246599,
                -0.19838925390606524,
                0.4576668637276064,
                -0.15269051510712137
              ],
              [
                0.0,
                0.20176207008161356,
                0.7297160802021383,
                0.42234033491708833,
                0.48448722756482543,
                0.36855989146397655,
                0.6916307662503116,
                0.3941290734239032,
                0.617758660604829,
                0.6263064788835949,
                0.0,
                0.10554933956556699,
                0.5025791387776031,
                -0.48349420387594116,
                0.8680223354372832,
                -0.1544458905226217
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0,
                0.04553185183355242,
                0.7964521713170105,
                0.5301722042781845,
                0.42442120087242186,
                0.43530188770888467,
                0.7428827216817772,
                0.42564490044874714,
                0.6768565222021264,
                0.6281172674522221,
                0.0,
                0.24071625718299236,
                0.4396343563451303,
                -0.556052252952736,
                0.9141059382943633,
                -0.17648808163364982
              ],
              [
                0.0,
                -0.3838805220604832,
                -0.2959795030200502,
                -0.007561555343332977,
                4.7101239767350466e-05,
                -0.19994566348509335,
                -0.3940098692742294,
                -0.005945920775498025,
                -0.1399209382675109,
                -0.08378882714168413,
                0.0,
                0.05309660824403203,
                -0.34480305595117805,
                0.19068060127245337,
                -0.33550531038409254,
                -0.07990536527806634
              ],
              [
                0.0,
                -0.12773750414390084,
                0.5343059116293278,
                0.7825300801673866,
                0.47102414704647594,
                0.5895213282068341,
                0.6699079089380798,
                0.03218059071546302,
                0.6360066614758606,
                0.4623045487787676,
                0.0,
                0.19909777356710454,
                0.1482679638529973,
                -0.48680997681762306,
                0.7071931098367824,
                -0.5100652857279221
              ],
              [
                0.0,
                -0.18071956632603803,
                0.5166820724421707,
                0.4525663205173282,
                0.5019679214508361,
                0.21197182438594098,
                0.29268714902574317,
                0.40193508690899116,
                0.41215618821503874,
                0.5230909051653908,
                0.0,
                0.34084337466706327,
                0.19456762552826978,
                -0.38727724946431724,
                0.5137207260187417,
                -0.2692235957241448
              ],
              [
                0.0,
                0.11652803210716618,
                0.6558909733305222,
                0.2794549319185665,
                0.3749324824851751,
                0.39023693134876736,
                0.6635758471126548,
                0.38257079329972726,
                0.6075693797083555,
                0.5868662136627606,
                0.0,
                0.013941390537833756,
                0.6100640235256496,
                -0.33975772749227606,
                0.8197461695215247,
                -0.006252816763298841
              ],
              [
                0.0,
                -0.07274309461308916,
                -0.4508225829333684,
                -0.26003370441163604,
                -0.27352966272072937,
                -0.641864590622923,
                -0.48405155721002785,
                -0.10539872706489778,
                -0.693262856943068,
                -0.5260921231322233,
                0.0,
                0.06059378684375343,
                -0.6083002952544989,
                0.33744160868595263,
                -0.6179100732148763,
                0.04721642078275402
              ]
            ],
            "mean_abs_correlation": 0.307602123247233,
            "max_abs_correlation": 0.9141059382943633
          }
        }
      },
      "independent_probe": {
        "branch2_from_branch1": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9560961364846824,
          "MSE": 0.0002930881714109305,
          "cosine": {
            "count": 5523,
            "mean": 0.9303327027694861,
            "quantiles": [
              0.0,
              0.9977074044586196,
              0.9985995530457764,
              0.9990697122189721,
              0.9994678502385328,
              0.9998062975607559
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "GSIR_channels": {
        "train": {
          "even_odd_cosine": {
            "count": 267073,
            "mean": 0.7732793092727661,
            "quantiles": [
              0.0,
              0.7289747595787048,
              0.7897635698318481,
              0.8404452204704285,
              0.9237404346466065,
              0.9986943006515503
            ]
          },
          "odd_over_even_norm": {
            "count": 267073,
            "mean": 0.14277763664722443,
            "quantiles": [
              0.0,
              0.0745115652680397,
              0.12333567440509796,
              0.1946699321269989,
              0.3142257213592529,
              0.6195827126502991
            ]
          }
        },
        "validation": {
          "even_odd_cosine": {
            "count": 117917,
            "mean": 0.7764317989349365,
            "quantiles": [
              0.0,
              0.7290292978286743,
              0.7895486354827881,
              0.8395305871963501,
              0.9201606512069702,
              0.9994837045669556
            ]
          },
          "odd_over_even_norm": {
            "count": 117917,
            "mean": 0.15489253401756287,
            "quantiles": [
              0.0,
              0.08239733427762985,
              0.13481472432613373,
              0.21077290177345276,
              0.3329466998577118,
              0.6317296028137207
            ]
          }
        }
      },
      "collision_distances": {
        "train": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.0573864968612865,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.4393340076781147,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.1613708686746817,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.8464222740244143,
            "ordered_vs_gsir": 0.5937985303014736,
            "symmetric_vs_gsir": 0.6446880196313911
          }
        },
        "validation": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.005808134993788,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.3371454085226224,
            "exact_collision_fraction": 0.0078125,
            "near_collision_fraction": 0.0078125,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.13863755825899815,
            "exact_collision_fraction": 0.0078125,
            "near_collision_fraction": 0.0078125,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.8464871805433865,
            "ordered_vs_gsir": 0.5939030374310995,
            "symmetric_vs_gsir": 0.6395269479502335
          }
        }
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 2,
      "test_opened": false,
      "independent_branch_diversity": {
        "train": {
          "token_cosine": {
            "count": 280455,
            "mean": 0.6705163717269897,
            "quantiles": [
              0.593218982219696,
              0.6604632437229156,
              0.671288013458252,
              0.6815056800842285,
              0.6957375705242157,
              0.7455700039863586
            ]
          },
          "pooled_cosine": {
            "count": 6912,
            "mean": 0.6171162128448486,
            "quantiles": [
              0.0,
              0.6675965934991837,
              0.676642656326294,
              0.6840600967407227,
              0.6947475641965866,
              0.7220015525817871
            ]
          }
        },
        "validation": {
          "token_cosine": {
            "count": 117917,
            "mean": 0.6733392477035522,
            "quantiles": [
              0.6004946827888489,
              0.6639285087585449,
              0.6739996075630188,
              0.6832709908485413,
              0.6961363673210144,
              0.7395656704902649
            ]
          },
          "pooled_cosine": {
            "count": 5523,
            "mean": 0.6307991743087769,
            "quantiles": [
              0.0,
              0.6679376661777496,
              0.6766524910926819,
              0.6834703683853149,
              0.6934437453746796,
              0.7123233079910278
            ]
          },
          "cross_statistics": {
            "cross_covariance": [
              [
                0.18551951732802197,
                0.0,
                0.1880656824143871,
                0.07638325787546636,
                0.15226529414457668,
                0.06608934703255474,
                0.06959566978793216,
                0.0004677760266957905,
                0.0,
                0.0,
                0.0,
                0.15870589232978055,
                0.0843340700827149,
                0.0,
                0.31451286521750776,
                0.013150436056314012
              ],
              [
                -0.0004253663967711195,
                0.0,
                -0.0006371057571662885,
                -0.00029981917945833843,
                -0.00040367853949534844,
                -0.00020806922161279505,
                -0.0002458517452506671,
                -4.3722917186124755e-07,
                0.0,
                0.0,
                0.0,
                -0.0004679402655859222,
                -0.00036118685313180044,
                0.0,
                -0.0010403796233447865,
                -6.678198069875805e-05
              ],
              [
                0.16917004796932636,
                0.0,
                0.17407065988933892,
                0.07326701589490983,
                0.13628052382163644,
                0.06107024688911701,
                0.06919788023205341,
                0.00033647929079896064,
                0.0,
                0.0,
                0.0,
                0.1498364605508491,
                0.0822369785967547,
                0.0,
                0.2965312374174589,
                0.015754046657732865
              ],
              [
                -0.0013939467208111986,
                0.0,
                -0.0020955093960815185,
                -0.0013911952871427302,
                -0.000918622308491945,
                -0.001196945358030761,
                -0.00158339722628195,
                -1.092446689062756e-05,
                0.0,
                0.0,
                0.0,
                -0.003217601218683745,
                -0.003460741150762414,
                0.0,
                -0.0056382047221565255,
                -0.0015722328344476035
              ],
              [
                0.07663080792920256,
                0.0,
                0.08036005739010553,
                0.033987433985397164,
                0.06251915871591382,
                0.02836676944624577,
                0.030913674468748684,
                0.00015337570925203105,
                0.0,
                0.0,
                0.0,
                0.06755780662454565,
                0.03716149524235122,
                0.0,
                0.1326082852754236,
                0.00753462123272082
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.05793765822353396,
                0.0,
                0.060028767221063664,
                0.0239318794794245,
                0.04865273538369597,
                0.02137726876964921,
                0.020884339795437884,
                0.00018188148666442895,
                0.0,
                0.0,
                0.0,
                0.04945663667466069,
                0.026117243379815937,
                0.0,
                0.09729785466312958,
                0.004143330240456736
              ],
              [
                0.047800608083368445,
                0.0,
                0.04645306932582306,
                0.020172986010227108,
                0.0379205660402955,
                0.018881350800454905,
                0.020669349240708786,
                8.411004032627888e-05,
                0.0,
                0.0,
                0.0,
                0.0446969407626658,
                0.026950998849160003,
                0.0,
                0.0914731683493618,
                0.005505501155531394
              ],
              [
                0.10784522880962419,
                0.0,
                0.11180077758184258,
                0.04596291405033834,
                0.0922911987937878,
                0.03865741882790161,
                0.03861613613009954,
                0.00032078213026361986,
                0.0,
                0.0,
                0.0,
                0.09143527914052167,
                0.050338594133975505,
                0.0,
                0.18456662523268844,
                0.007477662440041446
              ],
              [
                0.2507750978062602,
                0.0,
                0.25376914026686076,
                0.10451053100543775,
                0.2059337074844915,
                0.08988492145296258,
                0.09538683652737837,
                0.0005471446461991556,
                0.0,
                0.0,
                0.0,
                0.21342579225507322,
                0.11364981639446665,
                0.0,
                0.42799223393301566,
                0.01726772566440349
              ],
              [
                0.07103534097711127,
                0.0,
                0.06821081677634662,
                0.026721218157675038,
                0.05675988689813957,
                0.024066793126853236,
                0.025528021919619236,
                0.00013164122108531024,
                0.0,
                0.0,
                0.0,
                0.05708205028061527,
                0.02746607612699138,
                0.0,
                0.11435820408852031,
                0.0024077491644872006
              ],
              [
                0.07261079126121729,
                0.0,
                0.07711145894861954,
                0.0317922842659685,
                0.06236132754604405,
                0.02480674977869124,
                0.02591003917178938,
                0.0002145108135560686,
                0.0,
                0.0,
                0.0,
                0.06014185108213347,
                0.03225761342196311,
                0.0,
                0.12165778639439459,
                0.004580543322199047
              ],
              [
                0.35055658228187125,
                0.0,
                0.3516070455674539,
                0.14428598146844504,
                0.2870924784346711,
                0.1258727270332777,
                0.13373655697669273,
                0.0007742745728126871,
                0.0,
                0.0,
                0.0,
                0.2993413184887968,
                0.16025209305381502,
                0.0,
                0.6014036492642896,
                0.024165880302524898
              ],
              [
                0.2053491809554404,
                0.0,
                0.20690718278736026,
                0.08447317635619753,
                0.1643278149284647,
                0.07513195739164169,
                0.08122633919339388,
                0.00043005938956316503,
                0.0,
                0.0,
                0.0,
                0.17980468058632323,
                0.09599135011520252,
                0.0,
                0.3537331752431985,
                0.01724575978897041
              ],
              [
                0.2586376843736484,
                0.0,
                0.2647661742793531,
                0.1104443257021148,
                0.21393305722388686,
                0.09462600995265003,
                0.10171412201118975,
                0.0006147245922491056,
                0.0,
                0.0,
                0.0,
                0.223329930064081,
                0.12103503604203723,
                0.0,
                0.44988508145437334,
                0.01985171229532873
              ],
              [
                0.03589624703039813,
                0.0,
                0.033002750890198954,
                0.012774571635100596,
                0.027864392549341845,
                0.013193952675336528,
                0.012873140128174402,
                8.619056764757963e-05,
                0.0,
                0.0,
                0.0,
                0.031027426167047113,
                0.015933059486306692,
                0.0,
                0.0607451219996501,
                0.002276236304298563
              ]
            ],
            "cross_correlation": [
              [
                0.9736523783384259,
                0.0,
                0.9738147844944255,
                0.9167231071311432,
                0.9765933613577705,
                0.9471565006222548,
                0.8708845308884156,
                0.21403420702564643,
                0.0,
                0.0,
                0.0,
                0.9760952061817354,
                0.9420256783372377,
                0.0,
                0.9731970970158491,
                0.462696652232695
              ],
              [
                -0.10643349258582237,
                0.0,
                -0.1572820463620675,
                -0.17155375316428373,
                -0.1234381248583528,
                -0.14216704537734418,
                -0.14667377344930072,
                -0.009537952814157917,
                0.0,
                0.0,
                0.0,
                -0.13721145123886877,
                -0.19235010453316076,
                0.0,
                -0.15348114811120733,
                -0.112025350406835
              ],
              [
                0.9450221635397839,
                0.0,
                0.9593930842901237,
                0.9359501157922038,
                0.9303595810672066,
                0.9315885827602216,
                0.9216697773166573,
                0.1638731363295789,
                0.0,
                0.0,
                0.0,
                0.9808911868366825,
                0.9777572050434638,
                0.0,
                0.9766456902483305,
                0.5900007029246997
              ],
              [
                -0.06095797074697037,
                0.0,
                -0.0904120726534029,
                -0.1391227333421096,
                -0.04909302952287578,
                -0.14293369187776436,
                -0.16509664229201532,
                -0.04165004581073346,
                0.0,
                0.0,
                0.0,
                -0.16489266974858213,
                -0.3221059899250451,
                0.0,
                -0.14536947902230066,
                -0.46093858948142014
              ],
              [
                0.9009814280055036,
                0.0,
                0.932191543735479,
                0.91381122570155,
                0.8983055408498387,
                0.9107480989506521,
                0.8666167885490783,
                0.1572171512204084,
                0.0,
                0.0,
                0.0,
                0.9308351632477202,
                0.9299315278229616,
                0.0,
                0.9192447543777956,
                0.5939033017165816
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.8813156979438592,
                0.0,
                0.9009122227854489,
                0.8324785510230951,
                0.9044328944731231,
                0.887970924895236,
                0.7574524127514146,
                0.2412070336151246,
                0.0,
                0.0,
                0.0,
                0.8816169922837584,
                0.8455577254947141,
                0.0,
                0.8726134430986298,
                0.422534327937605
              ],
              [
                0.6974986191181206,
                0.0,
                0.6687700748057197,
                0.6731406152279669,
                0.6762126030678826,
                0.7523483136153223,
                0.7191190081551422,
                0.10700120682485571,
                0.0,
                0.0,
                0.0,
                0.764315268261806,
                0.8370090497876398,
                0.0,
                0.7869582980055106,
                0.5385780739918845
              ],
              [
                0.9207667348888041,
                0.0,
                0.9417724787777203,
                0.8973914286856727,
                0.9629583213978399,
                0.9012753583924579,
                0.7861067687249577,
                0.23877549597761683,
                0.0,
                0.0,
                0.0,
                0.9148445075131476,
                0.9147346373564421,
                0.0,
                0.9290731780958744,
                0.42801246867061427
              ],
              [
                0.9801533101954135,
                0.0,
                0.9785902784546344,
                0.9341042200118844,
                0.9836385918284647,
                0.9593396748238225,
                0.8889187821184419,
                0.1864415309861938,
                0.0,
                0.0,
                0.0,
                0.9775552445024106,
                0.945417633575382,
                0.0,
                0.9862648550221758,
                0.45246670076896134
              ],
              [
                0.9157430380783235,
                0.0,
                0.8675707317985829,
                0.7877367123210411,
                0.8942093285131787,
                0.8472144237731275,
                0.7846579053009273,
                0.14795238223592713,
                0.0,
                0.0,
                0.0,
                0.862349915645034,
                0.7536004220639132,
                0.0,
                0.8691896555796318,
                0.20809051117540506
              ],
              [
                0.882990077650053,
                0.0,
                0.9251796257341991,
                0.8841013712175886,
                0.926762653588018,
                0.823759583015722,
                0.751253931491652,
                0.22742319051117177,
                0.0,
                0.0,
                0.0,
                0.8570699139227282,
                0.8348957384826171,
                0.0,
                0.8722533184838334,
                0.3734337183135002
              ],
              [
                0.9787136825234497,
                0.0,
                0.9685177599501906,
                0.9211860422885262,
                0.9795302823978119,
                0.9596329134413991,
                0.8902494339026875,
                0.1884618435047102,
                0.0,
                0.0,
                0.0,
                0.9793749829108648,
                0.9522403970457094,
                0.0,
                0.9899463510349321,
                0.45231608671662366
              ],
              [
                0.9644647705185246,
                0.0,
                0.9587854775362944,
                0.9072728098566887,
                0.9431982638103648,
                0.9635939333499104,
                0.9096080773511449,
                0.17609731399721854,
                0.0,
                0.0,
                0.0,
                0.9896444461355811,
                0.9595571614439996,
                0.0,
                0.9795288967525191,
                0.5430222267299127
              ],
              [
                0.9644312727051765,
                0.0,
                0.9740796434780655,
                0.9417780548661263,
                0.9748906321431385,
                0.9635316143708348,
                0.9043254851190615,
                0.1998439350591155,
                0.0,
                0.0,
                0.0,
                0.9759132540847987,
                0.9605853134009643,
                0.0,
                0.9890748055836409,
                0.4962714982452866
              ],
              [
                0.8081408791221254,
                0.0,
                0.7330619165718594,
                0.6576730620726693,
                0.7666305625142583,
                0.811127101642466,
                0.691013546809949,
                0.16917207470419388,
                0.0,
                0.0,
                0.0,
                0.8185940556083976,
                0.7634534561177919,
                0.0,
                0.8063015701441222,
                0.34355577742184357
              ]
            ],
            "mean_abs_correlation": 0.4533281827464479,
            "max_abs_correlation": 0.9899463510349321
          }
        }
      },
      "independent_probe": {
        "branch2_from_branch1": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9963320564490039,
          "MSE": 0.00047849841388930206,
          "cosine": {
            "count": 5523,
            "mean": 0.9317273267111197,
            "quantiles": [
              0.0,
              0.9997188134334332,
              0.999838577104309,
              0.9998992667397524,
              0.9999471057295478,
              0.9999891859864611
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "GSIR_channels": {
        "train": {
          "even_odd_cosine": {
            "count": 280455,
            "mean": 0.8330239653587341,
            "quantiles": [
              0.0,
              0.8244661092758179,
              0.8602913618087769,
              0.8991359174251556,
              0.9581215381622314,
              0.9999170899391174
            ]
          },
          "odd_over_even_norm": {
            "count": 280455,
            "mean": 0.17406213283538818,
            "quantiles": [
              0.0,
              0.0832485556602478,
              0.14880110323429108,
              0.2432553544640541,
              0.39574947655200954,
              0.7700128555297852
            ]
          }
        },
        "validation": {
          "even_odd_cosine": {
            "count": 117917,
            "mean": 0.8351227641105652,
            "quantiles": [
              0.0,
              0.8239818811416626,
              0.8589814305305481,
              0.8966995477676392,
              0.956130039691925,
              0.9999369382858276
            ]
          },
          "odd_over_even_norm": {
            "count": 117917,
            "mean": 0.18312686681747437,
            "quantiles": [
              0.0,
              0.08820975571870804,
              0.15690042078495026,
              0.2552458643913269,
              0.41262180805206294,
              0.7532838582992554
            ]
          }
        }
      },
      "collision_distances": {
        "train": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 2.1121317234924906,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 3.147061739000538,
            "exact_collision_fraction": 0.00390625,
            "near_collision_fraction": 0.00390625,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.40817790305264,
            "exact_collision_fraction": 0.00390625,
            "near_collision_fraction": 0.00390625,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.8214753708693073,
            "ordered_vs_gsir": 0.7208291146876706,
            "symmetric_vs_gsir": 0.8609609767027788
          }
        },
        "validation": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 2.1641980978915694,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 3.3300990566496296,
            "exact_collision_fraction": 0.0078125,
            "near_collision_fraction": 0.0078125,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.46184548386463165,
            "exact_collision_fraction": 0.0078125,
            "near_collision_fraction": 0.0078125,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.7842148178846332,
            "ordered_vs_gsir": 0.7274925578363675,
            "symmetric_vs_gsir": 0.9043231853924707
          }
        }
      }
    }
  ],
  "pubmed": [
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 0,
      "test_opened": false,
      "independent_branch_diversity": {
        "train": {
          "token_cosine": {
            "count": 7933952,
            "mean": 0.4297749400138855,
            "quantiles": [
              0.057161618024110794,
              0.2854422628879547,
              0.4405379593372345,
              0.5683072507381439,
              0.6483680874109268,
              0.7212386131286621
            ]
          },
          "pooled_cosine": {
            "count": 73728,
            "mean": 0.5212206244468689,
            "quantiles": [
              0.0,
              0.5749682486057281,
              0.6391957402229309,
              0.6652096062898636,
              0.6871616542339325,
              0.7238893508911133
            ]
          }
        },
        "validation": {
          "token_cosine": {
            "count": 1444916,
            "mean": 0.4764232933521271,
            "quantiles": [
              0.057161618024110794,
              0.3505049869418144,
              0.515112578868866,
              0.6038035452365875,
              0.6621776819229126,
              0.7132095098495483
            ]
          },
          "pooled_cosine": {
            "count": 46536,
            "mean": 0.5488173961639404,
            "quantiles": [
              0.0,
              0.5994074493646622,
              0.6440441608428955,
              0.6658094078302383,
              0.685358852148056,
              0.7158598899841309
            ]
          },
          "cross_statistics": {
            "cross_covariance": [
              [
                0.06070121616778772,
                0.05255538211704217,
                0.01570870250463155,
                0.04286332079334596,
                0.03398397007272381,
                0.008674653737964045,
                0.03725579925977492,
                0.031690793600811853,
                0.038601454600584346,
                0.02920987927335373,
                -0.006010592906660166,
                0.0,
                0.02335035443413262,
                0.023351385567384603,
                0.03476124505930311,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.1012336450855537,
                0.08356784055724138,
                0.023000817130056406,
                0.06392478484288448,
                0.05427776763483707,
                0.014136731886152833,
                0.05727561658807752,
                0.05155333457706075,
                0.060182495041921996,
                0.04606818979765524,
                -0.009597726398702294,
                0.0,
                0.03566973777686522,
                0.03865490163116486,
                0.05756360514594171,
                0.0
              ],
              [
                0.09215566691738669,
                0.07795323248554002,
                0.03140998281159761,
                0.07436002944765159,
                0.046296053693613365,
                0.010720699100878342,
                0.05902071229972047,
                0.04483326812789464,
                0.06281961345844264,
                0.04991009272220551,
                -0.009498919955846523,
                0.0,
                0.04739835102982179,
                0.032907468783845935,
                0.04886650842707276,
                0.0
              ],
              [
                0.14913654904248705,
                0.12633391232276397,
                0.04567992728980679,
                0.11192061207091594,
                0.07884693639883611,
                0.019408457723843194,
                0.09329632785908816,
                0.07473173959152356,
                0.098052472680592,
                0.07544884300147635,
                -0.014249737967246216,
                0.0,
                0.06850474189877108,
                0.05483416312693033,
                0.08271576685040294,
                0.0
              ],
              [
                0.023300553820676112,
                0.018172030622742225,
                0.00476786483788347,
                0.013615050094555005,
                0.011678515970708705,
                0.003375192647394715,
                0.011782980349444404,
                0.01089893451731695,
                0.012729555372500409,
                0.01026291206449083,
                -0.0018222280378664,
                0.0,
                0.00801931394429396,
                0.008905323851004614,
                0.013644519596085682,
                0.0
              ],
              [
                0.021825343237764184,
                0.017489228478303136,
                0.003657220417771045,
                0.010981220032529769,
                0.01171036060162122,
                0.004254198157702939,
                0.010817212155538028,
                0.01035089131284695,
                0.010975043434467084,
                0.008444593210331768,
                -0.001055597431449376,
                0.0,
                0.00616317415963053,
                0.0089781012103579,
                0.014373588904434506,
                0.0
              ],
              [
                0.04446611756137023,
                0.0402589875915126,
                0.027171818636311334,
                0.05276571448135175,
                0.0224527544976828,
                0.004755517528314059,
                0.036819841410923156,
                0.019886328128508518,
                0.03733122457470154,
                0.029393418031211108,
                -0.002172730410159861,
                0.0,
                0.0380399427042101,
                0.01475901433467522,
                0.023320621197248575,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.05096988640401909,
                -0.044009808467617886,
                -0.010967473103551664,
                -0.03570403179134222,
                -0.02624103479375977,
                -0.004425047307737166,
                -0.031055369664333893,
                -0.028051154013964682,
                -0.03530586064287472,
                -0.027750460086505436,
                0.010061766605998498,
                0.0,
                -0.018525273665913007,
                -0.01768693011642675,
                -0.024354569987009706,
                0.0
              ],
              [
                0.022545713672730464,
                0.02090683200333196,
                0.020758729466116236,
                0.03590648798319787,
                0.010523643421896604,
                0.0021984757720519823,
                0.022870633345770032,
                0.009504106082203584,
                0.02273144322185385,
                0.017899380252835793,
                -0.00012424057283657168,
                0.0,
                0.02772163871658779,
                0.006705544129139633,
                0.011181286631161596,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.05888426138765482,
                0.04933824362604915,
                0.018836637951659376,
                0.04521862096171667,
                0.02963122219350302,
                0.006889619404899696,
                0.03689012572801809,
                0.02872095768248872,
                0.0393775793862333,
                0.031230596356111532,
                -0.006052325195176286,
                0.0,
                0.028908910327386607,
                0.02103110591495956,
                0.03167310557431229,
                0.0
              ],
              [
                0.08864488352104455,
                0.07177740153062477,
                0.02047947658756654,
                0.053234726529965436,
                0.04719862745852832,
                0.012830141938945732,
                0.04871912332534652,
                0.04342195777059042,
                0.050505062043611444,
                0.03817750329476091,
                -0.00630276838268879,
                0.0,
                0.032045265678734655,
                0.03417769809446169,
                0.05113513934012636,
                0.0
              ],
              [
                -0.11623817427392397,
                -0.09298167772128761,
                -0.0130941027065786,
                -0.05788374034799111,
                -0.05812772184731719,
                -0.013757018719547064,
                -0.057380655638517776,
                -0.06149194685274637,
                -0.06550513838104323,
                -0.052220195987420275,
                0.017480128924740827,
                0.0,
                -0.027166173185453522,
                -0.043829631579819846,
                -0.06249060483477965,
                0.0
              ],
              [
                0.0853969111402868,
                0.07195199358877649,
                0.023554235047710825,
                0.06070560958938573,
                0.045883398105329806,
                0.011302887137564456,
                0.052001973335963736,
                0.04331899336523033,
                0.05469932492898398,
                0.04182791689763535,
                -0.008290900622196068,
                0.0,
                0.035791105912794136,
                0.03169561187156754,
                0.04787583406443345,
                0.0
              ]
            ],
            "cross_correlation": [
              [
                0.8987786996834692,
                0.9332443727301457,
                0.5944114612879512,
                0.8066104928663402,
                0.9090770464780422,
                0.7047683044799574,
                0.8983498548930365,
                0.8761960327508835,
                0.8876707084363495,
                0.8306427121568912,
                -0.52113760363341,
                0.0,
                0.6224268842542279,
                0.8801853057081055,
                0.8734006638542772,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.9709465506791486,
                0.9612413202173563,
                0.563774196182304,
                0.7792241380444654,
                0.9405104528757133,
                0.7439749398332877,
                0.8946155852963295,
                0.9232939688394352,
                0.8964652863985731,
                0.8485954796471425,
                -0.5390369447183221,
                0.0,
                0.6158995004428177,
                0.9438024516249779,
                0.9368741353113668,
                0.0
              ],
              [
                0.9231739231024115,
                0.9365229266053668,
                0.8041196251690207,
                0.9467247018245404,
                0.8378700289064405,
                0.5892823397078734,
                0.9628578304536121,
                0.8386382538048508,
                0.9773487945676139,
                0.9602381950150115,
                -0.5572055431147994,
                0.0,
                0.8547993861785583,
                0.8391933624593618,
                0.8306835430058164,
                0.0
              ],
              [
                0.9482357972387457,
                0.9633298228744627,
                0.742248180608967,
                0.9044092744675469,
                0.905708161200189,
                0.6771145092153009,
                0.9660354091041403,
                0.8872584360307042,
                0.9682413972582724,
                0.9213273409923767,
                -0.5305408800417593,
                0.0,
                0.7841377785539559,
                0.8875433142392637,
                0.8924489289975615,
                0.0
              ],
              [
                0.8905182476010307,
                0.8329191400631701,
                0.46568472770115926,
                0.6613304149043643,
                0.8063719995221024,
                0.7078055808377167,
                0.7333781570215983,
                0.7778098005541509,
                0.7555838274235379,
                0.7533144620406309,
                -0.40781108082815826,
                0.0,
                0.5517638986968454,
                0.8664277971028057,
                0.8849070272497271,
                0.0
              ],
              [
                0.7554945364563364,
                0.726045268803863,
                0.32352873677009475,
                0.4831072031812763,
                0.7323382448803609,
                0.8080287208517609,
                0.6097921526067067,
                0.6690534006163747,
                0.590023532058418,
                0.5614073540619016,
                -0.21396773452953163,
                0.0,
                0.38407334903582663,
                0.7911536255063736,
                0.8443028988234432,
                0.0
              ],
              [
                0.5862206569937953,
                0.6365280668965277,
                0.9154657353233131,
                0.88411020353766,
                0.5347770169282506,
                0.3440079900505363,
                0.7905148954630021,
                0.48955252572137653,
                0.764358293429865,
                0.744236756402942,
                -0.16773259536282184,
                0.0,
                0.9028409450418711,
                0.49533080811895985,
                0.5217168169012953,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.7449189109126239,
                -0.7713786514373095,
                -0.4096315442562036,
                -0.6631858756608763,
                -0.6928631942267425,
                -0.3548559478861885,
                -0.7391426713560791,
                -0.7655240779933076,
                -0.8013734989803075,
                -0.7789232007874594,
                0.8610914780423542,
                0.0,
                -0.48741563138652244,
                -0.6580423943829535,
                -0.6040023316267554,
                0.0
              ],
              [
                0.3791697990270107,
                0.42167784467048525,
                0.892199552267486,
                0.7674769723804473,
                0.31974743995611804,
                0.20287581245476638,
                0.6263890839481797,
                0.2984652780358971,
                0.593730830451546,
                0.5781451188923571,
                -0.012235251879545257,
                0.0,
                0.8393210919488007,
                0.2870845734429797,
                0.3190981946509333,
                0.0
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.9345029748128648,
                0.9390483290628607,
                0.7639700401234183,
                0.9120558714046344,
                0.8495759740095498,
                0.5999506451563831,
                0.9534278414022681,
                0.8511246368580119,
                0.970562063274326,
                0.9518989583679206,
                -0.5624493630351503,
                0.0,
                0.8259479220131307,
                0.8496687527048948,
                0.852972284601843,
                0.0
              ],
              [
                0.9777093730148328,
                0.9494380655557251,
                0.5772533188058016,
                0.7462318925714994,
                0.9404953985492798,
                0.776473078953367,
                0.8750881599310937,
                0.8942898344278909,
                0.8651349432248516,
                0.8087098750292737,
                -0.4070681943454074,
                0.0,
                0.6362964028754129,
                0.9596326024926098,
                0.9570582337484692,
                0.0
              ],
              [
                -0.8241578197232416,
                -0.7906454655568551,
                -0.2372623499148087,
                -0.5216039409579996,
                -0.7445881266714317,
                -0.5352106772740852,
                -0.6625571544246566,
                -0.814127894513054,
                -0.7213230525401022,
                -0.7110976101327554,
                0.725748176240012,
                0.0,
                -0.34676044787678734,
                -0.7911075037435702,
                -0.7518637509940164,
                0.0
              ],
              [
                0.9521660168130069,
                0.9621353009269906,
                0.6711676264818175,
                0.8602447150664569,
                0.9242666646587926,
                0.6915104429600567,
                0.9442490951191648,
                0.90190679621235,
                0.9472079213700543,
                0.8957067962618027,
                -0.5413173444367578,
                0.0,
                0.7184310922601471,
                0.8996544556355541,
                0.9058362226830237,
                0.0
              ]
            ],
            "mean_abs_correlation": 0.5236311904246433,
            "max_abs_correlation": 0.9777093730148328
          }
        }
      },
      "independent_probe": {
        "branch2_from_branch1": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.9867388423992349,
          "MSE": 0.0011231943044327426,
          "cosine": {
            "count": 46536,
            "mean": 0.8540008589179706,
            "quantiles": [
              0.0,
              0.9983327927247811,
              0.9989992999857553,
              0.9993251178948148,
              0.9996019009724508,
              0.999897670195543
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "GSIR_channels": {
        "train": {
          "even_odd_cosine": {
            "count": 7933952,
            "mean": 0.807599663734436,
            "quantiles": [
              0.0,
              0.7512471377849579,
              0.8295899033546448,
              0.881120577454567,
              0.9278543531894683,
              1.0000001192092896
            ]
          },
          "odd_over_even_norm": {
            "count": 7933952,
            "mean": 0.3791540861129761,
            "quantiles": [
              0.0,
              0.19268788769841194,
              0.3543946295976639,
              0.561652272939682,
              0.7356078237295149,
              1.0
            ]
          }
        },
        "validation": {
          "even_odd_cosine": {
            "count": 1444916,
            "mean": 0.8236432075500488,
            "quantiles": [
              0.0,
              0.7727941572666168,
              0.84365314245224,
              0.8899108171463013,
              0.9358127862215042,
              1.0000001192092896
            ]
          },
          "odd_over_even_norm": {
            "count": 1444916,
            "mean": 0.4269293546676636,
            "quantiles": [
              0.0,
              0.24030153080821037,
              0.4208471029996872,
              0.6186814606189728,
              0.7578292191028595,
              1.0
            ]
          }
        }
      },
      "collision_distances": {
        "train": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.8158058633414638,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 2.981768080495101,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.6300852855422736,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.7724995902456557,
            "ordered_vs_gsir": 0.7073845275047479,
            "symmetric_vs_gsir": 0.7274290147611316
          }
        },
        "validation": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.8128717734734052,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 2.8765549464582385,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.6125850057271933,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.731428107770594,
            "ordered_vs_gsir": 0.6543051675940463,
            "symmetric_vs_gsir": 0.716846636947005
          }
        }
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 1,
      "test_opened": false,
      "independent_branch_diversity": {
        "train": {
          "token_cosine": {
            "count": 7939353,
            "mean": 0.573019802570343,
            "quantiles": [
              0.32248246669769287,
              0.5547305345535278,
              0.5774850249290466,
              0.5966380834579468,
              0.6175917983055115,
              0.6712128520011902
            ]
          },
          "pooled_cosine": {
            "count": 73728,
            "mean": 0.4872879981994629,
            "quantiles": [
              0.0,
              0.5728481262922287,
              0.5951700210571289,
              0.6085529327392578,
              0.6233114778995514,
              0.6465051174163818
            ]
          }
        },
        "validation": {
          "token_cosine": {
            "count": 1444916,
            "mean": 0.578741192817688,
            "quantiles": [
              0.32248246669769287,
              0.5614836663007736,
              0.583325207233429,
              0.6007893234491348,
              0.6195593625307083,
              0.6638637185096741
            ]
          },
          "pooled_cosine": {
            "count": 46536,
            "mean": 0.5118897557258606,
            "quantiles": [
              0.0,
              0.578989177942276,
              0.596364825963974,
              0.6088784486055374,
              0.6233160197734833,
              0.6473228335380554
            ]
          },
          "cross_statistics": {
            "cross_covariance": [
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0,
                0.0,
                0.05809219333079934,
                0.05465336025755775,
                0.04126231437685949,
                0.02531703321730078,
                0.0836742422218163,
                0.0,
                5.81523226108911e-06,
                0.0,
                0.0,
                0.04045252755667673,
                0.047238874414073886,
                0.0427383449618346,
                0.04933221963052633,
                0.0023148748868745436
              ],
              [
                0.0,
                0.0,
                0.0038009021329851868,
                0.003290444254919368,
                0.002797460727102521,
                0.0014016504904645528,
                0.005038348808403715,
                0.0,
                2.2492350607390422e-07,
                0.0,
                0.0,
                0.002379478972847533,
                0.003297882203233316,
                0.0029259663430195987,
                0.003224346685204204,
                0.0002506690207263428
              ],
              [
                0.0,
                0.0,
                0.04483195391267292,
                0.042727141127227225,
                0.03271037711466661,
                0.019475532578740358,
                0.06421743038654183,
                0.0,
                4.855760602133887e-06,
                0.0,
                0.0,
                0.030707522661745937,
                0.03683290342690351,
                0.03321969210432986,
                0.0382405391407566,
                0.0016128378744997359
              ],
              [
                0.0,
                0.0,
                0.04601510583639309,
                0.04253039858403369,
                0.03282040549246279,
                0.019171316084368867,
                0.0654828275730144,
                0.0,
                5.036700065838245e-06,
                0.0,
                0.0,
                0.03160627848404087,
                0.037666394953554935,
                0.0345778466133422,
                0.038776856954642794,
                0.0018741941423533158
              ],
              [
                0.0,
                0.0,
                0.08051202602370791,
                0.07601408048754602,
                0.05839199532750034,
                0.03490133070178843,
                0.11547951887564259,
                0.0,
                8.845532258095861e-06,
                0.0,
                0.0,
                0.05539417738196566,
                0.06636968173458149,
                0.06054258436541067,
                0.06832248312008918,
                0.0027089856606888675
              ],
              [
                0.0,
                0.0,
                0.03944056598737068,
                0.03722465114481721,
                0.028817943005210785,
                0.016717257251295158,
                0.0567565459509304,
                0.0,
                4.196595229208028e-06,
                0.0,
                0.0,
                0.027620250160252862,
                0.032510214076062624,
                0.03002607733209947,
                0.033320078973595194,
                0.0016144286265800643
              ],
              [
                0.0,
                0.0,
                0.047616270933854225,
                0.04505005580531308,
                0.03466698034947965,
                0.020533373390100373,
                0.06852819703108438,
                0.0,
                5.7890338227585045e-06,
                0.0,
                0.0,
                0.03361369792415581,
                0.03945555785528139,
                0.036089241424257804,
                0.04024891942215392,
                0.0015356897585633775
              ],
              [
                0.0,
                0.0,
                0.059869191393454015,
                0.05654443796732871,
                0.043055254141955435,
                0.026278257082257523,
                0.08571733113196636,
                0.0,
                6.500123183219418e-06,
                0.0,
                0.0,
                0.04053358055471643,
                0.04906490422187113,
                0.04432386837192051,
                0.05095827374137548,
                0.002013976740136501
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0,
                0.0,
                0.05532603119993524,
                0.05222921294366622,
                0.0398332951103563,
                0.023825739277592576,
                0.07964536296311908,
                0.0,
                4.967640931157065e-06,
                0.0,
                0.0,
                0.03829457732293217,
                0.045239864825068386,
                0.04104334943566467,
                0.04713536239288915,
                0.0023482768364812777
              ],
              [
                0.0,
                0.0,
                0.0330296525162028,
                0.03131675326893732,
                0.02512577834427475,
                0.013373148919073593,
                0.04709096146545104,
                0.0,
                3.2353450182959806e-06,
                0.0,
                0.0,
                0.0229141407750862,
                0.027630800238231522,
                0.02580669188626299,
                0.027869674724209318,
                0.0016318444842455618
              ],
              [
                0.0,
                0.0,
                0.04446820183223476,
                0.043278060783399186,
                0.032881406040721754,
                0.02021487611189709,
                0.06447045525549722,
                0.0,
                5.838429024496291e-06,
                0.0,
                0.0,
                0.030832648518317837,
                0.03683469935219494,
                0.03331482274110276,
                0.03798920038733871,
                0.000731016211137712
              ],
              [
                0.0,
                0.0,
                0.0528434729618434,
                0.050469707060536474,
                0.03894194863570171,
                0.022933438345428867,
                0.0760641675909988,
                0.0,
                6.152761032424509e-06,
                0.0,
                0.0,
                0.03704988687345426,
                0.04390288374109023,
                0.040029346340101274,
                0.04476152708592263,
                0.0016822167375536877
              ],
              [
                0.0,
                0.0,
                0.011458638306869802,
                0.010123691985811423,
                0.008139506241725743,
                0.0042826671091539155,
                0.01624810193982288,
                0.0,
                5.459196483891921e-07,
                0.0,
                0.0,
                0.00795715321824207,
                0.009528338149627672,
                0.008846116297090584,
                0.009742354577160127,
                0.0010188266174027787
              ],
              [
                0.0,
                0.0,
                0.018984938148299844,
                0.017847572690955594,
                0.014829322550380093,
                0.007100197865880244,
                0.026993384425065117,
                0.0,
                1.3065588724627902e-06,
                0.0,
                0.0,
                0.0132860866560477,
                0.015985267868136876,
                0.015309858673612642,
                0.01584506322567648,
                0.0011822736000946102
              ]
            ],
            "cross_correlation": [
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0,
                0.0,
                0.9755935862293326,
                0.9667610567050893,
                0.9473971062753842,
                0.9136304054714551,
                0.9801120874824871,
                0.0,
                0.04138017999665329,
                0.0,
                0.0,
                0.967620067286367,
                0.9577081701867823,
                0.9352278176524011,
                0.9691555294120798,
                0.21730182151607652
              ],
              [
                0.0,
                0.0,
                0.561553879166049,
                0.5120476746927216,
                0.5650619324206926,
                0.4449908162792334,
                0.5191893434656855,
                0.0,
                0.014080359282986845,
                0.0,
                0.0,
                0.5007196757187599,
                0.5881964138676073,
                0.5632777855765423,
                0.5572603390391252,
                0.20700941092265948
              ],
              [
                0.0,
                0.0,
                0.9616772697004373,
                0.9653763063166099,
                0.9593002173498762,
                0.897713171296057,
                0.9607876288595406,
                0.0,
                0.04413398050624726,
                0.0,
                0.0,
                0.938198008331311,
                0.9538061696839505,
                0.9285084070816719,
                0.9595715201085964,
                0.19338245899772372
              ],
              [
                0.0,
                0.0,
                0.9812984363970403,
                0.955325237137501,
                0.9569118478902723,
                0.8785352258275896,
                0.9740043591648172,
                0.0,
                0.045511475828072696,
                0.0,
                0.0,
                0.9600239896908644,
                0.9696996224396998,
                0.9608313803867955,
                0.9673529162688028,
                0.22340862652079374
              ],
              [
                0.0,
                0.0,
                0.9772791231710152,
                0.9718584804576931,
                0.9690328272557731,
                0.9103458615940289,
                0.9776775135044822,
                0.0,
                0.04549419495188537,
                0.0,
                0.0,
                0.9577011853187984,
                0.9725458611843982,
                0.9575630404492133,
                0.9701372202546655,
                0.183801585331098
              ],
              [
                0.0,
                0.0,
                0.9611583641266069,
                0.9555063195779803,
                0.960156655956519,
                0.8754339947179481,
                0.9647184034674489,
                0.0,
                0.043333427498787304,
                0.0,
                0.0,
                0.958710448049139,
                0.9564320684942131,
                0.9534522835908259,
                0.94988163728763,
                0.21991524748639676
              ],
              [
                0.0,
                0.0,
                0.9556627811616165,
                0.9523481478795728,
                0.9512454969992107,
                0.8855562795223877,
                0.9592932584364458,
                0.0,
                0.04922996495118626,
                0.0,
                0.0,
                0.9608898952999639,
                0.9559605468914236,
                0.9437904942345149,
                0.944963809600215,
                0.17228103043093435
              ],
              [
                0.0,
                0.0,
                0.9831598266843194,
                0.9780515370077898,
                0.9666609986680608,
                0.9273076858617383,
                0.9817980545631818,
                0.0,
                0.045228945937174546,
                0.0,
                0.0,
                0.9480772874470292,
                0.9726893846322746,
                0.9484336230574796,
                0.9789197675223671,
                0.18486719987470054
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.0,
                0.0,
                0.975369682406303,
                0.969849469685903,
                0.9600929408168238,
                0.9025945158412162,
                0.9793389455798835,
                0.0,
                0.0371077036429197,
                0.0,
                0.0,
                0.9615791920225701,
                0.9628164961019755,
                0.9428249864039775,
                0.9720715763719765,
                0.23140551757249575
              ],
              [
                0.0,
                0.0,
                0.9110863845778592,
                0.9098784912942296,
                0.9475505405465401,
                0.7926761712918801,
                0.9059952154791767,
                0.0,
                0.0378137980359787,
                0.0,
                0.0,
                0.9002583750552339,
                0.9200925279262667,
                0.9275481037580783,
                0.8992886471315339,
                0.25160484536741545
              ],
              [
                0.0,
                0.0,
                0.9471936464263763,
                0.970975153925483,
                0.9575619841716748,
                0.9252665514588831,
                0.9578174387767912,
                0.0,
                0.05269378084523972,
                0.0,
                0.0,
                0.9354230814168958,
                0.947171946450172,
                0.9246455170156447,
                0.9465880545702064,
                0.08703639549226545
              ],
              [
                0.0,
                0.0,
                0.9544670220149158,
                0.960177390904175,
                0.9616445232206006,
                0.8901133563904913,
                0.9582580734216567,
                0.0,
                0.04708838230341724,
                0.0,
                0.0,
                0.9531571346984132,
                0.9572935037584113,
                0.9420991825910792,
                0.9457712952396682,
                0.1698385235478667
              ],
              [
                0.0,
                0.0,
                0.8688389278856137,
                0.8085302993435152,
                0.8437846650789997,
                0.6977938677239498,
                0.8592938230624827,
                0.0,
                0.01753917386053313,
                0.0,
                0.0,
                0.8593538405917015,
                0.8721795715897397,
                0.8739920012950436,
                0.864135507783768,
                0.43180853615299114
              ],
              [
                0.0,
                0.0,
                0.8483936358868712,
                0.8400758331225175,
                0.9060180184962937,
                0.6818129372720516,
                0.8413531984242052,
                0.0,
                0.024739524419495864,
                0.0,
                0.0,
                0.8456552275062406,
                0.8623640087944117,
                0.891472500019557,
                0.8283118052601861,
                0.2953186594177654
              ]
            ],
            "mean_abs_correlation": 0.45872295743499636,
            "max_abs_correlation": 0.9831598266843194
          }
        }
      },
      "independent_probe": {
        "branch2_from_branch1": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.9892695022537187,
          "MSE": 0.000659237353519185,
          "cosine": {
            "count": 46536,
            "mean": 0.8544115580958983,
            "quantiles": [
              0.0,
              0.9990571425914305,
              0.9994748751666571,
              0.9996723532604697,
              0.9998242517727698,
              0.9999740159002575
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "GSIR_channels": {
        "train": {
          "even_odd_cosine": {
            "count": 7939353,
            "mean": 0.8283662796020508,
            "quantiles": [
              0.0,
              0.7465164065361023,
              0.8491995930671692,
              0.9277797341346741,
              0.9740303635597228,
              0.9996612071990967
            ]
          },
          "odd_over_even_norm": {
            "count": 7939353,
            "mean": 0.20231401920318604,
            "quantiles": [
              0.0,
              0.10574857890605927,
              0.1731194257736206,
              0.26970598101615906,
              0.4599769413471222,
              0.9027113914489746
            ]
          }
        },
        "validation": {
          "even_odd_cosine": {
            "count": 1444916,
            "mean": 0.832525372505188,
            "quantiles": [
              0.0,
              0.7477226704359055,
              0.8520686328411102,
              0.9319534301757812,
              0.9750332832336426,
              0.9995420575141907
            ]
          },
          "odd_over_even_norm": {
            "count": 1444916,
            "mean": 0.2366904318332672,
            "quantiles": [
              0.0,
              0.1299148164689541,
              0.20893341302871704,
              0.31457968801259995,
              0.5162055790424347,
              0.8768782615661621
            ]
          }
        }
      },
      "collision_distances": {
        "train": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.9261948168314759,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.2313623739134358,
            "exact_collision_fraction": 0.00390625,
            "near_collision_fraction": 0.00390625,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.26856811876210496,
            "exact_collision_fraction": 0.00390625,
            "near_collision_fraction": 0.00390625,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.9515118905839083,
            "ordered_vs_gsir": 0.786758333834022,
            "symmetric_vs_gsir": 0.7862757024957356
          }
        },
        "validation": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.850180876575794,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 1.1178378488438234,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.22177192546063262,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.9442182708985993,
            "ordered_vs_gsir": 0.7894694430502887,
            "symmetric_vs_gsir": 0.7868088815767853
          }
        }
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 2,
      "test_opened": false,
      "independent_branch_diversity": {
        "train": {
          "token_cosine": {
            "count": 7969809,
            "mean": 0.714561939239502,
            "quantiles": [
              0.0805598720908165,
              0.6483490467071533,
              0.7195533514022827,
              0.7771902680397034,
              0.8224695920944214,
              0.8876675367355347
            ]
          },
          "pooled_cosine": {
            "count": 73728,
            "mean": 0.5831594467163086,
            "quantiles": [
              0.0,
              0.6567879915237427,
              0.7118539810180664,
              0.7358319163322449,
              0.7620423883199692,
              0.8399917483329773
            ]
          }
        },
        "validation": {
          "token_cosine": {
            "count": 1444916,
            "mean": 0.7037693858146667,
            "quantiles": [
              0.0805598720908165,
              0.6392388790845871,
              0.6942711472511292,
              0.7687114179134369,
              0.8200703859329224,
              0.8821935057640076
            ]
          },
          "pooled_cosine": {
            "count": 46536,
            "mean": 0.6063013076782227,
            "quantiles": [
              0.0,
              0.6596105247735977,
              0.7048241496086121,
              0.7328373044729233,
              0.7643696516752243,
              0.8294371366500854
            ]
          },
          "cross_statistics": {
            "cross_covariance": [
              [
                0.11678382697927656,
                0.0,
                0.03885940634081386,
                0.0962715443870668,
                0.06846484013363585,
                -0.03298480285981147,
                0.18405569790456056,
                -0.14362308205143762,
                0.0,
                -0.16479482379724553,
                0.0,
                0.16919229966376015,
                0.10185347586671835,
                0.0,
                0.2884470636968116,
                0.10927301235022183
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.09005046671171653,
                0.0,
                0.03694560079146163,
                0.08071525287276768,
                0.0542856354710677,
                -0.024709885654133623,
                0.1505883652339433,
                -0.10881219089208082,
                0.0,
                -0.12580030815095866,
                0.0,
                0.14974143912656676,
                0.09212556835836733,
                0.0,
                0.2553643930663605,
                0.09200676964574553
              ],
              [
                0.06850469573554326,
                0.0,
                0.019858695924959455,
                0.05212146757576751,
                0.03835473326214317,
                -0.017642655095012498,
                0.10239648389386183,
                -0.08110029752836491,
                0.0,
                -0.0902452130588059,
                0.0,
                0.08582472871969145,
                0.04889362550706867,
                0.0,
                0.1480521902013099,
                0.05681838127507267
              ],
              [
                0.04725183421731259,
                0.0,
                0.012875462969750498,
                0.03853258770303152,
                0.027955379212884744,
                -0.012538920252130336,
                0.07350122526718747,
                -0.05473433807724737,
                0.0,
                -0.06274512317905773,
                0.0,
                0.06458946259757292,
                0.03999119308468715,
                0.0,
                0.1087397087294247,
                0.043111795398568575
              ],
              [
                -0.012007823015694913,
                0.0,
                -0.00424643960695038,
                -0.010923674628772374,
                -0.005914278473915627,
                0.006798238744833593,
                -0.021574665471826456,
                0.031294181828443554,
                0.0,
                0.03375485263587534,
                0.0,
                -0.0165073739929699,
                -0.009497101085503029,
                0.0,
                -0.03282275154564348,
                -0.011312680220794336
              ],
              [
                0.016972195849357392,
                0.0,
                0.007968212622106268,
                0.015293521922285936,
                0.013138839844908245,
                -0.0033326918919933776,
                0.028335530062874183,
                -0.013726105622127623,
                0.0,
                -0.017839367243029557,
                0.0,
                0.03550953643285915,
                0.023809269678300153,
                0.0,
                0.05913515973430005,
                0.02191632512368228
              ],
              [
                0.04755121923174146,
                0.0,
                0.01823999626466809,
                0.042092396776102305,
                0.03203184367837305,
                -0.012666569212615273,
                0.07811552744607962,
                -0.058338284534084746,
                0.0,
                -0.06644396486394334,
                0.0,
                0.08055191800350317,
                0.05440630993790119,
                0.0,
                0.1437873464132322,
                0.052182535761469265
              ],
              [
                -0.08996341821329489,
                0.0,
                -0.02117913914404131,
                -0.06708583388170114,
                -0.04610195694735409,
                0.03616920062068103,
                -0.1378290925673965,
                0.16478774561001922,
                0.0,
                0.1781388440775689,
                0.0,
                -0.09708375577479715,
                -0.05514610695145011,
                0.0,
                -0.18206993016393458,
                -0.07338808948800957
              ],
              [
                0.09490000529407815,
                0.0,
                0.036837863500914,
                0.07997736641970266,
                0.060647805563357485,
                -0.022755976602613835,
                0.14833895334245786,
                -0.10441030506378778,
                0.0,
                -0.12113563641396621,
                0.0,
                0.1542107346044942,
                0.09863405195884288,
                0.0,
                0.26765086671181776,
                0.09545107406718915
              ],
              [
                0.043702383843299275,
                0.0,
                0.015863449216020384,
                0.03804257162978022,
                0.025957839471658837,
                -0.012057741806775199,
                0.07228745593184231,
                -0.05187562656176564,
                0.0,
                -0.0599690217062475,
                0.0,
                0.06754700354444713,
                0.04044310161764244,
                0.0,
                0.11417499168364745,
                0.04278213162642125
              ],
              [
                0.05144940621162898,
                0.0,
                0.02045640564381999,
                0.0427416579315653,
                0.0297402331702651,
                -0.012615353348910396,
                0.08031872357277514,
                -0.0610929637734602,
                0.0,
                -0.06835159876926684,
                0.0,
                0.07739930839132733,
                0.0467111123241545,
                0.0,
                0.1344401986402461,
                0.04772736394918492
              ],
              [
                0.13026829986636515,
                0.0,
                0.05124355825397696,
                0.11500502427360496,
                0.08379850170108188,
                -0.03178250810981375,
                0.21250054898777643,
                -0.13841808355294258,
                0.0,
                -0.16440563838817676,
                0.0,
                0.2191444083524818,
                0.13848013800475517,
                0.0,
                0.37213397273408577,
                0.1347801583654906
              ],
              [
                0.17316586477674817,
                0.0,
                0.058342485263640734,
                0.145148349425866,
                0.1053126456348428,
                -0.05097449158775075,
                0.27734593024936216,
                -0.2223232219285355,
                0.0,
                -0.255021946882426,
                0.0,
                0.2601934736880679,
                0.1620959689188669,
                0.0,
                0.4501253881393204,
                0.16992272804170372
              ],
              [
                0.05773336345879982,
                0.0,
                0.02892040081174656,
                0.05188666750985384,
                0.04009299367224595,
                -0.009109446559564175,
                0.09419709257912207,
                -0.050752917076433125,
                0.0,
                -0.05889158032447728,
                0.0,
                0.10816823443868688,
                0.07126938765120987,
                0.0,
                0.18831468747775387,
                0.06452706977706027
              ],
              [
                0.10211029615830525,
                0.0,
                0.028371479477035718,
                0.0796491118807725,
                0.060951449062477785,
                -0.03144674380007298,
                0.15415495931689216,
                -0.1336304413219976,
                0.0,
                -0.1539240094377276,
                0.0,
                0.13803725360224697,
                0.08605406169241747,
                0.0,
                0.24188503024419225,
                0.09297368909159948
              ]
            ],
            "cross_correlation": [
              [
                0.9253396220101018,
                0.0,
                0.7521189091620551,
                0.9467823337782071,
                0.9225417313112101,
                -0.6414908110238834,
                0.9509147742198925,
                -0.7410653433533013,
                0.0,
                -0.7682814266357975,
                0.0,
                0.9498701431639777,
                0.8974339189480263,
                0.0,
                0.9515155236962053,
                0.9615105127088189
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                0.8315780889037657,
                0.0,
                0.8333965401328336,
                0.9251378138934567,
                0.8525148687353927,
                -0.5600746248102516,
                0.9067391363435118,
                -0.6543474737872204,
                0.0,
                -0.6835292228548896,
                0.0,
                0.9797702768143821,
                0.9460311129480439,
                0.0,
                0.9817676341605036,
                0.9435382666045147
              ],
              [
                0.9262530228085314,
                0.0,
                0.6558913641755377,
                0.8747011214984867,
                0.881918047172974,
                -0.585505975620556,
                0.9027514886316443,
                -0.7140778300209447,
                0.0,
                -0.7179460050063324,
                0.0,
                0.822217893233281,
                0.7351394146281574,
                0.0,
                0.833403716994268,
                0.8531410106350986
              ],
              [
                0.8970474870574426,
                0.0,
                0.5970786012551956,
                0.9079432183852328,
                0.9025309767127634,
                -0.5842718920040374,
                0.9098403932725582,
                -0.6766598971726888,
                0.0,
                -0.7008660942381989,
                0.0,
                0.8688076199457158,
                0.8442465470990305,
                0.0,
                0.8594413160645037,
                0.9088988158672968
              ],
              [
                -0.4640113624260045,
                0.0,
                -0.400830886662693,
                -0.5239222521363719,
                -0.3886566233748697,
                0.6447908127927222,
                -0.5436035451453968,
                0.7874840107713854,
                0.0,
                0.767465506993258,
                0.0,
                -0.45196782170151156,
                -0.4080971554443029,
                0.0,
                -0.5280446205719886,
                -0.4854589519434138
              ],
              [
                0.5277278620849781,
                0.0,
                0.6052081861608486,
                0.5902190876928631,
                0.6947506706975353,
                -0.2543461952799608,
                0.5744830285231453,
                -0.27792853067797696,
                0.0,
                -0.32636963621135145,
                0.0,
                0.7823159410830386,
                0.8232395625775633,
                0.0,
                0.7655068188692632,
                0.7567673551395052
              ],
              [
                0.7335808028091898,
                0.0,
                0.6873579120220166,
                0.8059789652384411,
                0.8403654786054667,
                -0.47962674535982625,
                0.7857737980361915,
                -0.5860757619134838,
                0.0,
                -0.6031150317693605,
                0.0,
                0.8804959736949776,
                0.933348302261754,
                0.0,
                0.9235029131614445,
                0.8939930570212871
              ],
              [
                -0.8111403209443667,
                0.0,
                -0.466455518851755,
                -0.7507487462408824,
                -0.7068859817932341,
                0.8004367937338795,
                -0.810298082992094,
                0.9675396242674628,
                0.0,
                0.9450330213302193,
                0.0,
                -0.6202143334915119,
                -0.5529082504331918,
                0.0,
                -0.6834387005079255,
                -0.7348154677048084
              ],
              [
                0.8305403820638368,
                0.0,
                0.7875186385735746,
                0.8687510990307348,
                0.9026296067194283,
                -0.48881900930046224,
                0.8464934455705057,
                -0.59504757141865,
                0.0,
                -0.6237703883300958,
                0.0,
                0.9562563024017767,
                0.9599078893362196,
                0.0,
                0.9752017473511994,
                0.9276795907873774
              ],
              [
                0.8400900376895917,
                0.0,
                0.7448867005379843,
                0.907662359344708,
                0.848573013893904,
                -0.5689115865352671,
                0.9060611739623874,
                -0.6493784442296238,
                0.0,
                -0.6782752710826222,
                0.0,
                0.9200088038868985,
                0.8645165901937756,
                0.0,
                0.913740755461758,
                0.9132838812607711
              ],
              [
                0.8810053329899984,
                0.0,
                0.8556563698525389,
                0.9084128856686594,
                0.8660490830388164,
                -0.5302194820505403,
                0.8967860443053124,
                -0.681244753344649,
                0.0,
                -0.688660478335994,
                0.0,
                0.9390753446550354,
                0.889460260777397,
                0.0,
                0.9584260647843159,
                0.9075870376542081
              ],
              [
                0.8208818129901678,
                0.0,
                0.788774855090781,
                0.8994819521739,
                0.8980036641616838,
                -0.4915731419439629,
                0.873123781996108,
                -0.5680002492183609,
                0.0,
                -0.6095606289581951,
                0.0,
                0.9784473698436412,
                0.9703704125820561,
                0.0,
                0.9762757636082943,
                0.9431711689183184
              ],
              [
                0.8969283200815842,
                0.0,
                0.7381629891234645,
                0.9331281767557889,
                0.9276324670227616,
                -0.6480469111873985,
                0.9366797275202907,
                -0.7498839945366821,
                0.0,
                -0.7771973654982529,
                0.0,
                0.9548981188511301,
                0.9336322294184732,
                0.0,
                0.9706446378880689,
                0.9773938194761044
              ],
              [
                0.6719407286999677,
                0.0,
                0.8222053612291437,
                0.7495379664289845,
                0.7935468251341792,
                -0.2602280995705208,
                0.7148509151071036,
                -0.38466167726487666,
                0.0,
                -0.40328830407389143,
                0.0,
                0.8920085872708278,
                0.9223915241410184,
                0.0,
                0.9124721128119703,
                0.8340051186663578
              ],
              [
                0.9313539416173588,
                0.0,
                0.6321193643572649,
                0.9016955158422788,
                0.9454296595465138,
                -0.7040102703075966,
                0.9168042011249314,
                -0.7937147104896093,
                0.0,
                -0.8260567809064947,
                0.0,
                0.8920859898581738,
                0.8728201511632514,
                0.0,
                0.9185134343355408,
                0.9417333498303544
              ]
            ],
            "mean_abs_correlation": 0.5447818415769209,
            "max_abs_correlation": 0.9817676341605036
          }
        }
      },
      "independent_probe": {
        "branch2_from_branch1": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.9878378705666987,
          "MSE": 0.0016808590246990224,
          "cosine": {
            "count": 46536,
            "mean": 0.8540123176915247,
            "quantiles": [
              0.0,
              0.9982752615947569,
              0.9990345212807109,
              0.9993957803559024,
              0.9996740177624136,
              0.9999150343533535
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "GSIR_channels": {
        "train": {
          "even_odd_cosine": {
            "count": 7969809,
            "mean": 0.7498756647109985,
            "quantiles": [
              0.0,
              0.6639024615287781,
              0.7630632519721985,
              0.8499701023101807,
              0.9422708868980407,
              0.9999954104423523
            ]
          },
          "odd_over_even_norm": {
            "count": 7969809,
            "mean": 0.29316985607147217,
            "quantiles": [
              0.0,
              0.13974840939044952,
              0.2586826682090759,
              0.4363666772842407,
              0.612379789352417,
              0.7797683477401733
            ]
          }
        },
        "validation": {
          "even_odd_cosine": {
            "count": 1444916,
            "mean": 0.7681407332420349,
            "quantiles": [
              0.0,
              0.6827442049980164,
              0.7844475209712982,
              0.8670922368764877,
              0.9519244432449341,
              0.999981164932251
            ]
          },
          "odd_over_even_norm": {
            "count": 1444916,
            "mean": 0.32791775465011597,
            "quantiles": [
              0.0,
              0.16774789988994598,
              0.30392663180828094,
              0.4905651733279228,
              0.6302873939275742,
              0.7650071978569031
            ]
          }
        }
      },
      "collision_distances": {
        "train": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 2.2931891308187353,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 3.5852904781176607,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.7176764119597834,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.7910472112143375,
            "ordered_vs_gsir": 0.760035564507527,
            "symmetric_vs_gsir": 0.8546010909979942
          }
        },
        "validation": {
          "ordered": {
            "sample_tokens": 512,
            "median_nonzero_distance": 2.221414050415615,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "symmetric": {
            "sample_tokens": 512,
            "median_nonzero_distance": 3.4996978638905833,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "gsir": {
            "sample_tokens": 512,
            "median_nonzero_distance": 0.6985412810354723,
            "exact_collision_fraction": 0.0,
            "near_collision_fraction": 0.0,
            "near_threshold_relative_to_median": 0.001
          },
          "distance_rank_correlations": {
            "ordered_vs_symmetric": 0.7800202742339745,
            "ordered_vs_gsir": 0.7394089028790052,
            "symmetric_vs_gsir": 0.8552184150174226
          }
        }
      }
    }
  ]
}

## EVEN matched control

{
  "state": "NOT_RUN",
  "reason": "EVEN did not emerge as a both-dataset RAW/capacity-passing alternative to FULL; no extra experiment justified."
}

Synthetic collision separation is expressivity evidence only. Real-data distance diagnostics are label-free sampled statistics, not proof of predictive information loss. Parameter matching differences are all below0.5%. No novelty or causal claim.
TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
HISTORICAL_RESULTS_MODIFIED: NO
