"""Stage 0: same-checkpoint partition diagnostics. Read-only; no training; no test."""
import argparse, json, math, time
from pathlib import Path
import numpy as np
import torch
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.metrics import roc_auc_score, average_precision_score

BASE = Path('/home/zhoulihui/crsi_partition_20261114')
R = BASE / 'research'
OUT = Path('/home/zhoulihui/cspi_stage0_20261115')
OUT.mkdir(parents=True, exist_ok=True)
DEV = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
torch.set_num_threads(2)
_TABLES = {}


def table(k):
    if k not in _TABLES:
        states = ((torch.arange(2 ** k, device=DEV)[:, None] >> torch.arange(k, device=DEV)[None]) & 1).double()
        i, j = torch.triu_indices(k, k, 1, device=DEV)
        _TABLES[k] = (states, states[:, i] * states[:, j], i, j)
    return _TABLES[k]


def metrics(s, y):
    s = np.asarray(s, dtype=np.float64)
    y = np.asarray(y, dtype=bool)
    pos, neg = s[y], s[~y]
    out = {}
    for k in (20, 50, 100):
        out[f'hits{k}'] = float((pos > np.partition(neg, -k)[-k]).mean()) if len(neg) >= k else float('nan')
    out['ap'] = float(average_precision_score(y, s))
    out['auc'] = float(roc_auc_score(y, s))
    out['pauc1'] = float(roc_auc_score(y, s, max_fpr=.01))
    return out


def desc(a):
    a = np.asarray(a, dtype=np.float64)
    a = a[np.isfinite(a)]
    if a.size == 0:
        return dict(mean=None, rms=None, p95_abs=None, max_abs=None)
    return dict(mean=float(a.mean()), rms=float(np.sqrt(np.mean(a * a))),
                p95_abs=float(np.quantile(np.abs(a), .95)), max_abs=float(np.max(np.abs(a))))


def single_stats(field, J, card, role, valid, method):
    """field [B,K], J [B,K,K], card [B,2], role/valid [B,K]."""
    k = field.shape[1]
    states, pairbits, i, j = table(k)
    v = valid.double()
    left = v * (role == 0).double()
    right = v * (role == 1).double()
    nL = left @ states.T
    nR = right @ states.T
    cover_bits = ((nL > 0) & (nR > 0)).double()
    norm1 = (v.sum(-1).clamp_min(1) ** 3)[:, None]
    norm2 = (v.sum(-1).clamp_min(1) ** 3)[:, None, None]
    triples = (nL * (nL - 1) * nR + nR * (nR - 1) * nL) / norm1
    if method == 'exact':
        energy = field.double() @ states.T + J.double()[:, i, j] @ pairbits.T \
                 + card[:, 0, None] * cover_bits + card[:, 1, None] * triples
        energy = energy - 1e4 * ((1 - v) @ states.T)
        F = torch.logsumexp(energy, -1)
        prob = (energy - F[:, None]).exp()
        m = prob @ states
        pp = prob @ pairbits
        cov = (prob * cover_bits).sum(-1)
        tri = (prob * triples).sum(-1)
        ent = F - (prob * energy).sum(-1)
    else:
        f, Jd, c = field.double(), J.double(), card.double()
        m = f.sigmoid() * v
        for _ in range(5):
            L = (m * left).sum(-1, keepdim=True)
            R = (m * right).sum(-1, keepdim=True)
            L2 = L.square() - (m.square() * left).sum(-1, keepdim=True)
            R2 = R.square() - (m.square() * right).sum(-1, keepdim=True)
            pL = torch.prod(torch.where(left.bool(), 1 - m, torch.ones_like(m)), dim=-1, keepdim=True)
            pR = torch.prod(torch.where(right.bool(), 1 - m, torch.ones_like(m)), dim=-1, keepdim=True)
            dcov = left * (pL / (1 - m).clamp_min(1e-6)) * (1 - pR) + \
                   right * (pR / (1 - m).clamp_min(1e-6)) * (1 - pL)
            dtri = (left * (2 * (L - m) * R + R2) + right * (2 * (R - m) * L + L2)) / norm1
            update = (f + torch.einsum('bij,bj->bi', Jd, m) + c[:, 0, None] * dcov + c[:, 1, None] * dtri).sigmoid() * v
            m = (.5 * m + .5 * update).clamp(1e-6, 1 - 1e-6) * v
        L = (m * left).sum(-1)
        R = (m * right).sum(-1)
        L2 = L.square() - (m.square() * left).sum(-1)
        R2 = R.square() - (m.square() * right).sum(-1)
        cov = (1 - torch.prod(torch.where(left.bool(), 1 - m, torch.ones_like(m)), -1)) * \
              (1 - torch.prod(torch.where(right.bool(), 1 - m, torch.ones_like(m)), -1))
        tri = (L2 * R + R2 * L) / norm1.squeeze(-1)
        ent = (-(m.clamp_min(1e-9).log() * m + (1 - m).clamp_min(1e-9).log() * (1 - m)) * v).sum(-1)
        F = (f * m).sum(-1) + (Jd[:, i, j] * m[:, i] * m[:, j]).sum(-1) + c[:, 0] * cov + c[:, 1] * tri + ent
        pp = m[:, i] * m[:, j]
    return dict(F=F, m=m, pp=pp, cover=cov, triad=tri, entropy=ent)


