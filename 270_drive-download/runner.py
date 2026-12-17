"""Validation-only L2 support-constrained fusion screen; frozen full-model experts."""
import os
os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('MKL_NUM_THREADS', '2')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
os.environ.setdefault('NUMBA_NUM_THREADS', '4')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
import argparse
import copy
import hashlib
import json
import math
import time
from pathlib import Path
import sys
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'LINKMOE_ROUTING_20261018'))
import linkmoe_routing as lm
b = lm.b
ARMS = ('LM3_BAL', 'LM4_NULL', 'LM4_SUPPORT', 'LM4_SHUFFLE', 'LM4_DUP_G')
DS = ('cora', 'pubmed', 'citeseer')


def write(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False), encoding='utf8')
    os.replace(tmp, path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ah(array):
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def support(struct):
    # R tokens, projected-G common support, simple-three-path support.
    return np.asarray(struct[:, [9, 10, 7]] > 0, dtype=bool)


def shuffled_mask(struct, mask, seed):
    bins = np.minimum(np.floor(struct[:, [3, 4]] / np.log(2.0)), 6).astype(np.int64)
    bins.sort(axis=1)
    _, group = np.unique(bins, axis=0, return_inverse=True)
    order = np.argsort(group, kind='stable')
    bounds = np.r_[0, np.flatnonzero(np.diff(group[order])) + 1, len(order)]
    donor = np.arange(len(mask))
    rng = np.random.RandomState(seed)
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        ix = order[lo:hi]
        donor[ix] = rng.permutation(ix)
    assert np.array_equal(bins, bins[donor])
    return mask[donor].copy(), donor


class Gate(nn.Module):
    def __init__(self, outputs):
        super().__init__()
        self.feat = nn.Sequential(nn.Linear(10, 16), nn.ReLU(), nn.Linear(16, 16), nn.ReLU())
        self.struct = nn.Sequential(nn.Linear(12, 16), nn.ReLU(), nn.Linear(16, 16), nn.ReLU())
        self.score = nn.Sequential(nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, outputs))
        nn.init.zeros_(self.score[2].weight)
        nn.init.zeros_(self.score[2].bias)

    def forward(self, x, mask=None):
        pair, structural = x
        logits = self.score(torch.cat((self.feat(pair), self.struct(structural)), 1))
        if mask is not None:
            logits = logits.masked_fill(~mask, -torch.inf)
        return torch.softmax(logits, 1)


def new_gates(seed, device):
    gates = {}
    # First layers and real-expert logits are identical; output dimension is explicit.
    for name in ARMS:
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(20261019 + seed)
            gates[name] = Gate(3 if name == 'LM3_BAL' else 4).to(device)
    reference = gates['LM4_NULL'].state_dict()
    for name, gate in gates.items():
        for key, value in gate.state_dict().items():
            assert torch.equal(value, reference[key][:3] if name == 'LM3_BAL' and key.startswith('score.2.') else reference[key]), key
    return gates


def data_for(ds):
    path = lm.CACHE / (ds + '_gate_features.npz')
    with np.load(path, allow_pickle=False) as z:
        a = {k: z[k].copy() for k in ('pool_pairs', 'pool_labels', 'pool_is_val',
             'pool_struct', 'pool_pair', 'valid_pairs', 'valid_pos', 'valid_neg',
             'valid_struct', 'valid_pair')}
    a['feature_cache_sha256'] = sha(path)
    return a


@torch.no_grad()
def extract(pred, h, data, stores, pairs, split):
    pred.set_store(stores[split])
    dsr = pred.base
    host, residual, original = [], [], []
    for start in range(0, len(pairs), 4096):
        t = torch.as_tensor(pairs[start:start+4096], dtype=torch.long, device='cuda')
        e = t.T
        host.append((dsr.base(h, data.adj_t, e).flatten() + pred.delta(e).flatten()).cpu())
        residual.append(torch.stack([branch(t) for branch in dsr.branches], 1).cpu())
        original.append(pred(h, data.adj_t, e).flatten().cpu())
    return [torch.cat(xs).numpy() for xs in (host, residual, original)]


def mask4(mask, device):
    return torch.as_tensor(np.column_stack((mask, np.ones(len(mask), bool))), device=device)


