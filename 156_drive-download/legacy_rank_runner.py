"""Ranking-aware RESP_SET on the legacy paper host (CiteSeer/PubMed).

Replicates the original vendor training step (target-masked adjacency,
multidomainforward, logistic positive/negative loss) and optionally adds a
pairwise positive-negative ranking term.  Validation only; never reads test.
"""
import argparse, importlib.util, json, os, sys, time
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
from torch_sparse import SparseTensor

HERE = Path(__file__).resolve().parent
WORK = Path('/home/ubuntu/research/DCDLP_WORK')
P40 = WORK / '40_L3_RESPONSE_GRAPH100_20261021'
sys.path.insert(0, str(P40))
spec = importlib.util.spec_from_file_location('legacy40', P40 / 'runner.py')
p = importlib.util.module_from_spec(spec); sys.modules['legacy40'] = p; spec.loader.exec_module(p)
OUT = HERE / 'legacy_rank_runs'
OUT.mkdir(exist_ok=True)


def write(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp'); tmp.write_text(json.dumps(obj, indent=2)); os.replace(str(tmp), str(path))


def run(ds, seed, arm, epochs=100, rank_weight=0.0, tag='', batch_size=None):
    p.DS = ds
    run_here = OUT / ('here_%s' % ds); run_here.mkdir(parents=True, exist_ok=True)
    cache_link = run_here / 'cache'
    if not cache_link.exists(): os.symlink(str(P40 / 'cache'), str(cache_link))
    p.HERE = run_here
    dest = OUT / ds / (arm + (('_' + tag) if tag else '')) / ('seed%d' % seed)
    dest.mkdir(parents=True, exist_ok=True)
    if (dest / 'result.json').exists():
        print('ALREADY', dest); return
    model, pred, opt, data, tr, scope, a, stores, ev, audit, batch, ref = p.make(seed, arm)
    write(dest / 'PARAMETER_AUDIT.json', audit)
    torch.set_num_threads(4)
    n = data.num_nodes
    if batch_size is None: batch_size = batch
    pos_edge = tr.T.contiguous().long()
    N = pos_edge.shape[1]
    adjmask = torch.ones(N, dtype=torch.bool, device='cuda')
    hist = []; curves = {}; start = time.perf_counter(); torch.cuda.reset_peak_memory_stats()
    for ep, neg in enumerate(p.l.schedule(ds, seed, a), 1):
        if ep > epochs: break
        if stores: pred.set_store(stores['train'])
        negedge = torch.as_tensor(np.asarray(neg).T.copy(), device='cuda', dtype=torch.long)
        losses = []
        it = scope.get('PermIterator')
        perms = it(adjmask.device, adjmask.shape[0], batch_size) if it is not None else [torch.randperm(N, device='cuda')]
        for perm in perms:
            opt.zero_grad(set_to_none=True)
            adjmask[perm] = 0
            tei = pos_edge[:, adjmask]
            adj = SparseTensor.from_edge_index(tei, sparse_sizes=(n, n)).to_symmetric()
            adjmask[perm] = 1
            h = model(data.x, adj)
            edge = pos_edge[:, perm]
            pos_outs = pred.multidomainforward(h, adj, edge, cndropprobs=[])
            loss = -F.logsigmoid(pos_outs).mean()
            if rank_weight > 0:
                en = edge.shape[1]
                neg_outs_rank = pred.multidomainforward(h, adj, negedge[:, perm[:en]], cndropprobs=[])
                loss = loss + rank_weight * (-F.logsigmoid(pos_outs - neg_outs_rank).mean())
            neg_outs = pred.multidomainforward(h, adj, negedge[:, perm], cndropprobs=[])
            loss = loss + (-F.logsigmoid(-neg_outs).mean())
            loss.backward(); opt.step()
            losses.append(float(loss.detach()))
        torch.cuda.synchronize()
        hist.append(dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - start))
        write(dest / 'progress.json', dict(state='TRAINING', dataset=ds, arm=arm, seed=seed, epoch=ep,
                                           epochs=epochs, loss=float(np.mean(losses)), test_opened=False))
        print('LEGACY_RANK', ds, arm, seed, ep, float(np.mean(losses)), flush=True)
        if ep in (5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
            curves[str(ep)] = p.l.evaluate(ds, arm, model, pred, data, a, stores, None, ev, dest, ep)
            write(dest / 'validation_curve.json', dict(curve=curves, test_opened=False))
    res = dict(state='COMPLETE', dataset=ds, arm=arm, seed=seed, epochs=epochs, rank_weight=rank_weight,
               validation=curves, history=hist, seconds=time.perf_counter() - start,
               peak_gpu_mib=torch.cuda.max_memory_allocated() / 2 ** 20,
               parameter_audit=audit, test_opened=False, new_split=False)
    write(dest / 'result.json', res)
    print('LEGACY_RESULT', json.dumps(res))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--ds', default='citeseer')
    ap.add_argument('--arm', default='RESP_SET')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--epochs', type=int, default=100)
    ap.add_argument('--rank_weight', type=float, default=0.0)
    ap.add_argument('--tag', default='')
    ap.add_argument('--batch', type=int, default=0)
    z = ap.parse_args()
    run(z.ds, z.seed, z.arm, z.epochs, z.rank_weight, z.tag, z.batch or None)