def path_channels(f0, f1, J0, J1, c0, c1, role, valid, solver, steps=5, chunk=256):
    B, K = f0.shape
    ts = torch.linspace(0, 1, steps, device=DEV, dtype=torch.float64)
    w = torch.full((steps,), 1.0 / (steps - 1), device=DEV, dtype=torch.float64)
    w[0] = w[-1] = 0.5 / (steps - 1)
    i, j = table(K)[2], table(K)[3]
    out = {k: [] for k in ('unary', 'pair', 'cover', 'triad', 'Fdiff', 'cover_mean', 'triad_mean',
                           'post_disp', 'post_contrast', 'entropy_pos', 'entropy_neg')}
    for lo in range(0, B, chunk):
        sl = slice(lo, min(lo + chunk, B))
        df = f1[sl] - f0[sl]
        dJ = J1[sl] - J0[sl]
        dc = c1[sl] - c0[sl]
        sts = []
        for t in ts:
            sts.append(single_stats(f0[sl] + t * df, J0[sl] + t * dJ, c0[sl] + t * dc,
                                    role[sl], valid[sl], solver))
        u = sum(w[t] * (sts[t]['m'] * df).sum(-1) for t in range(steps))
        p = sum(w[t] * (sts[t]['pp'] * dJ[:, i, j]).sum(-1) for t in range(steps))
        cv = sum(w[t] * sts[t]['cover'] * dc[:, 0] for t in range(steps))
        tr = sum(w[t] * sts[t]['triad'] * dc[:, 1] for t in range(steps))
        vm = valid[sl].double()
        cnt = vm.sum(-1).clamp_min(1)
        mm = torch.stack([s['m'] for s in sts])  # T,B,K
        mean = (mm * vm[None]).sum(-1) / cnt[None]
        var = (((mm - mean[..., None]) ** 2) * vm[None]).sum(-1) / cnt[None]
        disp = var.clamp_min(0).sqrt().mean(0)
        contrast = ((sts[-1]['m'] - sts[0]['m']) * vm).square().sum(-1) / cnt
        out['unary'].append(u)
        out['pair'].append(p)
        out['cover'].append(cv)
        out['triad'].append(tr)
        out['Fdiff'].append(sts[-1]['F'] - sts[0]['F'])
        out['cover_mean'].append(torch.stack([s['cover'] for s in sts]).mean(0))
        out['triad_mean'].append(torch.stack([s['triad'] for s in sts]).mean(0))
        out['post_disp'].append(disp)
        out['post_contrast'].append(contrast.sqrt())
        out['entropy_pos'].append(sts[-1]['entropy'])
        out['entropy_neg'].append(sts[0]['entropy'])
    return {k: torch.cat(v) for k, v in out.items()}


def cross_gap(f0, f1, J0, J1, c0, c1, role, valid, chunk=256):
    B = f0.shape[0]
    gpos, gneg = [], []
    for lo in range(0, B, chunk):
        sl = slice(lo, min(lo + chunk, B))
        e1 = single_stats(f1[sl], J1[sl], c1[sl], role[sl], valid[sl], 'exact')
        m1 = single_stats(f1[sl], J1[sl], c1[sl], role[sl], valid[sl], 'meanfield')
        e0 = single_stats(f0[sl], J0[sl], c0[sl], role[sl], valid[sl], 'exact')
        m0 = single_stats(f0[sl], J0[sl], c0[sl], role[sl], valid[sl], 'meanfield')
        gpos.append(e1['F'] - m1['F'])
        gneg.append(e0['F'] - m0['F'])
    return torch.cat(gneg), torch.cat(gpos)


