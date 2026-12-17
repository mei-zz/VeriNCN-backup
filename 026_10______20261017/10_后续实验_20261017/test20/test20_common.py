"""One-pass test scoring of the predeclared 20-epoch checkpoints."""
import csv
import hashlib
import importlib.util
import itertools
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT / 'PAPER_THREE_INNOVATIONS_FINAL_20261017'
BUDGET = ROOT / 'BUDGET20_20261017'
CAP = ROOT / 'CAP20_20261017'
OUT = HERE / 'test'
SMOKE = HERE / 'smoke'
REPORTS = HERE / 'reports'
MAX_WORKERS = 6
DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = tuple(range(10))
ARMS = ('B0', 'B3', 'D_CONTEXT', 'D_COS', 'N_CONTEXT',
        'FIXED_CONTEXT', 'COUNT_CONTEXT', 'ROUTER_SHUFFLE_CONTEXT', 'GLOBAL_CAP_CONTEXT')
SOURCE = {
    'B0': ('BUDGET20', 'B0', 'standard'),
    'B3': ('BUDGET20', 'B3', 'standard'),
    'D_CONTEXT': ('BUDGET20', 'D_CONTEXT', 'standard'),
    'D_COS': ('BUDGET20', 'D_COS', 'standard'),
    'N_CONTEXT': ('BUDGET20', 'N_CONTEXT', 'standard'),
    'FIXED_CONTEXT': ('BUDGET20', 'FIXED_CONTEXT', 'fixed'),
    'COUNT_CONTEXT': ('BUDGET20', 'COUNT_CONTEXT', 'count'),
    'ROUTER_SHUFFLE_CONTEXT': ('CAP20', 'ROUTER_SHUFFLE_CONTEXT', 'rsc'),
    'GLOBAL_CAP_CONTEXT': ('CAP20', 'GLOBAL_CAP_CONTEXT', 'gcc'),
}
FIVE_EPOCH_ARMS = ('B0', 'B3', 'D_CONTEXT', 'D_COS', 'N_CONTEXT')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


f = _load('frozen_formal_common_test20', BASE / 'common.py')
_original_inputs = f.inputs


def authorized_inputs(phase, ds):
    if phase == 'TEST':
        assert (HERE / 'TEST_OPEN_STARTED_20EPOCH.json').is_file(), 'NEW_TEST_AUTHORIZATION_MISSING'
    return _original_inputs(phase, ds)


f.inputs = authorized_inputs


def dest(ds, seed, arm, smoke=False):
    return (SMOKE if smoke else OUT) / ds / ('seed_' + str(seed)) / arm


def source_dir(ds, seed, arm):
    task, src_arm, _ = SOURCE[arm]
    return (BUDGET if task == 'BUDGET20' else CAP) / 'training' / ds / ('seed_' + str(seed)) / src_arm


def verify_sources():
    lock = f.read(HERE / 'SOURCE_FREEZE.json')
    for rel, digest in lock['files'].items():
        assert f.sha(HERE / rel) == digest, 'TEST20_SOURCE_CHANGED ' + rel
    f.verify_lock()
    marker = f.read(HERE / 'TEST_OPEN_STARTED_20EPOCH.json')
    assert marker['state'] == 'OPEN' and marker['checkpoints'] == 270 and marker['one_pass'] is True
    assert marker['no_selection'] is True
    return lock


def build_manifest():
    files = {}
    for ds in DATASETS:
        for seed in SEEDS:
            for arm in ARMS:
                src = source_dir(ds, seed, arm)
                result = f.read(src / 'result.json')
                assert result['state'] == 'COMPLETE' and result['epochs'] == 20, 'SOURCE_NOT_20_EPOCH ' + str(src)
                assert result.get('test_accessed') is False, 'SOURCE_ALREADY_TESTED ' + str(src)
                checkpoint = src / 'final.pt'
                assert f.sha(checkpoint) == result['checkpoint_sha256'], 'SOURCE_CHECKPOINT_CHANGED ' + str(src)
                files[ds + '/' + str(seed) + '/' + arm] = {
                    'source_result': str((src / 'result.json').relative_to(ROOT)),
                    'checkpoint': str(checkpoint.relative_to(ROOT)),
                    'checkpoint_sha256': result['checkpoint_sha256'],
                    'source_task': SOURCE[arm][0],
                    'source_arm': SOURCE[arm][1],
                }
    result = dict(state='COMPLETE', checkpoints=len(files), files=files,
                  test_authorization='TEST_AUTHORIZATION_20EPOCH_20261018.md',
                  test_reuse=True, no_selection=True)
    f.write(HERE / 'CHECKPOINT_MANIFEST.json', result)
    return result


