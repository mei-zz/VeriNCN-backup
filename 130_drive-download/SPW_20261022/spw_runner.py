"""SPW: structural-prior reweighting of the positive BCE term on ogbl-collab.

Only the positive-term weights change. Architecture, negative schedule, optimizer, budget and seeds
are exactly those of the frozen M0 runs. Test is never opened.
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(k, '4')
os.environ.setdefault('NUMBA_NUM_THREADS', '32')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
import argparse, gzip, hashlib, importlib.util, json, sys, time, traceback
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
from torch_sparse import SparseTensor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (ROOT / 'L3_RESP_SET_COLLAB100_20261021', ROOT / 'PAPER_OGBL_COLLAB_20261019', ROOT / 'stubs', ROOT):
    sys.path.insert(0, str(_p))
EPOCHS = 100
BATCH = 8192
EVAL = (20, 50, 100)
ARMS = ('SPW', 'SPW_PERM', 'SPW_ADD')


def load_module(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m


r = load_module('resp_runner_spw_parent', ROOT / 'L3_RESP_SET_COLLAB100_20261021/runner.py')
c = r.c
PARENT = r.PARENT


def write(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + '.tmp-' + str(os.getpid()))
    tmp.write_text(json.dumps(d, indent=2, allow_nan=False)); os.replace(tmp, p)


def ah(x):
    return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()


def weight_tensor(arm):
    if arm == 'SPW':
        w = np.load(HERE / 'weights_proxy.npy')
    elif arm == 'SPW_ADD':
        w = np.load(HERE / 'weights_add.npy')
    else:
        w0 = np.load(HERE / 'weights_proxy.npy')
        w = w0[np.random.RandomState(20261022).permutation(len(w0))]
    return torch.tensor(np.asarray(w, np.float32), device='cuda')


def make_weighted_train(scope, weights):
    def weighted_train(model, predictor, data, split_edge, optimizer, batch_size,
                       maskinput=True, cnprobs=[], alpha=None):
        if alpha is not None:
            predictor.setalpha(alpha)
        model.train(); predictor.train()
        pos_train_edge = split_edge['train']['edge'].to(data.x.device).t()
        total_loss = []
        adjmask = torch.ones_like(pos_train_edge[0], dtype=torch.bool)
        negedge = scope['negative_sampling'](data.edge_index.to(pos_train_edge.device), data.adj_t.sizes()[0])
        for perm in scope['PermIterator'](adjmask.device, adjmask.shape[0], batch_size):
            optimizer.zero_grad()
            if maskinput:
                adjmask[perm] = 0
                tei = pos_train_edge[:, adjmask]
                adj = SparseTensor.from_edge_index(
                    tei, sparse_sizes=(data.num_nodes, data.num_nodes)
                ).to_device(pos_train_edge.device, non_blocking=True)
                adjmask[perm] = 1
                adj = adj.to_symmetric()
            else:
                adj = data.adj_t
            h = model(data.x, adj)
            edge = pos_train_edge[:, perm]
            pos_outs = predictor.multidomainforward(h, adj, edge, cndropprobs=cnprobs).reshape(-1)
            w = weights[perm].reshape(-1)
            assert pos_outs.shape == w.shape, (pos_outs.shape, w.shape)
            pos_losss = -(w * F.logsigmoid(pos_outs)).sum() / w.sum().clamp(min=1e-12)
            edge = negedge[:, perm]
            neg_outs = predictor.multidomainforward(h, adj, edge, cndropprobs=cnprobs).reshape(-1)
            neg_losss = -F.logsigmoid(-neg_outs).mean()
            loss = neg_losss + pos_losss
            loss.backward(); optimizer.step()
            total_loss.append(loss.item())
        return float(np.average(total_loss))
    return weighted_train


def build(seed, arm):
    model, pred, opt, data, tr, scope, initial, a = r.build(seed, 'M0')
    w = weight_tensor(arm)
    scope['train'] = make_weighted_train(scope, w)
    return model, pred, opt, data, tr, scope, initial, a, w


def smoke(arm):
    seed = 0
    model, pred, opt, data, tr, scope, initial, a, w = build(seed, arm)
    neg = np.load(PARENT / 'cache/negative_seed0.npy', mmap_mode='r')
    scope['negative_sampling'] = lambda *args, **kwargs: torch.as_tensor(
        np.array(neg[:BATCH]).T.copy(), device='cuda', dtype=torch.long)
    torch.cuda.reset_peak_memory_stats()
    loss = scope['train'](model, pred, data, {'train': {'edge': tr[:BATCH]}}, opt, BATCH, False, [], None)
    torch.cuda.synchronize(); assert np.isfinite(loss)
    grad = float(torch.sqrt(sum((p.grad.float() ** 2).sum() for p in pred.parameters() if p.grad is not None)))
    wc = w.cpu().numpy()
    d = dict(state='PASS', arm=arm, seed=seed, loss=float(loss), gradient_l2=grad,
             weight_hash=ah(wc), weight_min=float(wc.min()), weight_max=float(wc.max()),
             weight_mean=float(wc.mean()), weight_effective_n=float(wc.sum() ** 2 / (wc * wc).sum()),
             peak_gpu_mib=torch.cuda.max_memory_allocated() / 2 ** 20,
             parameters=sum(p.numel() for p in pred.parameters()) + sum(p.numel() for p in model.parameters()),
             old_head_zero=True, test_opened=False)
    write(HERE / 'smoke' / (arm + '_SMOKE.json'), d); print(json.dumps(d)); return d


def train_locked(arm, seed):
    dest = HERE / 'results' / arm / ('seed%d' % seed)
    dest.mkdir(parents=True, exist_ok=True)
    assert not (dest / 'result.json').exists()
    model, pred, opt, data, tr, scope, initial, a, w = build(seed, arm)
    neg = np.load(PARENT / 'cache' / ('negative_seed%d.npy' % seed), mmap_mode='r')
    scope['negative_sampling'] = lambda *args, **kwargs: torch.as_tensor(
        np.array(neg).T.copy(), device='cuda', dtype=torch.long)
    hist = []; curves = {}; start = time.perf_counter(); torch.cuda.reset_peak_memory_stats()
    for ep in range(1, EPOCHS + 1):
        t = time.perf_counter()
        loss = scope['train'](model, pred, data, {'train': {'edge': tr}}, opt, BATCH, True, [], None)
        torch.cuda.synchronize(); assert np.isfinite(loss)
        hist.append(dict(epoch=ep, loss=float(loss), seconds=time.perf_counter() - t))
        write(dest / 'progress.json', dict(state='TRAINING', arm=arm, seed=seed, epoch=ep,
                                           epochs=EPOCHS, loss=float(loss), test_opened=False))
        print('SPW_COLLAB', arm, seed, ep, float(loss), flush=True)
        if ep in EVAL:
            curves[str(ep)], _ = c.eval_ncnc(model, pred, data, a, dest, ep)
            if ep == 100:
                with gzip.open(dest / 'epoch100.pt.gz.tmp', 'wb', compresslevel=1) as f:
                    torch.save(dict(model=model.state_dict(), predictor=pred.state_dict(),
                                    epoch=ep, arm=arm, seed=seed, base_sha256=initial), f)
                os.replace(dest / 'epoch100.pt.gz.tmp', dest / 'epoch100.pt.gz')
            write(dest / 'progress.json', dict(state='TRAINING', arm=arm, seed=seed, epoch=ep,
                                               validation=curves, test_opened=False))
    write(dest / 'result.json', dict(
        state='COMPLETE', dataset='ogbl-collab', arm=arm, seed=seed, epochs=EPOCHS,
        validation=curves, history=hist, seconds=time.perf_counter() - start,
        initial_backbone_sha256=initial,
        initial_fusion_sha256=pred.initial_fusion_sha256,
        parameters=sum(p.numel() for p in pred.parameters()) + sum(p.numel() for p in model.parameters()),
        peak_gpu_mib=torch.cuda.max_memory_allocated() / 2 ** 20,
        negative_pool_sha256=ah(np.asarray(neg)), weight_hash=ah(w.cpu().numpy()),
        official_metric='hits50', test_opened=False))


def train(arm, seed):
    import fcntl
    dest = HERE / 'results' / arm / ('seed%d' % seed)
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / '.run.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if (dest / 'result.json').is_file():
            print('SPW_ALREADY_COMPLETE', arm, seed, flush=True); return
        return train_locked(arm, seed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['smoke', 'train'])
    ap.add_argument('--arm', choices=ARMS, default='SPW')
    ap.add_argument('--seed', type=int, default=0)
    z = ap.parse_args()
    if z.cmd == 'smoke':
        print(json.dumps(smoke(z.arm)))
    else:
        train(z.arm, z.seed)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        write(HERE / 'STATUS.json', dict(state='FAILED', error=traceback.format_exc(), test_opened=False))
        raise
