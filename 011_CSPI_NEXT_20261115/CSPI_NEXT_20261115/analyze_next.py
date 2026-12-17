"""Analyze next-stage host/readout results. Read-only."""
import csv, json
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from sklearn.metrics import roc_auc_score, average_precision_score

ROOT = Path('/home/zhoulihui/cspi_next_20261115')
OUT = ROOT


def met(s, y):
    s = np.asarray(s, float); y = np.asarray(y, bool)
    pos, neg = s[y], s[~y]
    return dict(**{f'hits{k}': float((pos > np.partition(neg, -k)[-k]).mean()) if len(neg) >= k else None for k in (20, 50, 100)},
                ap=float(average_precision_score(y, s)), auc=float(roc_auc_score(y, s)),
                pauc1=float(roc_auc_score(y, s, max_fpr=.01)))


def wmet(s, y, cn):
    y = np.asarray(y, bool); cn = np.asarray(cn)
    pos, neg = cn[y], cn[~y]
    vals = np.unique(cn)
    pd = {v: float((pos == v).mean()) for v in vals}
    nd = {v: float((neg == v).mean()) for v in vals}
    w = np.ones(len(cn)); 
    for i, v in enumerate(cn):
        if not y[i]: w[i] = pd[v] / max(nd.get(v, 0.), 1e-8)
    w = np.clip(w, .01, 100.)
    return dict(ap=float(average_precision_score(y, s, sample_weight=w)),
                auc=float(roc_auc_score(y, s, sample_weight=w)),
                pauc1=float(roc_auc_score(y, s, max_fpr=.01, sample_weight=w)))


def load_host(ds, ep, seed):
    if ds == 'Citeseer': p = ROOT / 'host_ncnc' / f'Citeseer_B0_e{ep}_s{seed}_v2'
    else: p = ROOT / 'host_ncnc' / f'{ds}_B0_e{ep}_s{seed}'
    s = p / 'summary.json'
    if s.exists():
        j = json.loads(s.read_text()); return j['val']
    return None


def host_edges(ds, ep, seed):
    if ds == 'Citeseer':
        p = ROOT / 'host_ncnc' / f'Citeseer_B0_e{ep}_s{seed}_v2' / 'per_edge_best.parquet'
        if not p.exists(): return None
        d = pq.read_table(p).to_pydict(); return np.asarray(d['label'], bool), np.asarray(d['logit'], float), None, None
    p = ROOT / 'host_ncnc' / f'{ds}_B0_e{ep}_s{seed}' / 'per_edge_val.csv'
    if not p.exists(): return None
    rows = list(csv.DictReader(p.open()))
    y = np.array([int(r['y_true']) for r in rows], bool)
    s = np.array([float(r['new_logit']) for r in rows])
    cn = np.array([int(r['cn_count']) for r in rows])
    return y, s, cn, None


def readout_edges(ds, seed, kind, folder='screen', host='e200'):
    p = ROOT / 'runs' / folder / host / f'{ds}_{kind}' / 'per_edge_best.parquet'
    if not p.exists(): return None
    d = pq.read_table(p).to_pydict()
    y = np.asarray(d['label'], bool); s = np.asarray(d['logit'], float)
    c = ROOT / 'cache' / host / f'{ds}_s{seed}' / 'validation.pt'
    import torch
    v = torch.load(c, map_location='cpu', weights_only=False)
    cn = v['candidate'][4].numpy()
    kv = v['candidate'][3].sum(1).numpy()
    return y, s, cn, kv


