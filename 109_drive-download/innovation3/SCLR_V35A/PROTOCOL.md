# V35A Protocol Lock

Workspace: `DCDLP-main`. New code lives in `HYPERGRAPH_RESEARCH/SCLR_V35A`; artifacts live in `result/innovation3/SCLR_V35A`. V3.1 manuscript, historical test records, R-HSPE and DSR implementations are read-only.

## Data and splits

For each dataset, only the frozen benchmark archive members `x` and `train` are read. A deterministic seed partitions source train-positive edges into 80% inner training, 10% discovery and 10% confirmation. The discovery and confirmation partitions are independent of model seeds. Confirmation candidates are not feature-prepared or scored unless Phase A passes its gate. No historical validation or test candidates are reused.

The train-only negative sampler draws eight endpoint-corruption candidates per inner-training positive from a deterministic canonical-pair hash partition. It filters inner-training positives only. Evaluation negatives are separately sampled from the other hash partition, exclude source train positives, and are disjoint across discovery and confirmation. The training sampler never receives evaluation candidate arrays. A residual false-negative risk remains because a link withheld from the inner-training split can be sampled as a negative; this is disclosed and not corrected using held-out labels.

## Frozen model and objective arms

All arms use the official NCNC host, optimizer groups and dataset-specific learning rates from the frozen strong-backbone protocol. M3 consists of the frozen 75-parameter R-HSPE expert, the existing 75-parameter GRAPH expert, the existing 75-parameter PBD expert, and the existing 83-parameter router. A0–A5 share this exact M3 model, initialization, positive/negative groups, batch order, target masking and number of updates. A6 uses the frozen M1 NCNC+R-HSPE host with A3's objective. R-HSPE and DSR definitions are not changed.

- A0: original equal-class BCE on each positive and its shared group of eight negatives.
- A1: ordinary N-pair/listwise loss, `logsumexp([s_pos, s_negatives]) - s_pos`.
- A2: A1 with detached score-hardness weights `1 + sigmoid(s_neg - s_pos)`, normalized to mean one within each group.
- A3: A1 with candidate-conditioned structural-similarity weights. Similarity is an RBF of squared train-standardized distance between the positive and each negative over the frozen R-HSPE, GRAPH and PBD descriptors. Bandwidth is the median positive-descriptor squared distance, fit on inner training only. Weights are clipped at 0.05 and normalized to mean one within a group.
- A4: A3 weights cyclically permuted among the eight negatives of each positive; each group keeps the exact weight marginal while breaking candidate correspondence.
- A5: A1 with the same RBF construction using only the frozen GRAPH descriptor.
- A6: M1 plus A3.

No loss temperature, bandwidth, architecture, sampling ratio, optimizer or checkpoint is tuned on discovery or confirmation outcomes. The final epoch is always evaluated.

## Schedule and gates

Phase A: Cora, PubMed and CiteSeer; seeds 0–2; five epochs; discovery MRR primary. CE, Hits@10, Hits@20 and AUC are secondary. A3 advances only if its mean MRR is positive with at least two of three paired wins against each A0, A1, A2, A4 and A5 on at least one dataset. If it does not pass, stop.

Phase B: train seeds 3–7 from scratch under the frozen Phase A configuration; evaluate on the fresh sealed confirmation population. A3 is replicated only if it has positive mean MRR and at least three of five paired wins against every listed control on at least one dataset. Only then run a separately labeled 20-epoch robustness protocol for seeds 0–2.

Test access is prohibited at every stage. No manuscript update is automated.
