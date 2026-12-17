"""Stage 0 analysis: D0, D2, D3, D5, D6, D7, evidence matrix. Read-only."""
import argparse, json, math
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.linear_model import Ridge, LogisticRegression

BASE = Path('/home/zhoulihui/crsi_partition_20261114')
R = BASE / 'research'
OUT = Path('/home/zhoulihui/cspi_stage0_20261115')
OUT.mkdir(parents=True, exist_ok=True)


def read_pq(p):
    d = pq.read_table(p).to_pydict()
    return {k: np.asarray(v) for k, v in d.items()}


def metrics(s, y, weight=None):
    s = np.asarray(s, dtype=np.float64); y = np.asarray(y, dtype=bool)
    pos, neg = s[y], s[~y]
    out = {}
    for k in (20, 50, 100):
        out[f'hits{k}'] = float((pos > np.partition(neg, -k)[-k]).mean()) if len(neg) >= k else float('nan')
    if y.sum() and (~y).sum():
        out['ap'] = float(average_precision_score(y, s, sample_weight=weight))
        out['auc'] = float(roc_auc_score(y, s, sample_weight=weight))
        out['pauc1'] = float(roc_auc_score(y, s, max_fpr=.01, sample_weight=weight))
    else:
        out.update(ap=float('nan'), auc=float('nan'), pauc1=float('nan'))
    return out


def rank(a):
    a = np.asarray(a, dtype=np.float64)
    order = np.argsort(a)
    r = np.empty(len(a), dtype=np.float64)
    r[order] = np.arange(len(a), dtype=np.float64)
    return r


def spearman(a, b):
    a = np.asarray(a, dtype=np.float64); b = np.asarray(b, dtype=np.float64)
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 3:
        return None
    ra, rb = rank(a[m]), rank(b[m])
    if np.std(ra) < 1e-12 or np.std(rb) < 1e-12:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])


def group_metrics(s, y, cn, degree, kv, single, name):
    rows = []
    groups = []
    groups.append(('all', np.ones(len(y), dtype=bool)))
    groups.append(('cn0', cn == 0))
    groups.append(('cn>0', cn > 0))
    if len(degree) and np.isfinite(degree).any():
        qs = np.nanquantile(degree, [.25, .5, .75])
        groups += [('deg_q1', degree <= qs[0]), ('deg_q2', (degree > qs[0]) & (degree <= qs[1])),
                   ('deg_q3', (degree > qs[1]) & (degree <= qs[2])), ('deg_q4', degree > qs[2])]
    if len(kv):
        qs = np.quantile(kv, [.25, .5, .75])
        groups += [('kv_q1', kv <= qs[0]), ('kv_q2', (kv > qs[0]) & (kv <= qs[1])),
                   ('kv_q3', (kv > qs[1]) & (kv <= qs[2])), ('kv_q4', kv > qs[2])]
    groups += [('single_side', single.astype(bool)), ('double_side', ~single.astype(bool))]
    for gname, m in groups:
        if m.sum() == 0:
            continue
        yy = y[m]; ss = s[m]
        rec = dict(group=gname, n=int(m.sum()), n_pos=int(yy.sum()), n_neg=int((~yy).sum()),
                   mean_score=float(np.mean(ss)))
        if yy.sum() and (~yy).sum():
            rec.update(within_auc=float(roc_auc_score(yy, ss)), within_ap=float(average_precision_score(yy, ss)))
            for k in (20, 50, 100):
                rec[f'within_hits{k}'] = float((ss[yy] > np.partition(ss[~yy], -k)[-k]).mean()) if (~yy).sum() >= k else None
        rows.append(rec)
    return rows


def weighted_metrics(s, y, cn):
    y = np.asarray(y, dtype=bool); cn = np.asarray(cn)
    pos = cn[y]; neg = cn[~y]
    vals = np.unique(cn)
    pd = {v: float((pos == v).mean()) if len(pos) else 0. for v in vals}
    nd = {v: float((neg == v).mean()) if len(neg) else 0. for v in vals}
    w = np.ones(len(cn), dtype=np.float64)
    for i, v in enumerate(cn):
        if not y[i]:
            w[i] = pd[v] / max(nd.get(v, 0.), 1e-8)
    w = np.clip(w, .01, 100.)
    return metrics(s, y, weight=w)


