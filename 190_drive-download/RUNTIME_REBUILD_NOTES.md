# Read-only runtime rebuild audit

Scope: local sources only. No SSH, training, checkpoint loading, or historical result changes performed by this audit agent.

## Recommended minimal interface

Implement `build_view(dataset, retained_train, original_valid_keys, view_root)` and `install_view(model, pred, data, clean_a, clean_stores, view, seed, arm, clean_gate_norm)` in the new task only. Build all view-dependent arrays for **validation unique candidates only**; retain x, valid_pos and valid_neg exactly. Do not call historical `prepare` functions: these build full training candidate populations, negative schedules, normalization and historical output paths.

Instantiate the exact clean wrapper once with its original factory, load its frozen final checkpoint strictly, then replace only valid store, valid L3 cache, rich-gate lookup values, and host graph. Training cache is needed by the original factory to reconstruct architecture and train-only normalization, but **does not need to be rebuilt for each missing-edge view**. Original clean train caches can be released after factory construction if no training is performed. A later inference-only factory can skip them, but is unnecessary for a first correct diagnostic.

## Host graph and checkpoints

`HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py:121 make_models` creates data:

```python
tr = torch.as_tensor(retained_train, dtype=torch.long, device='cuda')
ei = torch.cat((tr.T, tr.T.flip(0)), 1)
data.edge_index = ei
data.adj_t = SparseTensor.from_edge_index(ei, sparse_sizes=(n,n)).to_symmetric().coalesce()
```

Keep data.x unchanged. Both model GCN embedding and NCNC recursion must receive the new adj_t. Updating auxiliary caches alone is invalid. Original valid positives are absent from every train subset; assert this. Uniform deletion should select canonical undirected edges once and preserve both directions together, nested fixed random masks across severities, same masks across all models/seeds.

Checkpoints are produced by `SOC_EXTERNAL_LONG100_20261020/runner.py:save_checkpoint`: `final.pt.gz`, gzip stream containing `epoch`, `model`, `predictor`, `metadata`. Load with gzip.open then torch.load(map_location='cuda', weights_only=False), then model/pred.load_state_dict(..., strict=True). No optimizer/RNG restoration is needed for frozen inference. Verify file hash against result metadata. Do not confuse full model checkpoints with the earlier independent old-L3 head.

## All view-dependent arrays

### Frozen R-HSPE and projected GRAPH

`v = p.l.joint().f.runtime(); sprint = v.p; frozen = sprint.f` in stage40/45 terms.

* Frozen token source is `HYPERGRAPH_RESEARCH/HSPE_V17_2/scripts/hspe_v17_2.py` exposed as sprint.f.
* `frozen.make_features(ds,split,view,pairs,targets,workers)` internally builds all needed structure, but writes under `frozen.OUT`, reads a SOURCE_HASHES manifest, and **refits ECDF dist to the supplied graph**. Do not call unchanged when requiring frozen normalizers.
* Reuse `frozen.feature_piece(bounds)` directly. Build new structure via `frozen.m.p.v16.stage0.build_structure(build_adjacency(n, retained_train))`. Set frozen.G = dict(struct=new_struct, pairs=canonical_unique_valid_pairs, targets=set(), dist=clean_train_active_star_size_distribution). Fork pool or iterate blocks; return tuples(row,tokens_real,tokens_rank,support). Combine offsets/tokens_rank/support; no labels used.
* **ECDF must be explicitly frozen to the clean training graph**, otherwise builder silently adapts rank normalization to each missing view. New star sizes and incident sets come from missing graph; rank lookup reference comes from clean train. Record this deployment interpretation.
* `sprint.make_stars(n, retained_train)` returns closed-star ptr/members and original degree. `sprint.graph_values(keys,n,ptr,members,degree)` computes the actual projected GRAPH two-vector. This is not ordinary raw-graph CN and cannot be replaced by it.
* GRAPH uses original `runtime/dsr32/data/FINAL/{ds}/graph_norm_seed{seed}.json` mean/std.

### PBD, static P3/P4 and six-coordinate legacy router context

Use `v.b` (PBD run30b runtime): `adjacency(n,retained_train)`, `counts(ptr,mem,keys,n)`, `enumerate3(ptr,mem,keys,n,off,nodes)`, `branches(nodes,off)` (features.py). No need to enumerate/store P4 node tuples: counts supplies exact P4. New `pbd=log1p(raw[:,3:5])`; static=log1p(counts[:,:2]).

