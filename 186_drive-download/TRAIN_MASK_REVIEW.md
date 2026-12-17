# Stage 52 training-mask source review

## Finding: changing `data.adj_t` alone is incorrect

Read-only review; no SSH, training, historical modification, or test access was performed for this review.

Authoritative source:

`E:/我的资料库/Documents/Downloads/DCDLP-main/HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/vendor/NeuralCommonNeighbor-11d597013750da17ce7468e344bec756a7af39a4/NeighborOverlap.py`, function `train`, lines 26 onward.

`benchmark173.py:78` imports the official model/utils modules and AST-extracts this exact `train` and `set_seed`; descendants receive it as `scope['train']`.

With `maskinput=True`, the official loop reconstructs every minibatch adjacency from **all** `split_edge['train']['edge']`, after clearing the current permutation rows. It does not use `data.adj_t` in this branch. Installing a dropped outer graph only into `data.adj_t`/`edge_index` while supplying the original full positive population therefore silently restores dropped edges during training.

Supplying only outer-view positives in `split_edge` is also unsuitable: it changes the training target population, negative-to-positive indexing, optimization steps, and original schedule semantics.

## Minimal correct loop

Retain the complete original positive population `tr`, original negative array `neg`, batch size, optimizer, and `scope['PermIterator']`. Replace only the minibatch graph construction with an outer-visible-edge restriction:

```python
# Construct all tensors and outer views before the training RNG snapshot.
# outer_edges is [E_visible, 2], without self-loops, one canonical orientation.
# int64 keys avoid orientation and original-row-index dependence.
def canonical_key(edge_2_by_B, n):
    return edge_2_by_B.min(0).values * n + edge_2_by_B.max(0).values

positive = tr.T
outer = outer_edges.T
outer_key = canonical_key(outer, n)

model.train()
predictor.train()
if alpha is not None:
    predictor.setalpha(alpha)
# `neg` is taken from the unchanged original scheduled array; do not sample anew.
negative = torch.as_tensor(neg.T.copy(), dtype=torch.long, device=tr.device)
losses = []
for perm in scope['PermIterator'](tr.device, len(tr), batch_size):
    optimizer.zero_grad()  # retain original behavior
    batch_key = canonical_key(positive[:, perm], n)
    # torch.isin is illustrative; sorted searchsorted is equivalent and avoids
    # old PyTorch API availability issues. Neither consumes random numbers.
    keep = ~torch.isin(outer_key, batch_key)
    adj = SparseTensor.from_edge_index(
        outer[:, keep], sparse_sizes=(n, n)
    ).to_device(tr.device, non_blocking=True).to_symmetric()
    h = model(data.x, adj)
    pos_out = predictor.multidomainforward(
        h, adj, positive[:, perm], cndropprobs=cnprobs)
    neg_out = predictor.multidomainforward(
        h, adj, negative[:, perm], cndropprobs=cnprobs)
    loss = -F.logsigmoid(pos_out).mean() - F.logsigmoid(-neg_out).mean()
    loss.backward()
    optimizer.step()
    losses.append(loss)
return np.average([loss.item() for loss in losses])
```

Use the existing exact `pred.set_store(...)` API to install the selected outer-view auxiliary cache before the epoch; that cache must contain the **original fixed positive/negative candidate population**, calculated from that outer view. Replacing graph adjacency while leaving clean R/G/P/gate or L3 caches installed would leak clean structure into the missing-structure condition. Every auxiliary target remains candidate-masked according to the frozen host convention; the host adjacency additionally masks the whole positive minibatch. Do not claim all auxiliary features use whole-minibatch removal, since that is a different protocol.

## Budget and RNG details

The official vendor `utils.py:8` `PermIterator(training=True)` uses one `torch.randperm` per epoch and **drops the incomplete final batch**. Its actual step count is:

`floor(len(tr) / batch_size)`

Do not substitute `range(0, len(tr), batch_size)`, pad the tail, or report ceil as actual steps. Retain this iterator for all arms and both clean/drop epochs. Positive supervision includes the same full population before permutation; as in the original protocol, the randomly permuted tail is omitted in each epoch.

`SOC_EXTERNAL_LONG100_20261020/runner.py:26` `schedule` is the original 100-epoch generator. Citation epochs 1–20 reuse frozen schedule entries; epochs 21–100 draw from the fixed candidate pool with its private NumPy RandomState. Preserve it and verify all negative hashes. Never call the general PyG negative sampler for a dropped graph: doing so can introduce known original training positives as sampled negatives and would no longer match the comparison.

View selection should be a fixed epoch cycle, not an extra call to the global training RNG. View construction, train-only normalization fitting, and donor/shuffle generation use separate local generators. Build/cache views before initialization or save and restore Python, NumPy, CPU Torch and CUDA RNG states. Calling `randperm` twice to inspect then run the iterator changes the trajectory; record the actual iterator's index, rather than reconstructing it.

Reusing the schedule and initial RNG does not guarantee identical end-of-epoch RNG hashes after different graph computations: NCNC operations or model branches may consume graph-dependent randomness. Record those hashes as diagnostics, not a false required equality across different outer views. The no-op clean custom-loop replay should, however, be verified numerically from the same state and RNG before full training.

## Required bounded checks before launch

1. Canonical batch-target keys have empty intersection with keys of the constructed adjacency, including reverse edges and duplicate original rows.
2. Every minibatch adjacency key belongs to the selected outer graph; its edge count cannot exceed that graph.
3. A positive target already absent from the outer graph stays absent without deleting any unrelated edge by original row index.
4. Toy graph with reversed candidate orientation produces exactly the same masked adjacency.
5. Clean outer graph/custom loop versus official loop: compare one actual update from identical parameters, RNG, negatives and permutation. The canonical mask is stricter if duplicate/reverse positive rows exist; explicitly assert original positives have unique undirected identities before demanding exact replay.
6. Record actual steps (floor), permutation hash, negative hash, graph hash and selected view per epoch. Match old learning rates, 100 epochs, loss reduction, target population, and Adam groups.
7. Full validation uses its declared outer graph and corresponding rebuilt caches; evaluation restores train RNG and selected training store/adjacency before continuing.

## Recommendation

Implement a new stage-local train function with the graph restriction above; preserve the historical official source. This is a necessary correctness change for the new outer-view protocol, not a change to the frozen I1/I2 architecture. No new training is needed to validate the graph-mask identities and clean one-step replay.
