# V18.1S final report

FINAL_STATUS: CHRI_PHENOMENON_CONFIRMED_METHOD_NOT_IMPROVED
REASON: No preregistered residualized variant improves canonical RAW and survives all controls.
SELECTED_VARIANT: NONE

## Determinism and nuisance predictability

{
  "state": "PASS",
  "pairs": [
    {
      "variant": "V1",
      "checkpoint_hashes": [
        "440fdec191a51fae06e9ed6e7b155ca12b5069e479f1c9269e94a9f4bf616caa",
        "440fdec191a51fae06e9ed6e7b155ca12b5069e479f1c9269e94a9f4bf616caa"
      ],
      "score_hashes": [
        "d6f9afb3895091aa6c684069cc701b013eca260c0e1062b9c9af8ec7576b9014",
        "d6f9afb3895091aa6c684069cc701b013eca260c0e1062b9c9af8ec7576b9014"
      ],
      "pass": true
    },
    {
      "variant": "V2",
      "checkpoint_hashes": [
        "8bff53734d7788b89fa2e95e8b8d7dd95a76dd50366e444fd1239e5cf73ee12b",
        "8bff53734d7788b89fa2e95e8b8d7dd95a76dd50366e444fd1239e5cf73ee12b"
      ],
      "score_hashes": [
        "d81dabb9d3818cc892516691fdf4d4c8d9c7905854927855694b5f982e99be07",
        "d81dabb9d3818cc892516691fdf4d4c8d9c7905854927855694b5f982e99be07"
      ],
      "pass": true
    },
    {
      "variant": "V3",
      "checkpoint_hashes": [
        "458199cb9ba5230259393f5a9fa7e48d9e388acd06c7da7e7da4197a9b042070",
        "458199cb9ba5230259393f5a9fa7e48d9e388acd06c7da7e7da4197a9b042070"
      ],
      "score_hashes": [
        "ae0c67be520f134b02fd6bc80c048bc2947e627cb00b6cebb1caed038510f11a",
        "ae0c67be520f134b02fd6bc80c048bc2947e627cb00b6cebb1caed038510f11a"
      ],
      "pass": true
    }
  ],
  "epochs": 5,
  "test_accessed": false
}

Nuisance MSE, R2, cosine and residual variance: 02_NUISANCE_DIAGNOSTICS.json. Negative R2 means the fitted nuisance is worse than the validation mean predictor; residualization is not assumed successful.

## Residualization, zero-init and gating

V1 tests residualized concat; V2 tests a zero-init additive correction; V3 tests the same correction with a conservative learned gate. All canonical encoders and supervised training rules are retained; nuisance fits detached Z/r without labels. See paired CE/MRR, every seed and all five requested metrics below.

# Paired variant comparison

Positive DeltaCE = CE(comparator)-CE(method); positive DeltaMRR = MRR(method)-MRR(comparator).

| Dataset | Contrast | Mean DeltaCE | Median DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|---:|
| cora | V1_vs_V0 | 0.002102010567 | 0.002108518839 | 3/3 | 0.0005765710138 |
| cora | V1_vs_VRAW | -0.0002153211103 | 0.0005082165575 | 2/3 | 0.000435269209 |
| cora | V2_vs_V0 | -0.003387112244 | -0.001905102121 | 1/3 | 3.658201768e-05 |
| cora | V2_vs_VRAW | -0.005704443921 | -0.004189403402 | 1/3 | -0.0001047197871 |
| cora | V3_vs_V0 | -0.003946652049 | -0.0006770510034 | 1/3 | -0.001596889239 |
| cora | V3_vs_VRAW | -0.006263983726 | -0.002961352284 | 0/3 | -0.001738191044 |
| cora | V3_vs_V3_NULL | -0.004586877982 | -0.002200939017 | 0/3 | -0.001686962523 |
| cora | V3_vs_V3_SHUFFLE | -0.0006320099563 | 8.639228012e-05 | 2/3 | -0.001390121044 |
| pubmed | V1_vs_V0 | -0.009581764246 | -0.01211430596 | 0/3 | 0.001340016615 |
| pubmed | V1_vs_VRAW | -0.01465676924 | -0.01270591748 | 0/3 | -0.001641728875 |
| pubmed | V2_vs_V0 | -0.001080161559 | -0.004762850509 | 1/3 | 0.00356530044 |
| pubmed | V2_vs_VRAW | -0.006155166549 | -0.005354462029 | 1/3 | 0.0005835549495 |
| pubmed | V3_vs_V0 | -0.01256907289 | -0.01275597962 | 0/3 | 0.002555563002 |
| pubmed | V3_vs_VRAW | -0.01764407788 | -0.01355455317 | 0/3 | -0.0004261824885 |
| pubmed | V3_vs_V3_NULL | -0.01113324046 | -0.01097716767 | 0/3 | 0.002713137912 |
| pubmed | V3_vs_V3_SHUFFLE | -0.004628592578 | -0.003122748236 | 0/3 | 0.004196950011 |


## Selection, relation specificity and Phase B

{
  "state": "NONE",
  "variant": null,
  "working_name": null,
  "passing_variants": [],
  "selection_keys": {},
  "architecture_frozen": false,
  "selection_order": [
    "min dataset CE vs RAW",
    "total CE wins vs RAW",
    "mean CE vs RAW",
    "mean MRR vs RAW",
    "fewer params",
    "registry order"
  ],
  "test_opened": false
}

{
  "state": "NOT_RUN",
  "reason": "No variant passed strict Phase-A RAW, Z, NULL, SHUFFLE and MRR gates."
}

# Cora Phase-A ranking specificity

{
  "V3": {
    "RAW_vs_SHUFFLE_mean_DeltaMRR": -0.0007161728113417309,
    "new_vs_own_SHUFFLE_mean_DeltaMRR": -0.0013901210438249656,
    "classification": "RANKING_TENSION_PERSISTS"
  }
}

Descriptive; CE promotion gate is unchanged.


## Correction analysis

# Correction and residual diagnostics

Associations only. RAW/V1 correction is a same-model zero-relation-slot counterfactual; V2/V3 is an explicit additive correction. Nuisance is fitted only on train representations.

| Dataset | Variant | Seed | R norm | Residual norm | Correction RMS | Harmful | Beneficial | Gate mean | Nuisance R2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cora | VRAW | 0 | 2.015580892562866 | None | 0.09133952111005783 | 0.042368278109722976 | 0.8895527792866196 | 1.0 | None |
| cora | VRAW | 1 | 1.597458004951477 | None | 0.1001114696264267 | 0.028607640774941157 | 0.9033134166214014 | 1.0 | None |
| cora | VRAW | 2 | 9.234219551086426 | None | 0.2908042073249817 | 0.056128915444504796 | 0.8757921419518377 | 1.0 | None |
| cora | V1 | 0 | 2.147683620452881 | 1.190226674079895 | 0.04414896294474602 | 0.16204961071881224 | 0.8379503892811878 | 1.0 | -2.4872375042574775 |
| cora | V1 | 1 | 1.6989479064941406 | 1.11038076877594 | 0.02942962758243084 | 0.40865471663950753 | 0.5911642223429295 | 1.0 | -3.5685633999252815 |
| cora | V1 | 2 | 8.712676048278809 | 5.8043904304504395 | 0.24593323469161987 | 0.12094875973202969 | 0.8790512402679703 | 1.0 | -4.93600758046612 |
| cora | V2 | 0 | 2.2529053688049316 | 1.1045764684677124 | 0.07433498650789261 | 0.10809342748506247 | 0.8919065725149375 | 1.0 | -2.088771447609355 |
| cora | V2 | 1 | 1.7566603422164917 | 0.9812875986099243 | 0.07885127514600754 | 0.047619047619047616 | 0.9523809523809523 | 1.0 | -2.4656002663334786 |
| cora | V2 | 2 | 7.444913387298584 | 4.296689510345459 | 0.29484719038009644 | 0.10465326815136701 | 0.895346731848633 | 1.0 | -5.349181496289373 |
| cora | V3 | 0 | 2.7448394298553467 | 1.3986796140670776 | 0.09261047095060349 | 0.10483432916892993 | 0.8946224877783813 | 0.600890576839447 | -1.9828400204097427 |
| cora | V3 | 1 | 1.6070095300674438 | 0.9609510898590088 | 0.07233842462301254 | 0.047619047619047616 | 0.9523809523809523 | 0.6464346647262573 | -2.995360752276576 |
| cora | V3 | 2 | 7.6663899421691895 | 4.561349868774414 | 0.38124141097068787 | 0.09487597320296941 | 0.9051240267970306 | 0.7247139811515808 | -5.111527043891735 |
| pubmed | VRAW | 0 | 5.209702491760254 | None | 1.1620527505874634 | 0.037132542547705004 | 0.8177539969056214 | 1.0 | None |
| pubmed | VRAW | 1 | 4.26206111907959 | None | 0.7587164640426636 | 0.043084923500085956 | 0.8118016159532405 | 1.0 | None |
| pubmed | VRAW | 2 | 6.875548839569092 | None | 1.0277539491653442 | 0.03706807632800413 | 0.8178184631253224 | 1.0 | None |
| pubmed | V1 | 0 | 8.565497398376465 | 1.2842845916748047 | 0.3630017042160034 | 0.5235516589307203 | 0.4764483410692797 | 1.0 | 0.8388651976088666 |
| pubmed | V1 | 1 | 7.490144729614258 | 1.2652724981307983 | 0.2661113739013672 | 0.5320826886711363 | 0.4678743338490631 | 1.0 | 0.822334349584599 |
| pubmed | V1 | 2 | 15.321911811828613 | 2.3918404579162598 | 0.33363842964172363 | 0.38428313563692623 | 0.6157168643630737 | 1.0 | 0.8092135517300614 |
| pubmed | V2 | 0 | 6.225996494293213 | 1.059544563293457 | 0.5534350872039795 | 0.4620293965961836 | 0.5379706034038164 | 1.0 | 0.8079922824513655 |
| pubmed | V2 | 1 | 8.227807998657227 | 1.3325514793395996 | 0.43288135528564453 | 0.491103661681279 | 0.5088748495788207 | 1.0 | 0.8109366840305106 |
| pubmed | V2 | 2 | 13.304540634155273 | 2.297238826751709 | 0.44546839594841003 | 0.4368445934330411 | 0.563155406566959 | 1.0 | 0.7788407769156656 |
| pubmed | V3 | 0 | 9.658162117004395 | 1.3855961561203003 | 0.30975526571273804 | 0.46768093518996046 | 0.5322331098504384 | 0.35559025406837463 | 0.8460116238617226 |
| pubmed | V3 | 1 | 14.443899154663086 | 2.206373691558838 | 0.3005253076553345 | 0.47595410005157296 | 0.5237665463297232 | 0.3070470094680786 | 0.8089440202397913 |
| pubmed | V3 | 2 | 29.335275650024414 | 4.11154317855835 | 0.24748027324676514 | 0.37931923671995876 | 0.6206592745401409 | 0.28609418869018555 | 0.8307374931320778 |


## Method contribution

CHRI_PHENOMENON_CONFIRMED_METHOD_NOT_IMPROVED. No preregistered residualized variant improves canonical RAW and survives all controls.

TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
CITESEER_RUN: NO
CRIB_RUN: NO
INNOVATION_3_STARTED: NO

## Full Phase A evidence

