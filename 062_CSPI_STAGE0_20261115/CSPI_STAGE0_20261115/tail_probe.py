"""D-HCP0: candidate-tail mass and correlation with partition residual. Read-only; no training."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
import pyarrow as pa
import pyarrow.parquet as pq

UG = Path('/home/collaborator/jsc_ncn_v3_20261110/ugsi_v1')
sys.path.insert(0, str(UG))
from run_ugsi import read
sys.path.insert(0, str(Path('/home/zhoulihui/crsi_partition_20261114')))
from runtime import host
from jsc_model import propose, proposal_embeddings
from jsc_data import adjacency

BASE = Path('/home/zhoulihui/crsi_partition_20261114')
R = BASE / 'research'
OUT = Path('/home/zhoulihui/cspi_stage0_20261115')
OUT.mkdir(parents=True, exist_ok=True)
DEV = torch.device('cuda')
torch.set_num_threads(2)


def spearman(a, b):
    a = np.asarray(a, dtype=np.float64); b = np.asarray(b, dtype=np.float64)
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 3:
        return None
    ra = np.argsort(np.argsort(a[m])).astype(np.float64)
    rb = np.argsort(np.argsort(b[m])).astype(np.float64)
    if ra.std() < 1e-12 or rb.std() < 1e-12:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--datasets', nargs='+', default=['Cora', 'Citeseer', 'Pubmed'])
    p.add_argument('--seeds', nargs='+', type=int, default=[0])
    p.add_argument('--kmax', type=int, default=64)
    p.add_argument('--chunk', type=int, default=256)
    a = p.parse_args()
    report = {}
    t0 = time.time()
    for ds in a.datasets:
        for seed in a.seeds:
            src = R / f'responses/{ds}_s{seed}'
            m = read(src / 'manifest.json')
            obj = torch.load(m['source_cache'], map_location='cpu', weights_only=False)
            x = obj['x'].to(DEV); train = obj['train'].to(DEV)
            graph = adjacency(train, len(x))
            enc, base = host(m['cfg'], x, m['checkpoint'])
            with torch.no_grad():
                h = enc(x, graph)
                prepared = proposal_embeddings(base, h)
                query = torch.cat((obj['valid']['edge'], obj['valid']['edge_neg'])).to(DEV)
                u_all, v_all, kvals, tails, tailcounts, nL_all, nR_all, gap_all = [], [], [], [], [], [], [], []
                for pairs in query.T.split(a.chunk, dim=1):
                    pairs = pairs.sort(dim=0).values
                    with torch.no_grad():
                        c = propose(base, h, graph, pairs, a.kmax, prepared)
                    pw = c.p.double() * c.valid.double()
                    total = pw.sum(1)
                    core = pw[:, :12].sum(1)
                    tail = total - core
                    kv = c.valid.sum(1)
                    kvals.append(kv.cpu()); tails.append((tail / total.clamp_min(1e-12)).cpu())
                    tailcounts.append((c.valid[:, 12:].sum(1)).cpu())
                    nL_all.append(((c.role == 0) & c.valid).sum(1).cpu())
                    nR_all.append(((c.role == 1) & c.valid).sum(1).cpu())
                    pg = torch.full((pairs.shape[1],), float('nan'), device=DEV)
                    ok = c.valid[:, 12]
                    pg[ok] = c.p[ok, 11] - c.p[ok, 12]
                    gap_all.append(pg.cpu())
                    u_all.append(pairs[0].cpu()); v_all.append(pairs[1].cpu())
            u = torch.cat(u_all).numpy(); v = torch.cat(v_all).numpy()
            kv = torch.cat(kvals).numpy(); tail = torch.cat(tails).numpy()
            tc = torch.cat(tailcounts).numpy(); nL = torch.cat(nL_all).numpy(); nR = torch.cat(nR_all).numpy()
            gap = torch.cat(gap_all).numpy()
            # align per-query exact diagnostics
            q = OUT / f'per_query_{ds}_s{seed}_exact.parquet'
            if q.exists():
                f = pq.read_table(q).to_pydict()
                assert np.array_equal(np.asarray(f['u']), u) and np.array_equal(np.asarray(f['v']), v)
                resid = np.asarray(f['final']) - np.asarray(f['base'])
                part = np.asarray(f['partition']); cn = np.asarray(f['cn'])
                tail_resid = spearman(tail, resid); tail_part = spearman(tail, part)
                # tail quartile effect
                bins = np.quantile(tail, [.25, .5, .75])
                qrows = []
                for name, mask in (('tail_q1', tail <= bins[0]), ('tail_q2', (tail > bins[0]) & (tail <= bins[1])),
                                   ('tail_q3', (tail > bins[1]) & (tail <= bins[2])), ('tail_q4', tail > bins[2])):
                    qrows.append(dict(group=name, n=int(mask.sum()), mean_tail=float(np.mean(tail[mask])),
                                      mean_resid=float(np.mean(resid[mask])), mean_part=float(np.mean(part[mask])),
                                      cn0_fraction=float(np.mean(cn[mask] == 0))))
                pq.write_table(pa.table(dict(u=u, v=v, kv=kv, tail_mass=tail, tail_count=tc, nL=nL, nR=nR,
                                             gap12_13=gap, residual=resid, partition=part, cn=cn)),
                               OUT / f'tail_{ds}_s{seed}.parquet')
                report[f'{ds}_s{seed}'] = dict(kmax=a.kmax, n=len(u), tail_mass_mean=float(np.mean(tail)),
                                               tail_mass_median=float(np.median(tail)),
                                               tail_mass_p90=float(np.quantile(tail, .9)),
                                               tail_count_mean=float(np.mean(tc)),
                                               gap_mean=float(np.nanmean(gap)), gap_nonpositive_fraction=float(np.nanmean(gap <= 0)),
                                               kv_mean=float(np.mean(kv)), kv0_fraction=float(np.mean(kv == 0)),
                                               spearman_tail_resid=tail_resid, spearman_tail_partition=tail_part,
                                               quartiles=qrows)
            else:
                report[f'{ds}_s{seed}'] = dict(kmax=a.kmax, n=len(u), tail_mass_mean=float(np.mean(tail)),
                                               tail_mass_median=float(np.median(tail)), tail_count_mean=float(np.mean(tc)))
            print('OK', ds, seed, report[f'{ds}_s{seed}'], flush=True)
    (OUT / 'TAIL_PROBE.json').write_text(json.dumps(dict(cases=report, seconds=time.time() - t0, test=False), indent=2))
    print('DONE', time.time() - t0, flush=True)


if __name__ == '__main__':
    main()

