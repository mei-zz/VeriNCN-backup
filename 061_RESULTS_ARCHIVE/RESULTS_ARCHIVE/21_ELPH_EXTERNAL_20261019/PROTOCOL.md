# ELPH external comparison: author model, shared-protocol adaptation

Date2026-10-19, DCDLP-main. L1/L2/L3 designs are now retained for scoped evidence; stop new method variants and fill an external baseline gap. This task trains/evaluates only training/validation. No new test access, no new graph partition, no changes to prior models/results.

## Source and fixed configuration

Author repository https://github.com/melifluos/subgraph-sketching, commit3562d94a07d1166faa0949030824bf75ad9bb2c4. Reuse the already installed author ELPH class, GCN/message-passing, link predictor and hashing equations; do not substitute a custom ELPH-style MLP. Source model code is unchanged.

Citation commands/defaults in the pinned README and src/runners/run.py: hidden1024,batch1024,Adam1e−4,weight_decay0,feature_prop=gcn,label_dropout.5,max_hash_hops2 andfeature_dropout.5 forCora/CiteSeer; PubMed3hops anddropout.2. MinHash128,HLLp8,no node embedding,no RA,no new loss. Exact configuration is config.json and frozen with source before fitting.100epochs is the author's default long budget,20the project's matched-epoch primary budget. No tuning against validation/test or selecting whichever budget makes the baseline look weaker.

## Data and target masking adaptation

Use existing common_inputs/{dataset}.npz, which contains onlyx/train/valid_pos/valid_neg. Same canonical LPsplit and validation candidate hashes,1positive+20negatives/query. No default author random split or automatic dataset downloads. This is a shared-protocol comparison, not reproduction of published original-split scores.

First20epochs use exact BUDGET20 negative arrays per seed; positive occurrence population is both train orientations, then canonicalized for the undirected ordered-sketch predictor. Counts match existing NCNC/BUDDY population.21–100resample the first5epoch unique fixed negative pool with the already frozen BUDDY extension seed formula. This is a fixed-pool long-budget reference, not native unrestricted100epoch negative resampling.

During each minibatch, remove every positive target edge and its reverse from the entire feature/sketch message-passing graph before calling author ELPH.forward. Negative examples are already nonedges. This matches the host's batch-positive deletion semantics. It differs from BUDDY's candidate-local precomputed deletion, and from the author's unmasked default training graph; explicitly disclose this adaptation. Validation uses train-only graph without heldout positives. Do not claim all methods share identical preprocessing contexts.

Canonicalize query endpoints before ordered subgraph feature construction. Explicit self-loops include all vertices, including high-index isolates; GCN normalization handles existing loops while max/min sketch aggregation is duplicate-invariant. Keep author equations, no learned-model simplification. Cast structural features to model float32 and move cardinality tensors to the current GPU without changing values.

## First external batch

Cora/PubMed/CiteSeer × seeds0–2 =9complete100epoch fits. Record all validation5/20/100 scores and six metrics; save losslessly compressed float32 model checkpoints20and100. Primary comparison20, long reference100, all results reported whether favorable or unfavorable. Do not condition completion on baseline weakness.

Author-source model+hyperparameters do not make this identical to an official leaderboard reproduction: split,candidate metric,sampling extension and target masking are explicitly adapted. Label it author-model shared-protocol ELPH. Same epochs are not equal compute. Baseline n3 must be compared to corresponding model seeds0–2 when presenting paired differences; full proposed-model n10 summaries can be shown with clear n labels.

## Minimal implementation preflight and resource plan

One toy checks batch deletion against independent physical graph deletion, hashes/node embeddings, canonical endpoint invariance and high-index isolates. One real1024example forward/backward per dataset checks model compatibility, finite gradients, memory and throughput; those discarded models are not part of reported fitting runs. No strict statistical-audit campaign.

Controller chooses up to3workers using actual profiled peak memory and free-GPU admission,2torch threads each. Require2GiB filesystem reserve and enough space for all18fixed checkpoint files, measured from model counts. Store only small score arrays, logs and losslessly compressed20/100weights; no new massive feature cache. Previously completed19/20checkpoints were locally backed up/SHA256verified before cleaning only their remote duplicates, freeing175MB; no dataset/dependency removal.

Run detached, verify actual optimization minibatches and no errors then stop foreground monitoring. At completion aggregate nine fits, all budgets and all six metrics. No automatic new baseline, more seeds, tuning, method variants or test. Prepare a concrete frozen test-evaluation plan after results if needed; previous test authorizations do not include ELPH.
