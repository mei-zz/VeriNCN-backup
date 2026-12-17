"""Frozen Cora-recipe LPFormer transfer to Actor; validation only.

The official classes and audited sparse-PPR compatibility adapter are reused
read-only. This file owns only PAPER_EXTERNAL_ACTOR_20261017/LP outputs.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('NUMBA_NUM_THREADS', '16')
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import random
import sys
import time
import traceback
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'PAPER_FAST_TRACK_20261016' / 'lpformer'
OUT = HERE / 'LP'
INPUTS = HERE / 'common_inputs'
PPR_LIMIT = 2_000_000_000
DISK_LIMIT = 5_000_000_000
EPOCHS = 100
sys.path.insert(0, str(OLD))
spec = importlib.util.spec_from_file_location('actor_frozen_lpformer_adapter', OLD / 'run.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


def write(path, value):
    old.write(path, value)


def ah(value):
    return hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest()


def config():
    c = old.config('cora').copy()
    c['eps'] = 1e-5
    return c


def guard():
    used = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file()) if OUT.exists() else 0
    if used > DISK_LIMIT:
        raise RuntimeError('LP_DISK_LIMIT_5GB_STOP_NO_EPS_RESCUE')
    return used


def inputs():
    with np.load(INPUTS / 'actor.npz', allow_pickle=False) as z:
        assert set(z.files) == {'x', 'train', 'valid_pos', 'valid_neg'}, 'INPUT_ALLOWLIST'
        a = {k: z[k].copy() for k in z.files}
    hard = np.load(INPUTS / 'hard_neg.npy', allow_pickle=False)
    n = len(a['x'])
    assert a['train'].ndim == 2 and a['train'].shape[1] == 2
    assert a['valid_pos'].ndim == 2 and a['valid_pos'].shape[1] == 2
    assert a['valid_neg'].ndim == 3 and a['valid_neg'].shape[2] == 2
    assert hard.ndim == 3 and hard.shape[2] == 2
    assert hard.shape[0] == len(a['valid_pos']) == len(a['valid_neg'])
    for values in (a['train'], a['valid_pos'], a['valid_neg'], hard):
        assert np.issubdtype(values.dtype, np.integer)
        assert np.all((values >= 0) & (values < n))
        assert np.all(values[..., 0] != values[..., 1])
    a['hard_neg'] = hard
    return a


def prepare():
    import torch
    from util.calc_ppr_scores import get_ppr_matrix, create_sparse_ppr_matrix
    a = inputs()
    folder = OUT / 'runtime/cache/actor'
    folder.mkdir(parents=True, exist_ok=True)
    source = old.sha(INPUTS / 'actor.npz')
    ready_path = folder / 'READY.json'
    if ready_path.exists():
        ready = json.loads(ready_path.read_text(encoding='utf8'))
        assert ready['input_sha256'] == source and ready['config'] == config()
        assert old.sha(folder / 'ppr.pt') == ready['ppr_sha256']
        guard()
        return ready
    guard()
    started = time.time()
    write(folder / 'progress.json', {'state': 'BUILDING_PPR', 'pid': os.getpid(), 'test_opened': False})
    rows, values = get_ppr_matrix(old.edge_index(a), len(a['x']), alpha=.15, eps=config()['eps'])
    ppr = create_sparse_ppr_matrix(rows, values).to_torch_sparse_coo_tensor().coalesce()
    assert torch.isfinite(ppr.values()).all()
    payload_bytes = sum(t.numel() * t.element_size() for t in (ppr.indices(), ppr.values()))
    if payload_bytes > PPR_LIMIT:
        raise RuntimeError('PPR_PAYLOAD_LIMIT_2GB_STOP_NO_EPS_RESCUE')
    pp = folder / 'ppr.pt'
    torch.save({'indices': ppr.indices(), 'values': ppr.values(), 'shape': tuple(ppr.shape)}, pp)
    if pp.stat().st_size > PPR_LIMIT:
        raise RuntimeError('PPR_FILE_LIMIT_2GB_STOP_NO_EPS_RESCUE')
    guard()
    ready = dict(state='READY', seconds=time.time()-started, ppr_nnz=ppr._nnz(),
                 ppr_file_bytes=pp.stat().st_size, ppr_sha256=old.sha(pp), input_sha256=source,
                 upstream_commit=old.COMMIT, config=config(), test_opened=False,
                 ppr_note='Cora recipe transferred; eps=1e-5 preregistered resource bound, no label tuning')
    write(ready_path, ready)
    return ready


def rng_snapshot(torch):
    return (random.getstate(), np.random.get_state(), torch.get_rng_state().clone(),
            [x.clone() for x in torch.cuda.get_rng_state_all()])


def rng_restore(torch, value):
    random.setstate(value[0])
    np.random.set_state(value[1])
    torch.set_rng_state(value[2])
    torch.cuda.set_rng_state_all(value[3])


def rng_hash(torch):
    import pickle
    return dict(python=hashlib.sha256(pickle.dumps(random.getstate())).hexdigest(),
                numpy=hashlib.sha256(pickle.dumps(np.random.get_state())).hexdigest(),
                cpu=ah(torch.get_rng_state().numpy()),
                cuda=[ah(x.cpu().numpy()) for x in torch.cuda.get_rng_state_all()])


def model_hash(model, score):
    h = hashlib.sha256()
    for prefix, module in [('model', model), ('predictor', score)]:
        for key, val in sorted(module.state_dict().items()):
            h.update((prefix + key + str(val.dtype) + str(tuple(val.shape))).encode())
            h.update(val.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def train(seed):
    import torch
    from torch_sparse import SparseTensor
    from compatibility import LinkTransformer
    from models.other_models import mlp_score
    dest = OUT / 'runtime/training/actor' / f'seed_{seed}'
    dest.mkdir(parents=True, exist_ok=True)
    if (dest / 'result.json').exists():
        return json.loads((dest / 'result.json').read_text(encoding='utf8'))
    prepare()
    a = inputs()
    torch.set_num_threads(2)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
    torch.cuda.reset_peak_memory_stats()
    c = config()
    n = len(a['x'])
    ei = old.edge_index(a).cuda()
    adj = SparseTensor.from_edge_index(ei, torch.ones(ei.shape[1], device='cuda'), sparse_sizes=(n,n)).coalesce()
    pp = torch.load(OUT / 'runtime/cache/actor/ppr.pt', map_location='cpu', weights_only=True)
    ppr = torch.sparse_coo_tensor(pp['indices'], pp['values'], pp['shape']).coalesce().cuda()
    d = dict(x=torch.tensor(a['x'], dtype=torch.float32, device='cuda'), num_nodes=n,
             train_pos=torch.tensor(a['train'], dtype=torch.long, device='cuda'), adj_t=adj,
             adj_mask=adj.to_torch_sparse_coo_tensor().coalesce().bool().int(), ppr=ppr,
             degree=torch.bincount(ei[0], minlength=n).float(), dataset='actor')
    m = LinkTransformer(c, d, device='cuda').cuda()
    score = mlp_score(m.out_dim, m.out_dim, 1, 2, c['pred_dropout']).cuda()
    init_hash = model_hash(m, score)
    params = list(m.parameters()) + list(score.parameters())
    opt = torch.optim.Adam(params, lr=c['lr'], weight_decay=c['weight_decay'])
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda e: c['decay']**e)
    negative_path = INPUTS / f'negatives_seed{seed}.npy'
    ng = np.load(negative_path, allow_pickle=False)
    assert ng.shape == (EPOCHS, len(a['train']), 2)
    known = np.minimum(a['train'][:,0], a['train'][:,1])*n + np.maximum(a['train'][:,0], a['train'][:,1])
    nk = np.minimum(ng[...,0], ng[...,1])*n + np.maximum(ng[...,0], ng[...,1])
    assert np.all(ng[...,0] != ng[...,1]) and np.all((ng >= 0) & (ng < n))
    assert not np.isin(nk, known).any(), 'TRAIN_NEGATIVE_KNOWN_EDGE'
    tr = d['train_pos']
    curve = {}
    trace = []
    started = time.time()
    train_times = []
    eval_times = []
    best = -float('inf')
    for ep in range(EPOCHS):
        before = rng_hash(torch)
        m.train()
        score.train()
        order = torch.randperm(len(tr), device='cuda')
        permutation_hash = ah(order.cpu().numpy())
        epoch_neg = torch.as_tensor(ng[ep], device='cuda')
        losses = []
        epstart = time.time()
        for bi in range(0, len(tr), c['batch']):
            ix = order[bi:bi+c['batch']]
            keep = torch.ones(len(tr), device='cuda', dtype=torch.bool)
            keep[ix] = False
            masked_adj = SparseTensor.from_edge_index(tr[keep].t(), sparse_sizes=(n,n)).to_symmetric()
            masked = masked_adj.to_torch_sparse_coo_tensor().coalesce().bool().int()
            pos = tr[ix].t()
            neg = epoch_neg[ix].t()
            opt.zero_grad()
            po = score(m(pos, adj_prop=masked_adj, adj_mask=masked))
            no = score(m(neg, adj_prop=masked_adj, adj_mask=masked))
            loss = -torch.log(po+1e-6).mean()-torch.log(1-no+1e-6).mean()
            assert torch.isfinite(loss), 'NONFINITE_LOSS'
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(), 1.)
            torch.nn.utils.clip_grad_norm_(score.parameters(), 1.)
            opt.step()
            losses.append(float(loss))
        sched.step()
        torch.cuda.synchronize()
        train_times.append(time.time()-epstart)
        post_train = rng_hash(torch)
        if (ep+1) % 5 == 0:
            snapshot = rng_snapshot(torch)
            evalstart = time.time()
            m.eval()
            score.eval()
            def predict(edges):
                ss = []
                with torch.no_grad():
                    for st in range(0, len(edges), 256):
                        ee = torch.tensor(edges[st:st+256], device='cuda').t()
                        ss.append(score(m(ee)).view(-1).cpu().numpy())
                return np.concatenate(ss)
            try:
                ps = predict(a['valid_pos'])
                checkpoints = {}
                for name, key in [('uniform', 'valid_neg'), ('hard', 'hard_neg')]:
                    vn = a[key]
                    ns = predict(vn.reshape(-1,2)).reshape(len(vn), -1)
                    checkpoints[name] = old.metrics(ps, ns)
                    np.savez_compressed(dest / f'{name}_epoch{ep+1}.npz', positive=ps, negative=ns)
                curve[str(ep+1)] = checkpoints
                if checkpoints['hard']['mrr'] > best:
                    best = checkpoints['hard']['mrr']
                    torch.save(dict(epoch=ep+1, model=m.state_dict(), predictor=score.state_dict(),
                                    selection_scope='hard_development_exploratory_not_blind_confirmation',
                                    test_opened=False), dest / 'best_hard_development_exploratory.pt')
            finally:
                rng_restore(torch, snapshot)
            assert rng_hash(torch) == post_train, 'EVALUATION_CHANGED_RNG'
            eval_times.append(dict(epoch=ep+1, seconds=time.time()-evalstart))
            guard()
        trace.append(dict(epoch=ep+1, rng_before=before, rng_after_train=post_train,
                          rng_after_eval=rng_hash(torch), permutation_sha256=permutation_hash,
                          negative_sha256=ah(ng[ep]), loss=float(np.mean(losses)),
                          learning_rate=opt.param_groups[0]['lr'], train_seconds=train_times[-1]))
        write(dest / 'progress.json', dict(state='RUNNING', pid=os.getpid(), epoch=ep+1,
              elapsed_seconds=time.time()-started, curve=curve, trace=trace, test_opened=False))
        print('ACTOR_LPFORMER', seed, ep+1, float(np.mean(losses)), curve.get(str(ep+1)), flush=True)
    best_epoch = max(curve, key=lambda e: (curve[e]['hard']['mrr'], -int(e)))
    result = dict(state='COMPLETE', task='ACTOR_FIXED_RECIPE_EXTERNAL_AUDIT', dataset='actor', seed=seed,
          epochs=EPOCHS, config=c, recipe_source='frozen Cora HeaRT adapter; eps preregistered 1e-5',
          curve=curve, primary_hard_fixed100=curve['100']['hard'], secondary_uniform_fixed100=curve['100']['uniform'],
          fixed20=curve['20'], exploratory_best_hard=dict(epoch=int(best_epoch), metrics=curve[best_epoch]),
          initialization_sha256=init_hash, final_model_sha256=model_hash(m,score),
          parameters=sum(p.numel() for p in params), trace=trace, train_seconds=train_times,
          eval_times=eval_times, wall_seconds=time.time()-started,
          peak_gpu_mb=torch.cuda.max_memory_allocated()/2**20,
          input_sha256=old.sha(INPUTS/'actor.npz'), hard_negative_sha256=old.sha(INPUTS/'hard_neg.npy'),
          train_negative_sha256=old.sha(negative_path), adapter_sha256=old.sha(Path(__file__)),
          original_adapter_sha256=old.sha(OLD/'run.py'), compatibility_sha256=old.sha(OLD/'compatibility.py'),
          upstream_commit=old.COMMIT,
          official_source_sha256={str(p.relative_to(old.UPSTREAM)):old.sha(p) for p in (old.UPSTREAM/'src').rglob('*.py')},
          ppr_training_target_masked=False, adj_batch_masked=True,
          old_first5_drift_cause='UNRESOLVED; no causal attribution to evaluation',
          evaluation_rng_preserved=True, comparison_warning='same 100 epochs is not equal compute; transferred recipe not Actor-tuned or original benchmark',
          selection_rights='fixed100 primary; hard-development best explicitly exploratory, host rights must match',
          test_opened=False, old_test_accessed=False, sealed_confirmation_accessed=False)
    write(dest/'result.json', result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['prepare', 'train'])
    parser.add_argument('--seed', type=int, choices=[0,1,2], default=0)
    args = parser.parse_args()
    try:
        result = prepare() if args.command == 'prepare' else train(args.seed)
        print(json.dumps({'state':result['state'], 'seed':args.seed}), flush=True)
    except Exception as error:
        write(OUT/'runtime/LAST_FAILURE.json', dict(error=repr(error), traceback=traceback.format_exc(),
              test_opened=False, sealed_confirmation_accessed=False))
        raise