`v.masked_context` itself reads both train/valid caches and fits new norms, so reconstruct only valid fields directly:
`[log1p(token_count), log1p(support), log1p(P3), log1p(P4), log1p(du+dv), log1p(abs(du-dv))]`.
Existing validation candidates are absent, so degree needs no target subtraction. Store degree_u/degree_v/CN/P3/P4/token_count/support as diagnostics. Normalize PBD with original `runtime/dsr32/features/FINAL/{ds}/norm_seed{seed}.json` pbd mean/std. Legacy context uses original `router_features/FINAL/{ds}/norm_seed{seed}.json`.

### Rich semantic L2 gate (critical)

`L2_JOINT_OPTIMIZATION_20261019/runner.py` `gate_arrays` produces 23 columns: 10 pair_summary coordinates, semantic contrast column, 12 structure coordinates. Use `lm.pair_summary(clean_a['x'], valid_pairs)` unchanged for pair-only portion; `PAPER_CONTEXT_CONTRAST_20261017/experiment.py contexts({x,train:retained_train})` and `features(keys,x,sums,degrees,edgekeys)` recomputes 5 semantic coordinates. Contrast=semantic[:,4].

`lm.build_struct(ds,pool_pairs,valid_pairs)` cannot directly avoid full-train cache reads: it reads DATA train_features, CTX train_context and their validation analogues. Extract its inner `one` math instead, using new raw CSR CN/AA/RA and rebuilt view fields. Structural 12 columns:
`log1p(CN),log1p(AA),log1p(RA),log1p(du),log1p(dv),log1p(du+dv),log1p(abs(du-dv)),log1p(P3),log1p(P4),log1p(token_count),log1p(support), shortest_path_proxy` (2 if CN>0 else3 if P3>0 else4 if P4>0 else5).

Use exact clean `audit['gate_norm']` returned by original joint make or saved in original result. `gate_arrays` otherwise refits from clean training occurrences, so doing it once at clean factory construction is valid. Do not refit from corrupted train or validation. `dsr.gate_values` is a Python dictionary keyed by `id(store)` rather than tensor parameter/buffer: install `dsr.gate_values[id(new_valid_store)] = normalized_new23`. Wrapper base for current set models is the rich DSR object directly; old independent33-param semantic head has been stripped, but original semantic r remains inside this gate.

### L3 event arrays

Use stage45 compact event builder portions, not `prepare`: graph from retained_train, unit raw attributes, CSR x, neighbor sums, `event_ops.edge_dot`, `sizes`, `tokens_only`. Recompute keys/off/du/8-value events, with chunk offsets rebased to zero before tokens_only. Stage45 Cache batches first6 for RESP_SET; RAW_SET columns[6,7,2,3,4,5]. Original clean stage45 norms.json used per seed/arm. No train events needed for view.

If evaluating J or MEMBER_K, additionally rerun corresponding `role_ops.build` or `member_ops.build` on new missing graph/base-event arrays, then original columns and clean stage46/48 norms. Roles derive from new response signs, so cannot reuse old role cache. Frozen control correspondence remains label-free and deterministic. These variants are optional diagnostics, not required for the first RESP_SET-vs-RAW_SET check.

## Store replacement mechanics

New valid Store needs `.n`, `.keys` sorted GPU long, `.offsets`, `.tokens_rank`, `.support`, `.graph`, `.path`, `.context`, `.raw_context`, `.donor_context`, `.lookup(pairs)` exactly canonical searchsorted. No donor_R/G is used by current real RGP branches, but adding identity donor arrays is harmless if matching original Store interface. Stage40 p.Wrapper caches use id(store). Install:

```python
stores['valid'] = new_store
dsr = pred.base
dsr.gate_values[id(new_store)] = normalized_rich_context
if pred.supplement is not None:
    pred.cache[id(new_store)] = new_valid_l3_cache
pred.set_store(new_store)  # propagates to DSR branches
model.eval(); pred.eval()
with torch.no_grad():
    metrics, ps, ns = v.evaluate(model, pred, data, clean_a)
```

