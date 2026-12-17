"""Validation-only SEAL baseline using the vendored official SEAL components.

20 epochs, frozen canonical training graph and BUDGET20 candidate schedules.
No subgraph cache (server disk is too small); target edge removed per candidate.
No test access.
"""
import argparse
import hashlib
import itertools
import json
import os
import random
import resource
import sys
import time
import traceback
from pathlib import Path

os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('MKL_NUM_THREADS', '2')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')

import numpy as np
import scipy.sparse as sp
import torch
torch.set_num_threads(1)

ROOT = Path('/home/ubuntu/DCDLP-main')
HERE = Path(__file__).resolve().parent
BUDDY = ROOT / 'PAPER_BUDDY_BASELINE_20261018' / 'third_party' / 'BUDDY_official'
BUDGET = ROOT / 'BUDGET20_20261017'
sys.path.insert(0, str(BUDDY))
from src.datasets.seal import SEALDynamicDataset
import src.datasets.seal as seal_module
from src.models.seal import SEALGCN
from src.labelling_tricks import get_max_label
from torch_geometric.data import Data
from torch_geometric.loader import DataLoader

# Python 3.11 rejects random.sample(set); official SEAL code predates this.
_orig_sample = seal_module.random.sample
def _sample(population, k):
    if isinstance(population, set):
        population = sorted(population)
    return _orig_sample(population, k)
seal_module.random.sample = _sample

DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = tuple(range(10))
EPOCHS = 20
EVAL_EPOCHS = (5, 20)
NUM_HOPS = 2
MAX_DIST = 10
MAX_NODES_PER_HOP = 100
HIDDEN = 32
LAYERS = 3
DROPOUT = 0.5
BATCH = 32
VAL_BATCH = 8
LR = 1e-3
WEIGHT_DECAY = 0.0
MAX_Z = int(get_max_label('drnl', MAX_DIST, NUM_HOPS)) + 1
MAX_WORKERS = 24
CONFIG = dict(num_hops=NUM_HOPS, max_dist=MAX_DIST, max_nodes_per_hop=MAX_NODES_PER_HOP,
              hidden_channels=HIDDEN, num_layers=LAYERS, dropout=DROPOUT, batch_size=BATCH,
              lr=LR, weight_decay=WEIGHT_DECAY, max_z=MAX_Z, node_label='drnl',
              pooling='edge', use_feature=True, epochs=EPOCHS, optimizer='Adam')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ah(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp-' + str(os.getpid()))
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False), encoding='utf8')
    os.replace(tmp, path)


def arrays(ds):
    with np.load(ROOT / 'PAPER_THREE_INNOVATIONS_FINAL_20261017' / 'common_inputs' / (ds + '.npz'), allow_pickle=False) as z:
        assert set(z.files) == {'x', 'train', 'valid_pos', 'valid_neg'}
        return {k: z[k].copy() for k in z.files}


def schedule(ds, seed):
    return np.load(BUDGET / 'schedules' / ds / ('negatives_seed' + str(seed) + '.npy'), mmap_mode='r')


def build_data(ds):
    a = arrays(ds)
    n = len(a['x'])
    t = np.asarray(a['train'], dtype=np.int64)
    row = np.r_[t[:, 0], t[:, 1]]
    col = np.r_[t[:, 1], t[:, 0]]
    edge_index = torch.tensor(np.stack((row, col)), dtype=torch.long)
    data = Data(x=torch.tensor(np.asarray(a['x'], dtype=np.float32)), edge_index=edge_index)
    return data, n, t


def make_train_dataset(ds, seed, epoch, data):
    a = arrays(ds)
    t = np.asarray(a['train'], dtype=np.int64)
    pos = np.concatenate((t, t[:, ::-1]), axis=0)
    neg = np.asarray(schedule(ds, seed)[epoch - 1])
    root = HERE / 'runtime_cache' / ds / ('seed_' + str(seed)) / ('epoch_' + str(epoch))
    return SEALDynamicDataset(
        str(root), data, torch.tensor(pos, dtype=torch.long), torch.tensor(neg, dtype=torch.long),
        num_hops=NUM_HOPS, percent=1.0, split='train', use_coalesce=False, node_label='drnl',
        ratio_per_hop=1.0, max_nodes_per_hop=MAX_NODES_PER_HOP, max_dist=MAX_DIST,
        directed=False, sign=False, k=None,
    )