def d0_residualization(ds, frames, seeds):
    # cross-seed fit of residual on query-level covariates; no labels used in fitting.
    feats = []
    for seed in seeds:
        f = frames[seed]
        x = np.column_stack([
            f['base'], f['ref'], f['route'], np.log1p(f['cn']),
            np.log1p(np.asarray(f['degree_u'], dtype=np.float64)),
            np.log1p(np.asarray(f['degree_v'], dtype=np.float64)),
            f['Kvalid'], f['nL'], f['nR'], f['single_side'],
            f['post_disp'], (f['entropy_pos'] + f['entropy_neg']) / 2
        ]).astype(np.float64)
        feats.append(x)
    out = {}
    for seed in seeds:
        ix = seeds.index(seed)
        xtr = np.concatenate([feats[i] for i in range(len(seeds)) if i != ix], 0)
        ftr = np.concatenate([frames[s]['raw'] - frames[s]['base'] for s in seeds if s != seed], 0)
        fte = frames[seed]
        xte = feats[ix]
        mu, sd = xtr.mean(0), xtr.std(0) + 1e-8
        model = Ridge(alpha=1.0).fit((xtr - mu) / sd, ftr)
        pred = model.predict((xte - mu) / sd)
        resid = fte['raw'] - fte['base']
        r2 = 1 - np.sum((resid - pred) ** 2) / max(np.sum((resid - resid.mean()) ** 2), 1e-12)
        sb = fte['raw'] - fte['base'] - fte['partition']
        score = fte['ref'] + fte['route'] * (fte['base'] + (resid - pred) - fte['ref'])
        # partition-only residualization
        ptr = np.concatenate([frames[s]['partition'] for s in seeds if s != seed], 0)
        modelp = Ridge(alpha=1.0).fit((xtr - mu) / sd, ptr)
        predp = modelp.predict((xte - mu) / sd)
        scorep = fte['ref'] + fte['route'] * (fte['base'] + sb + (fte['partition'] - predp) - fte['ref'])
        out[seed] = dict(r2_full=float(r2), metrics_full=metrics(score, fte['label']),
                         metrics_partition=metrics(scorep, fte['label']),
                         metrics_original=metrics(fte['final'], fte['label']),
                         residual_mean=float(np.mean(resid)), residual_rms=float(np.sqrt(np.mean(resid ** 2))),
                         pred_rms=float(np.sqrt(np.mean(pred ** 2))))
    return out


def _logistic_cross(Xtr, ytr, Xte):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-8
    clf = LogisticRegression(C=1.0, max_iter=3000, solver='lbfgs')
    clf.fit((Xtr - mu) / sd, ytr)
    return clf.decision_function((Xte - mu) / sd)


def _score_scale(f, x, a, already_scaled=False):
    den = np.sqrt(1 + np.asarray(f['Kvalid'], dtype=np.float64))
    sb = f['raw'] - f['base'] - f['partition']
    term = a * x if already_scaled else a * x / den
    return f['ref'] + f['route'] * (f['base'] + sb + term - f['ref'])


