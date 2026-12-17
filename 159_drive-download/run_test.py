"""One-pass official test evaluation for fixed CSPI/control checkpoints. No tuning."""
import argparse, json, math, sys
from pathlib import Path
import numpy as np
import torch
from sklearn.metrics import roc_auc_score, average_precision_score
import pyarrow as pa, pyarrow.parquet as pq

BASE = Path('/home/zhoulihui/crsi_partition_20261114')
ROOT = Path('/home/zhoulihui/cspi_test_20261115')
sys.path[:0] = [str(BASE), '/home/zhoulihui/crsi_sb_20261113', '/home/zhoulihui/crsi_ncn_20261112',
                '/home/collaborator/jsc_ncn_v3_20261110/ugsi_v1']
from runtime import host
from jsc_data import adjacency
from crsi import CRSIHead
from sb_model import ScaleBalancedHead
from partition_model import PartitionHead
from frozen_arch_model import ArchitectureHead as RowHead
from fit_crsi import forward as row_forward

DEV = torch.device('cuda')
ROOT.mkdir(parents=True, exist_ok=True)


def read(p): return json.loads(Path(p).read_text())
def write(p, d): Path(p).write_text(json.dumps(d, indent=2) + '\n')


def metrics(s, y):
    s = np.asarray(s, float); y = np.asarray(y, bool)
    pos, neg = s[y], s[~y]
    return dict(**{f'hits{k}': float((pos > np.partition(neg, -k)[-k]).mean()) for k in (20, 50, 100)},
                ap=float(average_precision_score(y, s)), auc=float(roc_auc_score(y, s)),
                pauc1=float(roc_auc_score(y, s, max_fpr=.01)),
                mrr=float(np.mean(1.0 / (1.0 + (neg[None, :] > pos[:, None]).sum(1)))))


class Route(torch.nn.Module):
    def __init__(self):
        super().__init__(); self.coeff = torch.nn.Linear(4, 1)
        torch.nn.init.zeros_(self.coeff.weight); torch.nn.init.zeros_(self.coeff.bias)
    def forward(self, score, ref, variance, response, valid, stats):
        scale = stats['scale']
        f = torch.stack((torch.relu((stats['q95'] - ref) / scale),
                         torch.relu((ref - stats['q995']) / scale),
                         variance.log1p().sum(1) / valid.sum(1).clamp_min(1),
                         (response.abs().sum(-1) > 0).float().mean(1)), -1)
        w = 2 * self.coeff(f).sigmoid().flatten()
        return ref + w * (score - ref), w


def run_dir(ds, seed, arch):
    if arch == 'ncnc200':
        return Path('/home/zhoulihui/cspi_next_20261115/host_ncnc') / (f'{ds}_B0_e200_s{seed}' if ds != 'Citeseer' else f'Citeseer_B0_e200_s{seed}_v2')
    return BASE / 'research' / 'runs' / f'{ds}_{arch}_s{seed}_e20'


def resolve_ckpt(run):
    if (run / 'best.ckpt').exists(): return run / 'best.ckpt'
    s = run / 'summary.json'
    if s.exists():
        j = read(s); p = j.get('best_checkpoint')
        if p: return run / p
    cands = sorted(run.glob('best_epoch_*.ckpt'))
    if cands: return cands[-1]
    raise FileNotFoundError(run)


def load_source(ds, seed):
    source = BASE / 'research' / 'responses' / f'{ds}_s{seed}'
    m = read(source / 'manifest.json')
    obj = torch.load(m['source_cache'], map_location='cpu', weights_only=False)
    return m, obj