def _count_values(ds, seed, stores):
    norm = f.read(f.cache(ds, 'train').parent / ('norm_seed' + str(seed) + '.json'))
    mu = np.asarray(norm['mean'])[5:7]
    sd = np.asarray(norm['std'])[5:7]
    values = {}
    for store in stores.values():
        with np.load(f.cache(ds, store.context_split), allow_pickle=False) as z:
            assert np.array_equal(z['keys'], store.keys.cpu().numpy())
            values[id(store)] = f.runtime().torch.as_tensor(
                ((z['raw'][:, 5:7].astype(np.float64) - mu) / sd).astype(np.float32), device='cuda'
            )
    return values


def make_test(ds, seed, arm):
    source, src_arm, kind = SOURCE[arm]
    if kind == 'standard':
        v, model, pred, opt, data, tr, scope, a, stores, audit = f.make(ds, seed, src_arm, test=True)
    else:
        v, model, pred, opt, data, tr, scope, a, stores, audit = f.make(ds, seed, 'D_CONTEXT', test=True)
        torch, nn = v.torch, v.nn
        dsr = pred.base
        if kind == 'fixed':
            del dsr.router
            dsr.arm = 'A4'
        elif kind == 'count':
            values = _count_values(ds, seed, stores)

            class CountExpert(nn.Module):
                def __init__(self):
                    super().__init__()
                    self.kind = 'COUNT_ONLY'
                    self.store = None
                    self.values = values
                    with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                        torch.manual_seed(3100100 + 100 * seed)
                        self.encoder1 = nn.Linear(2, 6).cuda()
                        self.encoder2 = nn.Linear(6, 7).cuda()
                        self.head = nn.Linear(7, 1).cuda()
                    nn.init.zeros_(self.head.weight)
                    nn.init.zeros_(self.head.bias)

                def forward(self, pairs):
                    x = self.values[id(self.store)][self.store.lookup(pairs)]
                    return self.head(torch.relu(self.encoder2(torch.relu(self.encoder1(x))))).flatten()

            dsr.branches[0] = CountExpert()
        elif kind == 'rsc':
            dsr.arm = 'A9'
        elif kind == 'gcc':
            dsr.arm = 'A10'
        pred.set_store(stores['valid'])
    src = source_dir(ds, seed, arm)
    row = f.read(src / 'result.json')
    assert f.sha(src / 'final.pt') == row['checkpoint_sha256'], 'CHECKPOINT_CHANGED ' + str(src)
    state = v.torch.load(src / 'final.pt', map_location='cuda', weights_only=True)
    model.load_state_dict(state['model'])
    pred.load_state_dict(state['predictor'])
    if stores and hasattr(pred, 'set_store'):
        pred.set_store(stores['valid'])
    return v, model, pred, data, stores, row