def din_stats(prior, f0, f1, J0, J1, c0, c1, role, valid, solver, chunk=256):
    B, K = f0.shape
    u0, u1 = f0 - prior, f1 - prior
    du = u1 - u0
    dJ = J1 - J0
    dc = c1 - c0
    zJ = torch.zeros_like(J0)
    zc = torch.zeros_like(c0)
    out = []
    for lo in range(0, B, chunk):
        sl = slice(lo, min(lo + chunk, B))
        e0 = single_stats(prior[sl], zJ[sl], zc[sl], role[sl], valid[sl], solver)
        ed = single_stats(prior[sl] + du[sl], dJ[sl], dc[sl], role[sl], valid[sl], solver)
        out.append(ed['F'] - e0['F'])
    return torch.cat(out)


def load_case(ds, seed):
    d = torch.load(R / f'responses/{ds}_s{seed}/validation.pt', map_location='cpu', weights_only=False)
    node, role, p, valid, cn, bridge = [x.cpu() for x in d['candidate']]
    p64 = p.double()
    same = (role[:, :, None] == role[:, None, :]) & valid[:, None, :]
    meanp = (same * p64[:, None, :]).sum(-1) / same.sum(-1).clamp_min(1)
    prior = (p64.clamp_min(1e-6).log() - meanp.clamp_min(1e-6).log()).clamp(-4, 4) * valid.double()
    kv = valid.sum(1)
    nL = (valid & (role == 0)).sum(1)
    nR = (valid & (role == 1)).sum(1)
    return dict(d=d, node=node, role=role, p=p, valid=valid.bool(), cn=cn, bridge=bridge,
                prior=prior, kv=kv, nL=nL, nR=nR, query=d['query'], degree=d['degree'],
                variance=d['variance'], response=d['response'])


def load_run(ds, seed, variant):
    run = R / f'runs/{ds}_{variant}_s{seed}_e20'
    z = np.load(run / 'representations_best.npz')
    frame = pq.read_table(run / 'per_edge_best.parquet').to_pydict()
    return run, z, frame


