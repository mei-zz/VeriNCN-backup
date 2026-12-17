# Official LPFormer comparison adapter

Upstream: https://github.com/HarryShomer/LPFormer

Pinned master commit: `3ca80aba3bd1ba4903ec5c042608e4a034110c9f`.
The repository's `main` branch contains only the initial README and is NOT the
implementation. All model/module/PPR Python source under `third_party/LPFormer_official`
comes verbatim from the master archive at this commit. No upstream dataset reader
or test evaluator is invoked.

## Comparison scope

This compares the same newly derived discovery population using each model's
documented recipe. LPFormer is not the NCNC backbone and does not have the same
capacity or optimizer update count. Epoch-matched scores and measured wall times
must both be reported. A fixed epoch-20 checkpoint is not an estimate of fully
converged official 100-epoch LPFormer performance.

Inputs are exclusively `../common_inputs/{dataset}.npz` with exactly four keys:
`x`, `train`, `valid_pos`, `valid_neg`. No old validation or historical test data
is read. Training negatives must be supplied by the common protocol as
`{dataset}_negatives_seed{seed}.npy`; no alternate sampler silently replaces them.

The architecture, predictor, Adam optimizer, component dropouts, PPR alpha/epsilon
and thresholds follow the official `scripts/replicate_heart.sh` dataset commands.
Changes to the official experiment recipe are explicit:

- Shared train-derived split and discovery negative population.
- 20 epochs with fixed checkpoint observations at 5 and 20; no score selection.
- One sampled known-innertrain-nonedge per positive, instead of unrestricted
  `torch.randint` pairs (which can include self loops/observed edges).
- Batch positive edges removed from propagation and pair adjacency for both
  positive and negative forwards. The official positive-only mask behavior is
  therefore strengthened and made common within a training step.
- PPR remains the official full-innertrain precomputation. It includes training
  target edges: `ppr_training_target_masked=false`. It contains no discovery edges.
- Evaluation uses full innertrain adjacency; global PPR is unchanged.
- Validation CE averages all positive and negative candidates; MRR and Hits use
  average optimistic/pessimistic rank for ties. No test evaluator is called.

## Torch compatibility

Official `get_ppr_vals` has a documented recent-PyTorch sparse-zero issue and its
current workaround fails under the server's torch 2.8 (misaligned mask sizes).
`compatibility.py` subclasses only that lookup, directly gathering source and
target PPR values at the same selected sparse coordinates. It does not change
learned layers, attention, PPR definitions or count features. Each result records
the compatibility SHA and all upstream source hashes.

`toy_smoke.py` tests all three official dataset model configurations on a synthetic
graph: forward/backward finite values and exact lookup equality with a dense PPR
reference. This is a dependency/correctness check, not predictive evidence.

## Commands

Use `/home/ubuntu/anaconda3/envs/mei_env/bin/python`:

```text
run.py prepare --dataset cora
run.py smoke --dataset cora --seed 0
run.py train --dataset cora --seed 0 --epochs 20
```

Repeat datasets cora/pubmed/citeseer and seeds 0/1/2. Prepare each dataset once,
before concurrent training. Cache writes require a single owner per dataset.
Status and results are atomic JSON in `runtime/`; completed jobs are resumable.

PPR preparation uses the official CPU numba algorithm with up to 16 threads and
can run alongside GPU jobs. The server already has required torch, PyG,
torch_sparse, torch_scatter, ogb, scipy, sklearn and numba; no dependency installation
was required. Preserve actual preparation runtime and PPR file size in comparison.
