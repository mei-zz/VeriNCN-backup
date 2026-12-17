"""Build one-pass official-test candidate/response cache for CSPI controls. No training."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
import pyarrow as pa, pyarrow.parquet as pq

BASE = Path('/home/zhoulihui/crsi_partition_20261114')
sys.path[:0] = [str(BASE), '/home/zhoulihui/crsi_sb_20261113', '/home/zhoulihui/crsi_ncn_20261112',
                '/home/collaborator/jsc_ncn_v3_20261110/ugsi_v1']
import run_ugsi as ug
from runtime import host
from jsc_data import adjacency, digest, assert_absent, hide_edges
from crsi import auxiliary_logits, standardize

OUT = Path('/home/zhoulihui/cspi_test_20261115')
OUT.mkdir(parents=True, exist_ok=True)
DEV = torch.device('cuda')


def read(p): return json.loads(Path(p).read_text())
def write(p, d): Path(p).write_text(json.dumps(d, indent=2) + '\n')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dataset', required=True, choices=('Cora', 'Citeseer', 'Pubmed'))
    p.add_argument('--seed', type=int, required=True)
    a = p.parse_args()
    source = Path('/home/zhoulihui/crsi_partition_20261114/research/responses') / f'{a.dataset}_s{a.seed}'
    m = read(source / 'manifest.json')
    obj = torch.load(m['source_cache'], map_location='cpu', weights_only=False)
    x = obj['x'].to(DEV); train = obj['train'].to(DEV)
    ug.seed_all(a.seed)
    with torch.serialization.safe_globals([ug.Data, ug.DataEdgeAttr, ug.DataTensorAttr, ug.GlobalStorage]):
        data, split = ug.loaddataset(a.dataset, False)
    test = {k: v.to(DEV) for k, v in split['test'].items()}
    query = torch.cat((test['edge'], test['edge_neg']))
    n_pos = len(test['edge'])
    enc, base = host(m['cfg'], x, m['checkpoint'])
    enc.eval(); base.eval()
    graph_edges = train
    g = adjacency(graph_edges, len(x))
    with torch.no_grad():
        h = enc(x, g)
        cache = ug.cache_candidates(base, h, g, query, 12)
        node, role, prob, valid, cn, bridge = [z.to(DEV) for z in cache]
        ell = []; vis = []
        for v in range(4):
            edges, hidden = hide_edges(graph_edges, len(x), 880000 + a.seed * 10000 + v, .10, 'independent')
            assert_absent(edges, query, len(x))
            gv = adjacency(edges, len(x)); hv = enc(x, gv)
            values, anchor = auxiliary_logits(base, hv, gv, query, node, role)
            ell.append(values); vis.append(anchor)
        ell = torch.stack(ell, -1); vis = torch.stack(vis, -1)
        response, variance, active = standardize(ell, vis, valid)
        old = torch.cat([base(h, g, e.T).flatten() for e in query.split(8192)])
        degree = g.storage.rowcount()[node]
    torch.save(dict(input_hash=digest(graph_edges), query_hash=digest(query), query=query.cpu(), h=h.cpu(),
                    candidate=tuple(z.cpu() for z in cache), clean_logits=None, logits=ell.cpu(),
                    anchor_visibility=vis.cpu(), response=response.cpu(), variance=variance.cpu(),
                    active=active.cpu(), degree=degree.cpu(), base_logit=old.cpu(), n_pos=n_pos,
                    labels=np.arange(len(query)) < n_pos), OUT / f'test_cache_{a.dataset}_s{a.seed}.pt')
    write(OUT / f'test_cache_{a.dataset}_s{a.seed}.json', dict(dataset=a.dataset, seed=a.seed,
          source=str(source), checkpoint=m['checkpoint'], split='official test', n_pos=n_pos,
          n_neg=len(test['edge_neg']), test=False))
    print('CACHE', a.dataset, a.seed, len(query), flush=True)


if __name__ == '__main__':
    main()