def compute_case(ds, seed, variant, steps=5):
    c = load_case(ds, seed)
    run, z, frame = load_run(ds, seed, variant)
    role, valid, prior = c['role'].to(DEV), c['valid'].to(DEV), c['prior'].to(DEV)
    f = torch.from_numpy(z['latent_field']).to(DEV).double()
    J = torch.from_numpy(z['latent_pair_factor']).to(DEV).double()
    card = torch.from_numpy(z['latent_card_factor']).to(DEV).double()
    ps = torch.from_numpy(z['partition_score']).to(DEV).double()
    free = torch.from_numpy(z['free_energy']).to(DEV).double()
    solver = 'meanfield' if variant == 'meanfield' else 'exact'
    B, K = f.shape[0], f.shape[2]
    f0, f1 = f[:, 0], f[:, 1]
    J0, J1 = J[:, 0], J[:, 1]
    c0, c1 = card[:, 0], card[:, 1]
    den = (1 + valid.sum(1).double()).sqrt()
    path = path_channels(f0, f1, J0, J1, c0, c1, role, valid, solver, steps=steps)
    Dout = path['Fdiff']
    Din = din_stats(prior, f0, f1, J0, J1, c0, c1, role, valid, solver)
    A1 = (Dout - Din) / den
    gneg, gpos = cross_gap(f0, f1, J0, J1, c0, c1, role, valid)
    gap_diff = gpos - gneg
    gap_common = torch.minimum(gpos, gneg)
    cancel = 1 - gap_diff.abs() / (gpos.abs() + gneg.abs() + 1e-12)
    # score replacements
    base = torch.from_numpy(np.asarray(frame['base_logit'])).to(DEV).double()
    ref = torch.from_numpy(np.asarray(frame['reference_b2'])).to(DEV).double()
    raw = torch.from_numpy(np.asarray(frame['raw_student_logit'])).to(DEV).double()
    final = torch.from_numpy(np.asarray(frame['logit'])).to(DEV).double()
    route = torch.from_numpy(np.asarray(frame['route'])).to(DEV).double()
    part = torch.from_numpy(np.asarray(z['partition_score'])).to(DEV).double()
    sb = raw - base - part
    raw_din = base + sb + Din / den
    final_din = ref + route * (raw_din - ref)
    final_a1_add = ref + route * (raw + A1 - ref)
    final_a1_sub = ref + route * (raw - A1 - ref)
    final_route1 = raw
    final_route0 = ref
    final_ref0 = base + route * (raw - base)
    # ranks among negatives
    y = np.asarray(frame['label'], dtype=bool)
    neg = ~y
    def neg_rank(s):
        s = np.asarray(s, dtype=np.float64)
        order = np.argsort(-s[neg])
        r = np.empty(len(s), dtype=np.int64)
        r[:] = 0
        r[np.where(neg)[0][order]] = np.arange(1, neg.sum() + 1)
        return r
    base_rank, final_rank = neg_rank(base.cpu().numpy()), neg_rank(final.cpu().numpy())
    # metrics
    base_np, final_np = base.cpu().numpy(), final.cpu().numpy()
    ref_np, raw_np, route_np = ref.cpu().numpy(), raw.cpu().numpy(), route.cpu().numpy()
    Dout_np, Din_np, A1_np = Dout.cpu().numpy(), Din.cpu().numpy(), A1.cpu().numpy()
    ch_np = {k: path[k].cpu().numpy() for k in ('unary', 'pair', 'cover', 'triad')}
    score_map = dict(base=base_np, final=final_np, raw=raw_np, ref=ref_np,
                     din=final_din.cpu().numpy(), a1_add=final_a1_add.cpu().numpy(),
                     a1_sub=final_a1_sub.cpu().numpy(), route1=final_route1.cpu().numpy(),
                     route0=final_route0.cpu().numpy(), ref0=final_ref0.cpu().numpy())
    mets = {k: metrics(v, y) for k, v in score_map.items()}
    # channel shares
    ach = {k: np.abs(v) for k, v in ch_np.items()}
    tot = sum(ach.values()) + 1e-12
    shares = {k: float(np.mean(ach[k] / tot)) for k in ach}
    # per-query arrays
    kv = c['kv'].numpy(); nL = c['nL'].numpy(); nR = c['nR'].numpy()
    cn = c['cn'].numpy()
    deg_min = np.minimum(np.asarray(frame['degree_u']), np.asarray(frame['degree_v']))
    out = dict(u=frame['u'], v=frame['v'], label=y, cn=cn,
               degree_u=frame['degree_u'], degree_v=frame['degree_v'],
               degree_min=deg_min, Kvalid=kv, nL=nL, nR=nR, single_side=((nL == 0) | (nR == 0)).astype(np.int8),
               base=base_np, ref=ref_np, raw=raw_np, final=final_np, route=route_np,
               partition=Dout_np / np.sqrt(1 + kv), Dout=Dout_np, Din=Din_np, A1=A1_np,
               unary=ch_np['unary'], pair=ch_np['pair'], cover=ch_np['cover'], triad=ch_np['triad'],
               gpos=gpos.cpu().numpy(), gneg=gneg.cpu().numpy(), gap_diff=gap_diff.cpu().numpy(),
               gap_common=gap_common.cpu().numpy(), cancellation=cancel.cpu().numpy(),
               post_disp=path['post_disp'].cpu().numpy(), post_contrast=path['post_contrast'].cpu().numpy(),
               entropy_pos=path['entropy_pos'].cpu().numpy(), entropy_neg=path['entropy_neg'].cpu().numpy(),
               score_din=score_map['din'], score_a1_add=score_map['a1_add'], score_a1_sub=score_map['a1_sub'],
               score_route1=score_map['route1'], score_route0=score_map['route0'], score_ref0=score_map['ref0'],
               base_neg_rank=base_rank, final_neg_rank=final_rank,
               delta_neg_rank=final_rank - base_rank)
    pq.write_table(pa.table(out), OUT / f'per_query_{ds}_s{seed}_{variant}.parquet')
    # aggregate
    yb = y
    def corr(a, b):
        a = np.asarray(a, dtype=np.float64); b = np.asarray(b, dtype=np.float64)
        m = np.isfinite(a) & np.isfinite(b)
        if m.sum() < 3 or np.std(a[m]) < 1e-12 or np.std(b[m]) < 1e-12:
            return None
        return float(np.corrcoef(a[m], b[m])[0, 1])
    # top false positives
    neg_idx = np.where(~yb)[0]
    top = neg_idx[np.argsort(-final_np[neg_idx])[:50]]
    tfp = []
    for idx in top:
        tfp.append(dict(u=int(frame['u'][idx]), v=int(frame['v'][idx]), final=float(final_np[idx]),
                        base=float(base_np[idx]), raw=float(raw_np[idx]), ref=float(ref_np[idx]),
                        route=float(route_np[idx]), cn=int(cn[idx]), degree_min=float(deg_min[idx]),
                        Kvalid=int(kv[idx]), base_rank=int(base_rank[idx]), final_rank=int(final_rank[idx]),
                        Dout=float(Dout_np[idx]), Din=float(Din_np[idx]), A1=float(A1_np[idx]),
                        gpos=float(gpos[idx].item()), gneg=float(gneg[idx].item())))
    summary = dict(dataset=ds, seed=seed, variant=variant, solver=solver, n=int(B), K=int(K),
                   metrics=mets, channel_shares=shares,
                   channel_desc={k: desc(v) for k, v in ch_np.items()},
                   Dout=desc(Dout_np), Din=desc(Din_np), A1=desc(A1_np),
                   gpos=desc(gpos.cpu().numpy()), gneg=desc(gneg.cpu().numpy()),
                   gap_diff=desc(gap_diff.cpu().numpy()), gap_common=desc(gap_common.cpu().numpy()),
                   cancellation=desc(cancel.cpu().numpy()),
                   post_disp=desc(path['post_disp'].cpu().numpy()), post_contrast=desc(path['post_contrast'].cpu().numpy()),
                   route=desc(route_np), partition=desc(ps.cpu().numpy()),
                   channel_closure=desc((path['unary'] + path['pair'] + path['cover'] + path['triad'] - Dout).cpu().numpy()),
                   corr=dict(Dout_cn=corr(Dout_np, np.log1p(cn)), Din_cn=corr(Din_np, np.log1p(cn)),
                             Dout_degree=corr(Dout_np, np.log1p(deg_min)), Din_degree=corr(Din_np, np.log1p(deg_min)),
                             Dout_kv=corr(Dout_np, kv), Din_kv=corr(Din_np, kv),
                             Dout_base=corr(Dout_np, base_np), Din_base=corr(Din_np, base_np),
                             Dout_ref=corr(Dout_np, ref_np), Din_ref=corr(Din_np, ref_np),
                             gapdiff_abs_vs_base=corr(np.abs(gap_diff.cpu().numpy()), base_np)),
                   top_false_positives=tfp,
                   hit_change={}, note='same checkpoint, inference-only replacement; no training; test closed')
    for Kk in (20, 50, 100):
        t0 = np.partition(base_np[~yb], -Kk)[-Kk]
        t1 = np.partition(final_np[~yb], -Kk)[-Kk]
        a = base_np > t0; b = final_np > t1
        summary['hit_change'][Kk] = dict(gained=int((b & ~a & yb).sum()), lost=int((a & ~b & yb).sum()),
                                         threshold_change=float(t1 - t0))
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--datasets', nargs='+', default=['Cora', 'Citeseer', 'Pubmed'])
    p.add_argument('--seeds', nargs='+', type=int, default=[0, 1, 2])
    p.add_argument('--variants', nargs='+', default=['exact', 'meanfield'])
    p.add_argument('--steps', type=int, default=5)
    a = p.parse_args()
    report = {}
    t0 = time.time()
    for ds in a.datasets:
        for seed in a.seeds:
            for v in a.variants:
                run = R / f'runs/{ds}_{v}_s{seed}_e20'
                if not (run / 'representations_best.npz').exists():
                    print('SKIP missing', ds, seed, v, flush=True)
                    continue
                try:
                    s = compute_case(ds, seed, v, a.steps)
                    report[f'{ds}_s{seed}_{v}'] = s
                    print('OK', ds, seed, v, s['metrics']['final'], flush=True)
                except Exception as e:
                    print('FAIL', ds, seed, v, repr(e), flush=True)
                    raise
    (OUT / 'STAGE0_PARTITION_SUMMARY.json').write_text(json.dumps(dict(cases=report, seconds=time.time() - t0, test=False), indent=2))
    print('DONE', time.time() - t0, flush=True)


if __name__ == '__main__':
    main()
