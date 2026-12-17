# Feature dependency

{
  "GRAPH": "Exactly recoverable from unweighted2-section of candidate-masked raw-star hypergraph.",
  "MULT": "Exactly reconstructable from endpoint-exclusive weighted incidence projections: m_u(w),m_v(w); M=dot(m_u,m_v), S=count(both>0). Whole-hypergraph weighted2-section alone lacks the removed shared-hyperedge triple-incidence correction; recoverability from that single matrix is not established here.",
  "HDP_PAIR": "Exact incidence/grouping functions; endpoint weights alone do not specify compatibility grouping. No claim of hypergraph exclusivity.",
  "source": "All raw-stars are deterministic functions of the original training graph, so every feature is reconstructable from that source graph. No native hypergraph-exclusive novelty claimed."
}

{
  "cora": [
    {
      "seed": 0,
      "splits": {
        "train": {
          "exact_equality_rate": 0.7877025462962963,
          "Pearson": 0.2963944970013006,
          "Spearman": 0.958757174224471,
          "top10pct_rank_overlap": 0.4600694444444444,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 34560,
            "zero_fraction": 0.7877025462962963,
            "mean": 3.6944155092592594,
            "median": 0.0,
            "p75": 0.0,
            "p90": 6.0,
            "p95": 14.0,
            "max": 157.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 20296,
              "S": {
                "count": 20296,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 1954,
              "S": {
                "count": 1954,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 12310,
              "S": {
                "count": 12310,
                "zero_fraction": 0.0,
                "mean": 4.622664500406174,
                "median": 3.0,
                "p75": 5.0,
                "p90": 10.0,
                "p95": 14.0,
                "max": 44.0
              }
            }
          }
        },
        "validation": {
          "exact_equality_rate": 0.9724787253304363,
          "Pearson": 0.24206571214964165,
          "Spearman": 0.9983825196159004,
          "top10pct_rank_overlap": 0.9710144927536232,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 5523,
            "zero_fraction": 0.9724787253304363,
            "mean": 0.9628824913996017,
            "median": 0.0,
            "p75": 0.0,
            "p90": 0.0,
            "p95": 0.0,
            "max": 154.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 4865,
              "S": {
                "count": 4865,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 234,
              "S": {
                "count": 234,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 424,
              "S": {
                "count": 424,
                "zero_fraction": 0.0,
                "mean": 3.936320754716981,
                "median": 3.0,
                "p75": 5.0,
                "p90": 8.0,
                "p95": 10.0,
                "max": 38.0
              }
            }
          }
        }
      }
    },
    {
      "seed": 1,
      "splits": {
        "train": {
          "exact_equality_rate": 0.7888888888888889,
          "Pearson": 0.29142637047124537,
          "Spearman": 0.9581157802042769,
          "top10pct_rank_overlap": 0.4615162037037037,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 34560,
            "zero_fraction": 0.7888888888888889,
            "mean": 3.702170138888889,
            "median": 0.0,
            "p75": 0.0,
            "p90": 6.0,
            "p95": 14.0,
            "max": 157.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 20288,
              "S": {
                "count": 20288,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 1951,
              "S": {
                "count": 1951,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 12321,
              "S": {
                "count": 12321,
                "zero_fraction": 0.0,
                "mean": 4.586072559045532,
                "median": 3.0,
                "p75": 5.0,
                "p90": 9.0,
                "p95": 14.0,
                "max": 44.0
              }
            }
          }
        },
        "validation": {
          "exact_equality_rate": 0.9724787253304363,
          "Pearson": 0.24206571214964165,
          "Spearman": 0.9983825196159004,
          "top10pct_rank_overlap": 0.9710144927536232,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 5523,
            "zero_fraction": 0.9724787253304363,
            "mean": 0.9628824913996017,
            "median": 0.0,
            "p75": 0.0,
            "p90": 0.0,
            "p95": 0.0,
            "max": 154.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 4865,
              "S": {
                "count": 4865,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 234,
              "S": {
                "count": 234,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 424,
              "S": {
                "count": 424,
                "zero_fraction": 0.0,
                "mean": 3.936320754716981,
                "median": 3.0,
                "p75": 5.0,
                "p90": 8.0,
                "p95": 10.0,
                "max": 38.0
              }
            }
          }
        }
      }
    },
    {
      "seed": 2,
      "splits": {
        "train": {
          "exact_equality_rate": 0.7878472222222223,
          "Pearson": 0.2921606298144291,
          "Spearman": 0.9584879725036212,
          "top10pct_rank_overlap": 0.4678819444444444,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 34560,
            "zero_fraction": 0.7878472222222223,
            "mean": 3.752546296296296,
            "median": 0.0,
            "p75": 0.0,
            "p90": 6.0,
            "p95": 14.0,
            "max": 157.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 20278,
              "S": {
                "count": 20278,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 1926,
              "S": {
                "count": 1926,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 12356,
              "S": {
                "count": 12356,
                "zero_fraction": 0.0,
                "mean": 4.597847199741016,
                "median": 3.0,
                "p75": 5.0,
                "p90": 10.0,
                "p95": 14.0,
                "max": 44.0
              }
            }
          }
        },
        "validation": {
          "exact_equality_rate": 0.9724787253304363,
          "Pearson": 0.24206571214964165,
          "Spearman": 0.9983825196159004,
          "top10pct_rank_overlap": 0.9710144927536232,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 5523,
            "zero_fraction": 0.9724787253304363,
            "mean": 0.9628824913996017,
            "median": 0.0,
            "p75": 0.0,
            "p90": 0.0,
            "p95": 0.0,
            "max": 154.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 4865,
              "S": {
                "count": 4865,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 234,
              "S": {
                "count": 234,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 424,
              "S": {
                "count": 424,
                "zero_fraction": 0.0,
                "mean": 3.936320754716981,
                "median": 3.0,
                "p75": 5.0,
                "p90": 8.0,
                "p95": 10.0,
                "max": 38.0
              }
            }
          }
        }
      }
    }
  ],
  "pubmed": [
    {
      "seed": 0,
      "splits": {
        "train": {
          "exact_equality_rate": 0.8565565321180556,
          "Pearson": 0.8956245320361844,
          "Spearman": 0.991694685955284,
          "top10pct_rank_overlap": 0.8114691840277778,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 368640,
            "zero_fraction": 0.8565565321180556,
            "mean": 4.583468967013889,
            "median": 0.0,
            "p75": 0.0,
            "p90": 13.0,
            "p95": 32.0,
            "max": 555.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 232453,
              "S": {
                "count": 232453,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 11484,
              "S": {
                "count": 11484,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 124703,
              "S": {
                "count": 124703,
                "zero_fraction": 0.0,
                "mean": 23.52606593265599,
                "median": 11.0,
                "p75": 31.0,
                "p90": 64.0,
                "p95": 86.0,
                "max": 258.0
              }
            }
          }
        },
        "validation": {
          "exact_equality_rate": 0.9837974901151797,
          "Pearson": 0.9103366878167722,
          "Spearman": 0.9997560286341594,
          "top10pct_rank_overlap": 1.0,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 46536,
            "zero_fraction": 0.9837974901151797,
            "mean": 0.5014827230531201,
            "median": 0.0,
            "p75": 0.0,
            "p90": 0.0,
            "p95": 0.0,
            "max": 302.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 41871,
              "S": {
                "count": 41871,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 1584,
              "S": {
                "count": 1584,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 3081,
              "S": {
                "count": 3081,
                "zero_fraction": 0.0,
                "mean": 15.089581304771178,
                "median": 5.0,
                "p75": 16.0,
                "p90": 42.0,
                "p95": 68.0,
                "max": 237.0
              }
            }
          }
        }
      }
    },
    {
      "seed": 1,
      "splits": {
        "train": {
          "exact_equality_rate": 0.8568115234375,
          "Pearson": 0.8953011825088573,
          "Spearman": 0.9917134203550887,
          "top10pct_rank_overlap": 0.8110622829861112,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 368640,
            "zero_fraction": 0.8568115234375,
            "mean": 4.579456922743056,
            "median": 0.0,
            "p75": 0.0,
            "p90": 13.0,
            "p95": 32.0,
            "max": 555.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 232361,
              "S": {
                "count": 232361,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 11593,
              "S": {
                "count": 11593,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 124686,
              "S": {
                "count": 124686,
                "zero_fraction": 0.0,
                "mean": 23.494145292975954,
                "median": 11.0,
                "p75": 31.0,
                "p90": 63.0,
                "p95": 86.0,
                "max": 258.0
              }
            }
          }
        },
        "validation": {
          "exact_equality_rate": 0.9837974901151797,
          "Pearson": 0.9103366878167722,
          "Spearman": 0.9997560286341594,
          "top10pct_rank_overlap": 1.0,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 46536,
            "zero_fraction": 0.9837974901151797,
            "mean": 0.5014827230531201,
            "median": 0.0,
            "p75": 0.0,
            "p90": 0.0,
            "p95": 0.0,
            "max": 302.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 41871,
              "S": {
                "count": 41871,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 1584,
              "S": {
                "count": 1584,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 3081,
              "S": {
                "count": 3081,
                "zero_fraction": 0.0,
                "mean": 15.089581304771178,
                "median": 5.0,
                "p75": 16.0,
                "p90": 42.0,
                "p95": 68.0,
                "max": 237.0
              }
            }
          }
        }
      }
    },
    {
      "seed": 2,
      "splits": {
        "train": {
          "exact_equality_rate": 0.8566758897569444,
          "Pearson": 0.8953337954424997,
          "Spearman": 0.991708480713798,
          "top10pct_rank_overlap": 0.811767578125,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 368640,
            "zero_fraction": 0.8566758897569444,
            "mean": 4.590494791666667,
            "median": 0.0,
            "p75": 0.0,
            "p90": 13.0,
            "p95": 32.0,
            "max": 555.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 232262,
              "S": {
                "count": 232262,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 11595,
              "S": {
                "count": 11595,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 124783,
              "S": {
                "count": 124783,
                "zero_fraction": 0.0,
                "mean": 23.508907463356387,
                "median": 11.0,
                "p75": 31.0,
                "p90": 64.0,
                "p95": 86.0,
                "max": 258.0
              }
            }
          }
        },
        "validation": {
          "exact_equality_rate": 0.9837974901151797,
          "Pearson": 0.9103366878167722,
          "Spearman": 0.9997560286341594,
          "top10pct_rank_overlap": 1.0,
          "rank_tie_policy": "stable candidate order; heavy ties limit interpretation",
          "count_difference": {
            "count": 46536,
            "zero_fraction": 0.9837974901151797,
            "mean": 0.5014827230531201,
            "median": 0.0,
            "p75": 0.0,
            "p90": 0.0,
            "p95": 0.0,
            "max": 302.0
          },
          "conditional_S_by_GRAPH": {
            "G0": {
              "count": 41871,
              "S": {
                "count": 41871,
                "zero_fraction": 1.0,
                "mean": 0.0,
                "median": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "max": 0.0
              }
            },
            "G1": {
              "count": 1584,
              "S": {
                "count": 1584,
                "zero_fraction": 0.0,
                "mean": 1.0,
                "median": 1.0,
                "p75": 1.0,
                "p90": 1.0,
                "p95": 1.0,
                "max": 1.0
              }
            },
            "G2plus": {
              "count": 3081,
              "S": {
                "count": 3081,
                "zero_fraction": 0.0,
                "mean": 15.089581304771178,
                "median": 5.0,
                "p75": 16.0,
                "p90": 42.0,
                "p95": 68.0,
                "max": 237.0
              }
            }
          }
        }
      }
    }
  ]
}
