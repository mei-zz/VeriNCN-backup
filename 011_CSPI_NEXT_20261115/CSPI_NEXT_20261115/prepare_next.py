"""Recompute host embeddings / response / base score for fixed K=12 candidates. Validation only."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
import pyarrow as pa, pyarrow.parquet as pq

BASE = Path('/home/zhoulihui/crsi_partition_20261114')
sys.path[:0] = [str(BASE), '/home/zhoulihui/crsi_sb_20261113', '/home/zhoulihui/crsi_ncn_20261112',
                '/home/collaborator/jsc_ncn_v3_20261110/ugsi_v1']
from runtime import host
from jsc_data import adjacency, digest, target_removed, hide_edges, assert_absent
from crsi import auxiliary_logits, standardize

DEV = torch.device('cuda')
torch.set_num_threads(2)


def read(p): return json.loads(Path(p).read_text())
def write(p, d): Path(p).write_text(json.dumps(d, indent=2) + '\n')


def resolve_ckpt(run):
    s = run / 'summary.json'
    if s.exists():
        j = read(s)
        if j.get('best_checkpoint'): return run / j['best_checkpoint']
    if (run / 'best.ckpt').exists(): return run / 'best.ckpt'
    cands = sorted(run.glob('best_epoch_*.ckpt'))
    if cands: return cands[-1]
    raise FileNotFoundError(run)


@torch.no_grad()
def build_case(obj, enc, base, x, train, query, cache, out, seed, ids=None, n_pos=None):
    n = len(x)
    graph_edges = target_removed(train, ids, n) if ids is not None else train
    g = adjacency(graph_edges, n)
    h = enc(x, g)
    node, role, p, valid, cn, bridge = [z.to(DEV) for z in cache]
    clean, clean_anchor = auxiliary_logits(base, h, g, query, node, role)
    ell, vis = [], []
    for v in range(4):
        mask_seed = seed + v
        edges, hidden = hide_edges(graph_edges, n, mask_seed, .10, 'independent')
        assert_absent(edges, query, n)
        gv = adjacency(edges, n)
        hv = enc(x, gv)
        values, anchor = auxiliary_logits(base, hv, gv, query, node, role)
        ell.append(values); vis.append(anchor)
    ell = torch.stack(ell, -1); vis = torch.stack(vis, -1)
    response, variance, active = standardize(ell, vis, valid)
    old = torch.cat([base(h, g, e.T).flatten() for e in query.split(8192)])
    degree = g.storage.rowcount()[node]
    objcase = dict(input_hash=digest(graph_edges), query_hash=digest(query), query=query.cpu(),
                   h=h.cpu(), candidate=cache, clean_logits=clean.cpu(), logits=ell.cpu(),
                   anchor_visibility=vis.cpu(), response=response.cpu(), variance=variance.cpu(),
                   active=active.cpu(), degree=degree.cpu(), base_logit=old.cpu(),
                   n_pos=int(n_pos if n_pos is not None else len(query)))
    torch.save(objcase, out)
    return objcase


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dataset', required=True, choices=('Cora', 'Citeseer', 'Pubmed'))
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--host-run', type=Path, required=True)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    m = read(a.source / 'manifest.json')
    obj = torch.load(m['source_cache'], map_location='cpu', weights_only=False)
    x = obj['x'].to(DEV); train = obj['train'].to(DEV)
    ck = resolve_ckpt(a.host_run)
    enc, base = host(m['cfg'], x, ck)
    enc.eval(); base.eval()
    # validation
    vd = torch.load(a.source / 'validation.pt', map_location='cpu', weights_only=False)
    vq = vd['query'].to(DEV)
    vcache = tuple(z.cpu() for z in vd['candidate'])
    build_case(obj, enc, base, x, train, vq, vcache, a.out / 'validation.pt',
               871000 + a.seed * 100, ids=None, n_pos=len(obj['valid']['edge']))
    paths = []
    for row in m['batches']:
        original = obj['schedule'][row['epoch'] - 1]['batches'][row['batch']]
        ids = original['ids'].to(DEV)
        bd = torch.load(a.source / row['file'], map_location='cpu', weights_only=False)
        bq = bd['query'].to(DEV)
        build_case(obj, enc, base, x, train, bq, tuple(z.cpu() for z in bd['candidate']),
                   a.out / row['file'], 880000 + a.seed * 10000 + row['epoch'] * 100 + row['batch'] * 4,
                   ids=ids, n_pos=len(ids))
        paths.append({k: row[k] for k in ('epoch', 'batch', 'file', 'target_hash', 'negative_hash', 'graph_hash')})
        print('CASE', row['file'], flush=True)
    write(a.out / 'manifest.json', dict(dataset=a.dataset, seed=a.seed, source=str(a.source),
                                        host_run=str(a.host_run), checkpoint=str(ck),
                                        checkpoint_sha=__import__('hashlib').sha256(ck.read_bytes()).hexdigest(),
                                        cfg=m['cfg'], split_hash=m['split_hash'], batches=paths,
                                        validation='validation.pt', n_pos=len(obj['valid']['edge']),
                                        protocol='fixed K=12 candidates from frozen source; host re-encoded; four-view response recomputed; validation only', test=False))
    print('PREPARED', a.out, flush=True)


if __name__ == '__main__':
    main()