def make_eval_datasets(ds, data):
    a = arrays(ds)
    pos = np.asarray(a['valid_pos'], dtype=np.int64).reshape(-1, 2)
    neg = np.asarray(a['valid_neg'], dtype=np.int64).reshape(-1, 2)
    empty = np.empty((0, 2), dtype=np.int64)
    root = HERE / 'runtime_cache' / ds / 'validation'
    pos_ds = SEALDynamicDataset(
        str(root / 'pos'), data, torch.tensor(pos, dtype=torch.long), torch.tensor(empty, dtype=torch.long),
        num_hops=NUM_HOPS, percent=1.0, split='valid', use_coalesce=False, node_label='drnl',
        ratio_per_hop=1.0, max_nodes_per_hop=MAX_NODES_PER_HOP, max_dist=MAX_DIST,
        directed=False, sign=False, k=None,
    )
    neg_ds = SEALDynamicDataset(
        str(root / 'neg'), data, torch.tensor(empty, dtype=torch.long), torch.tensor(neg, dtype=torch.long),
        num_hops=NUM_HOPS, percent=1.0, split='valid', use_coalesce=False, node_label='drnl',
        ratio_per_hop=1.0, max_nodes_per_hop=MAX_NODES_PER_HOP, max_dist=MAX_DIST,
        directed=False, sign=False, k=None,
    )
    return pos_ds, neg_ds, len(pos), len(neg) // 20


def forward_logits(model, batch):
    return model(batch.z, batch.edge_index, batch.batch, batch.x, batch.edge_weight,
                 batch.node_id, batch.src_degree, batch.dst_degree).view(-1)


def run_epoch(model, ds, loader, optimizer):
    model.train()
    total = 0.0
    count = 0
    for batch in loader:
        batch = batch.to('cuda')
        y = batch.y.view(-1).float()
        optimizer.zero_grad(set_to_none=True)
        logits = forward_logits(model, batch)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, y)
        if not torch.isfinite(loss):
            raise RuntimeError('NONFINITE_LOSS')
        loss.backward()
        optimizer.step()
        total += float(loss.detach().cpu()) * len(y)
        count += len(y)
    return total / max(count, 1)


def metrics(ps, ns):
    from sklearn.metrics import roc_auc_score, average_precision_score
    ranks = 1.0 + 0.5 * ((ns >= ps[:, None]).sum(1) + (ns > ps[:, None]).sum(1))
    flat = np.r_[ps, ns.ravel()].astype(np.float64)
    labels = np.r_[np.ones(ps.size), np.zeros(ns.size)]
    return dict(
        mrr=float(np.mean(1.0 / ranks)),
        hits10=float(np.mean(ranks <= 10)),
        hits20=float(np.mean(ranks <= 20)),
        ce=float((np.logaddexp(0, flat) - labels * flat).mean()),
        auc=float(roc_auc_score(labels, flat)),
        ap=float(average_precision_score(labels, flat)),
    )


@torch.no_grad()
def evaluate(model, ds, data, dest, label):
    model.eval()
    pos_ds, neg_ds, q, qneg = make_eval_datasets(ds, data)
    assert qneg == q
    ps = []
    ns = []
    for dataset, out in ((pos_ds, ps), (neg_ds, ns)):
        loader = DataLoader(dataset, batch_size=VAL_BATCH, shuffle=False, num_workers=0)
        for batch in loader:
            batch = batch.to('cuda')
            out.append(forward_logits(model, batch).cpu().numpy())
    ps = np.concatenate(ps).reshape(-1)
    ns = np.concatenate(ns).reshape(q, 20)
    assert len(ps) == q
    met = metrics(ps, ns)
    np.savez_compressed(dest / ('validation_' + label + '.npz'), positive=ps, negative=ns)
    return met