def main():
    report = {'host': {}, 'readout': {}, 'hard': {}, 'interaction': {}}
    for ds in ['Cora', 'Citeseer', 'Pubmed']:
        report['host'][ds] = {}
        for ep in (20, 100, 200):
            vals = [load_host(ds, ep, s) for s in (0, 1, 2)]
            vals = [v for v in vals if v]
            if not vals: continue
            report['host'][ds][ep] = {k: float(np.mean([v[k] for v in vals])) for k in ('hits20', 'hits50', 'hits100', 'ap', 'auc')}
            report['host'][ds][ep]['n'] = len(vals)
    for ds in ['Cora', 'Citeseer', 'Pubmed']:
        report['readout'][ds] = {}
        for kind in ('none', 'summary', 'mlp', 'unary', 'real', 'shuffled'):
            rows = []
            for seed in (0, 1, 2):
                folder = 'screen' if seed == 0 else 'multi'
                p = ROOT / 'runs' / folder / 'e200' / (f'{ds}_{kind}' if folder == 'screen' else f'{ds}_s{seed}_{kind}') / 'summary.json'
                if not p.exists(): continue
                j = json.loads(p.read_text()); rows.append(j['val'])
            if rows:
                report['readout'][ds][kind] = {k: float(np.mean([r[k] for r in rows])) for k in ('hits20', 'hits50', 'hits100', 'pauc1')}
                report['readout'][ds][kind]['n'] = len(rows)
    for ds in ['Cora', 'Citeseer']:
        report['hard'][ds] = {}
        for kind in ('unary', 'real', 'shuffled'):
            rows = []
            for seed in (0, 1, 2):
                p = ROOT / 'runs' / 'hard' / 'e200' / f'{ds}_s{seed}_{kind}' / 'summary.json'
                if p.exists():
                    rows.append(json.loads(p.read_text())['val'])
            if rows:
                report['hard'][ds][kind] = {k: float(np.mean([r[k] for r in rows])) for k in ('hits20', 'hits50', 'hits100', 'pauc1')}
                report['hard'][ds][kind]['n'] = len(rows)
    # seed0 interaction e20 vs e200 for real/none
    for ds in ['Cora', 'Citeseer', 'Pubmed']:
        def val(host, kind):
            p = ROOT / 'runs' / 'screen' / host / f'{ds}_{kind}' / 'summary.json'
            return json.loads(p.read_text())['val'] if p.exists() else None
        n20, r20, n200, r200 = val('e20', 'none'), val('e20', 'real'), val('e200', 'none'), val('e200', 'real')
        if all((n20, r20, n200, r200)):
            report['interaction'][ds] = dict(readout_gain_weak=r20['hits100'] - n20['hits100'],
                                             readout_gain_strong=r200['hits100'] - n200['hits100'])
            report['interaction'][ds]['delta_int'] = report['interaction'][ds]['readout_gain_strong'] - report['interaction'][ds]['readout_gain_weak']
    (OUT / 'NEXT_RESULTS.json').write_text(json.dumps(report, indent=2))
    L = ['# Next-stage host/readout results\n']
    L.append('## Host (mean over available seeds, validation H100)\n')
    L.append('| Dataset | 20 ep | 100 ep | 200 ep |')
    L.append('|---|---:|---:|---:|')
    for ds, d in report['host'].items():
        L.append(f'| {ds} | ' + ' | '.join(f'{d.get(ep,{}).get("hits100",float("nan")):.4f}' for ep in (20, 100, 200)) + ' |')
    L.append('\n## Readout on NCNC200 (mean seeds available)\n')
    L.append('| Dataset | none | summary | mlp | unary | real | shuffled |')
    L.append('|---|---:|---:|---:|---:|---:|---:|')
    for ds, d in report['readout'].items():
        L.append(f'| {ds} | ' + ' | '.join(f'{d.get(k,{}).get("hits100",float("nan")):.4f}' for k in ('none', 'summary', 'mlp', 'unary', 'real', 'shuffled')) + ' |')
    L.append('\n## Hard-negative readout (Cora/Citeseer, 3 seeds)\n')
    L.append('| Dataset | unary | real | shuffled |')
    L.append('|---|---:|---:|---:|')
    for ds, d in report['hard'].items():
        L.append(f'| {ds} | ' + ' | '.join(f'{d.get(k,{}).get("hits100",float("nan")):.4f}' for k in ('unary', 'real', 'shuffled')) + ' |')
    L.append('\n## Seed0 Host x Readout interaction (H100)\n')
    L.append('| Dataset | weak gain | strong gain | delta interaction |')
    L.append('|---|---:|---:|---:|')
    for ds, d in report['interaction'].items():
        L.append(f'| {ds} | {d["readout_gain_weak"]:.4f} | {d["readout_gain_strong"]:.4f} | {d["delta_int"]:.4f} |')
    (OUT / 'NEXT_RESULTS.md').write_text('\n'.join(L))
    print('DONE')


if __name__ == '__main__':
    main()