def teacher_ref(ds, seed, x, train, cache, cfg):
    refm = read(BASE / 'research' / 'references' / f'{ds}_s{seed}' / 'manifest.json')
    tpath = Path(refm['teacher'])
    if not tpath.exists():
        tpath = Path('/home/zhoulihui/crsi_rank_20261112') / refm['teacher']
    tck = torch.load(tpath, map_location='cpu', weights_only=False)
    m, _ = load_source(ds, seed)
    enc, base = host(m['cfg'], x, m['checkpoint'])
    enc.load_state_dict(tck['models'][0]); base.load_state_dict(tck['models'][1])
    head = CRSIHead(m['cfg']['dim']).to(DEV); head.load_state_dict(tck['models'][2])
    return refm, enc, base, head


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dataset', required=True, choices=('Cora', 'Citeseer', 'Pubmed'))
    p.add_argument('--seed', type=int, required=True)
    a = p.parse_args()
    ds, seed = a.dataset, a.seed
    cache = torch.load(ROOT / f'test_cache_{ds}_s{seed}.pt', map_location='cpu', weights_only=False)
    query = cache['query'].to(DEV); y = np.asarray(cache['labels'], bool); n_pos = cache['n_pos']
    node, role, p, valid, cn, bridge = [z.to(DEV) for z in cache['candidate']]
    response, variance, degree = cache['response'].to(DEV), cache['variance'].to(DEV), cache['degree'].to(DEV)
    # B0 graph and test cache h are fixed; per-checkpoint enc/base recomputed below.
    m, obj = load_source(ds, seed)
    x = obj['x'].to(DEV); train = obj['train'].to(DEV); g = adjacency(train, len(x))
    # teacher reference once
    stats = dict(q95=0., q995=0., scale=1.)
    try:
        refm, enc_t, base_t, head_t = teacher_ref(ds, seed, x, train, cache, m['cfg'])
        with torch.no_grad():
            ht = enc_t(x, g)
            ref_parts = []
            for lo in range(0, len(query), 256):
                q = query[lo:lo+256]; n = node[lo:lo+256]; r = role[lo:lo+256]
                pv = p[lo:lo+256]; vv = valid[lo:lo+256]; cc = cn[lo:lo+256]
                dd = degree[lo:lo+256]; rr = response[lo:lo+256]; va = variance[lo:lo+256]
                ba = base_t(ht, g, q.T).flatten()
                hd = head_t(ht, q, n, r, pv, vv, cc, dd, rr, va, 'b2', 19000 + lo)[0]
                ref_parts.append(ba + hd)
            ref = torch.cat(ref_parts)
        stats = dict(q95=refm['q95'], q995=refm['q995'], scale=refm['scale'])
    except Exception as e:
        print('NO_TEACHER_REF', ds, seed, repr(e), flush=True)
        refm, ref = None, cache['base_logit'].to(DEV)
    for arch in ('exact', 'meanfield', 'b2', 'row', 'unary_capacity', 'ncnc200'):
        run = run_dir(ds, seed, arch); ck_path = resolve_ckpt(run)
        ck = torch.load(ck_path, map_location=DEV, weights_only=False)
        # host/base
        enc, base = host(m['cfg'], x, m['checkpoint'])
        states = ck.get('models', ck.get('model'))
        enc.load_state_dict(states[0]); base.load_state_dict(states[1])
        enc.eval(); base.eval()
        if arch == 'ncnc200':
            with torch.no_grad():
                h = enc(x, g)
                s = torch.cat([base(h, g, e.T).flatten() for e in query.split(8192)]).cpu().numpy()
            raw = s; final = s; w = np.ones_like(s)
        else:
            if arch == 'b2':
                head = ScaleBalancedHead(m['cfg']['dim']).to(DEV); head.load_state_dict(ck['models'][2])
            elif arch == 'row':
                head = RowHead(m['cfg']['dim'], kind='transport', revision='row').to(DEV); head.load_state_dict(ck['models'][2])
            else:
                head = PartitionHead(m['cfg']['dim'], kind=arch).to(DEV); head.load_state_dict(ck['models'][2])
            route = Route().to(DEV); route.load_state_dict(ck['models'][3])
            with torch.no_grad():
                h = enc(x, g)
                outs = []; route_ws = []
                for lo in range(0, len(query), 256):
                    q = query[lo:lo+256]; n = node[lo:lo+256]; r = role[lo:lo+256]
                    pv = p[lo:lo+256]; vv = valid[lo:lo+256]; cc = cn[lo:lo+256]
                    dd = degree[lo:lo+256]; rr = response[lo:lo+256]; va = variance[lo:lo+256]
                    ba = base(h, g, q.T).flatten()
                    if arch == 'b2':
                        add = head(h, q, n, r, pv, vv, cc, dd, rr, va, 'b2', 19000 + lo)[0]
                    elif arch == 'row':
                        add = row_forward(head, h, dict(query=q, candidate=(n, r, pv, vv, cc, bridge[lo:lo+256]), degree=dd,
                                                       response=rr, variance=va), 'efficient', 19000 + lo)[0]
                    else:
                        add = head(h, q, n, r, pv, vv, cc, dd, rr, va, 'efficient', 19000 + lo, bridge=bridge[lo:lo+256])[0]
                    raw_b = ba + add
                    sc, wb = route(raw_b, ref[lo:lo+256], va, rr, vv, stats)
                    outs.append(sc); route_ws.append(wb)
                final = torch.cat(outs).cpu().numpy(); raw = None
                w = torch.cat(route_ws).cpu().numpy()
            raw = final  # route output only stored; raw not needed for primary
        s = final if arch != 'ncnc200' else final
        met = metrics(s, y)
        result = dict(dataset=ds, seed=seed, arch=arch, checkpoint=str(ck_path), n_pos=int(n_pos),
                      n_neg=int(len(y) - n_pos), metrics=met, route_mean=float(np.mean(w)),
                      test=True, note='official test split; fixed checkpoints; no tuning')
        (ROOT / 'results').mkdir(exist_ok=True)
        write(ROOT / 'results' / f'{arch}_{ds}_s{seed}.json', result)
        pq.write_table(pa.table(dict(u=query[:, 0].cpu().numpy(), v=query[:, 1].cpu().numpy(),
                                     label=y, logit=s, route=w)), ROOT / 'results' / f'{arch}_{ds}_s{seed}.parquet')
        print(arch, ds, seed, met, flush=True)


if __name__ == '__main__':
    main()