def cross_seed_calibration(frames, seeds):
    out = {}
    for seed in seeds:
        f = frames[seed]; y = np.asarray(f['label'], dtype=bool)
        others = [s for s in seeds if s != seed]
        Xch, Xcov, Ytr = [], [], []
        for s in others:
            g = frames[s]
            Xch.append(np.column_stack([g['partition'], g['unary'], g['pair'], g['cover'], g['triad'],
                                        g['base'], g['ref'], g['route']]))
            Xcov.append(np.column_stack([g['partition'], g['base'], g['ref'], g['route'],
                                         np.log1p(g['cn']), np.log1p(g['degree_u']), np.log1p(g['degree_v']),
                                         g['Kvalid'], g['nL'], g['nR'], g['single_side']]))
            Ytr.append(np.asarray(g['label'], dtype=bool))
        Xch_tr, Xcov_tr, ytr = np.vstack(Xch), np.vstack(Xcov), np.concatenate(Ytr)
        Xch_te = np.column_stack([f['partition'], f['unary'], f['pair'], f['cover'], f['triad'],
                                  f['base'], f['ref'], f['route']])
        Xcov_te = np.column_stack([f['partition'], f['base'], f['ref'], f['route'],
                                   np.log1p(f['cn']), np.log1p(f['degree_u']), np.log1p(f['degree_v']),
                                   f['Kvalid'], f['nL'], f['nR'], f['single_side']])
        s_ch = _logistic_cross(Xch_tr, ytr, Xch_te)
        s_cov = _logistic_cross(Xcov_tr, ytr, Xcov_te)
        # 1-D calibrated simple scores; choose a on other seeds by mean H100
        grid = np.linspace(0.0, 2.5, 51)
        def choose(key, already=False):
            best, besta = -1e9, 0.
            for a in grid:
                vals = []
                for s in others:
                    g = frames[s]
                    vals.append(metrics(_score_scale(g, g[key], a, already),
                                        np.asarray(g['label'], dtype=bool))['hits100'])
                v = float(np.mean(vals))
                if v > best:
                    best, besta = v, float(a)
            return besta
        a_part = choose('partition', True)
        a_din = choose('Din')
        a_a1 = choose('A1')
        # label-free affine alignment of Din/A1 to Dout on other seeds
        def align(key):
            xs = np.concatenate([frames[s][key] for s in others])
            ys = np.concatenate([frames[s]['Dout'] for s in others])
            A = np.column_stack([xs, np.ones_like(xs)])
            coef = np.linalg.lstsq(A, ys, rcond=None)[0]
            return float(coef[0]), float(coef[1])
        din_a, din_b = align('Din')
        a1_a, a1_b = align('A1')
        s_din_aff = _score_scale(f, din_a * f['Din'] + din_b, 1.0)
        s_a1_aff = _score_scale(f, a1_a * f['A1'] + a1_b, 1.0)
        out[seed] = dict(
            a_partition=a_part, a_din=a_din, a_a1=a_a1,
            din_affine=dict(a=din_a, b=din_b), a1_affine=dict(a=a1_a, b=a1_b),
            metrics=dict(
                original=metrics(f['final'], y),
                partition_scaled=metrics(_score_scale(f, f['partition'], a_part, True), y),
                din_scaled=metrics(_score_scale(f, f['Din'], a_din), y),
                a1_scaled=metrics(_score_scale(f, f['A1'], a_a1), y),
                din_affine=metrics(s_din_aff, y), a1_affine=metrics(s_a1_aff, y),
                simple_channel_logistic=metrics(s_ch, y),
                simple_cov_logistic=metrics(s_cov, y)),
            note='cross-seed fits use validation labels on other seeds; oracle calibration upper bound, not a selectable model')
    return out