def logits_for(name, gate, inputs, host, residual, masks):
    w = gate(inputs, masks if name in ('LM4_SUPPORT', 'LM4_SHUFFLE') else None)
    values = residual[:, 1:2].expand(-1, 3) if name == 'LM4_DUP_G' else residual
    return host + (w[:, :3] * values).sum(1), w


def precheck(ds):
    a = data_for(ds)
    result = dict(dataset=ds, feature_cache_sha256=a['feature_cache_sha256'], labels_used_for_design=False)
    for split in ('pool', 'valid'):
        st = a[split + '_struct']
        mask = support(st)
        shuffled, donor = shuffled_mask(st, mask, 20261019 + DS.index(ds) * 10 + (split == 'valid'))
        pat, count = np.unique(mask.dot(np.array([1, 2, 4])), return_counts=True)
        result[split] = dict(n=len(mask), availability=mask.mean(0).tolist(),
            all_missing=float((~mask).all(1).mean()), any_missing=float((~mask).any(1).mean()),
            shuffle_change=float((mask != shuffled).any(1).mean()),
            patterns={str(k): int(v) for k, v in zip(pat, count)}, donor_sha256=ah(donor))
        assert np.array_equal(mask[:, 0], mask[:, 1]), 'R/G_support_relation_changed'
    write(HERE / 'reports' / ('PRECHECK_' + ds + '.json'), result)
    return result


def sanity(gates, device):
    with torch.no_grad():
        x = (torch.zeros(7, 10, device=device), torch.zeros(7, 12, device=device))
        mask = torch.zeros(7, 4, dtype=torch.bool, device=device)
        mask[:, 3] = True
        w = gates['LM4_SUPPORT'](x, mask)
        assert torch.equal(w[:, :3], torch.zeros_like(w[:, :3]))
        assert torch.equal(w[:, 3], torch.ones_like(w[:, 3]))
        mask[:, 0] = True
        w = gates['LM4_SUPPORT'](x, mask)
        assert torch.equal(w[:, 1:3], torch.zeros_like(w[:, 1:3]))
        assert torch.allclose(w.sum(1), torch.ones(7, device=device))
    return dict(all_absent_exact_fallback=True, unavailable_weights_exact_zero=True,
                finite_softmax=True, invariant_inputs='original symmetric 22 coordinates and canonical unordered support')