def score(ds, seed, arm, smoke=False):
    verify_sources()
    target = dest(ds, seed, arm, smoke=smoke)
    if (target / 'result.json').exists():
        return f.read(target / 'result.json')
    manifest = f.read(HERE / 'CHECKPOINT_MANIFEST.json')
    key = ds + '/' + str(seed) + '/' + arm
    assert key in manifest['files']
    v, model, pred, data, stores, source_row = make_test(ds, seed, arm)
    a = f.inputs('TEST', ds)
    formal = f.read(BASE / 'test' / ds / 'seed_0' / 'B0' / 'result.json')
    assert f.ah(a['valid_pos']) == formal['test_positive_hash'], 'TEST_POSITIVE_HASH_CHANGED'
    assert f.ah(a['valid_neg']) == formal['test_negative_hash'], 'TEST_NEGATIVE_HASH_CHANGED'
    started = time.perf_counter()
    metrics, positive, negative = v.evaluate(model, pred, data, a)
    v.torch.cuda.synchronize()
    seconds = time.perf_counter() - started
    metrics = f.metric_extras(metrics, positive, negative)
    assert np.isfinite(positive).all() and np.isfinite(negative).all()
    target.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(target / 'scores.npz', positive=positive, negative=negative)
    result = dict(
        state='COMPLETE', dataset=ds, seed=seed, arm=arm,
        source_task=SOURCE[arm][0], source_arm=SOURCE[arm][1], epochs=20,
        test=metrics, inference_seconds=seconds,
        checkpoint_sha256=source_row['checkpoint_sha256'],
        test_positive_hash=formal['test_positive_hash'],
        test_negative_hash=formal['test_negative_hash'],
        test_authorization='TEST_AUTHORIZATION_20EPOCH_20261018.md',
        selection='predeclared all 270 checkpoints; no outcome-based selection',
        test_scored=True, test_accessed=True, test_used_for_model_selection=False,
    )
    f.write(target / 'result.json', result)
    return result