def train(ds, seed, epochs=EPOCHS, smoke=False):
    verify()
    dest = (HERE / 'smoke' if smoke else HERE / 'training') / ds / ('seed_' + str(seed))
    if (dest / 'result.json').exists():
        return read(dest / 'result.json')
    dest.mkdir(parents=True, exist_ok=True)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    data, n, t = build_data(ds)
    model = SEALGCN(hidden_channels=HIDDEN, num_layers=LAYERS, max_z=MAX_Z,
                    num_features=len(arrays(ds)['x'][0]), use_feature=True,
                    dropout=DROPOUT, pooling='edge').cuda()
    opt = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    history = []
    curves = {}
    try:
        for epoch in range(1, epochs + 1):
            epstart = time.perf_counter()
            train_ds = make_train_dataset(ds, seed, epoch, data)
            loader = DataLoader(train_ds, batch_size=BATCH, shuffle=True, num_workers=0)
            loss = run_epoch(model, ds, loader, opt)
            row = dict(epoch=epoch, loss=loss, seconds=time.perf_counter() - epstart)
            if epoch in EVAL_EPOCHS and epochs >= max(EVAL_EPOCHS):
                met = evaluate(model, ds, data, dest, str(epoch))
                row['validation'] = met
                curves[str(epoch)] = met
                print('SEAL_VALIDATION', ds, seed, epoch, met, flush=True)
            history.append(row)
            write(dest / 'progress.json', dict(state='RUNNING', dataset=ds, seed=seed, epoch=epoch,
                                               epochs=epochs, loss=loss, seconds=time.perf_counter() - start,
                                               test_accessed=False))
            print('SEAL_TRAIN', ds, seed, epoch, loss, flush=True)
        checkpoint = dest / 'final.pt'
        torch.save(dict(epoch=epochs, model=model.state_dict(), dataset=ds, seed=seed, config=CONFIG),
                   checkpoint)
        result = dict(
            state='COMPLETE', dataset=ds, seed=seed, epochs=epochs, host='SEAL',
            validation=curves.get('20'), validation_epoch5=curves.get('5'),
            history=history, config=CONFIG,
            train_seconds=time.perf_counter() - start,
            peak_gpu_mib=torch.cuda.max_memory_allocated() / 2**20,
            peak_cpu_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
            parameters=sum(p.numel() for p in model.parameters()),
            checkpoint_sha256=sha(checkpoint),
            schedule_hash=ah(np.asarray(schedule(ds, seed))),
            schedule_first5_hash=ah(np.asarray(schedule(ds, seed)[:5])),
            input_hashes={k: ah(v) for k, v in arrays(ds).items()},
            source_freeze=sha(HERE / 'SOURCE_FREEZE.json'),
            target_masking='per-candidate target edge removed in the enclosing subgraph',
            validation_only=True, test_accessed=False, test_scored=False, new_split=False,
        )
        write(dest / 'result.json', result)
        write(dest / 'progress.json', dict(state='COMPLETE', epoch=epochs, test_accessed=False))
        return result
    except BaseException:
        write(dest / 'progress.json', dict(state='FAILED', epoch=locals().get('epoch'), traceback=traceback.format_exc(),
                                           test_accessed=False))
        raise


def verify():
    lock = read(HERE / 'SOURCE_FREEZE.json')
    for rel, digest in lock['files'].items():
        assert sha(ROOT / rel) == digest, 'SEAL_SOURCE_CHANGED ' + rel
    for ds in DATASETS:
        a = arrays(ds)
        assert set(a) == {'x', 'train', 'valid_pos', 'valid_neg'}
        for seed in SEEDS:
            s = schedule(ds, seed)
            assert s.shape == (20, 2 * len(a['train']), 2)
            assert not np.isin(np.minimum(s[:5, :, 0], s[:5, :, 1]) * len(a['x']) + np.maximum(s[:5, :, 0], s[:5, :, 1]),
                               np.minimum(a['train'][:, 0], a['train'][:, 1]) * len(a['x']) + np.maximum(a['train'][:, 0], a['train'][:, 1])).any()
    return lock


