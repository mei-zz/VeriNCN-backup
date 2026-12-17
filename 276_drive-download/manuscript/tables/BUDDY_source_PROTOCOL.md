# Official-source BUDDY baseline — frozen protocol

Workspace: DCDLP-main. Date: 2026-10-18. Training and validation authorized by the user's request to add a modern external baseline. Historical methods and test records remain sources of comparison.

## Source and model

- Official author repository: https://github.com/melifluos/subgraph-sketching ; commit 3562d94a07d1166faa0949030824bf75ad9bb2c4, Apache-2.0.
- Paper: Graph Neural Networks for Link Prediction with Subgraph Sketching, ICLR 2023, https://openreview.net/pdf?id=m1oqEOAozQU .
- Import the official BUDDY network and official ElphHashes feature equations unchanged. This repository describes itself as an author reimplementation; results are an adapted benchmark, not the original public benchmark reproduction.
- Hyperparameters follow the official citation-data README commands and parser defaults: hidden1024, batch1024, Adam1e-4, no weight decay, feature/label dropout0.5, two hash hops. PubMed: three hash hops and feature dropout0.2. MinHash128/HLL precision8, SIGN k=0 (official one-step GCN feature preprocessing), no learned node embeddings, no RA or degree-normalized feature append, floor_sf/use_zero_one false.
- No hyperparameter sweep, rescue tuning, validation-selected checkpoint, or result-based configuration change.

## Populations, masking, orientation

- Existing canonical Cora/PubMed/CiteSeer split, ten optimizer seeds0–9; original x/train/validation inputs. No new split.
- Training negatives: exact BUDGET20 schedule for epochs1–20, whose first5 match the original formal experiment. Epochs21–100 sample uniformly with replacement from the seed's unique first5-epoch negative-candidate pool using a predeclared RNG. No validation/test-positive exclusion. Unknown false negatives remain a limitation.
- The host consumes both orientations of every training-positive edge. BUDDY therefore retains both positive occurrences and the matching 2×undirected-edge negative count; endpoints are canonicalized only inside feature lookup/prediction. This preserves the host candidate occurrence count and 1:1 training class balance.
- Validation: one positive plus20 frozen negatives, same midpoint rank and six metrics as the paper.
- Official BUDDY's global training-graph precomputation can retain training targets. This adapter instead removes the queried edge from closed-ball sketches and degree-normalized one-hop attribute preprocessing. It does not delete other positives in the minibatch. This matches the individual auxiliary-feature masking scope; NCNC's host still has a different batch-mask scope.
- The official hash equations are unchanged. Candidate-local registers are obtained by exact unions of precomputed closed one-hop registers and independently checked against full graph deletion on toy examples for hops2/3. One-hop GCN target deletion is checked against full masked propagation.
- Explicitly include self-loops for every vertex before calling upstream sketch propagation, avoiding its edge-index-based omission of high-index isolated vertices. Duplicate loops do not change min/max aggregation. This compatibility correction was identified in the prelaunch toy check, before any formal training.
- Canonical endpoint order (min,max) is used consistently for training and scoring, yielding wrapper endpoint-swap invariance while retaining the official directional feature coordinates. No endpoint-averaged predictor is introduced.
- Features use training graph, attributes, candidate keys and fixed sketches only; no candidate labels or heldout graph edges. Validation candidate keys may enter a label-free cache, with no fitted population normalization.

## Budgets and outputs

- 30 training trajectories =3datasets×10seeds, 100 epochs each. Save fixed checkpoints5,20,100 and validation scores/CE/MRR/Hits10/Hits20/AUC/AP. Fixed20 is the matching-epoch comparison; fixed100 is a longer reference. All checkpoints are reported; no convergence claim.
- Report train time, preprocessing time, parameters, memory and validation inference. Equal epochs do not imply equal compute; optimizer, minibatch and architecture differ.
- Primary validation paired contrasts: complete20−BUDDY20 and complete20−BUDDY100 on three datasets, six-test Holm family; report all seed differences, wins, exact two-sided sign-flip and paired-bootstrap intervals. Five-epoch comparisons are descriptive. These comparisons do not establish novelty of the proposed model.
- Output: result/PAPER_BUDDY_BASELINE_20261018, raw runs under PAPER_BUDDY_BASELINE_20261018/training; local reporting copies are also placed in E:/Z/后续实验结果_20261018/09_BUDDY_BASELINE_20261018.

## Test boundary

The earlier test authorizations covered named historical checkpoints only. New BUDDY test evaluation is currently OFF. The concrete proposed final batch is60 fixed checkpoints (epochs20 and100 ×3datasets×10seeds), all scored once after the experiment definition is frozen, without selection. It requires the user's explicit authorization for this new batch. Training/validation proceeds independently; completion without authorization is reported as TRAINING_COMPLETE_TEST_CLOSED.

## Execution and stopping

Use mei_env on the verified server, shared CPU feature preprocessing, GPU feature extraction and at most4 concurrent GPU training jobs (at most3 while preprocessing is active). Preserve a2GiB disk reserve and GPU memory admission. Failure stops the controller and preserves records. No automatic parameter/batch-size tuning after failure. Foreground stops after the detached pipeline is demonstrably making progress; no long monitoring.