{
  "state": "COMPLETE",
  "phase": "A",
  "seeds": [
    0,
    1,
    2
  ],
  "datasets": {
    "cora": {
      "seed_results": [
        {
          "seed": 0,
          "arms": {
            "V0": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 0,
              "arm": "A1",
              "epochs": 5,
              "validation": {
                "ce": 0.3997591951791965,
                "balanced_ce": 0.3815137434590622,
                "auc": 0.9089368069510908,
                "mrr": 0.7053188745304014,
                "hits10": 0.9315589353612167,
                "hits20": 1.0,
                "mean_positive_rank": 2.893536121673004,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.6035337893912974,
                "balanced_ce": 0.4679154753180369,
                "auc": 0.8602271248680767,
                "mrr": 0.6598461161213518,
                "hits10": 0.8897338403041825,
                "hits20": 0.9809885931558935,
                "mean_positive_rank": 3.802281368821293,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.9707279161170677,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5877781357062519,
                    "balanced_ce": 0.46278025940624984,
                    "auc": 0.8615926209718227,
                    "mrr": 0.660530747516174,
                    "hits10": 0.8897338403041825,
                    "hits20": 0.9809885931558935,
                    "mean_positive_rank": 3.7566539923954374,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9403302691600941,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.523610196115755,
                    "balanced_ce": 0.4424950900020743,
                    "auc": 0.8680528849629169,
                    "mrr": 0.665063713928474,
                    "hits10": 0.9011406844106464,
                    "hits20": 0.9885931558935361,
                    "mean_positive_rank": 3.623574144486692,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9018381613272206,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.39587490481364185,
                    "balanced_ce": 0.41398166889980137,
                    "auc": 0.8821567465193945,
                    "mrr": 0.6735669615712347,
                    "hits10": 0.908745247148289,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.3536121673003803,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.8806068786868342,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35414805868882365,
                    "balanced_ce": 0.3973295039815149,
                    "auc": 0.8973738235336639,
                    "mrr": 0.6893071221733124,
                    "hits10": 0.9163498098859315,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.0836501901140685,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.8265693563002126,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3997591951791965,
                    "balanced_ce": 0.3815137434590622,
                    "auc": 0.9089368069510908,
                    "mrr": 0.7053188745304014,
                    "hits10": 0.9315589353612167,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.893536121673004,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_0/V0/rep_1/runs/A/cora/seed_0/A1/final.pt",
              "checkpoint_sha256": "13c244f85515a2a26b906d654c3a31722008c1908fe1345fe95702f70e02b9df",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b27896fb8c66733466c537ae43adbf7f89da6a9177389016cf1abe09485e3462",
                  "permutation_hash": "828f04b0ba685be77747949928ff1b29b183e0059164ad2c945252417f5d3191",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "84a78b1f91cb72cdf0bf22ef047802ec4d51f64a92e460c86332e163f844db77",
                  "permutation_hash": "9c46dcd3db8c6b84c73bd11c5b7d2aa73f8b9763aa0f2cf909404684be7ea1e4",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3a8b0c2ac502a38cbf2f5b20595003813fc731829fc2bd7380e611a62c1a772d",
                  "permutation_hash": "34c06aff8b1facf0388214ca9af773d0a7ba1e405e993cdadd421e7b5464357b",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "78cd11bb3c17be96f5074e7251ea93fa6b9077c7589b402b4c1e648ae82618e1",
                  "permutation_hash": "f3dcffe20fce74b1f0f2f0134005a802c6f8c06aec7d1d58506732b5e225f301",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "02d52b5371477ad7a69df5bdc2c9a1477168062e0a029de9128b1787808a4390",
                  "permutation_hash": "6e842295a5c05c2dbce5e33c6dfe7085904e76d50ec552a8018bd85a103b4b49",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 26385,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 73.12548828125,
              "wall_seconds": 4.62597787193954,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V0",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "c2cac54fdadcc3a4dabb14aa01e6d22e6a5d57dc05390679731c8e90eab0c776",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "VRAW": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 0,
              "arm": "A2",
              "epochs": 5,
              "validation": {
                "ce": 0.3981588928973903,
                "balanced_ce": 0.37919069845541215,
                "auc": 0.9105690410443984,
                "mrr": 0.7126662377713009,
                "hits10": 0.9315589353612167,
                "hits20": 1.0,
                "mean_positive_rank": 2.844106463878327,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.6035337893912974,
                "balanced_ce": 0.4679154753180369,
                "auc": 0.8602271248680767,
                "mrr": 0.6598461161213518,
                "hits10": 0.8897338403041825,
                "hits20": 0.9809885931558935,
                "mean_positive_rank": 3.802281368821293,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.9707370378352977,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5879854018290193,
                    "balanced_ce": 0.462798447385659,
                    "auc": 0.8615492489409996,
                    "mrr": 0.6603617572331153,
                    "hits10": 0.8897338403041825,
                    "hits20": 0.9809885931558935,
                    "mean_positive_rank": 3.76425855513308,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9403741668771813,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5249965660260794,
                    "balanced_ce": 0.44256025244837593,
                    "auc": 0.8680434876895718,
                    "mrr": 0.66503544533333,
                    "hits10": 0.9011406844106464,
                    "hits20": 0.9885931558935361,
                    "mean_positive_rank": 3.6311787072243344,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9015302856763204,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3943881233882424,
                    "balanced_ce": 0.4121075976021077,
                    "auc": 0.8836624788561349,
                    "mrr": 0.6763226182332058,
                    "hits10": 0.9125475285171103,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.3041825095057034,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.8792964771941856,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.34995533615044916,
                    "balanced_ce": 0.3942735343203113,
                    "auc": 0.8997809712443435,
                    "mrr": 0.6898708719626271,
                    "hits10": 0.9239543726235742,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.03041825095057,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.8249476838994908,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3981588928973903,
                    "balanced_ce": 0.37919069845541215,
                    "auc": 0.9105690410443984,
                    "mrr": 0.7126662377713009,
                    "hits10": 0.9315589353612167,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.844106463878327,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_0/VRAW/rep_1/runs/A/cora/seed_0/A2/final.pt",
              "checkpoint_sha256": "c92c595e3af0d1f16a04094faa05357947447c3aefe55d8c620948e985e676b7",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b27896fb8c66733466c537ae43adbf7f89da6a9177389016cf1abe09485e3462",
                  "permutation_hash": "828f04b0ba685be77747949928ff1b29b183e0059164ad2c945252417f5d3191",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "84a78b1f91cb72cdf0bf22ef047802ec4d51f64a92e460c86332e163f844db77",
                  "permutation_hash": "9c46dcd3db8c6b84c73bd11c5b7d2aa73f8b9763aa0f2cf909404684be7ea1e4",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3a8b0c2ac502a38cbf2f5b20595003813fc731829fc2bd7380e611a62c1a772d",
                  "permutation_hash": "34c06aff8b1facf0388214ca9af773d0a7ba1e405e993cdadd421e7b5464357b",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "78cd11bb3c17be96f5074e7251ea93fa6b9077c7589b402b4c1e648ae82618e1",
                  "permutation_hash": "f3dcffe20fce74b1f0f2f0134005a802c6f8c06aec7d1d58506732b5e225f301",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "02d52b5371477ad7a69df5bdc2c9a1477168062e0a029de9128b1787808a4390",
                  "permutation_hash": "6e842295a5c05c2dbce5e33c6dfe7085904e76d50ec552a8018bd85a103b4b49",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 28481,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 87.52734375,
              "wall_seconds": 7.053667939268053,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "relation_shuffle_marginal_diagnostics": {
                "true_mean": [
                  0.33192676305770874,
                  0.0,
                  0.14498940110206604,
                  0.36749333143234253,
                  0.6290332078933716,
                  0.4578724205493927,
                  0.0,
                  0.4290785789489746,
                  0.0,
                  0.0,
                  0.4336453378200531,
                  0.0,
                  0.006542986258864403,
                  0.04531648010015488,
                  0.13513587415218353,
                  0.551552951335907,
                  0.4210943579673767,
                  0.0,
                  0.17150864005088806,
                  0.45654070377349854,
                  0.7616519331932068,
                  0.5699923634529114,
                  0.0,
                  0.5246126651763916,
                  0.0,
                  0.0,
                  0.5639709234237671,
                  0.0,
                  0.021563027054071426,
                  0.08793874830007553,
                  0.2431333363056183,
                  0.6927676796913147
                ],
                "shuffled_mean": [
                  0.33266720175743103,
                  0.0,
                  0.14446422457695007,
                  0.3667250871658325,
                  0.6317828893661499,
                  0.45832139253616333,
                  0.0,
                  0.43239501118659973,
                  0.0,
                  0.0,
                  0.4367203712463379,
                  0.0,
                  0.0065313419327139854,
                  0.04329466447234154,
                  0.13769546151161194,
                  0.5502294301986694,
                  0.42660313844680786,
                  0.0,
                  0.17285221815109253,
                  0.46101683378219604,
                  0.770865261554718,
                  0.5776641964912415,
                  0.0,
                  0.5329917073249817,
                  0.0,
                  0.0,
                  0.5753426551818848,
                  0.0,
                  0.023964866995811462,
                  0.0892760157585144,
                  0.25355064868927,
                  0.6987871527671814
                ],
                "true_std": [
                  0.10108751803636551,
                  0.0,
                  0.043040063232183456,
                  0.11015164852142334,
                  0.18393006920814514,
                  0.1365889608860016,
                  0.0,
                  0.12555015087127686,
                  0.0,
                  0.0,
                  0.13297148048877716,
                  0.0,
                  0.010305792093276978,
                  0.03328404203057289,
                  0.06500420719385147,
                  0.16737361252307892,
                  0.14228132367134094,
                  0.0,
                  0.04995264485478401,
                  0.1552603542804718,
                  0.246410071849823,
                  0.19053378701210022,
                  0.0,
                  0.16746918857097626,
                  0.0,
                  0.0,
                  0.19906751811504364,
                  0.0,
                  0.023312883451581,
                  0.048368263989686966,
                  0.12623579800128937,
                  0.23769733309745789
                ],
                "shuffled_std": [
                  0.09653651714324951,
                  0.0,
                  0.04146810621023178,
                  0.10591727495193481,
                  0.17823022603988647,
                  0.13093556463718414,
                  0.0,
                  0.12155238538980484,
                  0.0,
                  0.0,
                  0.12791410088539124,
                  0.0,
                  0.009872183203697205,
                  0.03128755837678909,
                  0.06211107596755028,
                  0.1604616343975067,
                  0.13733963668346405,
                  0.0,
                  0.04863801971077919,
                  0.15127748250961304,
                  0.2395080029964447,
                  0.1843928098678589,
                  0.0,
                  0.1627058982849121,
                  0.0,
                  0.0,
                  0.19318585097789764,
                  0.0,
                  0.023501815274357796,
                  0.04822114109992981,
                  0.12359176576137543,
                  0.22999849915504456
                ],
                "mean_absolute_standardized_mean_shift": 0.0225379541516304,
                "changed_candidate_fraction": 0.9364475828354155,
                "marginals_exactly_preserved": false,
                "donors": "matched training candidates; no labels used",
                "quantiles_true": [
                  [
                    0.269085693359375,
                    0.0,
                    0.12140222936868668,
                    0.310650110244751,
                    0.5475656032562256,
                    0.3848064005374908,
                    0.0,
                    0.36887727975845336,
                    0.0,
                    0.0,
                    0.3473101854324341,
                    0.0,
                    0.0,
                    0.0012067118193954238,
                    0.04435393735766412,
                    0.45615409016609193,
                    0.301771879196167,
                    0.0,
                    0.14742201864719393,
                    0.34005747437477113,
                    0.5978623628616333,
                    0.4252483189105988,
                    0.0,
                    0.4066226601600647,
                    0.0,
                    0.0,
                    0.39390460252761844,
                    0.0,
                    0.0,
                    0.00959950424730778,
                    0.08173762559890749,
                    0.5061487674713134
                  ],
                  [
                    0.351423054933548,
                    0.0,
                    0.15379978716373444,
                    0.3873446583747864,
                    0.6655286550521851,
                    0.4844217300415039,
                    0.0,
                    0.4558151960372925,
                    0.0,
                    0.0,
                    0.4588785171508789,
                    0.0,
                    0.0017003794200718403,
                    0.042035993188619614,
                    0.13993577659130096,
                    0.5812464952468872,
                    0.43779027462005615,
                    0.0,
                    0.183152973651886,
                    0.4653972387313843,
                    0.7827441692352295,
                    0.5876584053039551,
                    0.0,
                    0.5478248596191406,
                    0.0,
                    0.0,
                    0.5782124996185303,
                    0.0,
                    0.014721211045980453,
                    0.09225469827651978,
                    0.24241015315055847,
                    0.7060171365737915
                  ],
                  [
                    0.4164616763591767,
                    0.0,
                    0.17857157588005065,
                    0.4579674899578095,
                    0.7673408627510071,
                    0.5674939274787902,
                    0.0,
                    0.5239174485206604,
                    0.0,
                    0.0,
                    0.5476801872253418,
                    0.0,
                    0.020041643083095553,
                    0.09151314944028856,
                    0.21435141265392305,
                    0.6926924228668213,
                    0.5699246168136597,
                    0.0,
                    0.20717909634113313,
                    0.6352298974990844,
                    1.0388026714324952,
                    0.7644584894180297,
                    0.0,
                    0.6941851258277894,
                    0.0,
                    0.0,
                    0.786387026309967,
                    0.0,
                    0.05698999613523485,
                    0.14854444563388824,
                    0.4010709345340729,
                    0.9751156568527222
                  ]
                ],
                "quantiles_shuffled": [
                  [
                    0.27902343273162844,
                    0.0,
                    0.12337823957204819,
                    0.31678450107574463,
                    0.5594563484191895,
                    0.397880232334137,
                    0.0,
                    0.3797960221767426,
                    0.0,
                    0.0,
                    0.35946770906448366,
                    0.0,
                    0.0,
                    0.0005133219878189267,
                    0.051163626462221196,
                    0.459960013628006,
                    0.31989777088165283,
                    0.0,
                    0.15174715220928192,
                    0.35406029820442203,
                    0.6227630376815796,
                    0.44779351353645325,
                    0.0,
                    0.4301934719085694,
                    0.0,
                    0.0,
                    0.4178627371788025,
                    0.0,
                    0.0,
                    0.005408356431871653,
                    0.09458282589912416,
                    0.525318443775177
                  ],
                  [
                    0.3512285351753235,
                    0.0,
                    0.15285561978816986,
                    0.38525059819221497,
                    0.6666557788848877,
                    0.48408833146095276,
                    0.0,
                    0.4572652280330658,
                    0.0,
                    0.0,
                    0.4624180197715759,
                    0.0,
                    0.0022869694512337446,
                    0.04091239348053932,
                    0.14327473938465118,
                    0.5804721117019653,
                    0.4438258409500122,
                    0.0,
                    0.18387974798679352,
                    0.4691612422466278,
                    0.7916007041931152,
                    0.5975078344345093,
                    0.0,
                    0.5556308627128601,
                    0.0,
                    0.0,
                    0.5929729342460632,
                    0.0,
                    0.019260957837104797,
                    0.09309018403291702,
                    0.2556043863296509,
                    0.7150678634643555
                  ],
                  [
                    0.4083026945590973,
                    0.0,
                    0.17654204368591309,
                    0.4529021084308625,
                    0.7627304196357727,
                    0.5552355885505676,
                    0.0,
                    0.5196450829505921,
                    0.0,
                    0.0,
                    0.5417760372161866,
                    0.0,
                    0.019684305414557457,
                    0.08666983991861343,
                    0.21119898557662964,
                    0.6805469989776611,
                    0.5642518401145935,
                    0.0,
                    0.20718619227409363,
                    0.6292996406555176,
                    1.0308029890060424,
                    0.7515692710876465,
                    0.0,
                    0.6912769675254822,
                    0.0,
                    0.0,
                    0.7844394207000733,
                    0.0,
                    0.057988251745700846,
                    0.15029028952121734,
                    0.40852037072181707,
                    0.9551019191741945
                  ]
                ]
              },
              "variant": "VRAW",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "b4f6853d7058110843dce18b68f25b9a300bacbb08cc4a503e716579f514252f",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V1": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 0,
              "arm": "V1",
              "epochs": 5,
              "validation": {
                "ce": 0.3976506763398513,
                "balanced_ce": 0.3781745714770439,
                "auc": 0.9111328774450983,
                "mrr": 0.7116546965031055,
                "hits10": 0.9315589353612167,
                "hits20": 1.0,
                "mean_positive_rank": 2.8250950570342206,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.6035337893912974,
                "balanced_ce": 0.4679154753180369,
                "auc": 0.8602271248680767,
                "mrr": 0.6598461161213518,
                "hits10": 0.8897338403041825,
                "hits20": 0.9809885931558935,
                "mean_positive_rank": 3.802281368821293,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.015725623678278,
                  "nuisance_loss": 0.04498574889644428,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5880675682443631,
                    "balanced_ce": 0.4628130100858686,
                    "auc": 0.8615478032066389,
                    "mrr": 0.6603617572331153,
                    "hits10": 0.8897338403041825,
                    "hits20": 0.9809885931558935,
                    "mean_positive_rank": 3.76425855513308,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9644065852518434,
                  "nuisance_loss": 0.023927065371363247,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5260300391223014,
                    "balanced_ce": 0.4427295684814938,
                    "auc": 0.8681569778368923,
                    "mrr": 0.665063713928474,
                    "hits10": 0.9011406844106464,
                    "hits20": 0.9885931558935361,
                    "mean_positive_rank": 3.623574144486692,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9330541668114839,
                  "nuisance_loss": 0.03130060096305829,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.398336247249168,
                    "balanced_ce": 0.4125514597563159,
                    "auc": 0.8831145455334036,
                    "mrr": 0.6761964120876527,
                    "hits10": 0.908745247148289,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.326996197718631,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.9455401610445092,
                  "nuisance_loss": 0.06690937929131366,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35199436878467155,
                    "balanced_ce": 0.39434232448008766,
                    "auc": 0.8996306148708236,
                    "mrr": 0.690192777560198,
                    "hits10": 0.9239543726235742,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.026615969581749,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.4409176089145521,
                  "nuisance_loss": 0.6174061869581541,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3976506763398513,
                    "balanced_ce": 0.3781745714770439,
                    "auc": 0.9111328774450983,
                    "mrr": 0.7116546965031055,
                    "hits10": 0.9315589353612167,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.8250950570342206,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_0/V1/rep_1/runs/A/cora/seed_0/V1/final.pt",
              "checkpoint_sha256": "7defc3ba793a8e1445d171e9ccd3f004942d19c0e50476abdb767c50f5562538",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b27896fb8c66733466c537ae43adbf7f89da6a9177389016cf1abe09485e3462",
                  "permutation_hash": "828f04b0ba685be77747949928ff1b29b183e0059164ad2c945252417f5d3191",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "84a78b1f91cb72cdf0bf22ef047802ec4d51f64a92e460c86332e163f844db77",
                  "permutation_hash": "9c46dcd3db8c6b84c73bd11c5b7d2aa73f8b9763aa0f2cf909404684be7ea1e4",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3a8b0c2ac502a38cbf2f5b20595003813fc731829fc2bd7380e611a62c1a772d",
                  "permutation_hash": "34c06aff8b1facf0388214ca9af773d0a7ba1e405e993cdadd421e7b5464357b",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "78cd11bb3c17be96f5074e7251ea93fa6b9077c7589b402b4c1e648ae82618e1",
                  "permutation_hash": "f3dcffe20fce74b1f0f2f0134005a802c6f8c06aec7d1d58506732b5e225f301",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "02d52b5371477ad7a69df5bdc2c9a1477168062e0a029de9128b1787808a4390",
                  "permutation_hash": "6e842295a5c05c2dbce5e33c6dfe7085904e76d50ec552a8018bd85a103b4b49",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 39841,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 87.66357421875,
              "wall_seconds": 6.997008891776204,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V1",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "ca9e78e0af32272f407fe9ed98d49bc0a4d980c11d45d7d9310793159f9ded57",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V2": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 0,
              "arm": "V2",
              "epochs": 5,
              "validation": {
                "ce": 0.3877261646651526,
                "balanced_ce": 0.37730315941614784,
                "auc": 0.910965172259249,
                "mrr": 0.7089658823599189,
                "hits10": 0.9315589353612167,
                "hits20": 1.0,
                "mean_positive_rank": 2.8250950570342206,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.6035337893912974,
                "balanced_ce": 0.4679154753180369,
                "auc": 0.8602271248680767,
                "mrr": 0.6598461161213518,
                "hits10": 0.8897338403041825,
                "hits20": 0.9809885931558935,
                "mean_positive_rank": 3.802281368821293,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.0164015889167786,
                  "nuisance_loss": 0.046463478080652376,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5798457645928216,
                    "balanced_ce": 0.46067239621728345,
                    "auc": 0.8619930893897555,
                    "mrr": 0.660651454861216,
                    "hits10": 0.8897338403041825,
                    "hits20": 0.9809885931558935,
                    "mean_positive_rank": 3.741444866920152,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9725056577611854,
                  "nuisance_loss": 0.035735553406454894,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5049785829784065,
                    "balanced_ce": 0.4378939078143357,
                    "auc": 0.8700985990834043,
                    "mrr": 0.6641220231606817,
                    "hits10": 0.9011406844106464,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.5893536121673004,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9593709199516861,
                  "nuisance_loss": 0.061188172824956755,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3715916834204825,
                    "balanced_ce": 0.4094201663228012,
                    "auc": 0.8868206855672339,
                    "mrr": 0.6749301559349353,
                    "hits10": 0.9125475285171103,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.2547528517110265,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.9803653668474267,
                  "nuisance_loss": 0.10333683810852191,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3568546905371143,
                    "balanced_ce": 0.3919250451284001,
                    "auc": 0.900999002443291,
                    "mrr": 0.6893383457647017,
                    "hits10": 0.9315589353612167,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.9771863117870723,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.4936192587569908,
                  "nuisance_loss": 0.6692796509574962,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3877261646651526,
                    "balanced_ce": 0.37730315941614784,
                    "auc": 0.910965172259249,
                    "mrr": 0.7089658823599189,
                    "hits10": 0.9315589353612167,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.8250950570342206,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_0/V2/rep_1/runs/A/cora/seed_0/V2/final.pt",
              "checkpoint_sha256": "db9324dc07bbf1e8700f1cafa157b0ad39dac23d34c682cc907e2a2da5e992ea",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b27896fb8c66733466c537ae43adbf7f89da6a9177389016cf1abe09485e3462",
                  "permutation_hash": "828f04b0ba685be77747949928ff1b29b183e0059164ad2c945252417f5d3191",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "84a78b1f91cb72cdf0bf22ef047802ec4d51f64a92e460c86332e163f844db77",
                  "permutation_hash": "9c46dcd3db8c6b84c73bd11c5b7d2aa73f8b9763aa0f2cf909404684be7ea1e4",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3a8b0c2ac502a38cbf2f5b20595003813fc731829fc2bd7380e611a62c1a772d",
                  "permutation_hash": "34c06aff8b1facf0388214ca9af773d0a7ba1e405e993cdadd421e7b5464357b",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "78cd11bb3c17be96f5074e7251ea93fa6b9077c7589b402b4c1e648ae82618e1",
                  "permutation_hash": "f3dcffe20fce74b1f0f2f0134005a802c6f8c06aec7d1d58506732b5e225f301",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "02d52b5371477ad7a69df5bdc2c9a1477168062e0a029de9128b1787808a4390",
                  "permutation_hash": "6e842295a5c05c2dbce5e33c6dfe7085904e76d50ec552a8018bd85a103b4b49",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 40930,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 87.68017578125,
              "wall_seconds": 7.089853356126696,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V2",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "cdbeb64b5123c9f7183d831f34a97ba4fc5e5a6ac57f584fb2fe0ede1d113175",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 0,
              "arm": "V3",
              "epochs": 5,
              "validation": {
                "ce": 0.39973735797767407,
                "balanced_ce": 0.3797468120568052,
                "auc": 0.9108972227442929,
                "mrr": 0.70640462338231,
                "hits10": 0.9315589353612167,
                "hits20": 1.0,
                "mean_positive_rank": 2.840304182509506,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.6035337893912974,
                "balanced_ce": 0.4679154753180369,
                "auc": 0.8602271248680767,
                "mrr": 0.6598461161213518,
                "hits10": 0.8897338403041825,
                "hits20": 0.9809885931558935,
                "mean_positive_rank": 3.802281368821293,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.016623165872362,
                  "nuisance_loss": 0.04601058301826318,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5865499117477826,
                    "balanced_ce": 0.4624121603886802,
                    "auc": 0.861687316572453,
                    "mrr": 0.6605959827357372,
                    "hits10": 0.8897338403041825,
                    "hits20": 0.9809885931558935,
                    "mean_positive_rank": 3.7490494296577945,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9698237379391988,
                  "nuisance_loss": 0.03053294391267829,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5187485144527934,
                    "balanced_ce": 0.4410541302603148,
                    "auc": 0.868824184244387,
                    "mrr": 0.6649460242670581,
                    "hits10": 0.9011406844106464,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.623574144486692,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9460207025210062,
                  "nuisance_loss": 0.04656238867728798,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.38681839765072806,
                    "balanced_ce": 0.4121674393494391,
                    "auc": 0.8845154621289885,
                    "mrr": 0.6760892399412277,
                    "hits10": 0.9125475285171103,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.296577946768061,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.969205602451607,
                  "nuisance_loss": 0.09048086984290017,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3553432220151599,
                    "balanced_ce": 0.3946809227027632,
                    "auc": 0.8999465078286515,
                    "mrr": 0.6882611698776397,
                    "hits10": 0.9239543726235742,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.0190114068441063,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.49579785267512,
                  "nuisance_loss": 0.6708927282856569,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.39973735797767407,
                    "balanced_ce": 0.3797468120568052,
                    "auc": 0.9108972227442929,
                    "mrr": 0.70640462338231,
                    "hits10": 0.9315589353612167,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.840304182509506,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_0/V3/rep_1/runs/A/cora/seed_0/V3/final.pt",
              "checkpoint_sha256": "0a90cca3b5f78d9b2aadcd33e47485f2e3aaec2d7d23a707254f69f3e7a01844",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b27896fb8c66733466c537ae43adbf7f89da6a9177389016cf1abe09485e3462",
                  "permutation_hash": "828f04b0ba685be77747949928ff1b29b183e0059164ad2c945252417f5d3191",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "84a78b1f91cb72cdf0bf22ef047802ec4d51f64a92e460c86332e163f844db77",
                  "permutation_hash": "9c46dcd3db8c6b84c73bd11c5b7d2aa73f8b9763aa0f2cf909404684be7ea1e4",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3a8b0c2ac502a38cbf2f5b20595003813fc731829fc2bd7380e611a62c1a772d",
                  "permutation_hash": "34c06aff8b1facf0388214ca9af773d0a7ba1e405e993cdadd421e7b5464357b",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "78cd11bb3c17be96f5074e7251ea93fa6b9077c7589b402b4c1e648ae82618e1",
                  "permutation_hash": "f3dcffe20fce74b1f0f2f0134005a802c6f8c06aec7d1d58506732b5e225f301",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "02d52b5371477ad7a69df5bdc2c9a1477168062e0a029de9128b1787808a4390",
                  "permutation_hash": "6e842295a5c05c2dbce5e33c6dfe7085904e76d50ec552a8018bd85a103b4b49",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 87.65478515625,
              "wall_seconds": 7.103909159079194,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "9936bbaf52b24c2ca930e22770140ba41ccbe2687667c1c2e23c65ba0e2169ae",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_NULL": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 0,
              "arm": "V3_NULL",
              "epochs": 5,
              "validation": {
                "ce": 0.3975364189608299,
                "balanced_ce": 0.3806696224641901,
                "auc": 0.9093900446731918,
                "mrr": 0.7056236605766324,
                "hits10": 0.9315589353612167,
                "hits20": 1.0,
                "mean_positive_rank": 2.8783269961977185,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.6035337893912974,
                "balanced_ce": 0.4679154753180369,
                "auc": 0.8602271248680767,
                "mrr": 0.6598461161213518,
                "hits10": 0.8897338403041825,
                "hits20": 0.9809885931558935,
                "mean_positive_rank": 3.802281368821293,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.009847969920547,
                  "nuisance_loss": 0.0392277920273719,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5865919070375946,
                    "balanced_ce": 0.4624484057781314,
                    "auc": 0.8616345472682849,
                    "mrr": 0.6605835569796299,
                    "hits10": 0.8897338403041825,
                    "hits20": 0.9809885931558935,
                    "mean_positive_rank": 3.752851711026616,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9580407385472899,
                  "nuisance_loss": 0.01853046400679482,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5196511203971979,
                    "balanced_ce": 0.44149960386204595,
                    "auc": 0.8682820338590989,
                    "mrr": 0.665063713928474,
                    "hits10": 0.9011406844106464,
                    "hits20": 0.9885931558935361,
                    "mean_positive_rank": 3.623574144486692,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9151956505245633,
                  "nuisance_loss": 0.014656943682995105,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3908942843848066,
                    "balanced_ce": 0.4134512955645279,
                    "auc": 0.8826772108892711,
                    "mrr": 0.6755212810160484,
                    "hits10": 0.908745247148289,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.3422053231939164,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.8906015356381735,
                  "nuisance_loss": 0.010603303624386036,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3556117761654958,
                    "balanced_ce": 0.3965296914014911,
                    "auc": 0.8978147725136982,
                    "mrr": 0.6897647006419624,
                    "hits10": 0.9163498098859315,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.068441064638783,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.2808174424701264,
                  "nuisance_loss": 0.45469380178730234,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3975364189608299,
                    "balanced_ce": 0.3806696224641901,
                    "auc": 0.9093900446731918,
                    "mrr": 0.7056236605766324,
                    "hits10": 0.9315589353612167,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.8783269961977185,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_0/V3_NULL/rep_1/runs/A/cora/seed_0/V3_NULL/final.pt",
              "checkpoint_sha256": "0817a85a67e9095cee50e3f412e68456494b7ca0b222a17a486f467df313849f",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b27896fb8c66733466c537ae43adbf7f89da6a9177389016cf1abe09485e3462",
                  "permutation_hash": "828f04b0ba685be77747949928ff1b29b183e0059164ad2c945252417f5d3191",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "84a78b1f91cb72cdf0bf22ef047802ec4d51f64a92e460c86332e163f844db77",
                  "permutation_hash": "9c46dcd3db8c6b84c73bd11c5b7d2aa73f8b9763aa0f2cf909404684be7ea1e4",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3a8b0c2ac502a38cbf2f5b20595003813fc731829fc2bd7380e611a62c1a772d",
                  "permutation_hash": "34c06aff8b1facf0388214ca9af773d0a7ba1e405e993cdadd421e7b5464357b",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "78cd11bb3c17be96f5074e7251ea93fa6b9077c7589b402b4c1e648ae82618e1",
                  "permutation_hash": "f3dcffe20fce74b1f0f2f0134005a802c6f8c06aec7d1d58506732b5e225f301",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "02d52b5371477ad7a69df5bdc2c9a1477168062e0a029de9128b1787808a4390",
                  "permutation_hash": "6e842295a5c05c2dbce5e33c6dfe7085904e76d50ec552a8018bd85a103b4b49",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 73.51953125,
              "wall_seconds": 5.054324039723724,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_NULL",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "d629615260884c3bad0bf829ac8fe8166ac2bb60108ce6ca96a8ee05bf3b58b0",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_SHUFFLE": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 0,
              "arm": "V3_SHUFFLE",
              "epochs": 5,
              "validation": {
                "ce": 0.40011180329349766,
                "balanced_ce": 0.3804216267595643,
                "auc": 0.9103861556477613,
                "mrr": 0.7060196223151349,
                "hits10": 0.935361216730038,
                "hits20": 1.0,
                "mean_positive_rank": 2.8517110266159698,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.6035337893912974,
                "balanced_ce": 0.4679154753180369,
                "auc": 0.8602271248680767,
                "mrr": 0.6598461161213518,
                "hits10": 0.8897338403041825,
                "hits20": 0.9809885931558935,
                "mean_positive_rank": 3.802281368821293,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.016660886782187,
                  "nuisance_loss": 0.04604780901637342,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5865530463866373,
                    "balanced_ce": 0.4624153478113634,
                    "auc": 0.861677919299108,
                    "mrr": 0.6605959827357372,
                    "hits10": 0.8897338403041825,
                    "hits20": 0.9809885931558935,
                    "mean_positive_rank": 3.7490494296577945,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9697756634818182,
                  "nuisance_loss": 0.030467219788719104,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5187836963761366,
                    "balanced_ce": 0.4410965744489992,
                    "auc": 0.868745391721725,
                    "mrr": 0.6649301814280213,
                    "hits10": 0.9011406844106464,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.6273764258555135,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9457738907248885,
                  "nuisance_loss": 0.04623394749230808,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3868852834980698,
                    "balanced_ce": 0.4123596267581571,
                    "auc": 0.8843455883415979,
                    "mrr": 0.6761127219514016,
                    "hits10": 0.9163498098859315,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.300380228136882,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.9691625325768083,
                  "nuisance_loss": 0.09006558303479795,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3556081582420483,
                    "balanced_ce": 0.39513297701456496,
                    "auc": 0.8995872428400006,
                    "mrr": 0.689926176818312,
                    "hits10": 0.9277566539923955,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.0190114068441063,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.4956682346485277,
                  "nuisance_loss": 0.670268228208577,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.40011180329349766,
                    "balanced_ce": 0.3804216267595643,
                    "auc": 0.9103861556477613,
                    "mrr": 0.7060196223151349,
                    "hits10": 0.935361216730038,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.8517110266159698,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_0/V3_SHUFFLE/rep_1/runs/A/cora/seed_0/V3_SHUFFLE/final.pt",
              "checkpoint_sha256": "69af2028540b59513a868e45963ec2a1de78835dd071ac6ae494e29700b9aadc",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b27896fb8c66733466c537ae43adbf7f89da6a9177389016cf1abe09485e3462",
                  "permutation_hash": "828f04b0ba685be77747949928ff1b29b183e0059164ad2c945252417f5d3191",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "84a78b1f91cb72cdf0bf22ef047802ec4d51f64a92e460c86332e163f844db77",
                  "permutation_hash": "9c46dcd3db8c6b84c73bd11c5b7d2aa73f8b9763aa0f2cf909404684be7ea1e4",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3a8b0c2ac502a38cbf2f5b20595003813fc731829fc2bd7380e611a62c1a772d",
                  "permutation_hash": "34c06aff8b1facf0388214ca9af773d0a7ba1e405e993cdadd421e7b5464357b",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "78cd11bb3c17be96f5074e7251ea93fa6b9077c7589b402b4c1e648ae82618e1",
                  "permutation_hash": "f3dcffe20fce74b1f0f2f0134005a802c6f8c06aec7d1d58506732b5e225f301",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "02d52b5371477ad7a69df5bdc2c9a1477168062e0a029de9128b1787808a4390",
                  "permutation_hash": "6e842295a5c05c2dbce5e33c6dfe7085904e76d50ec552a8018bd85a103b4b49",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 88.38427734375,
              "wall_seconds": 9.09578566486016,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_SHUFFLE",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "9d168b777a9e0bae5dcbd57d0dca7feacb3aea3b493b9e285ab4aaf95b549c95",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            }
          }
        },
        {
          "seed": 1,
          "arms": {
            "V0": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 1,
              "arm": "A1",
              "epochs": 5,
              "validation": {
                "ce": 0.2674953907157541,
                "balanced_ce": 0.32312357009145753,
                "auc": 0.9439243013488702,
                "mrr": 0.768281786865437,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.159695817490494,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.3681181305400022,
                "balanced_ce": 0.3311185101232907,
                "auc": 0.9405477887492952,
                "mrr": 0.7548883817469969,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.2623574144486693,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.6188401966183275,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3590690758856037,
                    "balanced_ce": 0.3289644963502585,
                    "auc": 0.9404928508435859,
                    "mrr": 0.7548883817469969,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2623574144486693,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.5797956784566243,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3284187090865632,
                    "balanced_ce": 0.32170073535543314,
                    "auc": 0.9406475444201882,
                    "mrr": 0.756488497709701,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2699619771863118,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.5504626157107176,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.27977744141094174,
                    "balanced_ce": 0.3218318577349579,
                    "auc": 0.9415518512628489,
                    "mrr": 0.7583670057669163,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2509505703422055,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.5515033679979818,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.25608031862856157,
                    "balanced_ce": 0.33389539213303177,
                    "auc": 0.9431703508797293,
                    "mrr": 0.7608034302733476,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2015209125475286,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.525449033136721,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.2674953907157541,
                    "balanced_ce": 0.32312357009145753,
                    "auc": 0.9439243013488702,
                    "mrr": 0.768281786865437,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.159695817490494,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_1/V0/rep_1/runs/A/cora/seed_1/A1/final.pt",
              "checkpoint_sha256": "0ced68e1218bf9f17ff558116a1f5916ecf88cf4b12ed890ba781f221144395f",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "fd2dfca4ecadbda559654d2fc82c221e6917481c5075627ab65bdfc0193ee5fd",
                  "permutation_hash": "dcf42368184771d3ff29ccdfc12ab112445d75b8bd075e1ac7db66346863f32d",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "cc2b6012de72c1674ced4180dba938cbe7d45595cef9420ae2a74ee096853526",
                  "permutation_hash": "7f52c729daec0f7a70798423d056dd4a890c92ea115ca44e88aabdd9dca68c06",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1ca9ec6d793ec74e90f884d39a8455d357b9a7d4583950db80e2049e748810d",
                  "permutation_hash": "b3e4aa3ee5d9c7b632606133ad0c98836f7c2a2c428a99339749d94939072744",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "edfda1fd9778b8506d4d89fa1c4aff4f3b2d0dba792c1189494107eac3cba232",
                  "permutation_hash": "ced89535c051d2a66e84903f9edc0c2117c2a31d22c60dd9a3d8c1996f754eab",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "817d97cadec2cda5aef33c9b287ea06ec5454aca7b665d71f578cc6b49c39969",
                  "permutation_hash": "d6db9c4d41fc6f8e398b7e4718320fb1ec43fb3c97f96906d39bd9f92f1810c1",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 26385,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 73.033203125,
              "wall_seconds": 4.857353243045509,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V0",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "ac2d9e34b139b4b6c640f485b519c8e4837f175cd032d25a2b0d64fa78244192",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "VRAW": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 1,
              "arm": "A2",
              "epochs": 5,
              "validation": {
                "ce": 0.2652110894348278,
                "balanced_ce": 0.32133028787423357,
                "auc": 0.944365973196085,
                "mrr": 0.7662176912652198,
                "hits10": 0.973384030418251,
                "hits20": 1.0,
                "mean_positive_rank": 2.1520912547528517,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.3681181305400022,
                "balanced_ce": 0.3311185101232907,
                "auc": 0.9405477887492952,
                "mrr": 0.7548883817469969,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.2623574144486693,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.6188341158407705,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3589451244057464,
                    "balanced_ce": 0.32893602842065606,
                    "auc": 0.9405051395856525,
                    "mrr": 0.7548883817469969,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2623574144486693,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.5796058807108138,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.32738063642896237,
                    "balanced_ce": 0.32150189343652147,
                    "auc": 0.9407519987277537,
                    "mrr": 0.7565093893655737,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2661596958174903,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.5496411820252736,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.2767784873468673,
                    "balanced_ce": 0.32212524991392183,
                    "auc": 0.9419154534545823,
                    "mrr": 0.7584856171190324,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.23574144486692,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.551443953205038,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.25286047800502764,
                    "balanced_ce": 0.33360065620699764,
                    "auc": 0.9436778036403591,
                    "mrr": 0.762831820134437,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.1901140684410647,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.5245597848185787,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.2652110894348278,
                    "balanced_ce": 0.32133028787423357,
                    "auc": 0.944365973196085,
                    "mrr": 0.7662176912652198,
                    "hits10": 0.973384030418251,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.1520912547528517,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_1/VRAW/rep_1/runs/A/cora/seed_1/A2/final.pt",
              "checkpoint_sha256": "01ed5e27956d825f0485b8a91baa35ea391e8e8de459cb062821026e9a87049b",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "fd2dfca4ecadbda559654d2fc82c221e6917481c5075627ab65bdfc0193ee5fd",
                  "permutation_hash": "dcf42368184771d3ff29ccdfc12ab112445d75b8bd075e1ac7db66346863f32d",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "cc2b6012de72c1674ced4180dba938cbe7d45595cef9420ae2a74ee096853526",
                  "permutation_hash": "7f52c729daec0f7a70798423d056dd4a890c92ea115ca44e88aabdd9dca68c06",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1ca9ec6d793ec74e90f884d39a8455d357b9a7d4583950db80e2049e748810d",
                  "permutation_hash": "b3e4aa3ee5d9c7b632606133ad0c98836f7c2a2c428a99339749d94939072744",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "edfda1fd9778b8506d4d89fa1c4aff4f3b2d0dba792c1189494107eac3cba232",
                  "permutation_hash": "ced89535c051d2a66e84903f9edc0c2117c2a31d22c60dd9a3d8c1996f754eab",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "817d97cadec2cda5aef33c9b287ea06ec5454aca7b665d71f578cc6b49c39969",
                  "permutation_hash": "d6db9c4d41fc6f8e398b7e4718320fb1ec43fb3c97f96906d39bd9f92f1810c1",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 28481,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 88.86083984375,
              "wall_seconds": 8.429548827931285,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "relation_shuffle_marginal_diagnostics": {
                "true_mean": [
                  0.013888462446630001,
                  0.3522375524044037,
                  0.025758249685168266,
                  0.2794276177883148,
                  0.30096518993377686,
                  0.35641512274742126,
                  0.2814289331436157,
                  0.24698127806186676,
                  0.24182339012622833,
                  0.0,
                  0.42959272861480713,
                  0.16459015011787415,
                  0.20559923350811005,
                  0.3972480595111847,
                  0.11041780561208725,
                  0.08321588486433029,
                  0.03537531942129135,
                  0.4189528226852417,
                  0.05860982835292816,
                  0.3470521569252014,
                  0.36691969633102417,
                  0.43691539764404297,
                  0.3224661648273468,
                  0.2806645929813385,
                  0.31257155537605286,
                  0.0,
                  0.49513664841651917,
                  0.18848231434822083,
                  0.2476145327091217,
                  0.44206127524375916,
                  0.15454362332820892,
                  0.11280956864356995
                ],
                "shuffled_mean": [
                  0.012575481086969376,
                  0.36101600527763367,
                  0.022718610242009163,
                  0.2807377278804779,
                  0.306904137134552,
                  0.3617004454135895,
                  0.2866177558898926,
                  0.2510559856891632,
                  0.2432122677564621,
                  0.0,
                  0.4361964166164398,
                  0.16745392978191376,
                  0.20640261471271515,
                  0.4015379548072815,
                  0.1119820699095726,
                  0.0851646140217781,
                  0.035897597670555115,
                  0.43174609541893005,
                  0.0573774129152298,
                  0.3522203862667084,
                  0.3783041834831238,
                  0.4458857476711273,
                  0.3312898874282837,
                  0.28669920563697815,
                  0.31678876280784607,
                  0.0,
                  0.5048649907112122,
                  0.19323427975177765,
                  0.2504459023475647,
                  0.44905078411102295,
                  0.15848293900489807,
                  0.11736276000738144
                ],
                "true_std": [
                  0.015537438914179802,
                  0.10211150348186493,
                  0.028584128245711327,
                  0.08830824494361877,
                  0.08903656899929047,
                  0.10567955672740936,
                  0.07953933626413345,
                  0.07066942751407623,
                  0.07821372151374817,
                  0.0,
                  0.1221744641661644,
                  0.04770437255501747,
                  0.06028781831264496,
                  0.11140044033527374,
                  0.040041979402303696,
                  0.03092670626938343,
                  0.026672672480344772,
                  0.12912175059318542,
                  0.04708479344844818,
                  0.11698319762945175,
                  0.11772694438695908,
                  0.14176420867443085,
                  0.09577176719903946,
                  0.0820939764380455,
                  0.11197322607040405,
                  0.0,
                  0.14794768393039703,
                  0.054737888276576996,
                  0.0781608447432518,
                  0.1272045075893402,
                  0.05963371321558952,
                  0.037975579500198364
                ],
                "shuffled_std": [
                  0.013599283061921597,
                  0.0859404131770134,
                  0.024479160085320473,
                  0.07382746785879135,
                  0.07502708584070206,
                  0.08857500553131104,
                  0.0660090520977974,
                  0.0589018240571022,
                  0.06569436192512512,
                  0.0,
                  0.10149972885847092,
                  0.0397944450378418,
                  0.049948517233133316,
                  0.09178626537322998,
                  0.03417189046740532,
                  0.02738536335527897,
                  0.025662779808044434,
                  0.1103416308760643,
                  0.0424734465777874,
                  0.10159529745578766,
                  0.10205097496509552,
                  0.12151738256216049,
                  0.08158912509679794,
                  0.06924127042293549,
                  0.09678184241056442,
                  0.0,
                  0.12549440562725067,
                  0.04617510363459587,
                  0.06701697409152985,
                  0.10663355886936188,
                  0.0522623285651207,
                  0.03367350995540619
                ],
                "mean_absolute_standardized_mean_shift": 0.056218892335891724,
                "changed_candidate_fraction": 0.9628824913996017,
                "marginals_exactly_preserved": false,
                "donors": "matched training candidates; no labels used",
                "quantiles_true": [
                  [
                    0.0,
                    0.3067703485488892,
                    0.0,
                    0.22789134979248046,
                    0.2550788402557373,
                    0.3024530291557312,
                    0.26043184399604796,
                    0.22399553060531616,
                    0.18324637711048128,
                    0.0,
                    0.39571413397789,
                    0.1459810197353363,
                    0.1807410180568695,
                    0.37783772945404054,
                    0.06750678420066834,
                    0.05019372329115868,
                    0.0,
                    0.3352048218250275,
                    0.0,
                    0.2618410885334015,
                    0.2813835084438324,
                    0.33514329195022585,
                    0.2780043065547943,
                    0.2430901050567627,
                    0.21021911203861238,
                    0.0,
                    0.4239693760871887,
                    0.16626279056072235,
                    0.2000395715236664,
                    0.4005271017551422,
                    0.08886525928974152,
                    0.07654482573270799
                  ],
                  [
                    0.008959755301475525,
                    0.3755289316177368,
                    0.016429347917437553,
                    0.2905844748020172,
                    0.3185238242149353,
                    0.3778495788574219,
                    0.299079954624176,
                    0.26197493076324463,
                    0.2531455457210541,
                    0.0,
                    0.45477086305618286,
                    0.17412349581718445,
                    0.21638476848602295,
                    0.4200446605682373,
                    0.11606299877166748,
                    0.08698008209466934,
                    0.03398029878735542,
                    0.4411489963531494,
                    0.05314214527606964,
                    0.3578680157661438,
                    0.3852062523365021,
                    0.4533763825893402,
                    0.33956676721572876,
                    0.29746419191360474,
                    0.3183779716491699,
                    0.0,
                    0.5193383693695068,
                    0.19928625226020813,
                    0.2561623752117157,
                    0.46540021896362305,
                    0.15870675444602966,
                    0.11911056190729141
                  ],
                  [
                    0.034524000436067584,
                    0.42477272152900697,
                    0.06536833494901657,
                    0.36025924086570743,
                    0.37043291926383975,
                    0.4399360597133637,
                    0.3326522767543793,
                    0.2951457738876343,
                    0.31625627875328066,
                    0.0,
                    0.5109466195106507,
                    0.19850016832351686,
                    0.251765376329422,
                    0.46674939393997195,
                    0.15367957353591918,
                    0.11626058965921403,
                    0.07167128771543503,
                    0.5346487998962403,
                    0.12301228344440461,
                    0.4715969026088715,
                    0.47677471041679387,
                    0.5787364721298218,
                    0.396630597114563,
                    0.34153611660003663,
                    0.44548678398132324,
                    0.0,
                    0.6270342111587525,
                    0.22898639142513277,
                    0.32519313097000124,
                    0.5347059845924378,
                    0.22760939896106722,
                    0.149568510055542
                  ]
                ],
                "quantiles_shuffled": [
                  [
                    0.0,
                    0.31965855956077577,
                    0.0,
                    0.2355469048023224,
                    0.2684019386768341,
                    0.315500819683075,
                    0.2675027847290039,
                    0.23075008392333984,
                    0.19529813528060913,
                    0.0,
                    0.40376922488212585,
                    0.1515969604253769,
                    0.18367677927017212,
                    0.3822052478790283,
                    0.07874362915754318,
                    0.056768485158681874,
                    0.0,
                    0.360004198551178,
                    0.0,
                    0.27615741491317747,
                    0.3037768840789795,
                    0.3594377160072327,
                    0.29023039937019346,
                    0.25374556183815,
                    0.23521704971790314,
                    0.0,
                    0.44190847873687744,
                    0.17340243458747864,
                    0.20868590474128723,
                    0.409900438785553,
                    0.10853242874145508,
                    0.08816675841808319
                  ],
                  [
                    0.00857750978320837,
                    0.3778912127017975,
                    0.014505614526569843,
                    0.2865868806838989,
                    0.3191361427307129,
                    0.37608036398887634,
                    0.2979009747505188,
                    0.2606629431247711,
                    0.25101208686828613,
                    0.0,
                    0.4528113603591919,
                    0.1734912395477295,
                    0.2135947048664093,
                    0.4162231385707855,
                    0.11610132455825806,
                    0.08803215622901917,
                    0.03512180969119072,
                    0.44779065251350403,
                    0.05370864272117615,
                    0.3573719263076782,
                    0.3909626603126526,
                    0.45634859800338745,
                    0.34222865104675293,
                    0.2988305687904358,
                    0.31956231594085693,
                    0.0,
                    0.5186741352081299,
                    0.20041072368621826,
                    0.25432702898979187,
                    0.4628256559371948,
                    0.1614835113286972,
                    0.12221834808588028
                  ],
                  [
                    0.030889244750142097,
                    0.4209486186504364,
                    0.05623543635010722,
                    0.34767085313796997,
                    0.36489787697792053,
                    0.43051156401634216,
                    0.3281578838825226,
                    0.29034310579299927,
                    0.306110143661499,
                    0.0,
                    0.5029155492782593,
                    0.1961462050676346,
                    0.24455725550651553,
                    0.45676469802856445,
                    0.1469428837299347,
                    0.11466896533966064,
                    0.07086798548698425,
                    0.5255446434020996,
                    0.11331681907176971,
                    0.46235095858573916,
                    0.4737500250339508,
                    0.5668546319007874,
                    0.39821821451187134,
                    0.33800082206726073,
                    0.43167513608932495,
                    0.0,
                    0.6197736263275146,
                    0.2278758525848389,
                    0.32094335556030273,
                    0.5286829829216003,
                    0.2222044795751572,
                    0.1499522477388382
                  ]
                ]
              },
              "variant": "VRAW",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "3746f1609af5082c645e0b00609bcd442bcca334fad7a370e5e2ca06a9d34383",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V1": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 1,
              "arm": "V1",
              "epochs": 5,
              "validation": {
                "ce": 0.26696712121291244,
                "balanced_ce": 0.32137375085137654,
                "auc": 0.9442322427677139,
                "mrr": 0.7664968270006293,
                "hits10": 0.973384030418251,
                "hits20": 1.0,
                "mean_positive_rank": 2.1520912547528517,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.3681181305400022,
                "balanced_ce": 0.3311185101232907,
                "auc": 0.9405477887492952,
                "mrr": 0.7548883817469969,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.2623574144486693,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.6576464065799006,
                  "nuisance_loss": 0.03881982003373128,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35893158895491967,
                    "balanced_ce": 0.32893321205978565,
                    "auc": 0.9405000795153898,
                    "mrr": 0.7548883817469969,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2623574144486693,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.603787330565629,
                  "nuisance_loss": 0.024145312538301503,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3278113409627122,
                    "balanced_ce": 0.32155322222629035,
                    "auc": 0.9407147710679641,
                    "mrr": 0.756488497709701,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2699619771863118,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.5763795320634489,
                  "nuisance_loss": 0.02646540574453495,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.27821986953090466,
                    "balanced_ce": 0.3219832617161173,
                    "auc": 0.9417831687605719,
                    "mrr": 0.7583968275815737,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2433460076045626,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.5910262046036897,
                  "nuisance_loss": 0.03974831497503651,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.25457762761613884,
                    "balanced_ce": 0.3331970211046448,
                    "auc": 0.9434775694313927,
                    "mrr": 0.7608610405971176,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.193916349809886,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.5645624763435787,
                  "nuisance_loss": 0.04036835953593254,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.26696712121291244,
                    "balanced_ce": 0.32137375085137654,
                    "auc": 0.9442322427677139,
                    "mrr": 0.7664968270006293,
                    "hits10": 0.973384030418251,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.1520912547528517,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_1/V1/rep_1/runs/A/cora/seed_1/V1/final.pt",
              "checkpoint_sha256": "d4f62105bc936a9ea23287609518708b47a496bc419ae3758bb9b1f5d9456999",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "fd2dfca4ecadbda559654d2fc82c221e6917481c5075627ab65bdfc0193ee5fd",
                  "permutation_hash": "dcf42368184771d3ff29ccdfc12ab112445d75b8bd075e1ac7db66346863f32d",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "cc2b6012de72c1674ced4180dba938cbe7d45595cef9420ae2a74ee096853526",
                  "permutation_hash": "7f52c729daec0f7a70798423d056dd4a890c92ea115ca44e88aabdd9dca68c06",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1ca9ec6d793ec74e90f884d39a8455d357b9a7d4583950db80e2049e748810d",
                  "permutation_hash": "b3e4aa3ee5d9c7b632606133ad0c98836f7c2a2c428a99339749d94939072744",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "edfda1fd9778b8506d4d89fa1c4aff4f3b2d0dba792c1189494107eac3cba232",
                  "permutation_hash": "ced89535c051d2a66e84903f9edc0c2117c2a31d22c60dd9a3d8c1996f754eab",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "817d97cadec2cda5aef33c9b287ea06ec5454aca7b665d71f578cc6b49c39969",
                  "permutation_hash": "d6db9c4d41fc6f8e398b7e4718320fb1ec43fb3c97f96906d39bd9f92f1810c1",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 39841,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 88.9970703125,
              "wall_seconds": 8.196959321852773,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V1",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "7ee79016dc2c584d7899ebb3b15df93abc7b03289d24567e04d0a8e4e1742ff1",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V2": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 1,
              "arm": "V2",
              "epochs": 5,
              "validation": {
                "ce": 0.2694004928366043,
                "balanced_ce": 0.32140108634776543,
                "auc": 0.9437558732958407,
                "mrr": 0.76821841550929,
                "hits10": 0.9657794676806084,
                "hits20": 1.0,
                "mean_positive_rank": 2.167300380228137,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.3681181305400022,
                "balanced_ce": 0.3311185101232907,
                "auc": 0.9405477887492952,
                "mrr": 0.7548883817469969,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.2623574144486693,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.6573580205440521,
                  "nuisance_loss": 0.039105668388031145,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35410371518703304,
                    "balanced_ce": 0.32845649938270427,
                    "auc": 0.9405282713354248,
                    "mrr": 0.7548883817469969,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2623574144486693,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.6049777092757048,
                  "nuisance_loss": 0.026924291280684645,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.31903731468066404,
                    "balanced_ce": 0.3212375363510871,
                    "auc": 0.9409034394020441,
                    "mrr": 0.7566995034340148,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2623574144486693,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.5807763867908053,
                  "nuisance_loss": 0.0317779998122542,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.2694638600103359,
                    "balanced_ce": 0.32245133428339495,
                    "auc": 0.9420903873122353,
                    "mrr": 0.7604093904306385,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2319391634980987,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.5944750695316879,
                  "nuisance_loss": 0.043077439483669065,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.2511182202889782,
                    "balanced_ce": 0.33234443839688105,
                    "auc": 0.9434038369789934,
                    "mrr": 0.7643176600233187,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.1901140684410647,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.5607615356092098,
                  "nuisance_loss": 0.03714431484264356,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.2694004928366043,
                    "balanced_ce": 0.32140108634776543,
                    "auc": 0.9437558732958407,
                    "mrr": 0.76821841550929,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.167300380228137,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_1/V2/rep_1/runs/A/cora/seed_1/V2/final.pt",
              "checkpoint_sha256": "770a757f752a2a87989e2202ffd1f5c1c85b5814021c1bc8b9d6e1b1ecb1da59",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "fd2dfca4ecadbda559654d2fc82c221e6917481c5075627ab65bdfc0193ee5fd",
                  "permutation_hash": "dcf42368184771d3ff29ccdfc12ab112445d75b8bd075e1ac7db66346863f32d",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "cc2b6012de72c1674ced4180dba938cbe7d45595cef9420ae2a74ee096853526",
                  "permutation_hash": "7f52c729daec0f7a70798423d056dd4a890c92ea115ca44e88aabdd9dca68c06",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1ca9ec6d793ec74e90f884d39a8455d357b9a7d4583950db80e2049e748810d",
                  "permutation_hash": "b3e4aa3ee5d9c7b632606133ad0c98836f7c2a2c428a99339749d94939072744",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "edfda1fd9778b8506d4d89fa1c4aff4f3b2d0dba792c1189494107eac3cba232",
                  "permutation_hash": "ced89535c051d2a66e84903f9edc0c2117c2a31d22c60dd9a3d8c1996f754eab",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "817d97cadec2cda5aef33c9b287ea06ec5454aca7b665d71f578cc6b49c39969",
                  "permutation_hash": "d6db9c4d41fc6f8e398b7e4718320fb1ec43fb3c97f96906d39bd9f92f1810c1",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 40930,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 89.013671875,
              "wall_seconds": 8.342764328699559,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V2",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "fa0beef01860178dc498f41a31b02f3a6b91f93676ac66e17aab2274799466b0",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 1,
              "arm": "V3",
              "epochs": 5,
              "validation": {
                "ce": 0.26817244171917703,
                "balanced_ce": 0.3221823590858247,
                "auc": 0.9438881579898508,
                "mrr": 0.768300030134631,
                "hits10": 0.9657794676806084,
                "hits20": 1.0,
                "mean_positive_rank": 2.159695817490494,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.3681181305400022,
                "balanced_ce": 0.3311185101232907,
                "auc": 0.9405477887492952,
                "mrr": 0.7548883817469969,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.2623574144486693,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.6576724814044105,
                  "nuisance_loss": 0.0389258057154991,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35832862298637236,
                    "balanced_ce": 0.32882883302947025,
                    "auc": 0.9405073081871936,
                    "mrr": 0.7548883817469969,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2623574144486693,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.604586716051455,
                  "nuisance_loss": 0.0254744417551491,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.32640907812293557,
                    "balanced_ce": 0.32135687015992764,
                    "auc": 0.9407581430987869,
                    "mrr": 0.756488497709701,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2699619771863118,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.57729094447913,
                  "nuisance_loss": 0.028121133714362423,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.2774651316544197,
                    "balanced_ce": 0.322328004761371,
                    "auc": 0.9417932889010974,
                    "mrr": 0.7583968275815737,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2433460076045626,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.5899992397537938,
                  "nuisance_loss": 0.038679294771066415,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.25549895232059394,
                    "balanced_ce": 0.33356683160000233,
                    "auc": 0.9432773352224262,
                    "mrr": 0.7630214277384934,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.193916349809886,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.5605895254347059,
                  "nuisance_loss": 0.03591404655189425,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.26817244171917703,
                    "balanced_ce": 0.3221823590858247,
                    "auc": 0.9438881579898508,
                    "mrr": 0.768300030134631,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.159695817490494,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_1/V3/rep_1/runs/A/cora/seed_1/V3/final.pt",
              "checkpoint_sha256": "19cc19b119f8f3f027fea0b311ae50ec411196c6b1d4e4fc97ef4bbbbc1d758f",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "fd2dfca4ecadbda559654d2fc82c221e6917481c5075627ab65bdfc0193ee5fd",
                  "permutation_hash": "dcf42368184771d3ff29ccdfc12ab112445d75b8bd075e1ac7db66346863f32d",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "cc2b6012de72c1674ced4180dba938cbe7d45595cef9420ae2a74ee096853526",
                  "permutation_hash": "7f52c729daec0f7a70798423d056dd4a890c92ea115ca44e88aabdd9dca68c06",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1ca9ec6d793ec74e90f884d39a8455d357b9a7d4583950db80e2049e748810d",
                  "permutation_hash": "b3e4aa3ee5d9c7b632606133ad0c98836f7c2a2c428a99339749d94939072744",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "edfda1fd9778b8506d4d89fa1c4aff4f3b2d0dba792c1189494107eac3cba232",
                  "permutation_hash": "ced89535c051d2a66e84903f9edc0c2117c2a31d22c60dd9a3d8c1996f754eab",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "817d97cadec2cda5aef33c9b287ea06ec5454aca7b665d71f578cc6b49c39969",
                  "permutation_hash": "d6db9c4d41fc6f8e398b7e4718320fb1ec43fb3c97f96906d39bd9f92f1810c1",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 88.98828125,
              "wall_seconds": 8.355565062724054,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "7158f4f5fcc1adf69a9ab3d623dd88d762b66f868c158499b7e564675842f741",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_NULL": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 1,
              "arm": "V3_NULL",
              "epochs": 5,
              "validation": {
                "ce": 0.267952535603299,
                "balanced_ce": 0.3227067830707441,
                "auc": 0.9439040610678194,
                "mrr": 0.768247220671175,
                "hits10": 0.9657794676806084,
                "hits20": 1.0,
                "mean_positive_rank": 2.1634980988593155,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.3681181305400022,
                "balanced_ce": 0.3311185101232907,
                "auc": 0.9405477887492952,
                "mrr": 0.7548883817469969,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.2623574144486693,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.6537343285701892,
                  "nuisance_loss": 0.03498244609821726,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35836682449260204,
                    "balanced_ce": 0.32884455424866443,
                    "auc": 0.940492850843586,
                    "mrr": 0.7548883817469969,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2623574144486693,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.5983474144229182,
                  "nuisance_loss": 0.019164302006915764,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.32661896428764337,
                    "balanced_ce": 0.32144290506521794,
                    "auc": 0.9406475444201883,
                    "mrr": 0.756488497709701,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2699619771863118,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.5634128263703099,
                  "nuisance_loss": 0.014000222328360434,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.27791540654420344,
                    "balanced_ce": 0.3223971456762126,
                    "auc": 0.9416277523167892,
                    "mrr": 0.7584715152513184,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2433460076045626,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.5620552202065786,
                  "nuisance_loss": 0.010551217805456231,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.25597539157721566,
                    "balanced_ce": 0.333828934621886,
                    "auc": 0.9431652908094666,
                    "mrr": 0.7611202870540827,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.197718631178707,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.5331439960885932,
                  "nuisance_loss": 0.008152324533848851,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.267952535603299,
                    "balanced_ce": 0.3227067830707441,
                    "auc": 0.9439040610678194,
                    "mrr": 0.768247220671175,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.1634980988593155,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_1/V3_NULL/rep_1/runs/A/cora/seed_1/V3_NULL/final.pt",
              "checkpoint_sha256": "03807fe607b94183789274887df230c6e1db7b1213bcad1e5734d9075752e482",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "fd2dfca4ecadbda559654d2fc82c221e6917481c5075627ab65bdfc0193ee5fd",
                  "permutation_hash": "dcf42368184771d3ff29ccdfc12ab112445d75b8bd075e1ac7db66346863f32d",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "cc2b6012de72c1674ced4180dba938cbe7d45595cef9420ae2a74ee096853526",
                  "permutation_hash": "7f52c729daec0f7a70798423d056dd4a890c92ea115ca44e88aabdd9dca68c06",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1ca9ec6d793ec74e90f884d39a8455d357b9a7d4583950db80e2049e748810d",
                  "permutation_hash": "b3e4aa3ee5d9c7b632606133ad0c98836f7c2a2c428a99339749d94939072744",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "edfda1fd9778b8506d4d89fa1c4aff4f3b2d0dba792c1189494107eac3cba232",
                  "permutation_hash": "ced89535c051d2a66e84903f9edc0c2117c2a31d22c60dd9a3d8c1996f754eab",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "817d97cadec2cda5aef33c9b287ea06ec5454aca7b665d71f578cc6b49c39969",
                  "permutation_hash": "d6db9c4d41fc6f8e398b7e4718320fb1ec43fb3c97f96906d39bd9f92f1810c1",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 73.4697265625,
              "wall_seconds": 5.202327929902822,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_NULL",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "109a969ddf72aa323692cbd1f097c8b97a7488d3b5e4ea74d2698bcff3867c01",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_SHUFFLE": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 1,
              "arm": "V3_SHUFFLE",
              "epochs": 5,
              "validation": {
                "ce": 0.2682588339992998,
                "balanced_ce": 0.322300184446196,
                "auc": 0.9438418944903064,
                "mrr": 0.768247220671175,
                "hits10": 0.9657794676806084,
                "hits20": 1.0,
                "mean_positive_rank": 2.1634980988593155,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.3681181305400022,
                "balanced_ce": 0.3311185101232907,
                "auc": 0.9405477887492952,
                "mrr": 0.7548883817469969,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.2623574144486693,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.6576519277360704,
                  "nuisance_loss": 0.03890437136093775,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35832845192913915,
                    "balanced_ce": 0.3288330335621152,
                    "auc": 0.9405044167184722,
                    "mrr": 0.7548883817469969,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2623574144486693,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.6045776649757668,
                  "nuisance_loss": 0.02545984924115516,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.32640829675861793,
                    "balanced_ce": 0.3213826764420986,
                    "auc": 0.9407133253336033,
                    "mrr": 0.756488497709701,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2699619771863118,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.5771050640830288,
                  "nuisance_loss": 0.027908370105756652,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.27751240361506696,
                    "balanced_ce": 0.32243819237808796,
                    "auc": 0.9417484711359136,
                    "mrr": 0.7584873580903552,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.2395437262357416,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.5880482792854309,
                  "nuisance_loss": 0.03663146199175605,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.25566157228100067,
                    "balanced_ce": 0.33374086859944335,
                    "auc": 0.9432325174572423,
                    "mrr": 0.7611202870540827,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.197718631178707,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.5574043205490818,
                  "nuisance_loss": 0.032630483585375326,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.2682588339992998,
                    "balanced_ce": 0.322300184446196,
                    "auc": 0.9438418944903064,
                    "mrr": 0.768247220671175,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.1634980988593155,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_1/V3_SHUFFLE/rep_1/runs/A/cora/seed_1/V3_SHUFFLE/final.pt",
              "checkpoint_sha256": "ce498d9d4078c8cdb6159095c4c9d52da1ac40d2ec05945e3c3ac35f955275b6",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "fd2dfca4ecadbda559654d2fc82c221e6917481c5075627ab65bdfc0193ee5fd",
                  "permutation_hash": "dcf42368184771d3ff29ccdfc12ab112445d75b8bd075e1ac7db66346863f32d",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "cc2b6012de72c1674ced4180dba938cbe7d45595cef9420ae2a74ee096853526",
                  "permutation_hash": "7f52c729daec0f7a70798423d056dd4a890c92ea115ca44e88aabdd9dca68c06",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1ca9ec6d793ec74e90f884d39a8455d357b9a7d4583950db80e2049e748810d",
                  "permutation_hash": "b3e4aa3ee5d9c7b632606133ad0c98836f7c2a2c428a99339749d94939072744",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "edfda1fd9778b8506d4d89fa1c4aff4f3b2d0dba792c1189494107eac3cba232",
                  "permutation_hash": "ced89535c051d2a66e84903f9edc0c2117c2a31d22c60dd9a3d8c1996f754eab",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "817d97cadec2cda5aef33c9b287ea06ec5454aca7b665d71f578cc6b49c39969",
                  "permutation_hash": "d6db9c4d41fc6f8e398b7e4718320fb1ec43fb3c97f96906d39bd9f92f1810c1",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 90.6865234375,
              "wall_seconds": 9.628819296136498,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_SHUFFLE",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "60c205d8f3d46c8f1a9549cd8367885e4b19fb710e3b326a99cd92a81c8905aa",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            }
          }
        },
        {
          "seed": 2,
          "arms": {
            "V0": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 2,
              "arm": "A1",
              "epochs": 5,
              "validation": {
                "ce": 0.3719628856389891,
                "balanced_ce": 0.3446913004790586,
                "auc": 0.9299086295883995,
                "mrr": 0.7227126993812005,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.3802281368821294,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.5521600788352815,
                "balanced_ce": 0.47133897613525155,
                "auc": 0.8735134236435398,
                "mrr": 0.6188522953278867,
                "hits10": 0.908745247148289,
                "hits20": 0.9923954372623575,
                "mean_positive_rank": 3.5133079847908744,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.9542227100442956,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5424303931691369,
                    "balanced_ce": 0.4665165518659516,
                    "auc": 0.8753552892191588,
                    "mrr": 0.6229624670096306,
                    "hits10": 0.9049429657794676,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.4866920152091256,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9326030258779173,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5075509570382588,
                    "balanced_ce": 0.44788970576461085,
                    "auc": 0.882591912561986,
                    "mrr": 0.6307045186087317,
                    "hits10": 0.9163498098859315,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.3574144486692017,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.87359810979278,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.43540128753119156,
                    "balanced_ce": 0.4122403392572572,
                    "auc": 0.8966437276814757,
                    "mrr": 0.6455754563784087,
                    "hits10": 0.935361216730038,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.1102661596958177,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.8125368378780506,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.36390131910538215,
                    "balanced_ce": 0.37463926625604493,
                    "auc": 0.9149893738524483,
                    "mrr": 0.686648548958435,
                    "hits10": 0.9619771863117871,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.722433460076046,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.7227535181575351,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3719628856389891,
                    "balanced_ce": 0.3446913004790586,
                    "auc": 0.9299086295883995,
                    "mrr": 0.7227126993812005,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.3802281368821294,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_2/V0/rep_1/runs/A/cora/seed_2/A1/final.pt",
              "checkpoint_sha256": "5441bd6fff7059ac414c8dc25cb4b85769bf026c3c7287aed00a07045a726c1c",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b9397bee65686f80243116b7f3556004dd2f419909196a8a11b9edaa93ede1e0",
                  "permutation_hash": "65a736b7461b633ec186a215d18c9163c2c9ed7b2d15f56bf8fb3b5ee77aa164",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "95d67277ea8bf3b29ec0abcd00cabac51ad530e6c8751a2b4b1a8ea4c5944349",
                  "permutation_hash": "9f4fb249ed0a5069d09fca9e96d5015d2f9769e67ce42e2f68a76b76028e557a",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3ae5009c8051c91ac1235eac3ae2b5568a04730b9ae7773f028d5a3e6f26ba2f",
                  "permutation_hash": "8409917178fe0963d85e5fef5438d1d25ce453f0445ab33e00fb3ebb699891ae",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "5636666f2f4e17269e6ff9fc9ed52ef21eef2e468edee00c0c51b869b0fcf2fa",
                  "permutation_hash": "6d1c4f64e86f522e103d367b20374d95bafd519b60d198d645519b3e5e2c3c15",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a52526e9802cf9f4435c24ecb7ae9da78452a50d24834ecad31ccf51905b4419",
                  "permutation_hash": "680364e9b990f5875e82fab689a5124b63df617dc4df268208b497cd1b06795e",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 26385,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 73.2099609375,
              "wall_seconds": 3.0842038299888372,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V0",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "421b9b522014717d5cff79e17b4623e5f0228e993e4c55e301ccba005d8990ae",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "VRAW": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 2,
              "arm": "A2",
              "epochs": 5,
              "validation": {
                "ce": 0.3688954941692698,
                "balanced_ce": 0.339542813160539,
                "auc": 0.9321032543480461,
                "mrr": 0.7178533371549181,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.3422053231939164,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.5521600788352815,
                "balanced_ce": 0.47133897613525155,
                "auc": 0.8735134236435398,
                "mrr": 0.6188522953278867,
                "hits10": 0.908745247148289,
                "hits20": 0.9923954372623575,
                "mean_positive_rank": 3.5133079847908744,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.9542046763278819,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5421961742306922,
                    "balanced_ce": 0.4664136410499251,
                    "auc": 0.875447816218248,
                    "mrr": 0.6230512565470894,
                    "hits10": 0.9049429657794676,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.4790874524714828,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9321026029410185,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5051193083709742,
                    "balanced_ce": 0.4469410848339428,
                    "auc": 0.8831615319001287,
                    "mrr": 0.6325450734911118,
                    "hits10": 0.9163498098859315,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.3422053231939164,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.870901584625244,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.42667794779676227,
                    "balanced_ce": 0.40948789108141215,
                    "auc": 0.8983959577267273,
                    "mrr": 0.6457314337542475,
                    "hits10": 0.9391634980988594,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.068441064638783,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.8073697708271167,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35081088431042645,
                    "balanced_ce": 0.37112265362339547,
                    "auc": 0.9178569879570327,
                    "mrr": 0.6927701523233843,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.6692015209125475,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.716208142262918,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3688954941692698,
                    "balanced_ce": 0.339542813160539,
                    "auc": 0.9321032543480461,
                    "mrr": 0.7178533371549181,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.3422053231939164,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_2/VRAW/rep_1/runs/A/cora/seed_2/A2/final.pt",
              "checkpoint_sha256": "1da169d0a3736cfaa9c7fd058812666322e6d77d703f404da4b022c0f821d4c7",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b9397bee65686f80243116b7f3556004dd2f419909196a8a11b9edaa93ede1e0",
                  "permutation_hash": "65a736b7461b633ec186a215d18c9163c2c9ed7b2d15f56bf8fb3b5ee77aa164",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "95d67277ea8bf3b29ec0abcd00cabac51ad530e6c8751a2b4b1a8ea4c5944349",
                  "permutation_hash": "9f4fb249ed0a5069d09fca9e96d5015d2f9769e67ce42e2f68a76b76028e557a",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3ae5009c8051c91ac1235eac3ae2b5568a04730b9ae7773f028d5a3e6f26ba2f",
                  "permutation_hash": "8409917178fe0963d85e5fef5438d1d25ce453f0445ab33e00fb3ebb699891ae",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "5636666f2f4e17269e6ff9fc9ed52ef21eef2e468edee00c0c51b869b0fcf2fa",
                  "permutation_hash": "6d1c4f64e86f522e103d367b20374d95bafd519b60d198d645519b3e5e2c3c15",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a52526e9802cf9f4435c24ecb7ae9da78452a50d24834ecad31ccf51905b4419",
                  "permutation_hash": "680364e9b990f5875e82fab689a5124b63df617dc4df268208b497cd1b06795e",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 28481,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 88.99609375,
              "wall_seconds": 7.574841080699116,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "relation_shuffle_marginal_diagnostics": {
                "true_mean": [
                  1.4746884107589722,
                  0.009894992224872112,
                  1.485276460647583,
                  0.04562424123287201,
                  0.672724723815918,
                  0.0,
                  0.5222249031066895,
                  0.6292884349822998,
                  0.7354507446289062,
                  2.1606764793395996,
                  0.7744203209877014,
                  0.6833678483963013,
                  3.1280956268310547,
                  1.655272364616394,
                  1.9706752300262451,
                  0.08087576925754547,
                  2.139251232147217,
                  0.04078461602330208,
                  2.046546459197998,
                  0.10951456427574158,
                  0.9290466904640198,
                  0.0,
                  0.7532022595405579,
                  0.855019211769104,
                  1.1419062614440918,
                  3.0358901023864746,
                  1.0373494625091553,
                  0.9781513810157776,
                  4.366367340087891,
                  2.329211473464966,
                  2.8953757286071777,
                  0.19758248329162598
                ],
                "shuffled_mean": [
                  1.4977586269378662,
                  0.008057561703026295,
                  1.503514289855957,
                  0.04695650562644005,
                  0.6816349029541016,
                  0.0,
                  0.5329471230506897,
                  0.6326122283935547,
                  0.7510192394256592,
                  2.198484420776367,
                  0.7893484234809875,
                  0.700286328792572,
                  3.1776750087738037,
                  1.6752903461456299,
                  2.000976800918579,
                  0.07984112948179245,
                  2.2109501361846924,
                  0.03954565152525902,
                  2.0941708087921143,
                  0.11569491773843765,
                  0.9545770883560181,
                  0.0,
                  0.7850448489189148,
                  0.8724084496498108,
                  1.1947453022003174,
                  3.1295979022979736,
                  1.070267677307129,
                  1.020517110824585,
                  4.495173454284668,
                  2.386366367340088,
                  2.986973762512207,
                  0.20534811913967133
                ],
                "true_std": [
                  0.510877788066864,
                  0.020721662789583206,
                  0.4944142699241638,
                  0.03879062831401825,
                  0.23084793984889984,
                  0.0,
                  0.17871485650539398,
                  0.20811313390731812,
                  0.273528128862381,
                  0.728858232498169,
                  0.25664153695106506,
                  0.23207326233386993,
                  1.045560359954834,
                  0.5615070462226868,
                  0.6963508129119873,
                  0.056284137070178986,
                  0.9163860082626343,
                  0.055333588272333145,
                  0.8000664710998535,
                  0.06713275611400604,
                  0.3576373755931854,
                  0.0,
                  0.324499249458313,
                  0.32508817315101624,
                  0.5355955362319946,
                  1.2153441905975342,
                  0.3895966410636902,
                  0.4086291491985321,
                  1.7535933256149292,
                  0.9571885466575623,
                  1.265459418296814,
                  0.13055643439292908
                ],
                "shuffled_std": [
                  0.47127068042755127,
                  0.016910502687096596,
                  0.4561965763568878,
                  0.03635597229003906,
                  0.21190935373306274,
                  0.0,
                  0.16461047530174255,
                  0.1927134096622467,
                  0.25352242588996887,
                  0.6734588742256165,
                  0.23767510056495667,
                  0.21559937298297882,
                  0.9683456420898438,
                  0.5153103470802307,
                  0.6471595764160156,
                  0.05270227789878845,
                  0.8887659311294556,
                  0.05395141988992691,
                  0.7633321285247803,
                  0.06438958644866943,
                  0.3399435877799988,
                  0.0,
                  0.3152214288711548,
                  0.3122844099998474,
                  0.5247156620025635,
                  1.1685129404067993,
                  0.37074071168899536,
                  0.39721980690956116,
                  1.6904454231262207,
                  0.916812002658844,
                  1.2305372953414917,
                  0.12739142775535583
                ],
                "mean_absolute_standardized_mean_shift": 0.056519847363233566,
                "changed_candidate_fraction": 0.946586999818939,
                "marginals_exactly_preserved": false,
                "donors": "matched training candidates; no labels used",
                "quantiles_true": [
                  [
                    1.0025255680084229,
                    0.0,
                    1.0600367784500122,
                    0.0,
                    0.449058473110199,
                    0.0,
                    0.36936897635459903,
                    0.4678679406642914,
                    0.4528277695178986,
                    1.5074543714523316,
                    0.5575359582901002,
                    0.46844752430915837,
                    2.23523006439209,
                    1.1666741847991944,
                    1.3128070831298828,
                    0.005175976362079383,
                    1.2002936601638794,
                    0.0,
                    1.267234444618225,
                    0.0,
                    0.5510935425758362,
                    0.0,
                    0.43849526047706605,
                    0.5521630644798279,
                    0.5572278261184693,
                    1.8015414714813234,
                    0.654338252544403,
                    0.5578385353088379,
                    2.6369848728179934,
                    1.393428421020508,
                    1.6069640159606935,
                    0.024790759757161156
                  ],
                  [
                    1.5425074100494385,
                    0.0008027663570828736,
                    1.5620969533920288,
                    0.038253434002399445,
                    0.7115437388420105,
                    0.0,
                    0.5451940894126892,
                    0.6580514311790466,
                    0.7646082043647766,
                    2.276134490966797,
                    0.8146458864212036,
                    0.7202426791191101,
                    3.2831411361694336,
                    1.7313852310180664,
                    2.05124568939209,
                    0.07597606629133224,
                    2.1216070652008057,
                    0.011306408792734146,
                    2.0663232803344727,
                    0.11191046237945557,
                    0.9508461952209473,
                    0.0,
                    0.7419319152832031,
                    0.8635113835334778,
                    1.1253657341003418,
                    3.0552799701690674,
                    1.0563682317733765,
                    0.9842367768287659,
                    4.367671966552734,
                    2.3186848163604736,
                    2.848170280456543,
                    0.18154801428318024
                  ],
                  [
                    1.998860788345337,
                    0.030377440527081502,
                    1.964805245399475,
                    0.09976817220449449,
                    0.9022394895553589,
                    0.0,
                    0.7028382420539856,
                    0.8293301939964295,
                    1.0361343860626222,
                    2.8882936000823975,
                    1.0246375322341919,
                    0.9128747582435608,
                    4.157242965698242,
                    2.2120218753814695,
                    2.7054636955261233,
                    0.15693107843399048,
                    3.281517839431763,
                    0.1237576335668564,
                    3.1101995468139654,
                    0.19535296261310578,
                    1.3761767148971558,
                    0.0,
                    1.153577446937561,
                    1.272289252281189,
                    1.79922194480896,
                    4.539912700653076,
                    1.4934477806091309,
                    1.4527708530426025,
                    6.559120559692384,
                    3.628761148452759,
                    4.553223800659181,
                    0.3858427703380585
                  ]
                ],
                "quantiles_shuffled": [
                  [
                    1.0998975038528442,
                    0.0,
                    1.143488383293152,
                    0.0008321760687977076,
                    0.486551570892334,
                    0.0,
                    0.3984006941318512,
                    0.49254884719848635,
                    0.5058281421661377,
                    1.624635910987854,
                    0.602740490436554,
                    0.5199626922607422,
                    2.393222618103027,
                    1.26456880569458,
                    1.4324971437454224,
                    0.009935570880770683,
                    1.3616516590118408,
                    0.0,
                    1.3988327026367189,
                    0.007917848229408268,
                    0.627628493309021,
                    0.0,
                    0.4830124616622925,
                    0.5963505029678345,
                    0.659407925605774,
                    2.027462959289551,
                    0.726815938949585,
                    0.6395188689231873,
                    2.946192741394043,
                    1.5405007600784302,
                    1.8160449981689453,
                    0.04347580522298818
                  ],
                  [
                    1.5554546117782593,
                    0.0007031089626252651,
                    1.5654096603393555,
                    0.04146897420287132,
                    0.7152467966079712,
                    0.0,
                    0.5556640625,
                    0.6513332724571228,
                    0.7764675617218018,
                    2.2939157485961914,
                    0.8204843401908875,
                    0.7319105267524719,
                    3.2945053577423096,
                    1.7379904985427856,
                    2.0649919509887695,
                    0.07420817762613297,
                    2.179211139678955,
                    0.013322527520358562,
                    2.0906083583831787,
                    0.11841201782226562,
                    0.9666668176651001,
                    0.0,
                    0.7720913887023926,
                    0.8681694865226746,
                    1.172728419303894,
                    3.1252541542053223,
                    1.085974097251892,
                    1.0171196460723877,
                    4.4627580642700195,
                    2.3439416885375977,
                    2.909733772277832,
                    0.188542902469635
                  ],
                  [
                    1.9662187099456787,
                    0.024413074553012854,
                    1.9341965913772583,
                    0.09774064719676971,
                    0.8817765831947327,
                    0.0,
                    0.6956623911857607,
                    0.8141629099845886,
                    1.0158755779266357,
                    2.8439667701721194,
                    1.0169297695159913,
                    0.9046001434326172,
                    4.115593338012696,
                    2.1811317443847655,
                    2.6535136699676514,
                    0.15334490239620213,
                    3.3312788963317876,
                    0.11772094666957855,
                    3.143582344055176,
                    0.19725987315177917,
                    1.3871510028839111,
                    0.0,
                    1.1738145351409912,
                    1.2825263261795044,
                    1.8654216527938843,
                    4.589175319671631,
                    1.5052205324172974,
                    1.499856948852539,
                    6.643453598022461,
                    3.6349992752075195,
                    4.619187259674073,
                    0.38681167364120483
                  ]
                ]
              },
              "variant": "VRAW",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "41040567fb08c0acab213a755280637d7102ee09c1bac716a8a5e09e67bfc9ca",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V1": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 2,
              "arm": "V1",
              "epochs": 5,
              "validation": {
                "ce": 0.3682936422795076,
                "balanced_ce": 0.33682449615884624,
                "auc": 0.9331311714785526,
                "mrr": 0.7198915503148043,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.326996197718631,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.5521600788352815,
                "balanced_ce": 0.47133897613525155,
                "auc": 0.8735134236435398,
                "mrr": 0.6188522953278867,
                "hits10": 0.908745247148289,
                "hits20": 0.9923954372623575,
                "mean_positive_rank": 3.5133079847908744,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.0038978391223483,
                  "nuisance_loss": 0.04970227678616842,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5421032529917201,
                    "balanced_ce": 0.46643165950123255,
                    "auc": 0.8754145643279504,
                    "mrr": 0.6230303648912168,
                    "hits10": 0.9049429657794676,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.482889733840304,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.966470965632686,
                  "nuisance_loss": 0.03417882992437592,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5058765220768939,
                    "balanced_ce": 0.44730079076512874,
                    "auc": 0.8830025011204442,
                    "mrr": 0.6306439328067012,
                    "hits10": 0.9163498098859315,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.346007604562738,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9402220602388734,
                  "nuisance_loss": 0.06820376300149493,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.42989386896263143,
                    "balanced_ce": 0.4104750870907038,
                    "auc": 0.8979904292385317,
                    "mrr": 0.6458581764665415,
                    "hits10": 0.9391634980988594,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.0722433460076046,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 1.0178907403239497,
                  "nuisance_loss": 0.20886615470603662,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3532864790598373,
                    "balanced_ce": 0.370887410065908,
                    "auc": 0.9177926527779786,
                    "mrr": 0.6936816299458886,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.661596958174905,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.38097639437075,
                  "nuisance_loss": 0.6644564767678578,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3682936422795076,
                    "balanced_ce": 0.33682449615884624,
                    "auc": 0.9331311714785526,
                    "mrr": 0.7198915503148043,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.326996197718631,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_2/V1/rep_1/runs/A/cora/seed_2/V1/final.pt",
              "checkpoint_sha256": "2e70dbfd63c6cf053bef709f51e5eb9814ce514075f7ca53528586ea55b79528",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b9397bee65686f80243116b7f3556004dd2f419909196a8a11b9edaa93ede1e0",
                  "permutation_hash": "65a736b7461b633ec186a215d18c9163c2c9ed7b2d15f56bf8fb3b5ee77aa164",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "95d67277ea8bf3b29ec0abcd00cabac51ad530e6c8751a2b4b1a8ea4c5944349",
                  "permutation_hash": "9f4fb249ed0a5069d09fca9e96d5015d2f9769e67ce42e2f68a76b76028e557a",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3ae5009c8051c91ac1235eac3ae2b5568a04730b9ae7773f028d5a3e6f26ba2f",
                  "permutation_hash": "8409917178fe0963d85e5fef5438d1d25ce453f0445ab33e00fb3ebb699891ae",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "5636666f2f4e17269e6ff9fc9ed52ef21eef2e468edee00c0c51b869b0fcf2fa",
                  "permutation_hash": "6d1c4f64e86f522e103d367b20374d95bafd519b60d198d645519b3e5e2c3c15",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a52526e9802cf9f4435c24ecb7ae9da78452a50d24834ecad31ccf51905b4419",
                  "permutation_hash": "680364e9b990f5875e82fab689a5124b63df617dc4df268208b497cd1b06795e",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 39841,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 89.13232421875,
              "wall_seconds": 7.614611477125436,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V1",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "03e319ff40fd97cdb25bb107388a7b1f2099c5346689099add4314b538256f0e",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V2": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 2,
              "arm": "V2",
              "epochs": 5,
              "validation": {
                "ce": 0.39225215076380837,
                "balanced_ce": 0.3424285302658426,
                "auc": 0.9311505154042996,
                "mrr": 0.7192388089608776,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.3802281368821294,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.5521600788352815,
                "balanced_ce": 0.47133897613525155,
                "auc": 0.8735134236435398,
                "mrr": 0.6188522953278867,
                "hits10": 0.908745247148289,
                "hits20": 0.9923954372623575,
                "mean_positive_rank": 3.5133079847908744,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.0038674915278398,
                  "nuisance_loss": 0.05017254398100906,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5345692455966923,
                    "balanced_ce": 0.4652193578320235,
                    "auc": 0.8756881695557258,
                    "mrr": 0.6229984470836335,
                    "hits10": 0.9049429657794676,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.482889733840304,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9696471404146264,
                  "nuisance_loss": 0.03934725125630697,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.48867706899295515,
                    "balanced_ce": 0.4447672358948366,
                    "auc": 0.8843484798103195,
                    "mrr": 0.6312781407295468,
                    "hits10": 0.9239543726235742,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.3155893536121672,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9580728676584033,
                  "nuisance_loss": 0.08908578339550229,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.39973802845914586,
                    "balanced_ce": 0.4067082920997444,
                    "auc": 0.9014305541499805,
                    "mrr": 0.6495890057034096,
                    "hits10": 0.9467680608365019,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.0456273764258555,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 1.097757593349174,
                  "nuisance_loss": 0.2885465163875509,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.32858853221983336,
                    "balanced_ce": 0.3687059683437405,
                    "auc": 0.9196793361187816,
                    "mrr": 0.6904334628193944,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.6387832699619773,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.291333587081344,
                  "nuisance_loss": 0.5723185671700372,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.39225215076380837,
                    "balanced_ce": 0.3424285302658426,
                    "auc": 0.9311505154042996,
                    "mrr": 0.7192388089608776,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.3802281368821294,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_2/V2/rep_1/runs/A/cora/seed_2/V2/final.pt",
              "checkpoint_sha256": "a5516ab7557793edcbe16872d7982640f79f016370ab83e0c2cad77afc9af690",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b9397bee65686f80243116b7f3556004dd2f419909196a8a11b9edaa93ede1e0",
                  "permutation_hash": "65a736b7461b633ec186a215d18c9163c2c9ed7b2d15f56bf8fb3b5ee77aa164",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "95d67277ea8bf3b29ec0abcd00cabac51ad530e6c8751a2b4b1a8ea4c5944349",
                  "permutation_hash": "9f4fb249ed0a5069d09fca9e96d5015d2f9769e67ce42e2f68a76b76028e557a",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3ae5009c8051c91ac1235eac3ae2b5568a04730b9ae7773f028d5a3e6f26ba2f",
                  "permutation_hash": "8409917178fe0963d85e5fef5438d1d25ce453f0445ab33e00fb3ebb699891ae",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "5636666f2f4e17269e6ff9fc9ed52ef21eef2e468edee00c0c51b869b0fcf2fa",
                  "permutation_hash": "6d1c4f64e86f522e103d367b20374d95bafd519b60d198d645519b3e5e2c3c15",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a52526e9802cf9f4435c24ecb7ae9da78452a50d24834ecad31ccf51905b4419",
                  "permutation_hash": "680364e9b990f5875e82fab689a5124b63df617dc4df268208b497cd1b06795e",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 40930,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 89.14892578125,
              "wall_seconds": 7.459068119060248,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V2",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "26b18f14b11ee7c06072adaf9d5a936c3af7a55411b0c0fad4345c01060fde75",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 2,
              "arm": "V3",
              "epochs": 5,
              "validation": {
                "ce": 0.38314762798329405,
                "balanced_ce": 0.33948246842870566,
                "auc": 0.9324632422038773,
                "mrr": 0.7168180395416738,
                "hits10": 0.973384030418251,
                "hits20": 1.0,
                "mean_positive_rank": 2.3422053231939164,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.5521600788352815,
                "balanced_ce": 0.47133897613525155,
                "auc": 0.8735134236435398,
                "mrr": 0.6188522953278867,
                "hits10": 0.908745247148289,
                "hits20": 0.9923954372623575,
                "mean_positive_rank": 3.5133079847908744,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.0041855087986697,
                  "nuisance_loss": 0.05005416819066912,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5411598019149438,
                    "balanced_ce": 0.46619897492662055,
                    "auc": 0.8754593820931342,
                    "mrr": 0.6230303648912168,
                    "hits10": 0.9049429657794676,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.482889733840304,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9682752379664669,
                  "nuisance_loss": 0.03669443498882982,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5027349785147458,
                    "balanced_ce": 0.4463864307436829,
                    "auc": 0.8833715248160303,
                    "mrr": 0.6309851631859542,
                    "hits10": 0.9163498098859315,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.338403041825095,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9405370376728198,
                  "nuisance_loss": 0.07081491624315579,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.4225783456281819,
                    "balanced_ce": 0.4083893112997259,
                    "auc": 0.8990335265798262,
                    "mrr": 0.6464828369771336,
                    "hits10": 0.9391634980988594,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.0722433460076046,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 1.0194507704840767,
                  "nuisance_loss": 0.21238021524967968,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3440223009653618,
                    "balanced_ce": 0.3698965183845243,
                    "auc": 0.9185704578640721,
                    "mrr": 0.6915903751930369,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.661596958174905,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.3124996909388786,
                  "nuisance_loss": 0.5934382522547687,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.38314762798329405,
                    "balanced_ce": 0.33948246842870566,
                    "auc": 0.9324632422038773,
                    "mrr": 0.7168180395416738,
                    "hits10": 0.973384030418251,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.3422053231939164,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_2/V3/rep_1/runs/A/cora/seed_2/V3/final.pt",
              "checkpoint_sha256": "ed54293513c3eea04cebb7766955a7e56608ff1127df3b9c114cb6d279a140ef",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b9397bee65686f80243116b7f3556004dd2f419909196a8a11b9edaa93ede1e0",
                  "permutation_hash": "65a736b7461b633ec186a215d18c9163c2c9ed7b2d15f56bf8fb3b5ee77aa164",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "95d67277ea8bf3b29ec0abcd00cabac51ad530e6c8751a2b4b1a8ea4c5944349",
                  "permutation_hash": "9f4fb249ed0a5069d09fca9e96d5015d2f9769e67ce42e2f68a76b76028e557a",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3ae5009c8051c91ac1235eac3ae2b5568a04730b9ae7773f028d5a3e6f26ba2f",
                  "permutation_hash": "8409917178fe0963d85e5fef5438d1d25ce453f0445ab33e00fb3ebb699891ae",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "5636666f2f4e17269e6ff9fc9ed52ef21eef2e468edee00c0c51b869b0fcf2fa",
                  "permutation_hash": "6d1c4f64e86f522e103d367b20374d95bafd519b60d198d645519b3e5e2c3c15",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a52526e9802cf9f4435c24ecb7ae9da78452a50d24834ecad31ccf51905b4419",
                  "permutation_hash": "680364e9b990f5875e82fab689a5124b63df617dc4df268208b497cd1b06795e",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 89.12353515625,
              "wall_seconds": 6.433396020904183,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "587bfa4ea45ebe340895ed75295db59d19bb5c36623c577ede0bde282897852d",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_NULL": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 2,
              "arm": "V3_NULL",
              "epochs": 5,
              "validation": {
                "ce": 0.37180783916957616,
                "balanced_ce": 0.34334039753078316,
                "auc": 0.9301001893912012,
                "mrr": 0.7227126993812005,
                "hits10": 0.9695817490494296,
                "hits20": 1.0,
                "mean_positive_rank": 2.3802281368821294,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.5521600788352815,
                "balanced_ce": 0.47133897613525155,
                "auc": 0.8735134236435398,
                "mrr": 0.6188522953278867,
                "hits10": 0.908745247148289,
                "hits20": 0.9923954372623575,
                "mean_positive_rank": 3.5133079847908744,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.9984267000798827,
                  "nuisance_loss": 0.044271586117921057,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5414632984621811,
                    "balanced_ce": 0.46629154031029885,
                    "auc": 0.8754001069843426,
                    "mrr": 0.6230303648912168,
                    "hits10": 0.9049429657794676,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.482889733840304,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9503671659363641,
                  "nuisance_loss": 0.01845227240550297,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5042406542771615,
                    "balanced_ce": 0.44693809530184103,
                    "auc": 0.8828608191530888,
                    "mrr": 0.6308765265754164,
                    "hits10": 0.9163498098859315,
                    "hits20": 0.9961977186311787,
                    "mean_positive_rank": 3.3574144486692017,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.883966640189842,
                  "nuisance_loss": 0.01239485038375413,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.4291268029125117,
                    "balanced_ce": 0.41062771367419937,
                    "auc": 0.8971533490436467,
                    "mrr": 0.6462770678214651,
                    "hits10": 0.935361216730038,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.102661596958175,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.8295128257186324,
                  "nuisance_loss": 0.018729013580552956,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.35899544211596673,
                    "balanced_ce": 0.3734256477075941,
                    "auc": 0.9154585146525178,
                    "mrr": 0.6879159760813753,
                    "hits10": 0.9619771863117871,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.714828897338403,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.730606421276375,
                  "nuisance_loss": 0.008812833025499626,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.37180783916957616,
                    "balanced_ce": 0.34334039753078316,
                    "auc": 0.9301001893912012,
                    "mrr": 0.7227126993812005,
                    "hits10": 0.9695817490494296,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.3802281368821294,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_2/V3_NULL/rep_1/runs/A/cora/seed_2/V3_NULL/final.pt",
              "checkpoint_sha256": "674890369f83758d2705c3165a9df3f855e46953b65232a28d2f1b3895fbcd45",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b9397bee65686f80243116b7f3556004dd2f419909196a8a11b9edaa93ede1e0",
                  "permutation_hash": "65a736b7461b633ec186a215d18c9163c2c9ed7b2d15f56bf8fb3b5ee77aa164",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "95d67277ea8bf3b29ec0abcd00cabac51ad530e6c8751a2b4b1a8ea4c5944349",
                  "permutation_hash": "9f4fb249ed0a5069d09fca9e96d5015d2f9769e67ce42e2f68a76b76028e557a",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3ae5009c8051c91ac1235eac3ae2b5568a04730b9ae7773f028d5a3e6f26ba2f",
                  "permutation_hash": "8409917178fe0963d85e5fef5438d1d25ce453f0445ab33e00fb3ebb699891ae",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "5636666f2f4e17269e6ff9fc9ed52ef21eef2e468edee00c0c51b869b0fcf2fa",
                  "permutation_hash": "6d1c4f64e86f522e103d367b20374d95bafd519b60d198d645519b3e5e2c3c15",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a52526e9802cf9f4435c24ecb7ae9da78452a50d24834ecad31ccf51905b4419",
                  "permutation_hash": "680364e9b990f5875e82fab689a5124b63df617dc4df268208b497cd1b06795e",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 73.646484375,
              "wall_seconds": 4.37933649495244,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_NULL",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "4f4a2bca5443d0d097fa556b1d1d338c7cbcb935abcc89a6512414d25f8c8f29",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_SHUFFLE": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "cora",
              "seed": 2,
              "arm": "V3_SHUFFLE",
              "epochs": 5,
              "validation": {
                "ce": 0.3807907605184546,
                "balanced_ce": 0.3399000221097854,
                "auc": 0.9319124174124245,
                "mrr": 0.7214262132037798,
                "hits10": 0.9657794676806084,
                "hits20": 1.0,
                "mean_positive_rank": 2.376425855513308,
                "queries": 263,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.5521600788352815,
                "balanced_ce": 0.47133897613525155,
                "auc": 0.8735134236435398,
                "mrr": 0.6188522953278867,
                "hits10": 0.908745247148289,
                "hits20": 0.9923954372623575,
                "mean_positive_rank": 3.5133079847908744,
                "queries": 263,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 1.0041190606576424,
                  "nuisance_loss": 0.04998693049505904,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5411931820022526,
                    "balanced_ce": 0.4662115717063982,
                    "auc": 0.8754528762885107,
                    "mrr": 0.6230512565470894,
                    "hits10": 0.9049429657794676,
                    "hits20": 0.9923954372623575,
                    "mean_positive_rank": 3.4790874524714828,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.9669327426839759,
                  "nuisance_loss": 0.03531574637249664,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.5028336154606777,
                    "balanced_ce": 0.44643282604277823,
                    "auc": 0.8833075510705664,
                    "mrr": 0.6309145713803215,
                    "hits10": 0.9163498098859315,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.349809885931559,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.9362154845838194,
                  "nuisance_loss": 0.06634504651581798,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.42296992814248635,
                    "balanced_ce": 0.40855903572347785,
                    "auc": 0.8988629299252556,
                    "mrr": 0.6465077328670484,
                    "hits10": 0.9391634980988594,
                    "hits20": 1.0,
                    "mean_positive_rank": 3.064638783269962,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 1.009207370104613,
                  "nuisance_loss": 0.20164256542921066,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3441748073404983,
                    "balanced_ce": 0.37033459613128455,
                    "auc": 0.9182025184692565,
                    "mrr": 0.692136945226299,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.665399239543726,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.3103346383130108,
                  "nuisance_loss": 0.5900444068290568,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.3807907605184546,
                    "balanced_ce": 0.3399000221097854,
                    "auc": 0.9319124174124245,
                    "mrr": 0.7214262132037798,
                    "hits10": 0.9657794676806084,
                    "hits20": 1.0,
                    "mean_positive_rank": 2.376425855513308,
                    "queries": 263,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/cora/seed_2/V3_SHUFFLE/rep_1/runs/A/cora/seed_2/V3_SHUFFLE/final.pt",
              "checkpoint_sha256": "fdb52b3df5a21c18b7c8e5b3cabe9afbe6c4de97c3d4f6f3d54ca179c421e715",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "b9397bee65686f80243116b7f3556004dd2f419909196a8a11b9edaa93ede1e0",
                  "permutation_hash": "65a736b7461b633ec186a215d18c9163c2c9ed7b2d15f56bf8fb3b5ee77aa164",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "95d67277ea8bf3b29ec0abcd00cabac51ad530e6c8751a2b4b1a8ea4c5944349",
                  "permutation_hash": "9f4fb249ed0a5069d09fca9e96d5015d2f9769e67ce42e2f68a76b76028e557a",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "3ae5009c8051c91ac1235eac3ae2b5568a04730b9ae7773f028d5a3e6f26ba2f",
                  "permutation_hash": "8409917178fe0963d85e5fef5438d1d25ce453f0445ab33e00fb3ebb699891ae",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "5636666f2f4e17269e6ff9fc9ed52ef21eef2e468edee00c0c51b869b0fcf2fa",
                  "permutation_hash": "6d1c4f64e86f522e103d367b20374d95bafd519b60d198d645519b3e5e2c3c15",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a52526e9802cf9f4435c24ecb7ae9da78452a50d24834ecad31ccf51905b4419",
                  "permutation_hash": "680364e9b990f5875e82fab689a5124b63df617dc4df268208b497cd1b06795e",
                  "retained_train_pairs": 3456,
                  "official_floor_batch_tail": 1032,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 830212,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 89.5,
              "wall_seconds": 9.208691041916609,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_SHUFFLE",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "0da616360335dc92110ba76f5812b0609d60a9dc49491cc578c5f1e6dc1f45b3",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            }
          }
        }
      ],
      "effects": {
        "V1_vs_V0": {
          "ce": {
            "mean": 0.002102010567222793,
            "median": 0.002108518839345208,
            "std": 0.0015704970424130695,
            "wins": 3,
            "per_seed": [
              0.002108518839345208,
              0.0005282695028416828,
              0.003669243359481489
            ]
          },
          "mrr": {
            "mean": 0.000576571013833386,
            "median": -0.0017849598648077558,
            "std": 0.005014494064291239,
            "wins": 1,
            "per_seed": [
              0.006335821972704103,
              -0.0017849598648077558,
              -0.002821149066396189
            ]
          },
          "hits10": {
            "mean": 0.0012674271229404417,
            "median": 0.0,
            "std": 0.002195248171823691,
            "wins": 1,
            "per_seed": [
              0.0,
              0.0038022813688213253,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.0019088512676681175,
            "median": 0.002196070494007496,
            "std": 0.001478375845251648,
            "wins": 3,
            "per_seed": [
              0.002196070494007496,
              0.00030794141884371573,
              0.003222541890153141
            ]
          }
        },
        "V1_vs_VRAW": {
          "ce": {
            "mean": -0.00021532111026114262,
            "median": 0.0005082165575390207,
            "std": 0.0013351156936082318,
            "wins": 2,
            "per_seed": [
              0.0005082165575390207,
              -0.0017560317780846435,
              0.000601851889762195
            ]
          },
          "mrr": {
            "mean": 0.0004352692090334731,
            "median": 0.000279135735409497,
            "std": 0.001530860465258121,
            "wins": 2,
            "per_seed": [
              -0.0010115412681953595,
              0.000279135735409497,
              0.002038213159886282
            ]
          },
          "hits10": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.0004860077009451273,
            "median": 0.0005638364006999019,
            "std": 0.0005847215086181713,
            "wins": 2,
            "per_seed": [
              0.0005638364006999019,
              -0.00013373042837105942,
              0.0010279171305065393
            ]
          }
        },
        "V2_vs_V0": {
          "ce": {
            "mean": -0.0033871122438751677,
            "median": -0.001905102120850155,
            "std": 0.016212031468791317,
            "wins": 1,
            "per_seed": [
              0.012033030514043919,
              -0.001905102120850155,
              -0.020289265124819267
            ]
          },
          "mrr": {
            "mean": 3.658201768249233e-05,
            "median": -6.337135614697953e-05,
            "std": 0.003561501225445526,
            "wins": 1,
            "per_seed": [
              0.0036470078295174346,
              -6.337135614697953e-05,
              -0.003473890420322978
            ]
          },
          "hits10": {
            "mean": -0.0012674271229404048,
            "median": 0.0,
            "std": 0.002195248171823627,
            "wins": 0,
            "per_seed": [
              0.0,
              -0.0038022813688212143,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.0010339410236762658,
            "median": 0.0012418858159001234,
            "std": 0.0011130615640652492,
            "wins": 2,
            "per_seed": [
              0.0020283653081581976,
              -0.00016842805302952346,
              0.0012418858159001234
            ]
          }
        },
        "V2_vs_VRAW": {
          "ce": {
            "mean": -0.005704443921359104,
            "median": -0.004189403401776481,
            "std": 0.01694556409727861,
            "wins": 1,
            "per_seed": [
              0.010432728232237731,
              -0.004189403401776481,
              -0.02335665659453856
            ]
          },
          "mrr": {
            "mean": -0.00010471978711742065,
            "median": 0.0013854718059594928,
            "std": 0.0031290702369091788,
            "wins": 2,
            "per_seed": [
              -0.003700355411382028,
              0.0020007242440702733,
              0.0013854718059594928
            ]
          },
          "hits10": {
            "mean": -0.0025348542458808465,
            "median": 0.0,
            "std": 0.004390496343647318,
            "wins": 0,
            "per_seed": [
              0.0,
              -0.0076045627376425395,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": -0.0003889025430467245,
            "median": -0.0006100999002442986,
            "std": 0.0007011126010219918,
            "wins": 1,
            "per_seed": [
              0.00039613121485060354,
              -0.0006100999002442986,
              -0.0009527389437464784
            ]
          }
        },
        "V3_vs_V0": {
          "ce": {
            "mean": -0.00394665204873514,
            "median": -0.0006770510034229127,
            "std": 0.006278102780766594,
            "wins": 1,
            "per_seed": [
              2.1837201522434402e-05,
              -0.0006770510034229127,
              -0.011184742344304943
            ]
          },
          "mrr": {
            "mean": -0.0015968892394747265,
            "median": 1.8243269193973788e-05,
            "std": 0.0037600553373966943,
            "wins": 2,
            "per_seed": [
              0.0010857488519085967,
              1.8243269193973788e-05,
              -0.00589465983952675
            ]
          },
          "hits10": {
            "mean": 3.700743415417188e-17,
            "median": 0.0,
            "std": 0.0038022813688212698,
            "wins": 1,
            "per_seed": [
              0.0,
              -0.0038022813688212143,
              0.0038022813688213253
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.0014929616832201804,
            "median": 0.0019604157932020527,
            "std": 0.0013571621636902678,
            "wins": 2,
            "per_seed": [
              0.0019604157932020527,
              -3.614335901935828e-05,
              0.002554612615477847
            ]
          }
        },
        "V3_vs_VRAW": {
          "ce": {
            "mean": -0.006263983726219076,
            "median": -0.002961352284349239,
            "std": 0.00695240969907328,
            "wins": 0,
            "per_seed": [
              -0.001578465080283753,
              -0.002961352284349239,
              -0.014252133814024237
            ]
          },
          "mrr": {
            "mean": -0.0017381910442746396,
            "median": -0.0010352976132442793,
            "std": 0.004216151488755942,
            "wins": 1,
            "per_seed": [
              -0.006261614388990866,
              0.0020823388694112266,
              -0.0010352976132442793
            ]
          },
          "hits10": {
            "mean": -0.0012674271229404048,
            "median": 0.0,
            "std": 0.005808080728714615,
            "wins": 1,
            "per_seed": [
              0.0,
              -0.0076045627376425395,
              0.0038022813688213253
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 7.011811649719017e-05,
            "median": 0.00032818169989445867,
            "std": 0.0004747905880579462,
            "wins": 2,
            "per_seed": [
              0.00032818169989445867,
              -0.00047781520623413343,
              0.00035998785583124526
            ]
          }
        },
        "V3_vs_V3_NULL": {
          "ce": {
            "mean": -0.0045868779821466865,
            "median": -0.00220093901684415,
            "std": 0.005931481801627761,
            "wins": 0,
            "per_seed": [
              -0.00220093901684415,
              -0.00021990611587802134,
              -0.011339788813717888
            ]
          },
          "mrr": {
            "mean": -0.0016869625234643786,
            "median": 5.280946345598281e-05,
            "std": 0.0036621154201016116,
            "wins": 2,
            "per_seed": [
              0.0007809628056776319,
              5.280946345598281e-05,
              -0.00589465983952675
            ]
          },
          "hits10": {
            "mean": 0.0012674271229404417,
            "median": 0.0,
            "std": 0.002195248171823691,
            "wins": 1,
            "per_seed": [
              0.0,
              0.0,
              0.0038022813688213253
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.0012847759352695072,
            "median": 0.0015071780711010119,
            "std": 0.0012049708772103743,
            "wins": 2,
            "per_seed": [
              0.0015071780711010119,
              -1.5903077968615342e-05,
              0.002363052812676125
            ]
          }
        },
        "V3_vs_V3_SHUFFLE": {
          "ce": {
            "mean": -0.0006320099562976966,
            "median": 8.639228012274902e-05,
            "std": 0.001500697739860933,
            "wins": 2,
            "per_seed": [
              0.00037444531582359053,
              8.639228012274902e-05,
              -0.0023568674648394294
            ]
          },
          "mrr": {
            "mean": -0.0013901210438249656,
            "median": 5.280946345598281e-05,
            "std": 0.002791860456024676,
            "wins": 2,
            "per_seed": [
              0.00038500106717509475,
              5.280946345598281e-05,
              -0.004608173662105974
            ]
          },
          "hits10": {
            "mean": 0.0012674271229404048,
            "median": 0.0,
            "std": 0.005808080728714615,
            "wins": 1,
            "per_seed": [
              -0.0038022813688213253,
              0.0,
              0.0076045627376425395
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.00036938512917628064,
            "median": 0.0005110670965315922,
            "std": 0.00028053673418705134,
            "wins": 3,
            "per_seed": [
              0.0005110670965315922,
              4.626349954439668e-05,
              0.000550824791452853
            ]
          }
        }
      },
      "RAW_vs_Z": {
        "ce": {
          "mean": 0.002317331677483936,
          "median": 0.0022843012809263263,
          "std": 0.0007341021227632087,
          "wins": 3,
          "per_seed": [
            0.0016003022818061874,
            0.0022843012809263263,
            0.003067391469719294
          ]
        },
        "mrr": {
          "mean": 0.00014130180479991297,
          "median": -0.002064095600217253,
          "std": 0.006395222431106625,
          "wins": 1,
          "per_seed": [
            0.007347363240899463,
            -0.002064095600217253,
            -0.004859362226282471
          ]
        },
        "hits10": {
          "mean": 0.0012674271229404417,
          "median": 0.0,
          "std": 0.002195248171823691,
          "wins": 1,
          "per_seed": [
            0.0,
            0.0038022813688213253,
            0.0
          ]
        },
        "hits20": {
          "mean": 0.0,
          "median": 0.0,
          "std": 0.0,
          "wins": 0,
          "per_seed": [
            0.0,
            0.0,
            0.0
          ]
        },
        "auc": {
          "mean": 0.0014228435667229904,
          "median": 0.001632234093307594,
          "std": 0.000895038699033924,
          "wins": 3,
          "per_seed": [
            0.001632234093307594,
            0.00044167184721477515,
            0.0021946247596466018
          ]
        }
      },
      "metrics": {
        "V0": {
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
        "VRAW": {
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
        "V1": {
          "ce": {
            "mean": 0.3443038132774238,
            "median": 0.3682936422795076,
            "std": 0.0685651647472376,
            "wins": 3,
            "per_seed": [
              0.3976506763398513,
              0.26696712121291244,
              0.3682936422795076
            ]
          },
          "mrr": {
            "mean": 0.7326810246061797,
            "median": 0.7198915503148043,
            "std": 0.029573515328147403,
            "wins": 3,
            "per_seed": [
              0.7116546965031055,
              0.7664968270006293,
              0.7198915503148043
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
            "mean": 0.9294987638971216,
            "median": 0.9331311714785526,
            "std": 0.01684600204256844,
            "wins": 3,
            "per_seed": [
              0.9111328774450983,
              0.9442322427677139,
              0.9331311714785526
            ]
          }
        },
        "V2": {
          "ce": {
            "mean": 0.34979293608852174,
            "median": 0.3877261646651526,
            "std": 0.06965866662914877,
            "wins": 3,
            "per_seed": [
              0.3877261646651526,
              0.2694004928366043,
              0.39225215076380837
            ]
          },
          "mrr": {
            "mean": 0.7321410356100287,
            "median": 0.7192388089608776,
            "std": 0.03166332674457762,
            "wins": 3,
            "per_seed": [
              0.7089658823599189,
              0.76821841550929,
              0.7192388089608776
            ]
          },
          "hits10": {
            "mean": 0.9556400506970849,
            "median": 0.9657794676806084,
            "std": 0.02094133287941485,
            "wins": 3,
            "per_seed": [
              0.9315589353612167,
              0.9657794676806084,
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
            "mean": 0.9286238536531298,
            "median": 0.9311505154042996,
            "std": 0.01654072348240553,
            "wins": 3,
            "per_seed": [
              0.910965172259249,
              0.9437558732958407,
              0.9311505154042996
            ]
          }
        },
        "V3": {
          "ce": {
            "mean": 0.35035247589338175,
            "median": 0.38314762798329405,
            "std": 0.07165175013896516,
            "wins": 3,
            "per_seed": [
              0.39973735797767407,
              0.26817244171917703,
              0.38314762798329405
            ]
          },
          "mrr": {
            "mean": 0.7305075643528717,
            "median": 0.7168180395416738,
            "std": 0.03314080055499739,
            "wins": 3,
            "per_seed": [
              0.70640462338231,
              0.768300030134631,
              0.7168180395416738
            ]
          },
          "hits10": {
            "mean": 0.9569074778200254,
            "median": 0.9657794676806084,
            "std": 0.022279335654305406,
            "wins": 3,
            "per_seed": [
              0.9315589353612167,
              0.9657794676806084,
              0.973384030418251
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
            "mean": 0.9290828743126737,
            "median": 0.9324632422038773,
            "std": 0.016753227074329895,
            "wins": 3,
            "per_seed": [
              0.9108972227442929,
              0.9438881579898508,
              0.9324632422038773
            ]
          }
        },
        "V3_NULL": {
          "ce": {
            "mean": 0.345765597911235,
            "median": 0.37180783916957616,
            "std": 0.06860498854910463,
            "wins": 3,
            "per_seed": [
              0.3975364189608299,
              0.267952535603299,
              0.37180783916957616
            ]
          },
          "mrr": {
            "mean": 0.732194526876336,
            "median": 0.7227126993812005,
            "std": 0.03237060949710907,
            "wins": 3,
            "per_seed": [
              0.7056236605766324,
              0.768247220671175,
              0.7227126993812005
            ]
          },
          "hits10": {
            "mean": 0.9556400506970849,
            "median": 0.9657794676806084,
            "std": 0.02094133287941485,
            "wins": 3,
            "per_seed": [
              0.9315589353612167,
              0.9657794676806084,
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
            "mean": 0.9277980983774041,
            "median": 0.9301001893912012,
            "std": 0.017371788888856824,
            "wins": 3,
            "per_seed": [
              0.9093900446731918,
              0.9439040610678194,
              0.9301001893912012
            ]
          }
        },
        "V3_SHUFFLE": {
          "ce": {
            "mean": 0.34972046593708406,
            "median": 0.3807907605184546,
            "std": 0.07120620606347478,
            "wins": 3,
            "per_seed": [
              0.40011180329349766,
              0.2682588339992998,
              0.3807907605184546
            ]
          },
          "mrr": {
            "mean": 0.7318976853966966,
            "median": 0.7214262132037798,
            "std": 0.03240844483626811,
            "wins": 3,
            "per_seed": [
              0.7060196223151349,
              0.768247220671175,
              0.7214262132037798
            ]
          },
          "hits10": {
            "mean": 0.9556400506970849,
            "median": 0.9657794676806084,
            "std": 0.0175619853745894,
            "wins": 3,
            "per_seed": [
              0.935361216730038,
              0.9657794676806084,
              0.9657794676806084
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
            "mean": 0.9287134891834974,
            "median": 0.9319124174124245,
            "std": 0.016955720914650495,
            "wins": 3,
            "per_seed": [
              0.9103861556477613,
              0.9438418944903064,
              0.9319124174124245
            ]
          }
        }
      }
    },
    "pubmed": {
      "seed_results": [
        {
          "seed": 0,
          "arms": {
            "V0": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 0,
              "arm": "A1",
              "epochs": 5,
              "validation": {
                "ce": 0.1241429703969635,
                "balanced_ce": 0.13110014264839592,
                "auc": 0.988830850705079,
                "mrr": 0.9205738292493707,
                "hits10": 0.9990974729241877,
                "hits20": 1.0,
                "mean_positive_rank": 1.2251805054151625,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.164412654923898,
                "balanced_ce": 0.1357904147260649,
                "auc": 0.9875675266196613,
                "mrr": 0.9064724572960131,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2585740072202165,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2413448102823976,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13596338549919484,
                    "balanced_ce": 0.13524647930860395,
                    "auc": 0.9877037202361557,
                    "mrr": 0.9097005544094894,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.253158844765343,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.2437423192895949,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13563047146247784,
                    "balanced_ce": 0.1333617653264315,
                    "auc": 0.9880984740124334,
                    "mrr": 0.9158513643396314,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2355595667870036,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.2340129765474962,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.140770735515739,
                    "balanced_ce": 0.13233431810067872,
                    "auc": 0.988411955551356,
                    "mrr": 0.9176490765051233,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.230595667870036,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.2305800215755072,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14338889207357675,
                    "balanced_ce": 0.13261204899645887,
                    "auc": 0.9885273474664077,
                    "mrr": 0.9199116617437917,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.226534296028881,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.22842698805551562,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1241429703969635,
                    "balanced_ce": 0.13110014264839592,
                    "auc": 0.988830850705079,
                    "mrr": 0.9205738292493707,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2251805054151625,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_0/V0/rep_1/runs/A/pubmed/seed_0/A1/final.pt",
              "checkpoint_sha256": "ab96042750a8a9cee2a726ed839358d266a432c02fd23b508de794f46102d0d5",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "aabb35a3f6758294fcaccc3147fda963506e74cb97f6f6383a37b7ecc60011f7",
                  "permutation_hash": "88f43d37ebdffd25be5047cb7ce7b8d594341c4d9c253cd263851b410546b867",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "a1e9d5868d40a49dcbfd257c70053b4038de15de331b59be9fbdc82dfd19c82b",
                  "permutation_hash": "6491a7371eb8edca572424e106638875b35094860c77852dd3a177df8c306c12",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1d6089c2fe685e8553ea6842bbb3af009f79e52d67bea4a2682b1a143dc0af2",
                  "permutation_hash": "071fbb65ce470ad0bbd88cb9e175ef49cfaae1cd4e6060afbdfbed187d38bbf0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "762c219598dc3633130fa80cf7cb7ab463b5d0c5bc63072523cd4518a9bb3ec1",
                  "permutation_hash": "b8289b73bb54857584921d8fad2f10cb76d42de14e2efb529d59edab5d8dfcbe",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a25b9276e69a33cf73cb493114e667cfdc948731f33653691df798e1bc64e340",
                  "permutation_hash": "3a23017ef36dab8e8ca0e992955778ec8355b5dd16437d1c9c15ea3bb6b77c7d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 26385,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 105.771484375,
              "wall_seconds": 37.28563669370487,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V0",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "59f38e26711c31d9ede546739e4b58faece1d773532d66f2086f665d213cb457",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "VRAW": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 0,
              "arm": "A2",
              "epochs": 5,
              "validation": {
                "ce": 0.12355135887695168,
                "balanced_ce": 0.1286815971088768,
                "auc": 0.9890612323485904,
                "mrr": 0.9238045260495623,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2188628158844765,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.164412654923898,
                "balanced_ce": 0.1357904147260649,
                "auc": 0.9875675266196613,
                "mrr": 0.9064724572960131,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2585740072202165,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.24124264629143807,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13504580433258417,
                    "balanced_ce": 0.13516666031437385,
                    "auc": 0.9877416886868068,
                    "mrr": 0.9103774497163486,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2504512635379061,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.2423978111603194,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13558918955374052,
                    "balanced_ce": 0.13187437819885334,
                    "auc": 0.9883695630481956,
                    "mrr": 0.9186640450403989,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2278880866425992,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.22967362352129486,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13459646644753048,
                    "balanced_ce": 0.13011362700370696,
                    "auc": 0.9887504744783587,
                    "mrr": 0.9183128832158615,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2283393501805053,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.22517437363664308,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1423291801156404,
                    "balanced_ce": 0.12957359127845974,
                    "auc": 0.9888864593651032,
                    "mrr": 0.9226605925161883,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2197653429602888,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.22414998878310952,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12355135887695168,
                    "balanced_ce": 0.1286815971088768,
                    "auc": 0.9890612323485904,
                    "mrr": 0.9238045260495623,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2188628158844765,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_0/VRAW/rep_1/runs/A/pubmed/seed_0/A2/final.pt",
              "checkpoint_sha256": "da9c6c61783667bedf283ab2cb2aad82b4ed8b1de96f28b1533cc59fa34996fa",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "aabb35a3f6758294fcaccc3147fda963506e74cb97f6f6383a37b7ecc60011f7",
                  "permutation_hash": "88f43d37ebdffd25be5047cb7ce7b8d594341c4d9c253cd263851b410546b867",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "a1e9d5868d40a49dcbfd257c70053b4038de15de331b59be9fbdc82dfd19c82b",
                  "permutation_hash": "6491a7371eb8edca572424e106638875b35094860c77852dd3a177df8c306c12",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1d6089c2fe685e8553ea6842bbb3af009f79e52d67bea4a2682b1a143dc0af2",
                  "permutation_hash": "071fbb65ce470ad0bbd88cb9e175ef49cfaae1cd4e6060afbdfbed187d38bbf0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "762c219598dc3633130fa80cf7cb7ab463b5d0c5bc63072523cd4518a9bb3ec1",
                  "permutation_hash": "b8289b73bb54857584921d8fad2f10cb76d42de14e2efb529d59edab5d8dfcbe",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a25b9276e69a33cf73cb493114e667cfdc948731f33653691df798e1bc64e340",
                  "permutation_hash": "3a23017ef36dab8e8ca0e992955778ec8355b5dd16437d1c9c15ea3bb6b77c7d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 28481,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 166.90869140625,
              "wall_seconds": 65.32434670906514,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "relation_shuffle_marginal_diagnostics": {
                "true_mean": [
                  0.9175190925598145,
                  6.2662506934429985e-06,
                  0.6985645890235901,
                  0.9674704670906067,
                  1.461317539215088,
                  0.20018820464611053,
                  0.19120092689990997,
                  1.2987931966781616,
                  0.0,
                  0.18973170220851898,
                  1.175085425376892,
                  0.0,
                  0.6800840497016907,
                  0.40378156304359436,
                  0.5915743112564087,
                  0.7049774527549744,
                  1.2072283029556274,
                  0.0002567337651271373,
                  1.1252517700195312,
                  1.323650598526001,
                  2.034773588180542,
                  0.3371818959712982,
                  0.4129464626312256,
                  1.6059420108795166,
                  0.0,
                  0.522447407245636,
                  1.4250993728637695,
                  0.0,
                  0.8947426676750183,
                  0.7941322326660156,
                  1.1191534996032715,
                  1.0510823726654053
                ],
                "shuffled_mean": [
                  0.8934411406517029,
                  5.262059403321473e-06,
                  0.6726728677749634,
                  0.9384225606918335,
                  1.4146831035614014,
                  0.1928091198205948,
                  0.1813543438911438,
                  1.2714701890945435,
                  0.0,
                  0.19494833052158356,
                  1.1515191793441772,
                  0.0,
                  0.6638138294219971,
                  0.37939372658729553,
                  0.5908517241477966,
                  0.6774832606315613,
                  1.1734333038330078,
                  0.0002501332783140242,
                  1.088796615600586,
                  1.288695216178894,
                  1.972532868385315,
                  0.327800452709198,
                  0.3983885943889618,
                  1.57213294506073,
                  0.0,
                  0.5348547101020813,
                  1.3952224254608154,
                  0.0,
                  0.8747144937515259,
                  0.7584251165390015,
                  1.126508355140686,
                  1.0146554708480835
                ],
                "true_std": [
                  0.41385316848754883,
                  0.0002473974018357694,
                  0.35730087757110596,
                  0.4453839063644409,
                  0.6846567392349243,
                  0.10746365040540695,
                  0.12893463671207428,
                  0.5726097822189331,
                  0.0,
                  0.1446095108985901,
                  0.5194260478019714,
                  0.0,
                  0.30391189455986023,
                  0.2497466802597046,
                  0.3355221450328827,
                  0.34723880887031555,
                  0.5560895800590515,
                  0.0035833935253322124,
                  0.5479866862297058,
                  0.6113812327384949,
                  0.9611563682556152,
                  0.16598691046237946,
                  0.2282567322254181,
                  0.7209843397140503,
                  0.0,
                  0.3340274691581726,
                  0.6428172588348389,
                  0.0,
                  0.4053983688354492,
                  0.42091888189315796,
                  0.6188724040985107,
                  0.5073485970497131
                ],
                "shuffled_std": [
                  0.39582663774490356,
                  0.00019583574612624943,
                  0.3380928337574005,
                  0.4238755404949188,
                  0.6498302817344666,
                  0.10159799456596375,
                  0.12065862119197845,
                  0.5502697229385376,
                  0.0,
                  0.14226147532463074,
                  0.4988778531551361,
                  0.0,
                  0.29186931252479553,
                  0.23364602029323578,
                  0.3246394693851471,
                  0.32742783427238464,
                  0.5293182134628296,
                  0.00355771672911942,
                  0.5195713639259338,
                  0.5818705558776855,
                  0.9097394347190857,
                  0.15747639536857605,
                  0.2151709347963333,
                  0.6920904517173767,
                  0.0,
                  0.3267291784286499,
                  0.6160832643508911,
                  0.0,
                  0.38841092586517334,
                  0.39646297693252563,
                  0.6029042601585388,
                  0.4787610173225403
                ],
                "mean_absolute_standardized_mean_shift": 0.04670479893684387,
                "changed_candidate_fraction": 0.856691593604951,
                "marginals_exactly_preserved": false,
                "donors": "matched training candidates; no labels used",
                "quantiles_true": [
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
                    0.0,
                    0.0
                  ],
                  [
                    1.0206497311592102,
                    0.0,
                    0.7652954161167145,
                    1.0719000697135925,
                    1.6119613647460938,
                    0.21867875009775162,
                    0.1975787952542305,
                    1.4471232295036316,
                    0.0,
                    0.17338159680366516,
                    1.3077296614646912,
                    0.0,
                    0.7587164044380188,
                    0.42271290719509125,
                    0.6127348840236664,
                    0.774282693862915,
                    1.3277319073677063,
                    0.0,
                    1.228283703327179,
                    1.4565858244895935,
                    2.2225215435028076,
                    0.36572158336639404,
                    0.4447963684797287,
                    1.7836296558380127,
                    0.0,
                    0.5327484607696533,
                    1.5795217752456665,
                    0.0,
                    0.9896291494369507,
                    0.8549526929855347,
                    1.1797403693199158,
                    1.1444966793060303
                  ],
                  [
                    1.271932303905487,
                    0.0,
                    1.072125494480133,
                    1.3586267828941345,
                    2.0848615169525146,
                    0.31557756662368774,
                    0.34959299862384796,
                    1.7500084042549133,
                    0.0,
                    0.38423192501068115,
                    1.5825110077857971,
                    0.0,
                    0.9332321286201477,
                    0.7037522196769714,
                    0.9955626726150513,
                    1.0461419224739075,
                    1.7030436992645264,
                    0.0,
                    1.6628098487854004,
                    1.86088365316391,
                    2.909460425376892,
                    0.5008895397186279,
                    0.6607484817504883,
                    2.211044430732727,
                    0.0,
                    0.9477907419204712,
                    1.9727706909179688,
                    0.0,
                    1.239161729812622,
                    1.2504363059997559,
                    1.853398323059082,
                    1.5338733196258545
                  ]
                ],
                "quantiles_shuffled": [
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
                    0.0,
                    0.0
                  ],
                  [
                    0.9983663558959961,
                    0.0,
                    0.7408519387245178,
                    1.0454046726226807,
                    1.5690958499908447,
                    0.21202673017978668,
                    0.1886889785528183,
                    1.4243907928466797,
                    0.0,
                    0.18192089349031448,
                    1.2914548516273499,
                    0.0,
                    0.7439864277839661,
                    0.4001747667789459,
                    0.6197576224803925,
                    0.748168408870697,
                    1.297260046005249,
                    0.0,
                    1.1925575137138367,
                    1.428422451019287,
                    2.1685774326324463,
                    0.35821740329265594,
                    0.4315347373485565,
                    1.7538374662399292,
                    0.0,
                    0.5544290840625763,
                    1.5551929473876953,
                    0.0,
                    0.9736464619636536,
                    0.8196350336074829,
                    1.1990410089492798,
                    1.1103074550628662
                  ],
                  [
                    1.2261450290679932,
                    0.0,
                    1.025261640548706,
                    1.3051470518112183,
                    2.001525640487671,
                    0.30211497843265533,
                    0.3309965431690216,
                    1.6886258125305176,
                    0.0,
                    0.3831462860107422,
                    1.5295528769493103,
                    0.0,
                    0.9017871618270874,
                    0.6618728637695312,
                    0.9759522080421448,
                    0.9975975155830383,
                    1.6357890367507935,
                    0.0,
                    1.595401108264923,
                    1.791506290435791,
                    2.7900274991989136,
                    0.4819701611995697,
                    0.6331377923488617,
                    2.141459584236145,
                    0.0,
                    0.9425312280654907,
                    1.905052661895752,
                    0.0,
                    1.2003159523010254,
                    1.1872918605804443,
                    1.8233498930931091,
                    1.4677643179893494
                  ]
                ]
              },
              "variant": "VRAW",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "e63fdf35be937612aa92ab3300875d11026fa07319dd09621174fc14c9d9db80",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V1": {
              "state": "COMPLETE",
              "phase": "D",
              "dataset": "pubmed",
              "seed": 0,
              "arm": "V1",
              "epochs": 5,
              "validation": {
                "ce": 0.13625727635241772,
                "balanced_ce": 0.1294386676372052,
                "auc": 0.988789430577096,
                "mrr": 0.9223855529248127,
                "hits10": 0.9990974729241877,
                "hits20": 1.0,
                "mean_positive_rank": 1.2215703971119134,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.164412654923898,
                "balanced_ce": 0.1357904147260649,
                "auc": 0.9875675266196613,
                "mrr": 0.9064724572960131,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2585740072202165,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2668063100427389,
                  "nuisance_loss": 0.025606374243377812,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13483950637970607,
                    "balanced_ce": 0.1350463204674099,
                    "auc": 0.9877538917407369,
                    "mrr": 0.9101518179473955,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2509025270758123,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.28212226275354624,
                  "nuisance_loss": 0.03999212543324878,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13607794333788165,
                    "balanced_ce": 0.1311980471385096,
                    "auc": 0.9884368249374421,
                    "mrr": 0.9171893802647413,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2314981949458483,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.3101330836200052,
                  "nuisance_loss": 0.08067183398331206,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1304126082919465,
                    "balanced_ce": 0.12904164196765006,
                    "auc": 0.9888889132124099,
                    "mrr": 0.9196129682591776,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.223375451263538,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.2926698089059856,
                  "nuisance_loss": 0.0672948871118327,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12951677212158796,
                    "balanced_ce": 0.1302248849874098,
                    "auc": 0.98872079412608,
                    "mrr": 0.920564024072598,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2229241877256318,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.2968478735225896,
                  "nuisance_loss": 0.0707302874005917,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13625727635241772,
                    "balanced_ce": 0.1294386676372052,
                    "auc": 0.988789430577096,
                    "mrr": 0.9223855529248127,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2215703971119134,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/D/pubmed/seed_0/V1/rep_1/runs/D/pubmed/seed_0/V1/final.pt",
              "checkpoint_sha256": "440fdec191a51fae06e9ed6e7b155ca12b5069e479f1c9269e94a9f4bf616caa",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "aabb35a3f6758294fcaccc3147fda963506e74cb97f6f6383a37b7ecc60011f7",
                  "permutation_hash": "88f43d37ebdffd25be5047cb7ce7b8d594341c4d9c253cd263851b410546b867",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "a1e9d5868d40a49dcbfd257c70053b4038de15de331b59be9fbdc82dfd19c82b",
                  "permutation_hash": "6491a7371eb8edca572424e106638875b35094860c77852dd3a177df8c306c12",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1d6089c2fe685e8553ea6842bbb3af009f79e52d67bea4a2682b1a143dc0af2",
                  "permutation_hash": "071fbb65ce470ad0bbd88cb9e175ef49cfaae1cd4e6060afbdfbed187d38bbf0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "762c219598dc3633130fa80cf7cb7ab463b5d0c5bc63072523cd4518a9bb3ec1",
                  "permutation_hash": "b8289b73bb54857584921d8fad2f10cb76d42de14e2efb529d59edab5d8dfcbe",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a25b9276e69a33cf73cb493114e667cfdc948731f33653691df798e1bc64e340",
                  "permutation_hash": "3a23017ef36dab8e8ca0e992955778ec8355b5dd16437d1c9c15ea3bb6b77c7d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 39841,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.044921875,
              "wall_seconds": 90.96621263725683,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V1",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "d6f9afb3895091aa6c684069cc701b013eca260c0e1062b9c9af8ec7576b9014",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V2": {
              "state": "COMPLETE",
              "phase": "D",
              "dataset": "pubmed",
              "seed": 0,
              "arm": "V2",
              "epochs": 5,
              "validation": {
                "ce": 0.1289058209059365,
                "balanced_ce": 0.12852919484967995,
                "auc": 0.9890531326160905,
                "mrr": 0.9248931260776927,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2148014440433212,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.164412654923898,
                "balanced_ce": 0.1357904147260649,
                "auc": 0.9875675266196613,
                "mrr": 0.9064724572960131,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2585740072202165,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2785404775188201,
                  "nuisance_loss": 0.03766617306327033,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13322715947232808,
                    "balanced_ce": 0.1347519136103172,
                    "auc": 0.9878447197278734,
                    "mrr": 0.9118261213816268,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.246841155234657,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.26752548545805943,
                  "nuisance_loss": 0.02660295504352285,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13683698567571712,
                    "balanced_ce": 0.1302877852518619,
                    "auc": 0.98860780514864,
                    "mrr": 0.9197515706315345,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2256317689530687,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.28068801677889293,
                  "nuisance_loss": 0.05263117083813995,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1381720124976193,
                    "balanced_ce": 0.12909358027545795,
                    "auc": 0.9888981329582036,
                    "mrr": 0.9194732914498257,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2247292418772564,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.26225791602498955,
                  "nuisance_loss": 0.036762280861795366,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13970911548587026,
                    "balanced_ce": 0.1292018252835168,
                    "auc": 0.98892078777255,
                    "mrr": 0.9212056420314544,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2211191335740073,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.2655429219206174,
                  "nuisance_loss": 0.04186056177261182,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1289058209059365,
                    "balanced_ce": 0.12852919484967995,
                    "auc": 0.9890531326160905,
                    "mrr": 0.9248931260776927,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2148014440433212,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/D/pubmed/seed_0/V2/rep_1/runs/D/pubmed/seed_0/V2/final.pt",
              "checkpoint_sha256": "8bff53734d7788b89fa2e95e8b8d7dd95a76dd50366e444fd1239e5cf73ee12b",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "aabb35a3f6758294fcaccc3147fda963506e74cb97f6f6383a37b7ecc60011f7",
                  "permutation_hash": "88f43d37ebdffd25be5047cb7ce7b8d594341c4d9c253cd263851b410546b867",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "a1e9d5868d40a49dcbfd257c70053b4038de15de331b59be9fbdc82dfd19c82b",
                  "permutation_hash": "6491a7371eb8edca572424e106638875b35094860c77852dd3a177df8c306c12",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1d6089c2fe685e8553ea6842bbb3af009f79e52d67bea4a2682b1a143dc0af2",
                  "permutation_hash": "071fbb65ce470ad0bbd88cb9e175ef49cfaae1cd4e6060afbdfbed187d38bbf0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "762c219598dc3633130fa80cf7cb7ab463b5d0c5bc63072523cd4518a9bb3ec1",
                  "permutation_hash": "b8289b73bb54857584921d8fad2f10cb76d42de14e2efb529d59edab5d8dfcbe",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a25b9276e69a33cf73cb493114e667cfdc948731f33653691df798e1bc64e340",
                  "permutation_hash": "3a23017ef36dab8e8ca0e992955778ec8355b5dd16437d1c9c15ea3bb6b77c7d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 40930,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.0615234375,
              "wall_seconds": 91.20233612228185,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V2",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "d81dabb9d3818cc892516691fdf4d4c8d9c7905854927855694b5f982e99be07",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3": {
              "state": "COMPLETE",
              "phase": "D",
              "dataset": "pubmed",
              "seed": 0,
              "arm": "V3",
              "epochs": 5,
              "validation": {
                "ce": 0.13689895001811478,
                "balanced_ce": 0.12890097884045815,
                "auc": 0.9889300431551304,
                "mrr": 0.9232857683331511,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2184115523465704,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.164412654923898,
                "balanced_ce": 0.1357904147260649,
                "auc": 0.9875675266196613,
                "mrr": 0.9064724572960131,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2585740072202165,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2887554609009789,
                  "nuisance_loss": 0.04768068512203172,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.134919681707163,
                    "balanced_ce": 0.13474065544162767,
                    "auc": 0.9877978420805694,
                    "mrr": 0.9104376181880695,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2495487364620939,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.3211005541185538,
                  "nuisance_loss": 0.08027331778107004,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13726540565011364,
                    "balanced_ce": 0.12963482449642755,
                    "auc": 0.9886763906899608,
                    "mrr": 0.9209679685537087,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.220667870036101,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.3196345009427104,
                  "nuisance_loss": 0.09196121933766538,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1418522206781707,
                    "balanced_ce": 0.12905699952703475,
                    "auc": 0.9888497585658617,
                    "mrr": 0.9185009259693375,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2256317689530687,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.28657656421677935,
                  "nuisance_loss": 0.061029583810725145,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13541855745525871,
                    "balanced_ce": 0.12951992899214693,
                    "auc": 0.9888627609020058,
                    "mrr": 0.9191033269778757,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.226985559566787,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.3087586711885201,
                  "nuisance_loss": 0.08366861433670339,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13689895001811478,
                    "balanced_ce": 0.12890097884045815,
                    "auc": 0.9889300431551304,
                    "mrr": 0.9232857683331511,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2184115523465704,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/D/pubmed/seed_0/V3/rep_1/runs/D/pubmed/seed_0/V3/final.pt",
              "checkpoint_sha256": "458199cb9ba5230259393f5a9fa7e48d9e388acd06c7da7e7da4197a9b042070",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "aabb35a3f6758294fcaccc3147fda963506e74cb97f6f6383a37b7ecc60011f7",
                  "permutation_hash": "88f43d37ebdffd25be5047cb7ce7b8d594341c4d9c253cd263851b410546b867",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "a1e9d5868d40a49dcbfd257c70053b4038de15de331b59be9fbdc82dfd19c82b",
                  "permutation_hash": "6491a7371eb8edca572424e106638875b35094860c77852dd3a177df8c306c12",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1d6089c2fe685e8553ea6842bbb3af009f79e52d67bea4a2682b1a143dc0af2",
                  "permutation_hash": "071fbb65ce470ad0bbd88cb9e175ef49cfaae1cd4e6060afbdfbed187d38bbf0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "762c219598dc3633130fa80cf7cb7ab463b5d0c5bc63072523cd4518a9bb3ec1",
                  "permutation_hash": "b8289b73bb54857584921d8fad2f10cb76d42de14e2efb529d59edab5d8dfcbe",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a25b9276e69a33cf73cb493114e667cfdc948731f33653691df798e1bc64e340",
                  "permutation_hash": "3a23017ef36dab8e8ca0e992955778ec8355b5dd16437d1c9c15ea3bb6b77c7d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.0673828125,
              "wall_seconds": 91.25559467216954,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "ae0c67be520f134b02fd6bc80c048bc2947e627cb00b6cebb1caed038510f11a",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_NULL": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 0,
              "arm": "V3_NULL",
              "epochs": 5,
              "validation": {
                "ce": 0.12459603181647642,
                "balanced_ce": 0.13119821238409482,
                "auc": 0.9888047645772784,
                "mrr": 0.9193371798177755,
                "hits10": 0.9990974729241877,
                "hits20": 1.0,
                "mean_positive_rank": 1.2260830324909748,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.164412654923898,
                "balanced_ce": 0.1357904147260649,
                "auc": 0.9875675266196613,
                "mrr": 0.9064724572960131,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2585740072202165,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2553037660351644,
                  "nuisance_loss": 0.01401849789706628,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13609369924088502,
                    "balanced_ce": 0.13521260995260528,
                    "auc": 0.9877081086518786,
                    "mrr": 0.9099637914732679,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2522563176895307,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.24622824741527438,
                  "nuisance_loss": 0.0025540657006786205,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1356323801059094,
                    "balanced_ce": 0.13331576871610562,
                    "auc": 0.9881091854122952,
                    "mrr": 0.9166034702361419,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2346570397111913,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.23492396728963488,
                  "nuisance_loss": 0.001007463165579894,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14046731171516302,
                    "balanced_ce": 0.13234996223839057,
                    "auc": 0.9884229113177547,
                    "mrr": 0.9173938977188074,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2319494584837545,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.23084650750065017,
                  "nuisance_loss": 0.0005336237877094795,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14160480663612093,
                    "balanced_ce": 0.13255030730783576,
                    "auc": 0.988513184389214,
                    "mrr": 0.9190241767859096,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2278880866425992,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.22878493366038632,
                  "nuisance_loss": 0.00032244804727573256,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12459603181647642,
                    "balanced_ce": 0.13119821238409482,
                    "auc": 0.9888047645772784,
                    "mrr": 0.9193371798177755,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2260830324909748,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_0/V3_NULL/rep_1/runs/A/pubmed/seed_0/V3_NULL/final.pt",
              "checkpoint_sha256": "ff8778932ca43536e0a04e793a31c40dff4bbac02ebb58510ec95d0cc28553f8",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "aabb35a3f6758294fcaccc3147fda963506e74cb97f6f6383a37b7ecc60011f7",
                  "permutation_hash": "88f43d37ebdffd25be5047cb7ce7b8d594341c4d9c253cd263851b410546b867",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "a1e9d5868d40a49dcbfd257c70053b4038de15de331b59be9fbdc82dfd19c82b",
                  "permutation_hash": "6491a7371eb8edca572424e106638875b35094860c77852dd3a177df8c306c12",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1d6089c2fe685e8553ea6842bbb3af009f79e52d67bea4a2682b1a143dc0af2",
                  "permutation_hash": "071fbb65ce470ad0bbd88cb9e175ef49cfaae1cd4e6060afbdfbed187d38bbf0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "762c219598dc3633130fa80cf7cb7ab463b5d0c5bc63072523cd4518a9bb3ec1",
                  "permutation_hash": "b8289b73bb54857584921d8fad2f10cb76d42de14e2efb529d59edab5d8dfcbe",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a25b9276e69a33cf73cb493114e667cfdc948731f33653691df798e1bc64e340",
                  "permutation_hash": "3a23017ef36dab8e8ca0e992955778ec8355b5dd16437d1c9c15ea3bb6b77c7d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 106.16748046875,
              "wall_seconds": 44.51301368093118,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_NULL",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "a1b5f366a8f0153846644b96e3ea724441ca299da50cfdf8451acfb6b9f18a86",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_SHUFFLE": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 0,
              "arm": "V3_SHUFFLE",
              "epochs": 5,
              "validation": {
                "ce": 0.126845092676812,
                "balanced_ce": 0.13110569334084213,
                "auc": 0.9886202016594116,
                "mrr": 0.9194485355699252,
                "hits10": 0.9990974729241877,
                "hits20": 1.0,
                "mean_positive_rank": 1.226534296028881,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.164412654923898,
                "balanced_ce": 0.1357904147260649,
                "auc": 0.9875675266196613,
                "mrr": 0.9064724572960131,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2585740072202165,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.29104138057058054,
                  "nuisance_loss": 0.04998629103647545,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13443312259016169,
                    "balanced_ce": 0.13468087519588304,
                    "auc": 0.9878117353363787,
                    "mrr": 0.9109762417185702,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2495487364620939,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.3483423480453591,
                  "nuisance_loss": 0.10719315451569855,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13614975261902043,
                    "balanced_ce": 0.12943769449455733,
                    "auc": 0.9885965591969791,
                    "mrr": 0.916409876224858,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2319494584837545,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.32328093776272404,
                  "nuisance_loss": 0.09286092173877275,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13744244215512233,
                    "balanced_ce": 0.128364860047849,
                    "auc": 0.9887934880798004,
                    "mrr": 0.916431902183256,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2296931407942238,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.34016886689803666,
                  "nuisance_loss": 0.11295270875820683,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13673325437058415,
                    "balanced_ce": 0.1306041080754684,
                    "auc": 0.988605575303992,
                    "mrr": 0.9178172258948432,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2283393501805053,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.4300514607069393,
                  "nuisance_loss": 0.20189308483774462,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.126845092676812,
                    "balanced_ce": 0.13110569334084213,
                    "auc": 0.9886202016594116,
                    "mrr": 0.9194485355699252,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.226534296028881,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_0/V3_SHUFFLE/rep_1/runs/A/pubmed/seed_0/V3_SHUFFLE/final.pt",
              "checkpoint_sha256": "0d376f2bb87ab7a8be7beb66f977b9f44e488a3d47630db7dbca8c8927acf609",
              "initialization": {
                "encoder": "69b78da7311ed91143bd3b122a65cfe9ac4205fc275f2f8d23769068b670633f",
                "relation": "777e7b597d629f49bb159da219f048f5817f3770574598df1382ff1d3d1d9953",
                "decoder": "1146f0bf96f56735cb49d92d99792b6886da030ba05a51bb8a652ce3eeed89e0"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "aabb35a3f6758294fcaccc3147fda963506e74cb97f6f6383a37b7ecc60011f7",
                  "permutation_hash": "88f43d37ebdffd25be5047cb7ce7b8d594341c4d9c253cd263851b410546b867",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "a1e9d5868d40a49dcbfd257c70053b4038de15de331b59be9fbdc82dfd19c82b",
                  "permutation_hash": "6491a7371eb8edca572424e106638875b35094860c77852dd3a177df8c306c12",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "a1d6089c2fe685e8553ea6842bbb3af009f79e52d67bea4a2682b1a143dc0af2",
                  "permutation_hash": "071fbb65ce470ad0bbd88cb9e175ef49cfaae1cd4e6060afbdfbed187d38bbf0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "762c219598dc3633130fa80cf7cb7ab463b5d0c5bc63072523cd4518a9bb3ec1",
                  "permutation_hash": "b8289b73bb54857584921d8fad2f10cb76d42de14e2efb529d59edab5d8dfcbe",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "a25b9276e69a33cf73cb493114e667cfdc948731f33653691df798e1bc64e340",
                  "permutation_hash": "3a23017ef36dab8e8ca0e992955778ec8355b5dd16437d1c9c15ea3bb6b77c7d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 170.04345703125,
              "wall_seconds": 95.76466220384464,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_SHUFFLE",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "aa0803b116db244e2b90e0c33225468c57ca730c69114a1fea685738aaf653ff",
              "actual_decoder_initial_sha256": "f87476b4059a3fc6b8b706e14dd3bf798e26918914634459f385b7a3595783cf",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            }
          }
        },
        {
          "seed": 1,
          "arms": {
            "V0": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 1,
              "arm": "A1",
              "epochs": 5,
              "validation": {
                "ce": 0.1354396383464225,
                "balanced_ce": 0.12983901067775366,
                "auc": 0.9888901706818803,
                "mrr": 0.9212443380426233,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2278880866425992,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.14654117203710176,
                "balanced_ce": 0.13085139177739907,
                "auc": 0.988405581657522,
                "mrr": 0.9153757306171566,
                "hits10": 0.9995487364620939,
                "hits20": 1.0,
                "mean_positive_rank": 1.2423285198555956,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.24194599067171416,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14379030436767193,
                    "balanced_ce": 0.13157444036688243,
                    "auc": 0.9883983117530529,
                    "mrr": 0.914381713603284,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2454873646209386,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.23229471151717007,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1315584516116453,
                    "balanced_ce": 0.13190195457403192,
                    "auc": 0.988497697659946,
                    "mrr": 0.9162655435218613,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2378158844765343,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.22854104071545103,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12813437352432086,
                    "balanced_ce": 0.13256713276578286,
                    "auc": 0.9886515060309662,
                    "mrr": 0.9178648429889406,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2328519855595668,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.22791190440249112,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14345128928038492,
                    "balanced_ce": 0.1308024109621475,
                    "auc": 0.9888956078373234,
                    "mrr": 0.9186586891347722,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2319494584837545,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.22312391593327952,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1354396383464225,
                    "balanced_ce": 0.12983901067775366,
                    "auc": 0.9888901706818803,
                    "mrr": 0.9212443380426233,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2278880866425992,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_1/V0/rep_1/runs/A/pubmed/seed_1/A1/final.pt",
              "checkpoint_sha256": "b1700ec4783aa7c9252495d49374029fb7a56e26311bc4b968b4bd1be978655b",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9dc10aa2c88712594d42f2faa888f83cc2f23d7c8851339cfaa33aa064bedef5",
                  "permutation_hash": "019041e3f82662f7abd705d56a94083a813acbe2ea2a311dbbe230eb6ac9f638",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "92998d2293102adea812df78ad14b464a7ac01d81cbf3de8ef0bcb709b83c334",
                  "permutation_hash": "f8d7ffbe66dae576ddae035fe9b3bc591f94ba3261ae6bd7be7699bdc76111de",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "f1df5a78f8f2e9d8281484097a64f1feba4c8e720f31e70c780819961ea6a914",
                  "permutation_hash": "80eaa82c66bc4eeba22e9764a73ede0d4de38bac452bce5c4f4818bdda8f4d9b",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "15f65cf8ba674aefef05c89eb266c6960167217146aa3e2e5d784bd3862d6a80",
                  "permutation_hash": "2ec0bd6e6c5b190223fb35c7008fde8b10ec192dad7f40a5559e522789ace767",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "b31c095d5f2d89b6e84b7b3feb4de6e60c27499d5f55a58c355994ebe054a144",
                  "permutation_hash": "9f9420979191912108fb42e829b55ff26b29bf4ddeef25af41bcbd687c905a77",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 26385,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 105.771484375,
              "wall_seconds": 41.920778268016875,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V0",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "e242b6577ec278111ed997f872969138ea97c3838829c3fa2ca57a95f55e8bb5",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "VRAW": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 1,
              "arm": "A2",
              "epochs": 5,
              "validation": {
                "ce": 0.12271420704316653,
                "balanced_ce": 0.1280162526689193,
                "auc": 0.9891798468473458,
                "mrr": 0.9237472227431615,
                "hits10": 0.9990974729241877,
                "hits20": 1.0,
                "mean_positive_rank": 1.2211191335740073,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.14654117203710176,
                "balanced_ce": 0.13085139177739907,
                "auc": 0.988405581657522,
                "mrr": 0.9153757306171566,
                "hits10": 0.9995487364620939,
                "hits20": 1.0,
                "mean_positive_rank": 1.2423285198555956,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.24175315352881122,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14411145270652626,
                    "balanced_ce": 0.13154494282387513,
                    "auc": 0.9884077300466577,
                    "mrr": 0.9141313697834456,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.246841155234657,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.23044773421457243,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.118840100693065,
                    "balanced_ce": 0.13210348027751392,
                    "auc": 0.988687254818908,
                    "mrr": 0.9182292724824314,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2342057761732852,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.22604042483079764,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12901288170255001,
                    "balanced_ce": 0.12941347754934818,
                    "auc": 0.9891119842236963,
                    "mrr": 0.9212289052203313,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2256317689530687,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.22458767202786273,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1442838108887029,
                    "balanced_ce": 0.1282972198526872,
                    "auc": 0.9892668464254064,
                    "mrr": 0.9208157841957482,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.226985559566787,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.2205166704694016,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12271420704316653,
                    "balanced_ce": 0.1280162526689193,
                    "auc": 0.9891798468473458,
                    "mrr": 0.9237472227431615,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2211191335740073,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_1/VRAW/rep_1/runs/A/pubmed/seed_1/A2/final.pt",
              "checkpoint_sha256": "404be48dcc941afd16c4ea9d3a46b1312f7759d70308a1287e42f65df87dd795",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9dc10aa2c88712594d42f2faa888f83cc2f23d7c8851339cfaa33aa064bedef5",
                  "permutation_hash": "019041e3f82662f7abd705d56a94083a813acbe2ea2a311dbbe230eb6ac9f638",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "92998d2293102adea812df78ad14b464a7ac01d81cbf3de8ef0bcb709b83c334",
                  "permutation_hash": "f8d7ffbe66dae576ddae035fe9b3bc591f94ba3261ae6bd7be7699bdc76111de",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "f1df5a78f8f2e9d8281484097a64f1feba4c8e720f31e70c780819961ea6a914",
                  "permutation_hash": "80eaa82c66bc4eeba22e9764a73ede0d4de38bac452bce5c4f4818bdda8f4d9b",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "15f65cf8ba674aefef05c89eb266c6960167217146aa3e2e5d784bd3862d6a80",
                  "permutation_hash": "2ec0bd6e6c5b190223fb35c7008fde8b10ec192dad7f40a5559e522789ace767",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "b31c095d5f2d89b6e84b7b3feb4de6e60c27499d5f55a58c355994ebe054a144",
                  "permutation_hash": "9f9420979191912108fb42e829b55ff26b29bf4ddeef25af41bcbd687c905a77",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 28481,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 166.90869140625,
              "wall_seconds": 78.4583270768635,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "relation_shuffle_marginal_diagnostics": {
                "true_mean": [
                  0.0,
                  0.8612175583839417,
                  0.13602326810359955,
                  0.6263191103935242,
                  0.7125698328018188,
                  0.9137483835220337,
                  0.6605298519134521,
                  0.7508112192153931,
                  0.7104347944259644,
                  0.0,
                  0.8219934105873108,
                  0.449296236038208,
                  0.5730752348899841,
                  0.778986394405365,
                  0.30007272958755493,
                  0.21606403589248657,
                  0.0,
                  1.2011584043502808,
                  0.28253117203712463,
                  0.9047826528549194,
                  1.0117038488388062,
                  1.3222644329071045,
                  0.9289569854736328,
                  1.0778992176055908,
                  1.0478571653366089,
                  0.0,
                  1.13654625415802,
                  0.6083404421806335,
                  0.82313472032547,
                  1.1049264669418335,
                  0.4340544641017914,
                  0.331607460975647
                ],
                "shuffled_mean": [
                  0.0,
                  0.8369502425193787,
                  0.12866553664207458,
                  0.6093835234642029,
                  0.6929023861885071,
                  0.8849488496780396,
                  0.6439591646194458,
                  0.7301234006881714,
                  0.6863778233528137,
                  0.0,
                  0.8015396595001221,
                  0.44238582253456116,
                  0.5559804439544678,
                  0.7590855956077576,
                  0.2911326289176941,
                  0.2132476270198822,
                  0.0,
                  1.1650919914245605,
                  0.2710495889186859,
                  0.8791974186897278,
                  0.981206476688385,
                  1.2784390449523926,
                  0.903940737247467,
                  1.0457571744918823,
                  1.0122015476226807,
                  0.0,
                  1.1064083576202393,
                  0.5974185466766357,
                  0.7978693842887878,
                  1.0740222930908203,
                  0.4215967059135437,
                  0.3271828591823578
                ],
                "true_std": [
                  0.0,
                  0.4209718108177185,
                  0.11141882836818695,
                  0.31155484914779663,
                  0.35600465536117554,
                  0.4643758237361908,
                  0.32164159417152405,
                  0.3718404471874237,
                  0.36748796701431274,
                  0.0,
                  0.3962027430534363,
                  0.21021609008312225,
                  0.28577378392219543,
                  0.37966567277908325,
                  0.1550695151090622,
                  0.11283382028341293,
                  0.0,
                  0.603951096534729,
                  0.20246672630310059,
                  0.46359094977378845,
                  0.5213857293128967,
                  0.6881011724472046,
                  0.46303725242614746,
                  0.5488651990890503,
                  0.5517187714576721,
                  0.0,
                  0.5624948740005493,
                  0.2922280728816986,
                  0.4198032319545746,
                  0.5543395280838013,
                  0.2284649759531021,
                  0.17031198740005493
                ],
                "shuffled_std": [
                  0.0,
                  0.3954315185546875,
                  0.1055954098701477,
                  0.2936716377735138,
                  0.33562642335891724,
                  0.4358958303928375,
                  0.3037547767162323,
                  0.35016658902168274,
                  0.34484174847602844,
                  0.0,
                  0.3737175464630127,
                  0.20038369297981262,
                  0.26836323738098145,
                  0.3578629493713379,
                  0.1463187038898468,
                  0.10833017528057098,
                  0.0,
                  0.5659703016281128,
                  0.19139298796653748,
                  0.43614187836647034,
                  0.4901747405529022,
                  0.6446214318275452,
                  0.4360559284687042,
                  0.5156188607215881,
                  0.51678466796875,
                  0.0,
                  0.5291756987571716,
                  0.2775465250015259,
                  0.39363428950309753,
                  0.5209481716156006,
                  0.21531608700752258,
                  0.16277457773685455
                ],
                "mean_absolute_standardized_mean_shift": 0.04705234244465828,
                "changed_candidate_fraction": 0.8643630737493554,
                "marginals_exactly_preserved": false,
                "donors": "matched training candidates; no labels used",
                "quantiles_true": [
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
                    0.0,
                    0.0
                  ],
                  [
                    0.0,
                    0.9301341772079468,
                    0.12042010575532913,
                    0.6716237664222717,
                    0.7630399465560913,
                    0.9756099581718445,
                    0.7154666185379028,
                    0.807321697473526,
                    0.7546347081661224,
                    0.0,
                    0.8922320902347565,
                    0.4929242879152298,
                    0.6156310737133026,
                    0.8422943353652954,
                    0.3180541694164276,
                    0.23072682321071625,
                    0.0,
                    1.2857707142829895,
                    0.2651445120573044,
                    0.9610897898674011,
                    1.0761293172836304,
                    1.4029752016067505,
                    1.0008139610290527,
                    1.1515434384346008,
                    1.1084968447685242,
                    0.0,
                    1.2212257981300354,
                    0.6601443886756897,
                    0.8766210973262787,
                    1.1841455698013306,
                    0.45683127641677856,
                    0.35162150859832764
                  ],
                  [
                    0.0,
                    1.288097858428955,
                    0.28063803911209106,
                    0.950435221195221,
                    1.084317147731781,
                    1.4077051877975464,
                    0.9857289493083954,
                    1.1363535523414612,
                    1.1063312292099,
                    0.0,
                    1.2156680822372437,
                    0.6500303745269775,
                    0.8717555701732635,
                    1.165049135684967,
                    0.4679359048604965,
                    0.3395209163427353,
                    0.0,
                    1.8366250395774841,
                    0.5455932915210724,
                    1.4062587022781372,
                    1.579485535621643,
                    2.074962615966797,
                    1.4126155972480774,
                    1.6683368682861328,
                    1.6607586145401,
                    0.0,
                    1.7213261723518372,
                    0.9018715023994446,
                    1.275071918964386,
                    1.6921247243881226,
                    0.6880427598953247,
                    0.5178724825382233
                  ]
                ],
                "quantiles_shuffled": [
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
                    0.0,
                    0.0
                  ],
                  [
                    0.0,
                    0.9007107615470886,
                    0.11268090456724167,
                    0.6505745053291321,
                    0.7384909391403198,
                    0.941526472568512,
                    0.694757342338562,
                    0.7815768122673035,
                    0.7260241508483887,
                    0.0,
                    0.8654311895370483,
                    0.4824181795120239,
                    0.5955159664154053,
                    0.8174471259117126,
                    0.3073437064886093,
                    0.22657306492328644,
                    0.0,
                    1.242302656173706,
                    0.2530362606048584,
                    0.9299848079681396,
                    1.0359810590744019,
                    1.3528031706809998,
                    0.96778604388237,
                    1.1128548383712769,
                    1.0646450519561768,
                    0.0,
                    1.1833343505859375,
                    0.6440734267234802,
                    0.8488613367080688,
                    1.146814227104187,
                    0.4411146938800812,
                    0.3450564742088318
                  ],
                  [
                    0.0,
                    1.2363325357437134,
                    0.2664135694503784,
                    0.9158472418785095,
                    1.046601951122284,
                    1.3494581580162048,
                    0.9528746604919434,
                    1.0931230783462524,
                    1.0606253743171692,
                    0.0,
                    1.173155963420868,
                    0.6325652599334717,
                    0.8363794386386871,
                    1.1219671964645386,
                    0.451456218957901,
                    0.33118948340415955,
                    0.0,
                    1.7607060670852661,
                    0.5245359539985657,
                    1.354210376739502,
                    1.5141191482543945,
                    1.9818795919418335,
                    1.3599737882614136,
                    1.600587010383606,
                    1.583229124546051,
                    0.0,
                    1.6554600596427917,
                    0.876430332660675,
                    1.2192039489746094,
                    1.6235277652740479,
                    0.662672609090805,
                    0.5071178078651428
                  ]
                ]
              },
              "variant": "VRAW",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "6c973f662ffb3726cc03e50e13006e45da09ce70bf5739550064441aa0131026",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V1": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 1,
              "arm": "V1",
              "epochs": 5,
              "validation": {
                "ce": 0.15126680665639208,
                "balanced_ce": 0.12788264303947866,
                "auc": 0.989371959673005,
                "mrr": 0.9238476988815436,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2193140794223827,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.14654117203710176,
                "balanced_ce": 0.13085139177739907,
                "auc": 0.988405581657522,
                "mrr": 0.9153757306171566,
                "hits10": 0.9995487364620939,
                "hits20": 1.0,
                "mean_positive_rank": 1.2423285198555956,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.26442802666376036,
                  "nuisance_loss": 0.022651078182712406,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14380205780297065,
                    "balanced_ce": 0.13154413170310864,
                    "auc": 0.9884165476058596,
                    "mrr": 0.9140959133626101,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.246841155234657,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.26992273506604963,
                  "nuisance_loss": 0.0398605233090671,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12375739136002924,
                    "balanced_ce": 0.13034107113239346,
                    "auc": 0.9888015114477576,
                    "mrr": 0.9191482579794854,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2314981949458483,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.28400194086134434,
                  "nuisance_loss": 0.060613567733930215,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1181373163610559,
                    "balanced_ce": 0.12967206583182794,
                    "auc": 0.9891677150669889,
                    "mrr": 0.9211852001788825,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.226534296028881,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.2705571679915819,
                  "nuisance_loss": 0.04773979994934052,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12776753563178317,
                    "balanced_ce": 0.1268430264604915,
                    "auc": 0.9893906689859767,
                    "mrr": 0.9244978797776632,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2188628158844765,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.28681969958254033,
                  "nuisance_loss": 0.06702021839252363,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.15126680665639208,
                    "balanced_ce": 0.12788264303947866,
                    "auc": 0.989371959673005,
                    "mrr": 0.9238476988815436,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2193140794223827,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_1/V1/rep_1/runs/A/pubmed/seed_1/V1/final.pt",
              "checkpoint_sha256": "039389dda38f6a9ac94e1efe63289207a3d1faa577a566aebe2e6f77c49837e3",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9dc10aa2c88712594d42f2faa888f83cc2f23d7c8851339cfaa33aa064bedef5",
                  "permutation_hash": "019041e3f82662f7abd705d56a94083a813acbe2ea2a311dbbe230eb6ac9f638",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "92998d2293102adea812df78ad14b464a7ac01d81cbf3de8ef0bcb709b83c334",
                  "permutation_hash": "f8d7ffbe66dae576ddae035fe9b3bc591f94ba3261ae6bd7be7699bdc76111de",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "f1df5a78f8f2e9d8281484097a64f1feba4c8e720f31e70c780819961ea6a914",
                  "permutation_hash": "80eaa82c66bc4eeba22e9764a73ede0d4de38bac452bce5c4f4818bdda8f4d9b",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "15f65cf8ba674aefef05c89eb266c6960167217146aa3e2e5d784bd3862d6a80",
                  "permutation_hash": "2ec0bd6e6c5b190223fb35c7008fde8b10ec192dad7f40a5559e522789ace767",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "b31c095d5f2d89b6e84b7b3feb4de6e60c27499d5f55a58c355994ebe054a144",
                  "permutation_hash": "9f9420979191912108fb42e829b55ff26b29bf4ddeef25af41bcbd687c905a77",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 39841,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.044921875,
              "wall_seconds": 80.14647908462211,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V1",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "683eca1e9fe6aca6031cc57d6d84709c80cd2fac18e75ff6c258affa6ad93b3e",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V2": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 1,
              "arm": "V2",
              "epochs": 5,
              "validation": {
                "ce": 0.14528662024262975,
                "balanced_ce": 0.1280747905002873,
                "auc": 0.9892853164628106,
                "mrr": 0.9242871436125047,
                "hits10": 0.9990974729241877,
                "hits20": 1.0,
                "mean_positive_rank": 1.2193140794223827,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.14654117203710176,
                "balanced_ce": 0.13085139177739907,
                "auc": 0.988405581657522,
                "mrr": 0.9153757306171566,
                "hits10": 0.9995487364620939,
                "hits20": 1.0,
                "mean_positive_rank": 1.2423285198555956,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.27276140042684144,
                  "nuisance_loss": 0.03120872372851914,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14465248384089657,
                    "balanced_ce": 0.13149281861440748,
                    "auc": 0.9884538644124125,
                    "mrr": 0.9149962915644324,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2454873646209386,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.2610791366443866,
                  "nuisance_loss": 0.030884895564263895,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12624829696933784,
                    "balanced_ce": 0.12966195737857641,
                    "auc": 0.9889396549055767,
                    "mrr": 0.9191899819494584,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2319494584837545,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.29483782132673597,
                  "nuisance_loss": 0.07082069436243425,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12207421444344259,
                    "balanced_ce": 0.12971216538075284,
                    "auc": 0.9891861392856678,
                    "mrr": 0.9218581396040783,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2242779783393503,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.2746244533660097,
                  "nuisance_loss": 0.05071359373525613,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12693873912396442,
                    "balanced_ce": 0.12839160236098945,
                    "auc": 0.9893031399470864,
                    "mrr": 0.9216148071743739,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2242779783393503,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.2893869248736236,
                  "nuisance_loss": 0.06925272637616015,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14528662024262975,
                    "balanced_ce": 0.1280747905002873,
                    "auc": 0.9892853164628106,
                    "mrr": 0.9242871436125047,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2193140794223827,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_1/V2/rep_1/runs/A/pubmed/seed_1/V2/final.pt",
              "checkpoint_sha256": "71b5d26eeff1c1e8efab9ab4059a94272c577121eaff218da8d1b4873bc4a668",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9dc10aa2c88712594d42f2faa888f83cc2f23d7c8851339cfaa33aa064bedef5",
                  "permutation_hash": "019041e3f82662f7abd705d56a94083a813acbe2ea2a311dbbe230eb6ac9f638",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "92998d2293102adea812df78ad14b464a7ac01d81cbf3de8ef0bcb709b83c334",
                  "permutation_hash": "f8d7ffbe66dae576ddae035fe9b3bc591f94ba3261ae6bd7be7699bdc76111de",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "f1df5a78f8f2e9d8281484097a64f1feba4c8e720f31e70c780819961ea6a914",
                  "permutation_hash": "80eaa82c66bc4eeba22e9764a73ede0d4de38bac452bce5c4f4818bdda8f4d9b",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "15f65cf8ba674aefef05c89eb266c6960167217146aa3e2e5d784bd3862d6a80",
                  "permutation_hash": "2ec0bd6e6c5b190223fb35c7008fde8b10ec192dad7f40a5559e522789ace767",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "b31c095d5f2d89b6e84b7b3feb4de6e60c27499d5f55a58c355994ebe054a144",
                  "permutation_hash": "9f9420979191912108fb42e829b55ff26b29bf4ddeef25af41bcbd687c905a77",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 40930,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.0615234375,
              "wall_seconds": 79.798138783779,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V2",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "fd4534157bebe1ccf874804a6b515345ce90f15b69f5ecb6592612027693f3f5",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 1,
              "arm": "V3",
              "epochs": 5,
              "validation": {
                "ce": 0.14874429637847772,
                "balanced_ce": 0.1280611425324778,
                "auc": 0.9893897271566162,
                "mrr": 0.9246046234651829,
                "hits10": 0.9990974729241877,
                "hits20": 1.0,
                "mean_positive_rank": 1.2188628158844765,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.14654117203710176,
                "balanced_ce": 0.13085139177739907,
                "auc": 0.988405581657522,
                "mrr": 0.9153757306171566,
                "hits10": 0.9995487364620939,
                "hits20": 1.0,
                "mean_positive_rank": 1.2423285198555956,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2681357474583719,
                  "nuisance_loss": 0.026375238466749176,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14331705679079082,
                    "balanced_ce": 0.13131272000042044,
                    "auc": 0.9884477450670541,
                    "mrr": 0.913868132719667,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2477436823104693,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.28898892800013226,
                  "nuisance_loss": 0.059406385556536004,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12788400188479193,
                    "balanced_ce": 0.12842568918583563,
                    "auc": 0.9890748710559241,
                    "mrr": 0.9215315545866087,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2287906137184115,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.3455294264583952,
                  "nuisance_loss": 0.12229085255724688,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12039533215126368,
                    "balanced_ce": 0.12858898535169788,
                    "auc": 0.9892348700458757,
                    "mrr": 0.9221478957264156,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2238267148014441,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.3306693761195574,
                  "nuisance_loss": 0.10813905849742393,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12466631809285149,
                    "balanced_ce": 0.12749054142210997,
                    "auc": 0.9893568700393593,
                    "mrr": 0.924098042701382,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2197653429602888,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.3953363543065886,
                  "nuisance_loss": 0.1767259125546035,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14874429637847772,
                    "balanced_ce": 0.1280611425324778,
                    "auc": 0.9893897271566162,
                    "mrr": 0.9246046234651829,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2188628158844765,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_1/V3/rep_1/runs/A/pubmed/seed_1/V3/final.pt",
              "checkpoint_sha256": "b7107083f1c738b10f4ca4820a4e40b97072591f2407297c420e9c78ace17213",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9dc10aa2c88712594d42f2faa888f83cc2f23d7c8851339cfaa33aa064bedef5",
                  "permutation_hash": "019041e3f82662f7abd705d56a94083a813acbe2ea2a311dbbe230eb6ac9f638",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "92998d2293102adea812df78ad14b464a7ac01d81cbf3de8ef0bcb709b83c334",
                  "permutation_hash": "f8d7ffbe66dae576ddae035fe9b3bc591f94ba3261ae6bd7be7699bdc76111de",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "f1df5a78f8f2e9d8281484097a64f1feba4c8e720f31e70c780819961ea6a914",
                  "permutation_hash": "80eaa82c66bc4eeba22e9764a73ede0d4de38bac452bce5c4f4818bdda8f4d9b",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "15f65cf8ba674aefef05c89eb266c6960167217146aa3e2e5d784bd3862d6a80",
                  "permutation_hash": "2ec0bd6e6c5b190223fb35c7008fde8b10ec192dad7f40a5559e522789ace767",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "b31c095d5f2d89b6e84b7b3feb4de6e60c27499d5f55a58c355994ebe054a144",
                  "permutation_hash": "9f9420979191912108fb42e829b55ff26b29bf4ddeef25af41bcbd687c905a77",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.0673828125,
              "wall_seconds": 74.79201819375157,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "e3cc43d7244681e74238ea77868130cee77748e425352f593075e8c0f1c2a42f",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_NULL": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 1,
              "arm": "V3_NULL",
              "epochs": 5,
              "validation": {
                "ce": 0.13862466087352954,
                "balanced_ce": 0.12981543396580508,
                "auc": 0.9889223557911611,
                "mrr": 0.9213421118091696,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.227436823104693,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.14654117203710176,
                "balanced_ce": 0.13085139177739907,
                "auc": 0.988405581657522,
                "mrr": 0.9153757306171566,
                "hits10": 0.9995487364620939,
                "hits20": 1.0,
                "mean_positive_rank": 1.2423285198555956,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2598701842232711,
                  "nuisance_loss": 0.017972164729144424,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1441250511928095,
                    "balanced_ce": 0.1316428140502086,
                    "auc": 0.9883934346042564,
                    "mrr": 0.914156081834331,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2459386281588447,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.23624186109130582,
                  "nuisance_loss": 0.003859971623670491,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13238191438480623,
                    "balanced_ce": 0.1318410433448277,
                    "auc": 0.9884914357674413,
                    "mrr": 0.9161903329322102,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2382671480144405,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.22999844449158344,
                  "nuisance_loss": 0.0013980209421586348,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12771638805585597,
                    "balanced_ce": 0.13268602894348536,
                    "auc": 0.9886487365435493,
                    "mrr": 0.9183537118216721,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2319494584837545,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.22860340181634659,
                  "nuisance_loss": 0.0007140605715297473,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14081008103179343,
                    "balanced_ce": 0.1305063454968673,
                    "auc": 0.9889045984894889,
                    "mrr": 0.9195085687978288,
                    "hits10": 0.9995487364620939,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2292418772563176,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.22331914587670731,
                  "nuisance_loss": 0.0004451777062462901,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13862466087352954,
                    "balanced_ce": 0.12981543396580508,
                    "auc": 0.9889223557911611,
                    "mrr": 0.9213421118091696,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.227436823104693,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_1/V3_NULL/rep_1/runs/A/pubmed/seed_1/V3_NULL/final.pt",
              "checkpoint_sha256": "6acc8a2062ed978e51fbb5de65ec43f510a4cc3d31c95d667067ee2b1040f025",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9dc10aa2c88712594d42f2faa888f83cc2f23d7c8851339cfaa33aa064bedef5",
                  "permutation_hash": "019041e3f82662f7abd705d56a94083a813acbe2ea2a311dbbe230eb6ac9f638",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "92998d2293102adea812df78ad14b464a7ac01d81cbf3de8ef0bcb709b83c334",
                  "permutation_hash": "f8d7ffbe66dae576ddae035fe9b3bc591f94ba3261ae6bd7be7699bdc76111de",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "f1df5a78f8f2e9d8281484097a64f1feba4c8e720f31e70c780819961ea6a914",
                  "permutation_hash": "80eaa82c66bc4eeba22e9764a73ede0d4de38bac452bce5c4f4818bdda8f4d9b",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "15f65cf8ba674aefef05c89eb266c6960167217146aa3e2e5d784bd3862d6a80",
                  "permutation_hash": "2ec0bd6e6c5b190223fb35c7008fde8b10ec192dad7f40a5559e522789ace767",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "b31c095d5f2d89b6e84b7b3feb4de6e60c27499d5f55a58c355994ebe054a144",
                  "permutation_hash": "9f9420979191912108fb42e829b55ff26b29bf4ddeef25af41bcbd687c905a77",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 106.169921875,
              "wall_seconds": 51.15926312515512,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_NULL",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "f2715965d69cf7f46c189a9bfffd1ca2b65e63a5c90a017a282e068670be994e",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_SHUFFLE": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 1,
              "arm": "V3_SHUFFLE",
              "epochs": 5,
              "validation": {
                "ce": 0.14562154814244418,
                "balanced_ce": 0.12968907197609408,
                "auc": 0.9889094807292549,
                "mrr": 0.9206732585004246,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2319494584837545,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.14654117203710176,
                "balanced_ce": 0.13085139177739907,
                "auc": 0.988405581657522,
                "mrr": 0.9153757306171566,
                "hits10": 0.9995487364620939,
                "hits20": 1.0,
                "mean_positive_rank": 1.2423285198555956,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2686050887633529,
                  "nuisance_loss": 0.02684010215388197,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14342162012186657,
                    "balanced_ce": 0.1313932458173583,
                    "auc": 0.9884301863131932,
                    "mrr": 0.9140937644886201,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2472924187725631,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.2902456031491359,
                  "nuisance_loss": 0.060181152508852795,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1270907915662232,
                    "balanced_ce": 0.13027571238808244,
                    "auc": 0.9886338810945015,
                    "mrr": 0.9196858070729912,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2378158844765343,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.3405406712554395,
                  "nuisance_loss": 0.11480048428186113,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.12714559924403537,
                    "balanced_ce": 0.13026354655148165,
                    "auc": 0.9888309474334999,
                    "mrr": 0.921185944019879,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2278880866425992,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.33047678218119675,
                  "nuisance_loss": 0.10559983378172749,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1300785382636291,
                    "balanced_ce": 0.12929541565846314,
                    "auc": 0.9889450004235688,
                    "mrr": 0.9230706693026188,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2242779783393503,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.39256558789768153,
                  "nuisance_loss": 0.1711222030636337,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14562154814244418,
                    "balanced_ce": 0.12968907197609408,
                    "auc": 0.9889094807292549,
                    "mrr": 0.9206732585004246,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2319494584837545,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_1/V3_SHUFFLE/rep_1/runs/A/pubmed/seed_1/V3_SHUFFLE/final.pt",
              "checkpoint_sha256": "4d4e5bbeb16210169695fcd47b0ddf3b0ddc2f9abe79b879466afa0a9a5cf500",
              "initialization": {
                "encoder": "ea8a4c3922d2f76b665f7ba7df59b6f5aa2c2e3bbfb52dc40a13db2e8f543df5",
                "relation": "d02940f97e308ce520fe4fbbf5864c75cd5379f34fdcf3fcafbbb33d7bc98859",
                "decoder": "a9c4228d4f37e393d17d376b131856893657c0aabad27115b8cfdfcc7378508a"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9dc10aa2c88712594d42f2faa888f83cc2f23d7c8851339cfaa33aa064bedef5",
                  "permutation_hash": "019041e3f82662f7abd705d56a94083a813acbe2ea2a311dbbe230eb6ac9f638",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "92998d2293102adea812df78ad14b464a7ac01d81cbf3de8ef0bcb709b83c334",
                  "permutation_hash": "f8d7ffbe66dae576ddae035fe9b3bc591f94ba3261ae6bd7be7699bdc76111de",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "f1df5a78f8f2e9d8281484097a64f1feba4c8e720f31e70c780819961ea6a914",
                  "permutation_hash": "80eaa82c66bc4eeba22e9764a73ede0d4de38bac452bce5c4f4818bdda8f4d9b",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "15f65cf8ba674aefef05c89eb266c6960167217146aa3e2e5d784bd3862d6a80",
                  "permutation_hash": "2ec0bd6e6c5b190223fb35c7008fde8b10ec192dad7f40a5559e522789ace767",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "b31c095d5f2d89b6e84b7b3feb4de6e60c27499d5f55a58c355994ebe054a144",
                  "permutation_hash": "9f9420979191912108fb42e829b55ff26b29bf4ddeef25af41bcbd687c905a77",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 170.900390625,
              "wall_seconds": 91.02751934807748,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_SHUFFLE",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "805dc4bb98bdb42ab6e03ef6a101de18eac3ab23ebe7e58ae42df6b405e06b94",
              "actual_decoder_initial_sha256": "a3911f9fa1c54bd80e9e0611761627bf19fde821dadb0ae9f4bf09ae80830de5",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            }
          }
        },
        {
          "seed": 2,
          "arms": {
            "V0": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 2,
              "arm": "A1",
              "epochs": 5,
              "validation": {
                "ce": 0.14247393424598032,
                "balanced_ce": 0.1346545622063422,
                "auc": 0.9876651255962544,
                "mrr": 0.91078127523299,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2581227436823104,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.15480124381043892,
                "balanced_ce": 0.14472064130051554,
                "auc": 0.9860339127806956,
                "mrr": 0.8966212700756924,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.296028880866426,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.28205527510080075,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1472346051645059,
                    "balanced_ce": 0.14156866281646663,
                    "auc": 0.986226193608349,
                    "mrr": 0.8970727126864311,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2915162454873645,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.2681933912552065,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14674244682611623,
                    "balanced_ce": 0.1397878005286195,
                    "auc": 0.9866618125969322,
                    "mrr": 0.9021293713306349,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2779783393501805,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.2662270656372938,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14495738903956626,
                    "balanced_ce": 0.1383852579603973,
                    "auc": 0.9870411050987892,
                    "mrr": 0.9042114511541406,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2779783393501805,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.26117465138021445,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14151568394427563,
                    "balanced_ce": 0.13563576461779797,
                    "auc": 0.9874838208988779,
                    "mrr": 0.9086177172706956,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2644404332129964,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.257819532442631,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14247393424598032,
                    "balanced_ce": 0.1346545622063422,
                    "auc": 0.9876651255962544,
                    "mrr": 0.91078127523299,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2581227436823104,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_2/V0/rep_1/runs/A/pubmed/seed_2/A1/final.pt",
              "checkpoint_sha256": "d220208ecc9f53c60b5d4efaae0b5dcc573f69789ad42678da5c50db569448de",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9812244acdffca05497b96852cc0eba5ee3474f9b26b9c6621a49e8ec7afcb43",
                  "permutation_hash": "d150680ddbd2d7c7a75f5994d9a31cd78186dfcbb063fc023e14115144d3d3e0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "94971b8bf734bc8faa98212a6b20e7964b4765395d96620d78d946b666761f9e",
                  "permutation_hash": "6e0ff262795d25a8e6a9a006e253fc722509acaa43086529b020b7c91dbfc20d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "b4e43b86e53893c49a276e752d547985f07ef64fbf373b73c201692adfb1b0ca",
                  "permutation_hash": "f82da99562be04cf7c2711a6de29ace79e451113fc74b6de6f8c71056f78a1a7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "7c3a243c18279a73f1bc729d22ec757492823b3860bfcc33ed388ba9a2b4f4bb",
                  "permutation_hash": "3f506ae3ed6fdbeb59a5c82a8e338e1bd01839e0259d7210ff8af8093c1728b7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "6551188660758d3ab31cd5c994c603576bcab126f00f1218e11b6b0a8c72c01a",
                  "permutation_hash": "12d85669ec739bb0ff3e88b4c2e06ca6f61b0fce819bf6b1f04a783a7d4f9944",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 26385,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 105.771484375,
              "wall_seconds": 44.69688879419118,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V0",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "e970a5b2979ef8267c5f5082ff22c1ff75d101c83d045fa4dff930d098694e67",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "VRAW": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 2,
              "arm": "A2",
              "epochs": 5,
              "validation": {
                "ce": 0.14056596210012182,
                "balanced_ce": 0.13357249522412235,
                "auc": 0.9878340286918895,
                "mrr": 0.9139929302045728,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2463898916967509,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.15480124381043892,
                "balanced_ce": 0.14472064130051554,
                "auc": 0.9860339127806956,
                "mrr": 0.8966212700756924,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.296028880866426,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.2816968903255959,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14857769967721646,
                    "balanced_ce": 0.14084246632328243,
                    "auc": 0.98638619768927,
                    "mrr": 0.8980536736628795,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2883574007220218,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.26440675316068035,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.15742037292139954,
                    "balanced_ce": 0.1376695293666932,
                    "auc": 0.9871635174608037,
                    "mrr": 0.9054479490625699,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2680505415162455,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.26225731894373894,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1630090749275226,
                    "balanced_ce": 0.13738358424560074,
                    "auc": 0.9873769716306742,
                    "mrr": 0.9045437827815986,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2716606498194947,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.2595935760376354,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1361300720529759,
                    "balanced_ce": 0.1353244785062523,
                    "auc": 0.9875426114148498,
                    "mrr": 0.9083163214142456,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2581227436823104,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.2554598878810389,
                  "nuisance_loss": 0.0,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14056596210012182,
                    "balanced_ce": 0.13357249522412235,
                    "auc": 0.9878340286918895,
                    "mrr": 0.9139929302045728,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2463898916967509,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_2/VRAW/rep_1/runs/A/pubmed/seed_2/A2/final.pt",
              "checkpoint_sha256": "5e4fe22f569ac6390b33a84dd9a49845adfef2be15050b52785cfc51befa3d6c",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9812244acdffca05497b96852cc0eba5ee3474f9b26b9c6621a49e8ec7afcb43",
                  "permutation_hash": "d150680ddbd2d7c7a75f5994d9a31cd78186dfcbb063fc023e14115144d3d3e0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "94971b8bf734bc8faa98212a6b20e7964b4765395d96620d78d946b666761f9e",
                  "permutation_hash": "6e0ff262795d25a8e6a9a006e253fc722509acaa43086529b020b7c91dbfc20d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "b4e43b86e53893c49a276e752d547985f07ef64fbf373b73c201692adfb1b0ca",
                  "permutation_hash": "f82da99562be04cf7c2711a6de29ace79e451113fc74b6de6f8c71056f78a1a7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "7c3a243c18279a73f1bc729d22ec757492823b3860bfcc33ed388ba9a2b4f4bb",
                  "permutation_hash": "3f506ae3ed6fdbeb59a5c82a8e338e1bd01839e0259d7210ff8af8093c1728b7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "6551188660758d3ab31cd5c994c603576bcab126f00f1218e11b6b0a8c72c01a",
                  "permutation_hash": "12d85669ec739bb0ff3e88b4c2e06ca6f61b0fce819bf6b1f04a783a7d4f9944",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 28481,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 166.90869140625,
              "wall_seconds": 78.14812106406316,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "relation_shuffle_marginal_diagnostics": {
                "true_mean": [
                  1.078922986984253,
                  0.0,
                  1.1887192726135254,
                  0.3942740559577942,
                  0.29003801941871643,
                  0.0,
                  0.2495190054178238,
                  0.7224630117416382,
                  0.3969303369522095,
                  1.363905906677246,
                  0.6740503311157227,
                  0.8787986636161804,
                  1.9263275861740112,
                  1.3468108177185059,
                  1.129670262336731,
                  0.9018827676773071,
                  1.725184679031372,
                  0.0,
                  1.680660367012024,
                  0.753161609172821,
                  0.5728186368942261,
                  0.0,
                  0.44311824440956116,
                  1.0448977947235107,
                  0.9760736227035522,
                  1.962124228477478,
                  0.9426422119140625,
                  1.138718605041504,
                  2.7092812061309814,
                  2.247612953186035,
                  1.6085197925567627,
                  1.5014110803604126
                ],
                "shuffled_mean": [
                  1.0366986989974976,
                  0.0,
                  1.1573044061660767,
                  0.37604793906211853,
                  0.2743037939071655,
                  0.0,
                  0.23932088911533356,
                  0.706933856010437,
                  0.40089505910873413,
                  1.3232970237731934,
                  0.6562844514846802,
                  0.8611284494400024,
                  1.8708887100219727,
                  1.2930001020431519,
                  1.1001925468444824,
                  0.8656315803527832,
                  1.6789608001708984,
                  0.0,
                  1.6446635723114014,
                  0.7340238094329834,
                  0.5551820397377014,
                  0.0,
                  0.43376222252845764,
                  1.0286014080047607,
                  1.0008339881896973,
                  1.9190373420715332,
                  0.9216143488883972,
                  1.1182295083999634,
                  2.6463723182678223,
                  2.190192461013794,
                  1.573268175125122,
                  1.4614057540893555
                ],
                "true_std": [
                  0.5479283928871155,
                  0.0,
                  0.5480839610099792,
                  0.2501465678215027,
                  0.18538744747638702,
                  0.0,
                  0.13391917943954468,
                  0.3328859806060791,
                  0.3116844594478607,
                  0.6351416707038879,
                  0.3094620406627655,
                  0.3892673850059509,
                  0.8876769542694092,
                  0.6981284618377686,
                  0.5224926471710205,
                  0.47771933674812317,
                  0.8361076712608337,
                  0.0,
                  0.7772427797317505,
                  0.39601510763168335,
                  0.3114500641822815,
                  0.0,
                  0.2252322882413864,
                  0.4841427803039551,
                  0.6603729724884033,
                  0.9139884114265442,
                  0.4388633072376251,
                  0.5121647119522095,
                  1.258329153060913,
                  1.1034296751022339,
                  0.7527596354484558,
                  0.7432700991630554
                ],
                "shuffled_std": [
                  0.5155359506607056,
                  0.0,
                  0.5193197131156921,
                  0.23532791435718536,
                  0.17344996333122253,
                  0.0,
                  0.12603634595870972,
                  0.31683585047721863,
                  0.2967410683631897,
                  0.6002203822135925,
                  0.2936967611312866,
                  0.37152501940727234,
                  0.8396946787834167,
                  0.6558917760848999,
                  0.4937308430671692,
                  0.44883009791374207,
                  0.7965302467346191,
                  0.0,
                  0.7416629195213318,
                  0.3785080909729004,
                  0.2966342866420746,
                  0.0,
                  0.21632693707942963,
                  0.46399810910224915,
                  0.636409342288971,
                  0.8720631003379822,
                  0.418025940656662,
                  0.4903808534145355,
                  1.1984604597091675,
                  1.0514358282089233,
                  0.7156945466995239,
                  0.7080298066139221
                ],
                "mean_absolute_standardized_mean_shift": 0.04759998992085457,
                "changed_candidate_fraction": 0.8606025442668042,
                "marginals_exactly_preserved": false,
                "donors": "matched training candidates; no labels used",
                "quantiles_true": [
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
                    0.0,
                    0.0
                  ],
                  [
                    1.1738965511322021,
                    0.0,
                    1.309097707271576,
                    0.4112660735845566,
                    0.2986353933811188,
                    0.0,
                    0.26960574090480804,
                    0.8024223744869232,
                    0.3590061813592911,
                    1.500614583492279,
                    0.7423093616962433,
                    0.9775580167770386,
                    2.1191229820251465,
                    1.4613020420074463,
                    1.2397767305374146,
                    0.979119747877121,
                    1.8831036686897278,
                    0.0,
                    1.8445901274681091,
                    0.8255526423454285,
                    0.6121753752231598,
                    0.0,
                    0.4824446737766266,
                    1.1496177911758423,
                    0.9858505129814148,
                    2.155538558959961,
                    1.0322046875953674,
                    1.2629566192626953,
                    2.9738967418670654,
                    2.4403940439224243,
                    1.7599557638168335,
                    1.6322384476661682
                  ],
                  [
                    1.6614640951156616,
                    0.0,
                    1.6971207857131958,
                    0.7036681771278381,
                    0.5189224779605865,
                    0.0,
                    0.39915575087070465,
                    1.027402400970459,
                    0.8241465389728546,
                    1.9656217098236084,
                    0.9615882933139801,
                    1.208607017993927,
                    2.750114679336548,
                    2.1029715538024902,
                    1.61785227060318,
                    1.4274264574050903,
                    2.587032675743103,
                    0.0,
                    2.4245238304138184,
                    1.1891270875930786,
                    0.9276494979858398,
                    0.0,
                    0.6895190477371216,
                    1.5113775134086609,
                    1.8229689002037048,
                    2.8504611253738403,
                    1.3640384674072266,
                    1.5983774662017822,
                    3.9178953170776367,
                    3.404055953025818,
                    2.343313455581665,
                    2.2854286432266235
                  ]
                ],
                "quantiles_shuffled": [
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
                    0.0,
                    0.0
                  ],
                  [
                    1.1274971961975098,
                    0.0,
                    1.2761605978012085,
                    0.39365406334400177,
                    0.28322726488113403,
                    0.0,
                    0.2582498788833618,
                    0.7850293517112732,
                    0.37375354766845703,
                    1.458501935005188,
                    0.7238946855068207,
                    0.9574937224388123,
                    2.062180280685425,
                    1.4047352075576782,
                    1.2105859518051147,
                    0.9392417669296265,
                    1.830025553703308,
                    0.0,
                    1.8029605150222778,
                    0.8052222430706024,
                    0.5926889181137085,
                    0.0,
                    0.4707312285900116,
                    1.1317425966262817,
                    1.0300862789154053,
                    2.103985905647278,
                    1.008575439453125,
                    1.239820957183838,
                    2.9031468629837036,
                    2.377434492111206,
                    1.721297264099121,
                    1.5881590247154236
                  ],
                  [
                    1.5832399129867554,
                    0.0,
                    1.6322831511497498,
                    0.667143702507019,
                    0.4868491142988205,
                    0.0,
                    0.3802093416452408,
                    0.9926938712596893,
                    0.8028575778007507,
                    1.883951187133789,
                    0.9242545366287231,
                    1.1690120697021484,
                    2.6376171112060547,
                    2.0011757612228394,
                    1.5501046180725098,
                    1.3575966358184814,
                    2.486375570297241,
                    0.0,
                    2.340005874633789,
                    1.1478081941604614,
                    0.8895328342914581,
                    0.0,
                    0.6672370731830597,
                    1.464375376701355,
                    1.8003332018852234,
                    2.74630343914032,
                    1.3187081813812256,
                    1.5473310947418213,
                    3.7742769718170166,
                    3.2760114669799805,
                    2.263150453567505,
                    2.198953151702881
                  ]
                ]
              },
              "variant": "VRAW",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "03ee040f8f7a93d97945896feb17dd0f4b440b8dc40b4d70d4a892c306b4b15c",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V1": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 2,
              "arm": "V1",
              "epochs": 5,
              "validation": {
                "ce": 0.14327775271990736,
                "balanced_ce": 0.13406477581837692,
                "auc": 0.9877499920580877,
                "mrr": 0.9103862405644898,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2545126353790614,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.15480124381043892,
                "balanced_ce": 0.14472064130051554,
                "auc": 0.9860339127806956,
                "mrr": 0.8966212700756924,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.296028880866426,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.37762498333015376,
                  "nuisance_loss": 0.09596487734880713,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14856676223355544,
                    "balanced_ce": 0.14081677884654414,
                    "auc": 0.9864002284012563,
                    "mrr": 0.8978935825506223,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2883574007220218,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.48769266344606876,
                  "nuisance_loss": 0.2240425477632218,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.15079408720599474,
                    "balanced_ce": 0.1363142977284581,
                    "auc": 0.9872937240971471,
                    "mrr": 0.9097673648553612,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2581227436823104,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.4196285700632466,
                  "nuisance_loss": 0.15827523979047933,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1531044409900876,
                    "balanced_ce": 0.13607765267878244,
                    "auc": 0.9873819302349828,
                    "mrr": 0.9071426943493731,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2639891696750902,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.4081952776759863,
                  "nuisance_loss": 0.15044711095591387,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1531720951203911,
                    "balanced_ce": 0.13528051928727147,
                    "auc": 0.9874940537476051,
                    "mrr": 0.9071543065338191,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2612815884476534,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.46927164443251157,
                  "nuisance_loss": 0.2118147233914998,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14327775271990736,
                    "balanced_ce": 0.13406477581837692,
                    "auc": 0.9877499920580877,
                    "mrr": 0.9103862405644898,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2545126353790614,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_2/V1/rep_1/runs/A/pubmed/seed_2/V1/final.pt",
              "checkpoint_sha256": "b2595f29f6387a704627448d9216fc52d146bf97e16bfb9676b14789734ac8b9",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9812244acdffca05497b96852cc0eba5ee3474f9b26b9c6621a49e8ec7afcb43",
                  "permutation_hash": "d150680ddbd2d7c7a75f5994d9a31cd78186dfcbb063fc023e14115144d3d3e0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "94971b8bf734bc8faa98212a6b20e7964b4765395d96620d78d946b666761f9e",
                  "permutation_hash": "6e0ff262795d25a8e6a9a006e253fc722509acaa43086529b020b7c91dbfc20d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "b4e43b86e53893c49a276e752d547985f07ef64fbf373b73c201692adfb1b0ca",
                  "permutation_hash": "f82da99562be04cf7c2711a6de29ace79e451113fc74b6de6f8c71056f78a1a7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "7c3a243c18279a73f1bc729d22ec757492823b3860bfcc33ed388ba9a2b4f4bb",
                  "permutation_hash": "3f506ae3ed6fdbeb59a5c82a8e338e1bd01839e0259d7210ff8af8093c1728b7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "6551188660758d3ab31cd5c994c603576bcab126f00f1218e11b6b0a8c72c01a",
                  "permutation_hash": "12d85669ec739bb0ff3e88b4c2e06ca6f61b0fce819bf6b1f04a783a7d4f9944",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 39841,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.044921875,
              "wall_seconds": 81.64337808592245,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V1",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "ed2966be246613bb6794b3988623969ea7630d493afaa73836bb4de6704f80f5",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": false,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V2": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 2,
              "arm": "V2",
              "epochs": 5,
              "validation": {
                "ce": 0.1311045865188873,
                "balanced_ce": 0.1351363834249971,
                "auc": 0.9878629097619545,
                "mrr": 0.9141150741556878,
                "hits10": 0.9990974729241877,
                "hits20": 1.0,
                "mean_positive_rank": 1.2459386281588447,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.15480124381043892,
                "balanced_ce": 0.14472064130051554,
                "auc": 0.9860339127806956,
                "mrr": 0.8966212700756924,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.296028880866426,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.36283495986006326,
                  "nuisance_loss": 0.08112196571245375,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14803273445362924,
                    "balanced_ce": 0.14084423866252974,
                    "auc": 0.9863974996415957,
                    "mrr": 0.8980461526039143,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2879061371841156,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.4843983611919814,
                  "nuisance_loss": 0.2200815486204293,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1500160378275249,
                    "balanced_ce": 0.1367109810347899,
                    "auc": 0.9873346860378736,
                    "mrr": 0.906833212665794,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2657942238267148,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.5153888766136434,
                  "nuisance_loss": 0.2554792225774791,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.13893277002417226,
                    "balanced_ce": 0.13660492593269602,
                    "auc": 0.9875285756118939,
                    "mrr": 0.9091347005381302,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2621841155234657,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.4367664256650541,
                  "nuisance_loss": 0.1790485535748303,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1548853882090943,
                    "balanced_ce": 0.13536370152875443,
                    "auc": 0.9876930852008369,
                    "mrr": 0.911401925391095,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2527075812274369,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.45934979896992445,
                  "nuisance_loss": 0.2026817315361566,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1311045865188873,
                    "balanced_ce": 0.1351363834249971,
                    "auc": 0.9878629097619545,
                    "mrr": 0.9141150741556878,
                    "hits10": 0.9990974729241877,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2459386281588447,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_2/V2/rep_1/runs/A/pubmed/seed_2/V2/final.pt",
              "checkpoint_sha256": "eb00a8a497527c9577048a40ffd2206a83b143bed527d6455f442beedab96582",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9812244acdffca05497b96852cc0eba5ee3474f9b26b9c6621a49e8ec7afcb43",
                  "permutation_hash": "d150680ddbd2d7c7a75f5994d9a31cd78186dfcbb063fc023e14115144d3d3e0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "94971b8bf734bc8faa98212a6b20e7964b4765395d96620d78d946b666761f9e",
                  "permutation_hash": "6e0ff262795d25a8e6a9a006e253fc722509acaa43086529b020b7c91dbfc20d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "b4e43b86e53893c49a276e752d547985f07ef64fbf373b73c201692adfb1b0ca",
                  "permutation_hash": "f82da99562be04cf7c2711a6de29ace79e451113fc74b6de6f8c71056f78a1a7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "7c3a243c18279a73f1bc729d22ec757492823b3860bfcc33ed388ba9a2b4f4bb",
                  "permutation_hash": "3f506ae3ed6fdbeb59a5c82a8e338e1bd01839e0259d7210ff8af8093c1728b7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "6551188660758d3ab31cd5c994c603576bcab126f00f1218e11b6b0a8c72c01a",
                  "permutation_hash": "12d85669ec739bb0ff3e88b4c2e06ca6f61b0fce819bf6b1f04a783a7d4f9944",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 40930,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.0615234375,
              "wall_seconds": 80.37475480185822,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V2",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "b7d630acbddfca675f8999c0db541f0dc543cd4b85c32dd1edf6025a70cc4758",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 2,
              "arm": "V3",
              "epochs": 5,
              "validation": {
                "ce": 0.1541205152689229,
                "balanced_ce": 0.13491453775827875,
                "auc": 0.9876642092217415,
                "mrr": 0.9123757397335918,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.25,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.15480124381043892,
                "balanced_ce": 0.14472064130051554,
                "auc": 0.9860339127806956,
                "mrr": 0.8966212700756924,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.296028880866426,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.402345871552825,
                  "nuisance_loss": 0.1205303739471775,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14685535377958575,
                    "balanced_ce": 0.1410698292815069,
                    "auc": 0.9863474452293136,
                    "mrr": 0.8977290146175525,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2879061371841156,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.654954918142822,
                  "nuisance_loss": 0.3904159153915114,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.15893689023049856,
                    "balanced_ce": 0.1373434105554699,
                    "auc": 0.9872276127670111,
                    "mrr": 0.9059255200275056,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2685018050541517,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.6789533037485348,
                  "nuisance_loss": 0.4172114469110966,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1423859215929269,
                    "balanced_ce": 0.13631653609740485,
                    "auc": 0.9873855499143088,
                    "mrr": 0.9093341876735379,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2581227436823104,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.6976274552030696,
                  "nuisance_loss": 0.43993546306673026,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1456189743923912,
                    "balanced_ce": 0.1350996698599678,
                    "auc": 0.9875214329816627,
                    "mrr": 0.9105024588327837,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2545126353790614,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.994962467915482,
                  "nuisance_loss": 0.7369234044518735,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1541205152689229,
                    "balanced_ce": 0.13491453775827875,
                    "auc": 0.9876642092217415,
                    "mrr": 0.9123757397335918,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.25,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_2/V3/rep_1/runs/A/pubmed/seed_2/V3/final.pt",
              "checkpoint_sha256": "524aa00afcdf34625c83104fbcdaa346b9abc6ae5828577786f626b467e70a52",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9812244acdffca05497b96852cc0eba5ee3474f9b26b9c6621a49e8ec7afcb43",
                  "permutation_hash": "d150680ddbd2d7c7a75f5994d9a31cd78186dfcbb063fc023e14115144d3d3e0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "94971b8bf734bc8faa98212a6b20e7964b4765395d96620d78d946b666761f9e",
                  "permutation_hash": "6e0ff262795d25a8e6a9a006e253fc722509acaa43086529b020b7c91dbfc20d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "b4e43b86e53893c49a276e752d547985f07ef64fbf373b73c201692adfb1b0ca",
                  "permutation_hash": "f82da99562be04cf7c2711a6de29ace79e451113fc74b6de6f8c71056f78a1a7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "7c3a243c18279a73f1bc729d22ec757492823b3860bfcc33ed388ba9a2b4f4bb",
                  "permutation_hash": "3f506ae3ed6fdbeb59a5c82a8e338e1bd01839e0259d7210ff8af8093c1728b7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "6551188660758d3ab31cd5c994c603576bcab126f00f1218e11b6b0a8c72c01a",
                  "permutation_hash": "12d85669ec739bb0ff3e88b4c2e06ca6f61b0fce819bf6b1f04a783a7d4f9944",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 167.0673828125,
              "wall_seconds": 80.05545518407598,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "3185ad19c7aa09dfb3205e2b0386fafc05dc3c8a81cdd27033878089ba4387a2",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_NULL": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 2,
              "arm": "V3_NULL",
              "epochs": 5,
              "validation": {
                "ce": 0.14314334759485572,
                "balanced_ce": 0.13470204734888142,
                "auc": 0.9876452657241722,
                "mrr": 0.9114474261698992,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2558664259927799,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.15480124381043892,
                "balanced_ce": 0.14472064130051554,
                "auc": 0.9860339127806956,
                "mrr": 0.8966212700756924,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.296028880866426,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.3011477554941343,
                  "nuisance_loss": 0.019114736643839732,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14719338760542075,
                    "balanced_ce": 0.14157940602316177,
                    "auc": 0.9862271150738313,
                    "mrr": 0.896847080917478,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2919675090252707,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.27118752979569966,
                  "nuisance_loss": 0.0030723628729497753,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14644093796832056,
                    "balanced_ce": 0.1397452621083492,
                    "auc": 0.9866680133978026,
                    "mrr": 0.9019413448565073,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2784296028880866,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.26704362221062183,
                  "nuisance_loss": 0.0010162332148158587,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14329283788230132,
                    "balanced_ce": 0.13831922090702492,
                    "auc": 0.9870635257285382,
                    "mrr": 0.9039320975354369,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2770758122743682,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.26149647977824014,
                  "nuisance_loss": 0.0006239746488871686,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1404029564699985,
                    "balanced_ce": 0.13556584963288265,
                    "auc": 0.9875065062590417,
                    "mrr": 0.9082918047155412,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2644404332129964,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 0.2578526569219927,
                  "nuisance_loss": 0.00046012994021617085,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14314334759485572,
                    "balanced_ce": 0.13470204734888142,
                    "auc": 0.9876452657241722,
                    "mrr": 0.9114474261698992,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2558664259927799,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_2/V3_NULL/rep_1/runs/A/pubmed/seed_2/V3_NULL/final.pt",
              "checkpoint_sha256": "e003fe1f905df4bc5edaecdfb39eede4afc3bc96cfdec058b75fe9f2b0c4e76c",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9812244acdffca05497b96852cc0eba5ee3474f9b26b9c6621a49e8ec7afcb43",
                  "permutation_hash": "d150680ddbd2d7c7a75f5994d9a31cd78186dfcbb063fc023e14115144d3d3e0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "94971b8bf734bc8faa98212a6b20e7964b4765395d96620d78d946b666761f9e",
                  "permutation_hash": "6e0ff262795d25a8e6a9a006e253fc722509acaa43086529b020b7c91dbfc20d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "b4e43b86e53893c49a276e752d547985f07ef64fbf373b73c201692adfb1b0ca",
                  "permutation_hash": "f82da99562be04cf7c2711a6de29ace79e451113fc74b6de6f8c71056f78a1a7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "7c3a243c18279a73f1bc729d22ec757492823b3860bfcc33ed388ba9a2b4f4bb",
                  "permutation_hash": "3f506ae3ed6fdbeb59a5c82a8e338e1bd01839e0259d7210ff8af8093c1728b7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "6551188660758d3ab31cd5c994c603576bcab126f00f1218e11b6b0a8c72c01a",
                  "permutation_hash": "12d85669ec739bb0ff3e88b4c2e06ca6f61b0fce819bf6b1f04a783a7d4f9944",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 106.17919921875,
              "wall_seconds": 53.07870143512264,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_NULL",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "aca7ee01e906e5d08fbe4cf896e9a5cf46f49c963164601162ad4280c3c8179b",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            },
            "V3_SHUFFLE": {
              "state": "COMPLETE",
              "phase": "A",
              "dataset": "pubmed",
              "seed": 2,
              "arm": "V3_SHUFFLE",
              "epochs": 5,
              "validation": {
                "ce": 0.1534113431110994,
                "balanced_ce": 0.13605681535554406,
                "auc": 0.9873451988899243,
                "mrr": 0.9075534874271337,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.2590252707581226,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "A0_frozen_NCNC": {
                "ce": 0.15480124381043892,
                "balanced_ce": 0.14472064130051554,
                "auc": 0.9860339127806956,
                "mrr": 0.8966212700756924,
                "hits10": 0.9986462093862816,
                "hits20": 1.0,
                "mean_positive_rank": 1.296028880866426,
                "queries": 2216,
                "negatives_per_query": 20
              },
              "history": [
                {
                  "epoch": 1,
                  "loss": 0.385701989599814,
                  "nuisance_loss": 0.1038978426432651,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.14669468019163007,
                    "balanced_ce": 0.1408677690917069,
                    "auc": 0.9863727117110219,
                    "mrr": 0.8984102076723918,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.285649819494585,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 2,
                  "loss": 0.6529928951834639,
                  "nuisance_loss": 0.3882715246743626,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1594265449706276,
                    "balanced_ce": 0.13775885818280725,
                    "auc": 0.987077688805732,
                    "mrr": 0.9024622677262568,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2770758122743682,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 3,
                  "loss": 0.6104765956600507,
                  "nuisance_loss": 0.3466479761732949,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1608964619706992,
                    "balanced_ce": 0.1374522973672622,
                    "auc": 0.987168257153423,
                    "mrr": 0.9029210523231281,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.272563176895307,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 4,
                  "loss": 0.7561837463743157,
                  "nuisance_loss": 0.49424431369536453,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.15049385011670957,
                    "balanced_ce": 0.13576293827426064,
                    "auc": 0.9872964783116553,
                    "mrr": 0.9065841499054496,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.263086642599278,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                },
                {
                  "epoch": 5,
                  "loss": 1.2894124413530033,
                  "nuisance_loss": 1.0294417111823957,
                  "null_loss": 0.0,
                  "validation": {
                    "ce": 0.1534113431110994,
                    "balanced_ce": 0.13605681535554406,
                    "auc": 0.9873451988899243,
                    "mrr": 0.9075534874271337,
                    "hits10": 0.9986462093862816,
                    "hits20": 1.0,
                    "mean_positive_rank": 1.2590252707581226,
                    "queries": 2216,
                    "negatives_per_query": 20
                  }
                }
              ],
              "checkpoint": "/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/CHRI_V18_1S/executions/A/pubmed/seed_2/V3_SHUFFLE/rep_1/runs/A/pubmed/seed_2/V3_SHUFFLE/final.pt",
              "checkpoint_sha256": "61e5606c7f06b0652888b8677726840d7e162b1a87c8cbd9878969679cdef786",
              "initialization": {
                "encoder": "27beab5ae9421a6d92a8f4ad4c56c98f41ec74724cd4aba03dcfc04c06d0c253",
                "relation": "84f5df3f63b5075a4b2469162a2f5def65e10f2868870a9f030324504aa722d6",
                "decoder": "5be411f38c74eca525712bdb6723c9075669ae454cf450fdc4ab682a9af04547"
              },
              "training_trace": [
                {
                  "epoch": 1,
                  "official_negative_hash": "9812244acdffca05497b96852cc0eba5ee3474f9b26b9c6621a49e8ec7afcb43",
                  "permutation_hash": "d150680ddbd2d7c7a75f5994d9a31cd78186dfcbb063fc023e14115144d3d3e0",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 2,
                  "official_negative_hash": "94971b8bf734bc8faa98212a6b20e7964b4765395d96620d78d946b666761f9e",
                  "permutation_hash": "6e0ff262795d25a8e6a9a006e253fc722509acaa43086529b020b7c91dbfc20d",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 3,
                  "official_negative_hash": "b4e43b86e53893c49a276e752d547985f07ef64fbf373b73c201692adfb1b0ca",
                  "permutation_hash": "f82da99562be04cf7c2711a6de29ace79e451113fc74b6de6f8c71056f78a1a7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 4,
                  "official_negative_hash": "7c3a243c18279a73f1bc729d22ec757492823b3860bfcc33ed388ba9a2b4f4bb",
                  "permutation_hash": "3f506ae3ed6fdbeb59a5c82a8e338e1bd01839e0259d7210ff8af8093c1728b7",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                },
                {
                  "epoch": 5,
                  "official_negative_hash": "6551188660758d3ab31cd5c994c603576bcab126f00f1218e11b6b0a8c72c01a",
                  "permutation_hash": "12d85669ec739bb0ff3e88b4c2e06ca6f61b0fce819bf6b1f04a783a7d4f9944",
                  "retained_train_pairs": 36864,
                  "official_floor_batch_tail": 812,
                  "mask": "all positives in this minibatch removed from NCNC message graph; own target removed from raw-star views"
                }
              ],
              "trainable_parameters": 41284,
              "encoder_trainable": true,
              "relation_parameters": 2096,
              "downstream_decoder_capacity_matched": true,
              "frozen_NCNC_parameters": 591364,
              "frozen_I1_parameters": 0,
              "peak_gpu_mb": 169.15234375,
              "wall_seconds": 65.83939933916554,
              "checkpoint_selection": "fixed final epoch; no best-validation selection",
              "test_accessed": false,
              "variant": "V3_SHUFFLE",
              "replicate": 1,
              "canonical_protocol": "CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1",
              "score_vector_sha256": "3d21ac3f82194faca222fab61b4738ab883caa71f932efb61accf503bed21cd9",
              "actual_decoder_initial_sha256": "1980f6a8e93cdc64a164c971c28ee2f76d2133c9099da132e3acb1a32b0e81de",
              "zero_init_asserted": true,
              "nuisance_labels_used": false,
              "nuisance_encoder_gradients": false,
              "conditional_null_regularization": false
            }
          }
        }
      ],
      "effects": {
        "V1_vs_V0": {
          "ce": {
            "mean": -0.009581764246450283,
            "median": -0.012114305955454222,
            "std": 0.007825316971529859,
            "wins": 0,
            "per_seed": [
              -0.012114305955454222,
              -0.01582716830996958,
              -0.0008038184739270482
            ]
          },
          "mrr": {
            "mean": 0.001340016615287376,
            "median": 0.001811723675442023,
            "std": 0.00155385796251772,
            "wins": 2,
            "per_seed": [
              0.001811723675442023,
              0.002603360838920321,
              -0.00039503466850021596
            ]
          },
          "hits10": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.0001750784416582792,
            "median": 8.486646183325508e-05,
            "std": 0.00027302123828982665,
            "wins": 2,
            "per_seed": [
              -4.14201279830273e-05,
              0.0004817889911246098,
              8.486646183325508e-05
            ]
          }
        },
        "V1_vs_VRAW": {
          "ce": {
            "mean": -0.014656769236159045,
            "median": -0.012705917475466039,
            "std": 0.013030395976447213,
            "wins": 0,
            "per_seed": [
              -0.012705917475466039,
              -0.02855259961322555,
              -0.002711790619785548
            ]
          },
          "mrr": {
            "mean": -0.001641728875483491,
            "median": -0.0014189731247495896,
            "std": 0.0018635945429786034,
            "wins": 1,
            "per_seed": [
              -0.0014189731247495896,
              0.00010047613838215508,
              -0.0036066896400830384
            ]
          },
          "hits10": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0004512635379061436,
            "wins": 1,
            "per_seed": [
              0.0004512635379061436,
              -0.0004512635379061436,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": -5.457519321239168e-05,
            "median": -8.403663380185389e-05,
            "std": 0.00023335631708664312,
            "wins": 1,
            "per_seed": [
              -0.00027180177149443985,
              0.0001921128256591187,
              -8.403663380185389e-05
            ]
          }
        },
        "V2_vs_V0": {
          "ce": {
            "mean": -0.001080161559362409,
            "median": -0.004762850508973002,
            "std": 0.01107722027838303,
            "wins": 1,
            "per_seed": [
              -0.004762850508973002,
              -0.009846981896207252,
              0.011369347727093027
            ]
          },
          "mrr": {
            "mean": 0.0035653004403004194,
            "median": 0.003333798922697806,
            "std": 0.0006689934212740896,
            "wins": 3,
            "per_seed": [
              0.004319296828321995,
              0.003042805569881457,
              0.003333798922697806
            ]
          },
          "hits10": {
            "mean": 0.00015042117930204787,
            "median": 0.0004512635379061436,
            "std": 0.0005210742501711498,
            "wins": 2,
            "per_seed": [
              -0.0004512635379061436,
              0.0004512635379061436,
              0.0004512635379061436
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.0002717372858805911,
            "median": 0.00022228191101147932,
            "std": 0.00010757452007400433,
            "wins": 3,
            "per_seed": [
              0.00022228191101147932,
              0.00039514578093025055,
              0.00019778416570004342
            ]
          }
        },
        "V2_vs_VRAW": {
          "ce": {
            "mean": -0.0061551665490711715,
            "median": -0.005354462028984819,
            "std": 0.016031897944658778,
            "wins": 1,
            "per_seed": [
              -0.005354462028984819,
              -0.022572413199463223,
              0.009461375581234527
            ]
          },
          "mrr": {
            "mean": 0.0005835549495295522,
            "median": 0.0005399208693432911,
            "std": 0.0004847032978176178,
            "wins": 3,
            "per_seed": [
              0.001088600028130382,
              0.0005399208693432911,
              0.00012214395111498355
            ]
          },
          "hits10": {
            "mean": 0.00015042117930204787,
            "median": 0.0,
            "std": 0.0002605371250855749,
            "wins": 1,
            "per_seed": [
              0.0,
              0.0,
              0.0004512635379061436
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 4.208365100992021e-05,
            "median": 2.8881070064934455e-05,
            "std": 5.792434986245452e-05,
            "wins": 2,
            "per_seed": [
              -8.099732499933232e-06,
              0.00010546961546475941,
              2.8881070064934455e-05
            ]
          }
        },
        "V3_vs_V0": {
          "ce": {
            "mean": -0.012569072892049693,
            "median": -0.012755979621151284,
            "std": 0.00084469250977771,
            "wins": 0,
            "per_seed": [
              -0.012755979621151284,
              -0.013304658032055217,
              -0.011646581022942581
            ]
          },
          "mrr": {
            "mean": 0.0025555630023139284,
            "median": 0.0027119390837804236,
            "std": 0.0008932362460442085,
            "wins": 3,
            "per_seed": [
              0.0027119390837804236,
              0.003360285422559617,
              0.0015944645006017444
            ]
          },
          "hits10": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0004512635379061436,
            "wins": 1,
            "per_seed": [
              -0.0004512635379061436,
              0.0004512635379061436,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.00019927751675811548,
            "median": 9.919245005141075e-05,
            "std": 0.0002648226456367925,
            "wins": 2,
            "per_seed": [
              9.919245005141075e-05,
              0.0004995564747358738,
              -9.16374512938134e-07
            ]
          }
        },
        "V3_vs_VRAW": {
          "ce": {
            "mean": -0.017644077881758456,
            "median": -0.013554553168801081,
            "std": 0.007263236151644747,
            "wins": 0,
            "per_seed": [
              -0.013347591141163101,
              -0.026030089335311188,
              -0.013554553168801081
            ]
          },
          "mrr": {
            "mean": -0.00042618248845693874,
            "median": -0.000518757716411189,
            "std": 0.001239890326901741,
            "wins": 1,
            "per_seed": [
              -0.000518757716411189,
              0.0008574007220214508,
              -0.001617190470981078
            ]
          },
          "hits10": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": -3.03761181125554e-05,
            "median": -0.0001311891934600018,
            "std": 0.0002089627664043489,
            "wins": 1,
            "per_seed": [
              -0.0001311891934600018,
              0.0002098803092703827,
              -0.0001698194701480471
            ]
          }
        },
        "V3_vs_V3_NULL": {
          "ce": {
            "mean": -0.011133240460217903,
            "median": -0.010977167674067173,
            "std": 0.0010999772131045792,
            "wins": 0,
            "per_seed": [
              -0.012302918201638355,
              -0.010119635504948182,
              -0.010977167674067173
            ]
          },
          "mrr": {
            "mean": 0.002713137911693845,
            "median": 0.0032625116560133227,
            "std": 0.0015833110336101492,
            "wins": 3,
            "per_seed": [
              0.003948588515375606,
              0.0032625116560133227,
              0.0009283135636926065
            ]
          },
          "hits10": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0004512635379061436,
            "wins": 1,
            "per_seed": [
              -0.0004512635379061436,
              0.0004512635379061436,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.00020386448029215595,
            "median": 0.00012527857785205043,
            "std": 0.00023431537768767676,
            "wins": 3,
            "per_seed": [
              0.00012527857785205043,
              0.00046737136545516034,
              1.8943497569257062e-05
            ]
          }
        },
        "V3_vs_V3_SHUFFLE": {
          "ce": {
            "mean": -0.004628592578386603,
            "median": -0.0031227482360335346,
            "std": 0.004850923693703291,
            "wins": 0,
            "per_seed": [
              -0.010053857341302791,
              -0.0031227482360335346,
              -0.0007091721578234844
            ]
          },
          "mrr": {
            "mean": 0.004196950011480756,
            "median": 0.0039313649647583215,
            "std": 0.0005435691657178876,
            "wins": 3,
            "per_seed": [
              0.003837232763225895,
              0.0039313649647583215,
              0.0048222523064580525
            ]
          },
          "hits10": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0004512635379061436,
            "wins": 1,
            "per_seed": [
              -0.0004512635379061436,
              0.0004512635379061436,
              0.0
            ]
          },
          "hits20": {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "wins": 0,
            "per_seed": [
              0.0,
              0.0,
              0.0
            ]
          },
          "auc": {
            "mean": 0.0003696994182991187,
            "median": 0.0003190103318171378,
            "std": 9.584621953055686e-05,
            "wins": 3,
            "per_seed": [
              0.00030984149571888775,
              0.0004802464273613305,
              0.0003190103318171378
            ]
          }
        }
      },
      "RAW_vs_Z": {
        "ce": {
          "mean": 0.005075004989708763,
          "median": 0.0019079721458584997,
          "std": 0.0066580754282736625,
          "wins": 3,
          "per_seed": [
            0.0005916115200118172,
            0.012725431303255971,
            0.0019079721458584997
          ]
        },
        "mrr": {
          "mean": 0.002981745490770867,
          "median": 0.0032116549715828224,
          "std": 0.000414814886577021,
          "wins": 3,
          "per_seed": [
            0.0032306968001916125,
            0.002502884700538166,
            0.0032116549715828224
          ]
        },
        "hits10": {
          "mean": 0.0,
          "median": 0.0,
          "std": 0.0004512635379061436,
          "wins": 1,
          "per_seed": [
            -0.0004512635379061436,
            0.0004512635379061436,
            0.0
          ]
        },
        "hits20": {
          "mean": 0.0,
          "median": 0.0,
          "std": 0.0,
          "wins": 0,
          "per_seed": [
            0.0,
            0.0,
            0.0
          ]
        },
        "auc": {
          "mean": 0.0002296536348706709,
          "median": 0.00023038164351141255,
          "std": 6.038982610091983e-05,
          "wins": 3,
          "per_seed": [
            0.00023038164351141255,
            0.00028967616546549113,
            0.00016890309563510897
          ]
        }
      },
      "metrics": {
        "V0": {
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
        "VRAW": {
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
        "V1": {
          "ce": {
            "mean": 0.1436006119095724,
            "median": 0.14327775271990736,
            "std": 0.007509971939278108,
            "wins": 3,
            "per_seed": [
              0.13625727635241772,
              0.15126680665639208,
              0.14327775271990736
            ]
          },
          "mrr": {
            "mean": 0.9188731641236153,
            "median": 0.9223855529248127,
            "std": 0.007386160797296975,
            "wins": 3,
            "per_seed": [
              0.9223855529248127,
              0.9238476988815436,
              0.9103862405644898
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
            "mean": 0.9886371274360629,
            "median": 0.988789430577096,
            "std": 0.0008216397757147201,
            "wins": 3,
            "per_seed": [
              0.988789430577096,
              0.989371959673005,
              0.9877499920580877
            ]
          }
        },
        "V2": {
          "ce": {
            "mean": 0.1350990092224845,
            "median": 0.1311045865188873,
            "std": 0.008890962055847067,
            "wins": 3,
            "per_seed": [
              0.1289058209059365,
              0.14528662024262975,
              0.1311045865188873
            ]
          },
          "mrr": {
            "mean": 0.9210984479486285,
            "median": 0.9242871436125047,
            "std": 0.006055364219927319,
            "wins": 3,
            "per_seed": [
              0.9248931260776927,
              0.9242871436125047,
              0.9141150741556878
            ]
          },
          "hits10": {
            "mean": 0.9989470517448856,
            "median": 0.9990974729241877,
            "std": 0.0002605371250855749,
            "wins": 3,
            "per_seed": [
              0.9986462093862816,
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
            "mean": 0.9887337862802852,
            "median": 0.9890531326160905,
            "std": 0.0007630837223426581,
            "wins": 3,
            "per_seed": [
              0.9890531326160905,
              0.9892853164628106,
              0.9878629097619545
            ]
          }
        },
        "V3": {
          "ce": {
            "mean": 0.1465879205551718,
            "median": 0.14874429637847772,
            "std": 0.008810961635398495,
            "wins": 3,
            "per_seed": [
              0.13689895001811478,
              0.14874429637847772,
              0.1541205152689229
            ]
          },
          "mrr": {
            "mean": 0.920088710510642,
            "median": 0.9232857683331511,
            "std": 0.006712099773583826,
            "wins": 3,
            "per_seed": [
              0.9232857683331511,
              0.9246046234651829,
              0.9123757397335918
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
            "mean": 0.9886613265111627,
            "median": 0.9889300431551304,
            "std": 0.0008935935943999154,
            "wins": 3,
            "per_seed": [
              0.9889300431551304,
              0.9893897271566162,
              0.9876642092217415
            ]
          }
        },
        "V3_NULL": {
          "ce": {
            "mean": 0.1354546800949539,
            "median": 0.13862466087352954,
            "std": 0.00967146908427741,
            "wins": 3,
            "per_seed": [
              0.12459603181647642,
              0.13862466087352954,
              0.14314334759485572
            ]
          },
          "mrr": {
            "mean": 0.9173755725989481,
            "median": 0.9193371798177755,
            "std": 0.005230882156549986,
            "wins": 3,
            "per_seed": [
              0.9193371798177755,
              0.9213421118091696,
              0.9114474261698992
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
            "mean": 0.9884574620308705,
            "median": 0.9888047645772784,
            "std": 0.0007058357130780621,
            "wins": 3,
            "per_seed": [
              0.9888047645772784,
              0.9889223557911611,
              0.9876452657241722
            ]
          }
        },
        "V3_SHUFFLE": {
          "ce": {
            "mean": 0.1419593279767852,
            "median": 0.14562154814244418,
            "std": 0.013656511558250838,
            "wins": 3,
            "per_seed": [
              0.126845092676812,
              0.14562154814244418,
              0.1534113431110994
            ]
          },
          "mrr": {
            "mean": 0.9158917604991612,
            "median": 0.9194485355699252,
            "std": 0.0072470742325366376,
            "wins": 3,
            "per_seed": [
              0.9194485355699252,
              0.9206732585004246,
              0.9075534874271337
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
            "mean": 0.9882916270928637,
            "median": 0.9886202016594116,
            "std": 0.0008322952316044345,
            "wins": 3,
            "per_seed": [
              0.9886202016594116,
              0.9889094807292549,
              0.9873451988899243
            ]
          }
        }
      }
    }
  },
  "test_accessed": false,
  "variant_gates": {
    "V1": {
      "preliminary_pass": false,
      "all_gates_pass": false
    },
    "V2": {
      "preliminary_pass": false,
      "all_gates_pass": false
    },
    "V3": {
      "preliminary_pass": false,
      "all_gates_pass": false
    }
  }
}