def _holm(items):
    order = np.argsort([x['p'] for x in items])
    high = 0.0
    for rank, idx in enumerate(order):
        high = max(high, min(1.0, (len(items) - rank) * items[idx]['p']))
        items[idx]['holm_p'] = float(high)
    return items


def _paired(diffs, rng_seed):
    d = np.asarray(diffs, dtype=np.float64)
    rng = np.random.RandomState(rng_seed)
    boot = d[rng.randint(len(d), size=(10000, len(d)))].mean(1)
    signs = np.array(list(itertools.product((-1, 1), repeat=len(d))))
    p = float(np.mean(np.abs(signs @ d / len(d)) >= abs(d.mean()) - 1e-15))
    return dict(mean=float(d.mean()), wins=int((d > 0).sum()), n=int(len(d)),
                ci=[float(np.quantile(boot, .025)), float(np.quantile(boot, .975))],
                p=p, per_seed=[float(x) for x in d])


def summarize():
    verify()
    records = []
    for ds in DATASETS:
        for seed in SEEDS:
            r = read(HERE / 'training' / ds / ('seed_' + str(seed)) / 'result.json')
            assert r['state'] == 'COMPLETE' and r['epochs'] == EPOCHS and not r['test_accessed']
            records.append(dict(dataset=ds, seed=seed, model='SEAL', split='validation', epochs=EPOCHS,
                                **r['validation'], total_parameters=r['parameters'],
                                source=str((HERE / 'training' / ds / ('seed_' + str(seed)) / 'result.json'))))
    out = HERE / 'reports'
    out.mkdir(parents=True, exist_ok=True)
    import csv
    with (out / 'SEAL_VALIDATION_PER_SEED.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        w = csv.DictWriter(stream, fieldnames=list(records[0])); w.writeheader(); w.writerows(records)
    means = {}
    for ds in DATASETS:
        rows = [r for r in records if r['dataset'] == ds]
        means[ds] = {k: dict(mean=float(np.mean([r[k] for r in rows])), sd=float(np.std([r[k] for r in rows], ddof=1)))
                     for k in ('mrr', 'ce', 'hits10', 'hits20', 'auc', 'ap')}
    budget = {}
    for ds in DATASETS:
        budget[ds] = {}
        for arm in ('B0', 'B3', 'D_CONTEXT', 'D_COS', 'COUNT_CONTEXT', 'FIXED_CONTEXT'):
            vals = [read(BUDGET / 'training' / ds / ('seed_' + str(s)) / arm / 'result.json')['validation']['mrr'] for s in SEEDS]
            budget[ds][arm] = dict(mean=float(np.mean(vals)), sd=float(np.std(vals, ddof=1)))
    contrasts = []
    controls = ('B0', 'B3', 'D_CONTEXT', 'D_COS', 'COUNT_CONTEXT', 'FIXED_CONTEXT')
    for ds in DATASETS:
        seal = {r['seed']: r['mrr'] for r in records if r['dataset'] == ds}
        for arm in controls:
            vals = {s: read(BUDGET / 'training' / ds / ('seed_' + str(s)) / arm / 'result.json')['validation']['mrr'] for s in SEEDS}
            diffs = [seal[s] - vals[s] for s in SEEDS]
            contrasts.append(dict(dataset=ds, control=arm, contrast='SEAL_minus_' + arm,
                                  **_paired(diffs, 20270617 + 10 * DATASETS.index(ds) + controls.index(arm))))
    _holm(contrasts)
    result = dict(state='COMPLETE', task=HERE.name, model='SEAL', epochs=EPOCHS, datasets=list(DATASETS),
                  seeds=list(SEEDS), validation_only=True, test_accessed=False,
                  records=records, means=means, budget20_reference=budget, contrasts=contrasts,
                  source='vendored SEAL components from BUDDY_official; official commit 3562d94a07d1166faa0949030824bf75ad9bb2c4',
                  config=CONFIG, no_test=True, no_new_split=True)
    write(out / 'RESULTS.json', result)
    lines = ['# SEAL validation baseline (20 epochs)', '',
             'Canonical training graph; frozen canonical validation candidates; target edge removed per candidate; no test.', '',
             '| Dataset | SEAL MRR | CE | Hits@10 | Hits@20 | AUC | AP |', '|---|---:|---:|---:|---:|---:|---:|']
    for ds in DATASETS:
        m = means[ds]
        lines.append('| {} | {:.6f} ± {:.6f} | {:.6f} | {:.6f} | {:.6f} | {:.6f} | {:.6f} |'.format(
            ds, m['mrr']['mean'], m['mrr']['sd'], m['ce']['mean'], m['hits10']['mean'], m['hits20']['mean'],
            m['auc']['mean'], m['ap']['mean']))
    lines += ['', '## BUDGET20 20-epoch validation reference (MRR)', '',
              '| Dataset | NCNC | DSR | Complete | D_COS | COUNT_CONTEXT | FIXED_CONTEXT |', '|---|---:|---:|---:|---:|---:|---:|']
    for ds in DATASETS:
        b = budget[ds]
        lines.append('| {} | {:.6f} | {:.6f} | {:.6f} | {:.6f} | {:.6f} | {:.6f} |'.format(
            ds, b['B0']['mean'], b['B3']['mean'], b['D_CONTEXT']['mean'], b['D_COS']['mean'],
            b['COUNT_CONTEXT']['mean'], b['FIXED_CONTEXT']['mean']))
    lines += ['', '## SEAL minus BUDGET20 reference (validation MRR; descriptive)', '',
              '| Dataset | Control | Delta | Wins | 95% CI | p | Holm |', '|---|---|---:|---:|---|---:|---:|']
    for row in contrasts:
        lines.append('| {} | {} | {:+.6f} | {}/10 | [{:+.6f}, {:+.6f}] | {:.4f} | {:.4f} |'.format(
            row['dataset'], row['control'], row['mean'], row['wins'], row['ci'][0], row['ci'][1], row['p'], row['holm_p']))
    lines += ['', '## Boundaries', '',
              '- Validation only; no test access.',
              '- Dynamic SEAL subgraphs, no cache; 2-hop DRNL with max_dist=10, max_nodes_per_hop=100.',
              '- Training negatives use the BUDGET20 fixed-candidate-pool schedules (20 epochs).',
              '- Seeds are optimization repeats on one graph/split; not independent graph samples.',
              '- The vendored SEAL code is old; a Python 3.11 `random.sample(set)` compatibility shim is used.',
              '- SEAL is an external architecture reference; do not merge its validation numbers into test tables.']
    (out / 'FINAL_REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf8')
    (out / 'C2C_HANDOFF.md').write_text(
        'STATUS: COMPLETE\nTASK: PAPER_SEAL_BASELINE_20261018\nMODEL: SEAL\nTRAINING: 30/30\n'
        'VALIDATION_ONLY: YES\nTEST_ACCESSED: NO\nNEXT: REVIEW_SEAL_RESULTS\n', encoding='utf8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('train', 'smoke', 'summary'))
    parser.add_argument('--dataset', choices=DATASETS)
    parser.add_argument('--seed', type=int, choices=SEEDS)
    parser.add_argument('--epochs', type=int, default=EPOCHS)
    args = parser.parse_args()
    if args.command == 'train':
        print(train(args.dataset, args.seed, args.epochs))
    elif args.command == 'smoke':
        print(train(args.dataset, args.seed, epochs=1, smoke=True))
    else:
        print(summarize())
