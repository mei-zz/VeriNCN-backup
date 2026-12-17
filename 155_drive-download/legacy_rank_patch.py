"""Ranking-aware RESP_SET via a loss patch on the exact legacy training loop."""
import argparse, importlib.util, json, os, sys, time
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
WORK = Path('/home/ubuntu/research/DCDLP_WORK')
P40 = WORK / '40_L3_RESPONSE_GRAPH100_20261021'
sys.path.insert(0, str(P40))
spec = importlib.util.spec_from_file_location('legacy40p', P40 / 'runner.py')
p = importlib.util.module_from_spec(spec); sys.modules['legacy40p'] = p; spec.loader.exec_module(p)
OUT = HERE / 'legacy_rank_runs'; OUT.mkdir(exist_ok=True)
_MODS = {}
def get_p(ds):
    key = ds if ds in ('cora','pubmed') else 'cite'
    if key in _MODS: return _MODS[key]
    path = WORK / ({'cora':'40_cora','pubmed':'40_pubmed'}.get(key,'40_L3_RESPONSE_GRAPH100_20261021'))
    sp = importlib.util.spec_from_file_location('legacy40_' + key, path / 'runner.py')
    m = importlib.util.module_from_spec(sp); sys.modules[sp.name] = m; sp.loader.exec_module(m)
    _MODS[key] = m; return m

_ORIG = F.logsigmoid
_STATE = dict(active=False, call=0, pos=None, weight=0.0, head_only=False, deltas=[], dpos=None)

def _patched(x):
    out = _ORIG(x)
    if not _STATE['active'] or _STATE['weight'] <= 0:
        return out
    if x.ndim > 1:
        x = x.reshape(-1)
    if _STATE['call'] == 0:
        _STATE['pos'] = x
        if _STATE['head_only'] and _STATE['deltas']:
            _STATE['dpos'] = _STATE['deltas'][-1]
        _STATE['call'] = 1
    elif _STATE['call'] == 1:
        neg = -x
        pos = _STATE['pos']
        if _STATE['head_only']:
            dneg = _STATE['deltas'][-1] if _STATE['deltas'] else None
            dpos = _STATE['dpos']
            if dpos is not None and dneg is not None:
                dpos = dpos.reshape(-1); dneg = dneg.reshape(-1)
                if dpos.shape == dneg.shape:
                    rank = -_ORIG(dpos - dneg).mean()
                    out = out - _STATE['weight'] * rank
        elif pos is not None and pos.shape == neg.shape:
            rank = -_ORIG(pos - neg).mean()
            out = out - _STATE['weight'] * rank
        _STATE['call'] = 0; _STATE['pos'] = None; _STATE['dpos'] = None
        if len(_STATE['deltas']) > 8: _STATE['deltas'] = _STATE['deltas'][-4:]
    return out
F.logsigmoid = _patched


def write(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp'); tmp.write_text(json.dumps(obj, indent=2)); os.replace(str(tmp), str(path))


def run(ds, seed, arm, epochs=100, rank_weight=0.0, tag='', head_only=False):
    global p
    p = get_p(ds)
    p.DS = ds
    run_here = OUT / ('here_%s' % ds); run_here.mkdir(parents=True, exist_ok=True)
    src40 = WORK / {'cora': '40_cora', 'pubmed': '40_pubmed'}.get(ds, '40_L3_RESPONSE_GRAPH100_20261021')
    cache_link = run_here / 'cache'
    if cache_link.is_symlink() or cache_link.exists():
        if cache_link.is_symlink(): cache_link.unlink()
    os.symlink(str(src40 / 'cache'), str(cache_link))
    p.HERE = run_here
    dest = OUT / ds / (arm + (('_' + tag) if tag else '')) / ('seed%d' % seed)
    dest.mkdir(parents=True, exist_ok=True)
    if (dest / 'result.json').exists():
        print('ALREADY', dest); return
    if seed >= 3 or ds != 'citeseer':
        def _make_no_ref(ds, seed, arm):
            j = p.l.joint()
            ev, model, base, _, data, tr, scope, a, stores, audit = j.make(ds, seed, 'CONTRAST_JOINT')
            pred = base
            rates = (ev.p.b.NCFG[ds]['gnnlr'], ev.p.b.NCFG[ds]['prelr'])
            b = ev.p.b.NCFG[ds]['batch']
            opt = torch.optim.Adam([dict(params=model.parameters(), lr=rates[0]),
                                    dict(params=pred.parameters(), lr=rates[1])])
            audit = dict(audit, initial_full_host_hash=p.c.statehash(model, base))
            return model, pred, opt, data, tr, scope, a, stores, ev, audit, b, None
        p.c.make = _make_no_ref
    model, pred, opt, data, tr, scope, a, stores, ev, audit, batch, ref = p.make(seed, arm)
    _STATE['head_only'] = bool(head_only)
    _STATE['deltas'] = []
    if head_only and arm != 'M0':
        _orig_mdf = pred.multidomainforward
        def _mdf(*args, **kwargs):
            out = _orig_mdf(*args, **kwargs)
            edge = args[2] if len(args) > 2 else kwargs.get('edge')
            try:
                _STATE['deltas'].append(pred.added_delta(edge).reshape(-1).detach() if False else pred.added_delta(edge).reshape(-1))
            except Exception:
                _STATE['deltas'].append(None)
            return out
        pred.multidomainforward = _mdf
    write(dest / 'PARAMETER_AUDIT.json', audit)
    torch.set_num_threads(4)
    hist = []; curves = {}; start = time.perf_counter(); torch.cuda.reset_peak_memory_stats()
    for ep, neg in enumerate(p.l.schedule(ds, seed, a), 1):
        if ep > epochs: break
        if stores: pred.set_store(stores['train'])
        scope['negative_sampling'] = lambda *args, **kwargs: torch.as_tensor(np.asarray(neg).T.copy(), device='cuda', dtype=torch.long)
        _STATE.update(active=True, call=0, pos=None, weight=rank_weight)
        if head_only: _STATE['deltas'] = []
        t = time.perf_counter()
        loss = scope['train'](model, pred, data, {'train': {'edge': tr}}, opt, batch, True, [], None)
        _STATE['active'] = False
        torch.cuda.synchronize()
        hist.append(dict(epoch=ep, loss=float(loss), seconds=time.perf_counter() - t))
        write(dest / 'progress.json', dict(state='TRAINING', dataset=ds, arm=arm, seed=seed, epoch=ep,
                                           epochs=epochs, loss=float(loss), test_opened=False))
        print('LEGACY_PATCH', ds, arm, seed, ep, float(loss), flush=True)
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
    ap.add_argument('--head_only', action='store_true')
    z = ap.parse_args()
    run(z.ds, z.seed, z.arm, z.epochs, z.rank_weight, z.tag, z.head_only)