def _holm(items, key='p'):
    order = np.argsort([x[key] for x in items])
    high = 0.0
    m = len(items)
    for rank, idx in enumerate(order):
        high = max(high, min(1.0, (m - rank) * items[idx][key]))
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
    verify_sources()
    records = []
    for ds in DATASETS:
        for seed in SEEDS:
            for arm in ARMS:
                p = dest(ds, seed, arm) / 'result.json'
                assert p.is_file(), 'MISSING_TEST_RESULT ' + str(p)
                r = f.read(p)
                assert r['state'] == 'COMPLETE' and r['test_scored'] and r['test_accessed']
                records.append(dict(
                    dataset=ds, seed=seed, arm=arm, epochs=20, split='test',
                    mrr=r['test']['mrr'], ce=r['test']['ce'], hits10=r['test']['hits10'],
                    hits20=r['test']['hits20'], auc=r['test']['auc'], ap=r['test']['ap'],
                    source_task=r['source_task'], source_arm=r['source_arm'],
                    source=str(p.relative_to(ROOT)),
                ))
    REPORTS.mkdir(parents=True, exist_ok=True)
    with (REPORTS / 'ALL_PER_SEED_TEST_METRICS.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    means = {}
    for ds in DATASETS:
        means[ds] = {}
        for arm in ARMS:
            rows = [r for r in records if r['dataset'] == ds and r['arm'] == arm]
            means[ds][arm] = {k: dict(mean=float(np.mean([r[k] for r in rows])),
                                      sd=float(np.std([r[k] for r in rows], ddof=1)))
                              for k in ('mrr', 'ce', 'hits10', 'hits20', 'auc', 'ap')}
    controls = ('B3', 'D_COS', 'N_CONTEXT', 'FIXED_CONTEXT', 'COUNT_CONTEXT',
                'ROUTER_SHUFFLE_CONTEXT', 'GLOBAL_CAP_CONTEXT')
    contrasts = []
    for ds in DATASETS:
        full = {r['seed']: r['mrr'] for r in records if r['dataset'] == ds and r['arm'] == 'D_CONTEXT'}
        for control in controls:
            vals = {r['seed']: r['mrr'] for r in records if r['dataset'] == ds and r['arm'] == control}
            diffs = [full[s] - vals[s] for s in SEEDS]
            contrasts.append(dict(dataset=ds, control=control, contrast='D_CONTEXT20_minus_control20',
                                  **_paired(diffs, 20270417 + 10 * DATASETS.index(ds) + controls.index(control))))
    _holm(contrasts)
    budget_contrasts = []
    for ds in DATASETS:
        for arm in FIVE_EPOCH_ARMS:
            five = f.read(BASE / 'test' / ds / 'seed_0' / arm / 'result.json')
            # per-seed five-epoch test results
            old = []
            new = []
            for seed in SEEDS:
                five_row = f.read(BASE / 'test' / ds / ('seed_' + str(seed)) / arm / 'result.json')
                new_row = next(r for r in records if r['dataset'] == ds and r['seed'] == seed and r['arm'] == arm)
                old.append(five_row['test']['mrr'])
                new.append(new_row['mrr'])
            diffs = [n - o for n, o in zip(new, old)]
            budget_contrasts.append(dict(dataset=ds, arm=arm, contrast='MRR20_minus_MRR5_test',
                                         **_paired(diffs, 20270517 + 10 * DATASETS.index(ds) + FIVE_EPOCH_ARMS.index(arm))))
    _holm(budget_contrasts)
    result = dict(
        state='COMPLETE', task=HERE.name, checkpoints=len(records), epochs=20,
        datasets=list(DATASETS), seeds=list(SEEDS), arms=list(ARMS),
        split='canonical test; 1:20 candidates; one authorized second pass',
        test_scored=True, test_accessed=True, test_reuse=True, no_selection=True,
        authorization='TEST_AUTHORIZATION_20EPOCH_20261018.md',
        records=records, means=means, contrasts20=contrasts, contrasts20_vs_5=budget_contrasts,
        families=dict(A='D_CONTEXT20 - control20; 21 tests; Holm 21',
                      B='MRR20 - MRR5 test for arms with formal 5-epoch test scores; 15 tests; Holm 15'),
    )
    f.write(REPORTS / 'RESULTS.json', result)
    lines = ['# 20 epoch test scoring results', '',
             'Canonical test candidates; 10 seeds; 9 arms x 3 datasets = 270 predeclared checkpoints; one authorized pass; no selection.', '',
             '## Test MRR (mean ± sample SD over ten seeds)', '',
             '| Dataset | Arm | MRR | CE | Hits@10 | Hits@20 | AUC | AP |',
             '|---|---|---:|---:|---:|---:|---:|---:|']
    for ds in DATASETS:
        for arm in ARMS:
            m = means[ds][arm]
            lines.append('| {} | {} | {:.6f} ± {:.6f} | {:.6f} | {:.6f} | {:.6f} | {:.6f} | {:.6f} |'.format(
                ds, arm, m['mrr']['mean'], m['mrr']['sd'], m['ce']['mean'], m['hits10']['mean'],
                m['hits20']['mean'], m['auc']['mean'], m['ap']['mean']))
    lines += ['', '## Complete model minus controls (20 epoch test MRR)', '',
              '| Dataset | Control | ΔMRR | Wins | 95% CI | Holm p |', '|---|---|---:|---:|---|---:|']
    for row in contrasts:
        lines.append('| {} | {} | {:+.6f} | {}/10 | [{:+.6f}, {:+.6f}] | {:.6f} |'.format(
            row['dataset'], row['control'], row['mean'], row['wins'], row['ci'][0], row['ci'][1], row['holm_p']))
    lines += ['', '## 20 epoch minus 5 epoch test MRR', '',
              '| Dataset | Arm | ΔMRR | Wins | 95% CI | Holm p |', '|---|---|---:|---:|---|---:|']
    for row in budget_contrasts:
        lines.append('| {} | {} | {:+.6f} | {}/10 | [{:+.6f}, {:+.6f}] | {:.6f} |'.format(
            row['dataset'], row['arm'], row['mean'], row['wins'], row['ci'][0], row['ci'][1], row['holm_p']))
    lines += ['', '## Boundaries', '',
              '- Test is reused from the original formal study; this is not a fresh blind holdout.',
              '- All 270 predeclared checkpoints were scored; no outcome-based selection.',
              '- The 20-epoch negative schedules are the fixed-candidate-pool extension, not native 20-epoch resampling.',
              '- The original 5-epoch test table is unchanged; both budgets are reported separately.',
              '- Seeds are optimization repeats on fixed graphs; not independent graph samples.']
    (REPORTS / 'FINAL_REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf8')
    (REPORTS / 'C2C_HANDOFF.md').write_text(
        'STATUS: COMPLETE\nTASK: TEST20_20261018\nCHECKPOINTS: 270/270\nTEST_REUSE: YES (authorized)\n'
        'NO_SELECTION: YES\nNEXT: REVIEW_20EPOCH_TEST_RESULTS\n', encoding='utf8')
    return result