def prior_stats(ds, seed):
    import torch
    d = torch.load(R / f'responses/{ds}_s{seed}/validation.pt', map_location='cpu', weights_only=False)
    node, role, p, valid, cn, bridge = [x.cpu() for x in d['candidate']]
    p64 = p.double()
    same = (role[:, :, None] == role[:, None, :]) & valid[:, None, :]
    meanp = (same * p64[:, None, :]).sum(-1) / same.sum(-1).clamp_min(1)
    eta = (p64.clamp_min(1e-6).log() - meanp.clamp_min(1e-6).log()).clamp(-4, 4) * valid.double()
    z = np.load(R / f'runs/{ds}_exact_s{seed}_e20/representations_best.npz')
    fld = z['latent_field']
    u = fld - eta.numpy()[:, None, :]
    vm = valid.numpy()
    m2 = np.broadcast_to(vm[:, None, :], fld.shape)
    ev = eta.numpy()[vm]
    return dict(prior_rms=float(np.sqrt(np.mean(ev ** 2))),
                prior_abs_mean=float(np.mean(np.abs(ev))),
                prior_nonzero_fraction=float(np.mean(np.abs(ev) > .1)),
                field_rms=float(np.sqrt(np.mean(fld[m2] ** 2))),
                unary_rms=float(np.sqrt(np.mean(u[m2] ** 2))),
                prior_share=float(np.sqrt(np.mean(ev ** 2)) / max(np.sqrt(np.mean(fld[m2] ** 2)), 1e-12)),
                corr_prior_logp=float(np.corrcoef(ev, np.log(p.numpy()[vm] + 1e-6))[0, 1]) if vm.sum() > 2 else None)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--datasets', nargs='+', default=['Cora', 'Citeseer', 'Pubmed'])
    p.add_argument('--seeds', nargs='+', type=int, default=[0, 1, 2])
    a = p.parse_args()
    report = {'cases': {}, 'groups': {}, 'd0': {}, 'calibration': {}, 'prior': {}, 'evidence': []}
    for ds in a.datasets:
        frames = {}
        for seed in a.seeds:
            q = OUT / f'per_query_{ds}_s{seed}_exact.parquet'
            if not q.exists():
                continue
            frames[seed] = read_pq(q)
        if not frames:
            continue
        report['d0'][ds] = d0_residualization(ds, frames, sorted(frames))
        report['calibration'][ds] = cross_seed_calibration(frames, sorted(frames))
        for seed, f in frames.items():
            y = np.asarray(f['label'], dtype=bool)
            cn = np.asarray(f['cn'])
            degree = np.asarray(f['degree_min'], dtype=np.float64)
            kv = np.asarray(f['Kvalid'])
            single = np.asarray(f['single_side'])
            case_key = f'{ds}_s{seed}'
            case = {}
            for ckey, sname in (('base', 'base'), ('final', 'final'), ('score_din', 'din'),
                                ('score_a1_add', 'a1_add'), ('score_a1_sub', 'a1_sub'),
                                ('score_route1', 'route1'), ('score_route0', 'route0'), ('score_ref0', 'ref0')):
                case[sname] = metrics(f[ckey], y)
            case['weighted_cn'] = weighted_metrics(f['final'], y, cn)
            case['group_rows'] = group_metrics(f['final'], y, cn, degree, kv, single, case_key)
            route = np.asarray(f['route'], dtype=np.float64)
            case['route_stats'] = dict(mean=float(route.mean()), min=float(route.min()), max=float(route.max()),
                                       w_le1_fraction=float(np.mean(route <= 1.0)),
                                       w_ge1_fraction=float(np.mean(route >= 1.0)),
                                       mean_cn0=float(route[cn == 0].mean()) if (cn == 0).any() else None,
                                       mean_cnpos=float(route[cn > 0].mean()) if (cn > 0).any() else None)
            gpos = np.asarray(f['gpos'], dtype=np.float64); gneg = np.asarray(f['gneg'], dtype=np.float64)
            canc = np.asarray(f['cancellation'], dtype=np.float64)
            case['gap_stats'] = dict(gpos_rms=float(np.sqrt(np.mean(gpos ** 2))),
                                     gneg_rms=float(np.sqrt(np.mean(gneg ** 2))),
                                     gap_diff_rms=float(np.sqrt(np.mean((gpos - gneg) ** 2))),
                                     class_gap_corr=float(np.corrcoef(gpos, gneg)[0, 1]) if np.std(gpos) > 1e-12 and np.std(gneg) > 1e-12 else None,
                                     cancellation_mean=float(np.mean(canc)),
                                     cancellation_gt_0_8=float(np.mean(canc > 0.8)),
                                     gap_diff_abs_vs_base=float(np.corrcoef(np.abs(gpos - gneg), f['base'])[0, 1]) if np.std(gpos - gneg) > 1e-12 else None)
            case['post_stats'] = dict(post_disp_mean=float(np.mean(f['post_disp'])),
                                      post_contrast_mean=float(np.mean(f['post_contrast'])),
                                      post_contrast_rms=float(np.sqrt(np.mean(np.asarray(f['post_contrast']) ** 2))),
                                      entropy_pos_mean=float(np.mean(f['entropy_pos'])),
                                      entropy_neg_mean=float(np.mean(f['entropy_neg'])),
                                      corr_Dout_postcont=float(np.corrcoef(f['Dout'], f['post_contrast'])[0, 1]) if np.std(f['post_contrast']) > 1e-12 else None,
                                      corr_Din_postcont=float(np.corrcoef(f['Din'], f['post_contrast'])[0, 1]) if np.std(f['post_contrast']) > 1e-12 else None)
            # route ranking / top-K overlap
            case['rank'] = dict(
                base_final=spearman(f['base'], f['final']),
                ref_final=spearman(f['ref'], f['final']),
                raw_final=spearman(f['raw'], f['final']),
                din_final=spearman(f['score_din'], f['final']),
                a1_final=spearman(f['score_a1_add'], f['final']),
                base_din=spearman(f['base'], f['score_din']))
            # hard negatives
            neg = np.where(~y)[0]
            top = neg[np.argsort(-f['final'][neg])[:100]]
            case['top_neg'] = dict(
                n=100, mean_cn=float(np.mean(cn[top])), cn0_fraction=float(np.mean(cn[top] == 0)),
                mean_degree=float(np.mean(degree[top])), mean_route=float(np.mean(f['route'][top])),
                mean_Dout=float(np.mean(f['Dout'][top])), mean_Din=float(np.mean(f['Din'][top])),
                promoted_fraction=float(np.mean(f['final_neg_rank'][top] < f['base_neg_rank'][top])))
            # difficult positives
            pos = np.where(y)[0]
            bot = pos[np.argsort(f['final'][pos])[:100]]
            bpr = rank(-np.asarray(f['base'])[pos]); fpr = rank(-np.asarray(f['final'])[pos])
            case['bottom_pos'] = dict(
                n=100, mean_cn=float(np.mean(cn[bot])), cn0_fraction=float(np.mean(cn[bot] == 0)),
                mean_degree=float(np.mean(degree[bot])), mean_route=float(np.mean(f['route'][bot])),
                mean_Dout=float(np.mean(f['Dout'][bot])), mean_Din=float(np.mean(f['Din'][bot])),
                demoted_fraction=float(np.mean(fpr[np.isin(pos, bot)] > bpr[np.isin(pos, bot)])))
            # lag / high-score false positive counts
            case['n_pos'] = int(y.sum()); case['n_neg'] = int((~y).sum())
            case['cn0_neg_fraction'] = float(np.mean(cn[~y] == 0))
            case['cn0_pos_fraction'] = float(np.mean(cn[y] == 0))
            report['cases'][case_key] = case
            report['groups'][case_key] = case['group_rows']
        for seed in sorted(frames):
            report['prior'][f'{ds}_s{seed}'] = prior_stats(ds, seed)
    # evidence matrix
    variants = ['ncnc', 'b2', 'row', 'unary_capacity', 'exact', 'meanfield',
                'no_pair', 'no_card', 'independent', 'pair_null']
    for ds in a.datasets:
        for seed in a.seeds:
            for v in variants:
                best = R / f'runs/{ds}_{v}_s{seed}_e20/per_edge_best.parquet'
                last = R / f'runs/{ds}_{v}_s{seed}_e20/per_edge_last.parquet'
                if not best.exists():
                    continue
                for point, path in (('best', best), ('last', last)):
                    if not path.exists():
                        continue
                    f = read_pq(path); y = np.asarray(f['label'], dtype=bool)
                    m = metrics(np.asarray(f['logit']), y)
                    report['evidence'].append(dict(dataset=ds, seed=seed, variant=v, point=point, **m))
    (OUT / 'STAGE0_ANALYSIS.json').write_text(json.dumps(report, indent=2))
    # CSV
    import csv
    with (OUT / 'EVIDENCE_MATRIX.csv').open('w', newline='', encoding='utf8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(report['evidence'][0].keys()) if report['evidence'] else [])
        w.writeheader(); w.writerows(report['evidence'])
    print('DONE', len(report['cases']), 'cases', len(report['evidence']), 'evidence rows', flush=True)


if __name__ == '__main__':
    main()