def run(ds, seed):
    dest = HERE / 'results' / ds / ('seed_' + str(seed))
    dest.mkdir(parents=True, exist_ok=True)
    if (dest / 'result.json').is_file():
        return json.loads((dest / 'result.json').read_text())
    torch.set_num_threads(2)
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    lock = json.loads((HERE / 'SOURCE_FREEZE.json').read_text())
    for relative, expected in lock['files'].items():
        assert sha(ROOT / relative) == expected, 'SOURCE_CHANGED ' + relative
    a = data_for(ds)
    v, model, pred, opt, data, tr, scope, arrays, stores, audit = b.make(ds, seed, 'D_CONTEXT')
    checkpoint = lm.BUDGET / 'training' / ds / ('seed_' + str(seed)) / 'D_CONTEXT/final.pt'
    state = torch.load(checkpoint, map_location='cuda', weights_only=True)
    model.load_state_dict(state['model'])
    pred.load_state_dict(state['predictor'])
    model.eval()
    pred.eval()
    with torch.no_grad():
        h = model(data.x, data.adj_t)
        hp, rp, original_pool = extract(pred, h, data, stores, a['pool_pairs'], 'train')
        hv, rv, original_valid = extract(pred, h, data, stores, a['valid_pairs'], 'valid')
        # Actual reversed endpoint extraction, rather than a symbolic symmetry claim.
        hp_reverse, rp_reverse, _ = extract(pred, h, data, stores, a['pool_pairs'][:32, ::-1].copy(), 'train')
        assert np.allclose(hp[:32], hp_reverse, atol=1e-6)
        assert np.allclose(rp[:32], rp_reverse, atol=1e-6)
    with np.load(checkpoint.parent / 'validation_scores_epoch20.npz', allow_pickle=False) as z:
        ref = np.r_[z['positive'].ravel(), z['negative'].ravel()]
    assert original_valid.shape == ref.shape
    error = float(np.max(np.abs(original_valid - ref)))
    assert error < 2e-5, ('FROZEN_SCORE_REPLAY_FAILED', error)
    del state, model, pred, opt, data, tr, scope, arrays, stores, h, v
    torch.cuda.empty_cache()
    dev = 'cuda'
    pool = torch.as_tensor(hp, device=dev)
    pool_res = torch.as_tensor(rp, device=dev)
    valid = torch.as_tensor(hv, device=dev)
    valid_res = torch.as_tensor(rv, device=dev)
    y = torch.as_tensor(a['pool_labels'], device=dev)
    internal_val = a['pool_is_val']
    pool_inputs, valid_inputs = [], []
    normalization = {}
    for field in ('pair', 'struct'):
        raw = a['pool_' + field].astype(np.float64)
        mu = raw[~internal_val].mean(0)
        sd = raw[~internal_val].std(0)
        sd[sd < 1e-6] = 1.0
        pool_inputs.append(torch.as_tensor(((raw - mu) / sd).astype(np.float32), device=dev))
        valid_inputs.append(torch.as_tensor(((a['valid_' + field] - mu) / sd).astype(np.float32), device=dev))
        normalization[field] = dict(mean=mu.tolist(), std=sd.tolist(), fit='pre-existing gate-training pool only')
    pool_inputs, valid_inputs = tuple(pool_inputs), tuple(valid_inputs)
    masks, vmasks = {}, {}
    for tag, st, target in [('pool', a['pool_struct'], masks), ('valid', a['valid_struct'], vmasks)]:
        actual = support(st)
        shuffled, _ = shuffled_mask(st, actual, 20261019 + DS.index(ds) * 10 + (tag == 'valid'))
        target['LM4_SUPPORT'] = mask4(actual, dev)
        target['LM4_SHUFFLE'] = mask4(shuffled, dev)
    gates = new_gates(seed, dev)
    check = sanity(gates, dev)
    params = {name: sum(p.numel() for p in g.parameters()) for name, g in gates.items()}
    assert len({params[x] for x in ARMS[1:]}) == 1
    optimizer = torch.optim.Adam([p for g in gates.values() for p in g.parameters()], lr=1e-3, weight_decay=0.0)
    pos = torch.as_tensor(np.flatnonzero((a['pool_labels'] > .5) & ~internal_val), device=dev)
    neg = torch.as_tensor(np.flatnonzero((a['pool_labels'] < .5) & ~internal_val), device=dev)
    pval = torch.as_tensor(np.flatnonzero((a['pool_labels'] > .5) & internal_val), device=dev)
    nval = torch.as_tensor(np.flatnonzero((a['pool_labels'] < .5) & internal_val), device=dev)
    best = {k: math.inf for k in ARMS}
    states, best_epoch = {}, {}
    waiting = {k: 0 for k in ARMS}
    history = {k: [] for k in ARMS}
    active = set(ARMS)
    torch.manual_seed(20261019 + seed)
    epochs = 0
    for epoch in range(1, 301):
        epochs = epoch
        pp = pos[torch.randperm(len(pos), device=dev)]
        nn_ = neg[torch.randperm(len(neg), device=dev)]
        batches = min(math.ceil(len(pp)/2048), math.ceil(len(nn_)/2048))
        for offset in range(batches):
            pi, ni = pp[offset*2048:(offset+1)*2048], nn_[offset*2048:(offset+1)*2048]
            ix = torch.cat((pi, ni))
            x = tuple(z[ix] for z in pool_inputs)
            optimizer.zero_grad(set_to_none=True)
            losses = []
            for name in ARMS:
                if name not in active:
                    continue
                logits, _ = logits_for(name, gates[name], x, pool[ix], pool_res[ix], masks[name][ix] if name in masks else None)
                losses.append(F.binary_cross_entropy_with_logits(logits[:len(pi)], y[pi]) +
                              F.binary_cross_entropy_with_logits(logits[len(pi):], y[ni]))
            loss = torch.stack(losses).sum()
            assert torch.isfinite(loss), 'NONFINITE_TRAIN_LOSS'
            loss.backward()
            optimizer.step()
        with torch.no_grad():
            ix = torch.cat((pval, nval))
            for name in tuple(active):
                logits, _ = logits_for(name, gates[name], tuple(z[ix] for z in pool_inputs), pool[ix], pool_res[ix], masks[name][ix] if name in masks else None)
                vl = float(F.binary_cross_entropy_with_logits(logits[:len(pval)], y[pval]) +
                           F.binary_cross_entropy_with_logits(logits[len(pval):], y[nval]))
                assert math.isfinite(vl)
                history[name].append(dict(epoch=epoch, internal_monitor_bce=vl))
                if vl < best[name] - 1e-6:
                    best[name], best_epoch[name], waiting[name] = vl, epoch, 0
                    states[name] = {k: v.detach().clone() for k, v in gates[name].state_dict().items()}
                else:
                    waiting[name] += 1
                    if waiting[name] >= 30:
                        active.remove(name)
        if epoch == 1 or epoch % 10 == 0 or not active:
            write(dest / 'progress.json', dict(state='GATE_TRAINING', dataset=ds, seed=seed,
                  epoch=epoch, active=sorted(active), seconds=time.perf_counter()-started, test_opened=False))
            print('GATE_PROGRESS', ds, seed, epoch, sorted(active), flush=True)
        if not active:
            break
    result = dict(state='COMPLETE', dataset=ds, seed=seed, checkpoint_sha256=sha(checkpoint),
        feature_cache_sha256=a['feature_cache_sha256'], frozen_score_replay_max_error=error,
        parameter_counts=params, sanity=check, normalization=normalization, arms={},
        pool_pairs_sha256=ah(a['pool_pairs']), monitor_membership_sha256=ah(internal_val),
        valid_positive_sha256=ah(a['valid_pos']), valid_negative_sha256=ah(a['valid_neg']),
        note='post-hoc gate fits; host saw gate-pool labels during historical fitting; not blind or out-of-fold stacking',
        test_opened=False, I1_modified=False, I3_modified=False)
    q = len(a['valid_pos'])
    score_data = {}

    def record(name, values, weights=None):
        ps, ns = values[:q], values[q:].reshape(q, 20)
        item = dict(metrics=lm.ranking_metrics(ps, ns))
        score_data[name + '_positive'] = ps
        score_data[name + '_negative'] = ns
        if weights is not None:
            item['weights'] = lm.weights_diag(weights)
            item['null_mean'] = float(weights[:, 3].mean()) if weights.shape[1] == 4 else 0.0
            score_data[name + '_weights'] = weights.astype(np.float32)
        if name in gates:
            item.update(best_monitor_epoch=best_epoch[name], best_monitor_bce=best[name], history=history[name])
        result['arms'][name] = item

    record('ORIGINAL_FULL', original_valid)
    record('FROZEN_HOST_L3', hv)
    record('FIXED_FULL', hv + rv.mean(1))
    with torch.no_grad():
        for name in ARMS:
            gates[name].load_state_dict(states[name])
            logits, w = logits_for(name, gates[name], valid_inputs, valid, valid_res, vmasks.get(name))
            if name == 'LM4_SUPPORT':
                assert torch.equal(w[:, :3][~vmasks[name][:, :3]], torch.zeros_like(w[:, :3][~vmasks[name][:, :3]]))
                no_support = ~vmasks[name][:, :3].any(1)
                assert torch.equal(logits[no_support], valid[no_support])
                result['actual_zero_support_exact_fallback'] = True
            record(name, logits.cpu().numpy(), w.cpu().numpy())
            torch.save({k: z.cpu() for k, z in states[name].items()}, dest / (name + '.pt'))
    score_data['support_mask'] = support(a['valid_struct'])
    np.savez_compressed(dest / 'validation_scores.npz', **score_data)
    result['seconds'] = time.perf_counter() - started
    result['max_gpu_allocated_mib'] = torch.cuda.max_memory_allocated()/2**20
    result['last_epoch'] = epochs
    write(dest / 'result.json', result)
    write(dest / 'progress.json', dict(state='COMPLETE', epoch=epochs, test_opened=False))
    print('SEED_COMPLETE', ds, seed, result['seconds'], flush=True)
    return result


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=('precheck', 'run'))
    ap.add_argument('--dataset', required=True, choices=DS)
    ap.add_argument('--seed', type=int, default=0, choices=range(10))
    args = ap.parse_args()
    print(json.dumps(precheck(args.dataset) if args.command == 'precheck' else run(args.dataset, args.seed)))