Use v.evaluate/p.evaluate directly: l.evaluate additionally saves group diagnostics using whatever a['train'] is passed. If passing clean_a for fixed subgroup membership, keep diagnostic degree explicitly named clean-degree; don't silently report corrupted-degree groups as fixed cohorts. The actual network graph is data.adj_t, not a['train'] within core v.evaluate.

## Gates before launch

1. Zero-deletion view must reproduce existing validation scores within tolerance, not just aggregate metrics. This catches semantic column, GRAPH projection, rank ECDF, or normalization mismatch.
2. Candidate cardinality and pos/negative ordering exact. Nonzero supplement output must stay `(batch,)` or `(batch,1)` matching base, never BxB broadcasting.
3. Pair swap predictions invariant; finite zero-degree and empty-event paths after deletion.
4. Check checkpoint tensor hashes unchanged before/after inference, eval mode and same graph/candidates for all arms.
5. Hash retained_train, candidates, raw caches and clean normalizers; all files in new isolated view directory. No old prepare paths may be written.

## Costs and risks

Validation-only rebuild scales with tens of thousands of citation candidates, not millions of training-negative candidates. P4 counts and R token construction dominate; use measured elapsed time, multiprocessing R and numba parallel path/event builders, shared cache per dataset/mask across seeds/arms. No hardware benchmark was run by this agent, so a numeric runtime forecast would be unsupported. Expect much cheaper than18 full100epoch fits. CPU/cache prep can overlap GPU inference for another prepared view. Avoid simultaneous many fork pools/Numba pools that oversubscribe RAM.

New training on missing-edge views is a separate decision: an epoch must use the same missing graph for GCN, NCNC, R/G/P, gate and L3 features. Merely training a new head with clean auxiliary caches is not an end-to-end missing-structure experiment. Start frozen inference diagnosis first to learn whether a useful gap exists.

## Follow-up: adjacency caching audit

Verified local official vendor source `HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/vendor/NeuralCommonNeighbor-11d597013750da17ce7468e344bec756a7af39a4/model.py`.

**Current `puregcn` host does not cache normalized adjacency, propagated features, or NCNC overlap between forward calls. No model-cache clearing is required when changing views.**

* `strong174.py:129` constructs GCN with `conv_fn='puregcn'`.
* `model.py:14 PureConv`, forward at24, computes `norm=rsqrt(1+adj_t.sum(-1))` and sparse propagation from the received adjacency on every call.
* `GCN.forward` at180 recomputes input embedding and every conv. `DropAdj.forward` at90 returns the passed adjacency untouched in eval mode.
* `IncompleteCN1Predictor.multidomainforward` recomputes adjoverlap from its received adj on every call and passes that same adj into completion recursion. It has no persistent adjacency/feature cache.
* `cached=True` appears only in the separate `convdict['gcn_cached']` branch at43, not the active puregcn branch.
* SparseTensor may memoize CSR/CSC representations internally for that tensor; construct a fresh SparseTensor for every view rather than mutating old storage in place. Its own fresh internal representations are valid for the new graph.

Every view must call `h=model(data.x,data.adj_t)` again and then decode with that same adjacency. Reusing clean-view h would still make the experiment incorrect even though the modules themselves have no caches. Keep model and predictor in eval mode. Parent reports clean Cora feature/cache exact replay succeeded; this agent has not independently executed GPU replay.

## Short implemented-source review

Read new task `source/build_view.py` and `source/evaluate.py` after deployment. **No blocking implementation defect identified in the requested scope.** The builder freezes clean ECDF, rebuilds R/GRAPH/PBD/23-coordinate gate/events/J/K from retained train, and never needs a newly generated train-candidate cache. The evaluator strictly loads checkpoint tensors, creates fresh adjacency per view, recomputes GCN through ev.evaluate, clears old cache and gate dictionary ids, binds the new valid Store and checks unchanged model state at the end. Original clean factory caches are used for architecture and frozen normalization, not missing-view feature production. Original checkpoint replay and zero-deletion rebuilt-logit replay are both checked. Parent reports all12 original/rebuilt checkpoint gates passed, max error at most9.54e-7, and finite30% deletion inference. This source review does not independently claim GPU execution or result verification. No extra algorithm or optional gate proposed; continue the authorized360 frozen inference conditions.
