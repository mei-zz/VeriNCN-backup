"""Preflight: load a frozen B3 checkpoint, reproduce validation scores, and
extract host/R/G/P/router components without touching test."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, '/home/ubuntu/DCDLP-main/BUDGET20_20261017')
import budget20_common as b


def run(ds, seed=0):
    v, model, pred, opt, data, tr, scope, a, stores, audit = b.make(ds, seed, 'B3')
    ckpt_path = b.OUT / ds / ('seed_' + str(seed)) / 'B3' / 'final.pt'
    ckpt = torch.load(ckpt_path, map_location='cuda', weights_only=True)
    model.load_state_dict(ckpt['model'])
    pred.load_state_dict(ckpt['predictor'])
    model.eval()
    pred.eval()
    pred.set_store(stores['valid'])
    metrics, positive, negative = v.evaluate(model, pred, data, a)
    ref = np.load(b.OUT / ds / ('seed_' + str(seed)) / 'B3' / 'validation_scores_epoch20.npz')
    dpos = float(np.max(np.abs(positive - ref['positive'])))
    dneg = float(np.max(np.abs(negative - ref['negative'])))
    pairs = np.asarray(a['valid_pos'][:64], dtype=np.int64)
    edge = torch.as_tensor(pairs, dtype=torch.long, device='cuda').T
    with torch.no_grad():
        h = model(data.x, data.adj_t)
        host = pred.base(h, data.adj_t, edge)
        branches = torch.stack([br(edge.T) for br in pred.branches], 1)
        alpha = pred.alpha(edge.T)
        recon = host + (alpha * branches).sum(1)
        final = pred(h, data.adj_t, edge).flatten()
        train_keys = stores['train'].keys[:8]
        train_pairs = torch.stack((train_keys // stores['train'].n, train_keys % stores['train'].n), 1)
        train_rows = stores['train'].lookup(train_pairs).cpu().numpy().tolist()
    return dict(dataset=ds, seed=seed, checkpoint=str(ckpt_path),
                checkpoint_sha=hashlib.sha256(ckpt_path.read_bytes()).hexdigest(),
                metrics={k: float(v) for k, v in metrics.items()},
                max_abs_diff_positive=dpos, max_abs_diff_negative=dneg,
                host_shape=list(host.shape), branch_shape=list(branches.shape),
                alpha_shape=list(alpha.shape), alpha_row_sums=alpha.sum(1)[:4].detach().cpu().numpy().tolist(),
                recon_vs_final=float((recon - final).abs().max()),
                router_param_count=sum(p.numel() for p in pred.router.parameters()),
                host_param_count=sum(p.numel() for p in pred.base.parameters()),
                branch_param_counts=[sum(p.numel() for p in br.parameters()) for br in pred.branches],
                train_store_keys=int(len(stores['train'].keys)), train_rows=train_rows,
                test_accessed=False)


if __name__ == '__main__':
    out = []
    for ds in ('cora', 'pubmed', 'citeseer'):
        try:
            out.append(run(ds))
        except Exception as exc:
            out.append(dict(dataset=ds, error=repr(exc)))
            import traceback
            traceback.print_exc()
    print(json.dumps(out, indent=2))
