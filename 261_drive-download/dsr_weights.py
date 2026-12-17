"""Diagnostic: validation router weights of the jointly trained B3 checkpoint."""
import json
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUDGET = ROOT / 'BUDGET20_20261017'
DATA = ROOT / 'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/data/FINAL'
sys.path.insert(0, str(BUDGET))
import budget20_common as b  # noqa: E402

CACHE = HERE / 'cache'
OUT = HERE / 'results'
DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = tuple(range(10))


def diag(w):
    w = np.asarray(w, dtype=np.float64)
    return dict(mean_weights=[float(x) for x in w.mean(0)],
                mean_max=float(w.max(1).mean()), std_max=float(w.max(1).std()),
                mean_std=float(w.std(1).mean()),
                mean_entropy=float((-(w * np.log(w + 1e-12)).sum(1)).mean()))


def run(ds, seed):
    dest = OUT / ds / ('seed_' + str(seed))
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / 'dsr_joint_weights.json'
    if out.exists():
        return json.loads(out.read_text(encoding='utf8'))
    with np.load(CACHE / (ds + '_gate_features.npz'), allow_pickle=False) as z:
        valid_pairs = z['valid_pairs'].copy()
        valid_pos = z['valid_pos'].copy()
    v, model, pred, opt, data, tr, scope, a, stores, audit = b.make(ds, seed, 'B3')
    ckpt = BUDGET / 'training' / ds / ('seed_' + str(seed)) / 'B3' / 'final.pt'
    state = torch.load(ckpt, map_location='cuda', weights_only=True)
    model.load_state_dict(state['model'])
    pred.load_state_dict(state['predictor'])
    model.eval(); pred.eval(); pred.set_store(stores['valid'])
    chunks = []
    with torch.no_grad():
        for start in range(0, len(valid_pairs), 4096):
            t = torch.as_tensor(valid_pairs[start:start + 4096], dtype=torch.long, device='cuda')
            chunks.append(pred.alpha(t).cpu().numpy())
    w = np.concatenate(chunks, 0)
    result = dict(state='COMPLETE', dataset=ds, seed=seed, n=int(len(w)),
                  q=int(len(valid_pos)), weights=diag(w), test_accessed=False)
    out.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


if __name__ == '__main__':
    for ds in DATASETS:
        for seed in SEEDS:
            print(ds, seed, json.dumps(run(ds, seed)['weights']), flush=True)
