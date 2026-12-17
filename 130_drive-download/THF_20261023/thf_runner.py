"""THF runner: year-homogeneous batches with year-prefix message-passing graphs.

THF: true occurrence years; THF_SHUF: time-shuffled year labels (same block/prefix-size structure).
Only the training-time graph construction changes; evaluation uses the full training graph.
Test is never opened.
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
ARMS = ('THF', 'THF_SHUF')
SHM = Path('/dev/shm/THF_20261023')


def load_module(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m


r = load_module('resp_runner_thf_parent', ROOT / 'L3_RESP_SET_COLLAB100_20261021/runner.py')
c = r.c
PARENT = r.PARENT

_meta = json.loads((SHM / 'READY.json').read_text()) if (SHM / 'READY.json').is_file() else None
OCC_KEY = np.load(SHM / 'occ_key.npy') if (SHM / 'occ_key.npy').is_file() else None


def write(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + '.tmp-' + str(os.getpid()))
    tmp.write_text(json.dumps(d, indent=2, allow_nan=False)); os.replace(tmp, p)


def ah(x):
    return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()


class Snap:
    def __init__(self, tag):
        self.tag = tag; self.handles = {}

    def get(self, y):
        if y not in self.handles:
            self.handles[y] = (
                np.load(SHM / self.tag / f'y{y}.eu.npy', mmap_mode='r'),
                np.load(SHM / self.tag / f'y{y}.ev.npy', mmap_mode='r'),
                np.load(SHM / self.tag / f'y{y}.keys.npy', mmap_mode='r'))
        return self.handles[y]


def make_blocks(years, seed, epoch):
    rng = np.random.RandomState(20261023 + seed * 100003 + epoch)
    order = np.argsort(years, kind='stable')
    bounds = np.r_[0, 1 + np.flatnonzero(np.diff(years[order])), len(order)]
    segs = [order[a:b] for a, b in zip(bounds[:-1], bounds[1:])]
    blocks = []
    for si in rng.permutation(len(segs)):
        seg = segs[si][rng.permutation(len(segs[si]))]
        y = int(years[seg[0]])
        for s in range(0, len(seg), BATCH):
            blocks.append((y, seg[s:s + BATCH]))
    return blocks


def thf_train(model, pred, data, tr, neg, years, tag, seed, epoch, opt, max_blocks=None):
    model.train(); pred.train()
    blocks = make_blocks(years, seed, epoch)
    if max_blocks:
        blocks = blocks[:max_blocks]
    snap = Snap(tag)
    dev = 'cuda'
    n = data.num_nodes
    losses = []
    for y, idx in blocks:
        eu, ev, pkeys = snap.get(y)
        ck = np.unique(OCC_KEY[idx])
        pos = np.searchsorted(pkeys, ck)
        pc = np.clip(pos, 0, len(pkeys) - 1) if len(pkeys) else pos
        hit = (pos < len(pkeys)) & (pkeys[pc] == ck) if len(pkeys) else np.zeros(len(ck), bool)
        if len(pkeys):
            drop = np.zeros(len(pkeys), bool); drop[pos[hit]] = True
            keep = ~drop
            tei_np = np.stack([eu[keep], ev[keep]]).astype(np.int64)
        else:
            tei_np = np.arange(n, dtype=np.int64)[None, :].repeat(2, 0)
        tei = torch.as_tensor(tei_np, device=dev)
        adj = SparseTensor.from_edge_index(tei, sparse_sizes=(n, n)).to_symmetric()
        edge = torch.as_tensor(np.ascontiguousarray(tr[idx].T), device=dev)
        negedge = torch.as_tensor(neg[idx].T.copy(), device=dev)
        opt.zero_grad()
        h = model(data.x, adj)
        pos_outs = pred.multidomainforward(h, adj, edge, cndropprobs=[]).reshape(-1)
        neg_outs = pred.multidomainforward(h, adj, negedge, cndropprobs=[]).reshape(-1)
        loss = -F.logsigmoid(pos_outs).mean() - F.logsigmoid(-neg_outs).mean()
        loss.backward(); opt.step()
        losses.append(loss.item())
    return float(np.mean(losses)), len(blocks)


def arm_data(arm):
    if arm == 'THF':
        return np.load(SHM / 'years.npy'), 'thf'
    return np.load(SHM / 'years_shuf.npy'), 'shuf'


def build(seed, arm):
    model, pred, opt, data, tr, scope, initial, a = r.build(seed, 'M0')
    tr_np = tr.detach().cpu().numpy().astype(np.int64) if torch.is_tensor(tr) else np.asarray(tr, np.int64)
    years, tag = arm_data(arm)
    assert len(years) == len(tr_np)
    return model, pred, opt, data, tr_np, scope, initial, a, years, tag


def smoke(arm):
    seed = 0
    model, pred, opt, data, tr, scope, initial, a, years, tag = build(seed, arm)
    neg = np.load(PARENT / 'cache/negative_seed0.npy')
    torch.cuda.reset_peak_memory_stats()
    loss, nb = thf_train(model, pred, data, tr, neg, years, tag, seed, 1, opt, max_blocks=12)
    torch.cuda.synchronize(); assert np.isfinite(loss)
    grad = float(torch.sqrt(sum((p.grad.float() ** 2).sum() for p in pred.parameters() if p.grad is not None)))
    d = dict(state='PASS', arm=arm, seed=seed, loss=float(loss), blocks=nb, gradient_l2=grad,
             years_hash=ah(years), peak_gpu_mib=torch.cuda.max_memory_allocated() / 2 ** 20,
             parameters=sum(p.numel() for p in pred.parameters()) + sum(p.numel() for p in model.parameters()),
             test_opened=False)
    write(HERE / 'smoke' / (arm + '_SMOKE.json'), d); print(json.dumps(d)); return d


def train_locked(arm, seed):
    dest = HERE / 'results' / arm / ('seed%d' % seed)
    dest.mkdir(parents=True, exist_ok=True)
    assert not (dest / 'result.json').exists()
    model, pred, opt, data, tr, scope, initial, a, years, tag = build(seed, arm)
    neg = np.load(PARENT / 'cache' / ('negative_seed%d.npy' % seed))
    hist = []; curves = {}; start = time.perf_counter(); torch.cuda.reset_peak_memory_stats()
    for ep in range(1, EPOCHS + 1):
        t = time.perf_counter()
        loss, nb = thf_train(model, pred, data, tr, neg, years, tag, seed, ep, opt)
        torch.cuda.synchronize(); assert np.isfinite(loss)
        hist.append(dict(epoch=ep, loss=float(loss), blocks=nb, seconds=time.perf_counter() - t))
        write(dest / 'progress.json', dict(state='TRAINING', arm=arm, seed=seed, epoch=ep,
                                           epochs=EPOCHS, loss=float(loss), test_opened=False))
        print('THF_COLLAB', arm, seed, ep, float(loss), nb, flush=True)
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
        years_hash=ah(years), negative_pool_sha256=ah(np.asarray(neg)),
        parameters=sum(p.numel() for p in pred.parameters()) + sum(p.numel() for p in model.parameters()),
        peak_gpu_mib=torch.cuda.max_memory_allocated() / 2 ** 20,
        official_metric='hits50', test_opened=False))


def train(arm, seed):
    import fcntl
    dest = HERE / 'results' / arm / ('seed%d' % seed)
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / '.run.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if (dest / 'result.json').is_file():
            print('THF_ALREADY_COMPLETE', arm, seed, flush=True); return
        return train_locked(arm, seed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['smoke', 'train'])
    ap.add_argument('--arm', choices=ARMS, default='THF')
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
