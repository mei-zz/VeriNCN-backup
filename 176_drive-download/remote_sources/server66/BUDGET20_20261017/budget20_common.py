"""20-epoch fixed-budget validation study around the frozen three-module model.

Test access is sealed. The first five epochs of every 20-epoch negative schedule
must be bitwise identical to the frozen five-epoch schedule, and every run must
reproduce the frozen initialization and first-five trace before it is accepted.
"""
import csv
import hashlib
import importlib.util
import inspect
import itertools
import json
import os
import random
import resource
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT / 'PAPER_THREE_INNOVATIONS_FINAL_20261017'
MECH = ROOT / 'PAPER_MECHANISM_120_20261017'
OUT = HERE / 'training'
SMOKE = HERE / 'smoke'
SCHED = HERE / 'schedules'
REFS = HERE / 'references'
REPORTS = HERE / 'reports'

DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = tuple(range(10))
ARMS = ('B0', 'B3', 'D_CONTEXT', 'D_COS', 'N_CONTEXT', 'FIXED_CONTEXT', 'COUNT_CONTEXT')
EPOCHS = 20
EVAL_EPOCHS = (5, 20)
MAX_WORKERS = 6
DESIGN = 'FROZEN_POOL_RESAMPLE_V1'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


f = _load('frozen_formal_common_budget20', BASE / 'common.py')
_original_inputs = f.inputs


def sealed_inputs(phase, ds):
    if phase == 'TEST':
        raise RuntimeError('TEST_ACCESS_FORBIDDEN_BUDGET20')
    return _original_inputs(phase, ds)


f.inputs = sealed_inputs


def train_path(ds, seed, arm, smoke=False):
    root = SMOKE if smoke else OUT
    return root / ds / ('seed_' + str(seed)) / arm


def schedule_path(ds, seed):
    return SCHED / ds / ('negatives_seed' + str(seed) + '.npy')


def reference_path(ds, seed, arm):
    if arm in ('B0', 'B3', 'D_CONTEXT', 'D_COS', 'N_CONTEXT'):
        return f.train_path(ds, seed, arm) / 'result.json'
    if arm == 'FIXED_CONTEXT':
        return MECH / 'training' / ds / ('seed_' + str(seed)) / 'FIXED_FUSION' / 'result.json'
    if arm == 'COUNT_CONTEXT':
        return MECH / 'training' / ds / ('seed_' + str(seed)) / 'R_COUNT_ONLY' / 'result.json'
    raise KeyError(arm)


def verify_sources():
    lock = f.read(HERE / 'SOURCE_FREEZE.json')
    for rel, digest in lock['files'].items():
        assert f.sha(HERE / rel) == digest, 'BUDGET20_SOURCE_CHANGED ' + rel
    f.verify_lock()
    assert (f.OLD / 'data' / 'FINAL').is_dir(), 'CANONICAL_FINAL_DATA_MISSING'
    return lock


def prepare_schedules():
    summary = {}
    for ds in DATASETS:
        a = f.inputs('FINAL', ds)
        ref = f.read(f.train_path(ds, 0, 'B0') / 'result.json')
        assert f.ah(a['train']) == ref['input_hashes']['train'], 'CANONICAL_TRAIN_ARRAY_CHANGED ' + ds
        for seed in SEEDS:
            frozen_path = f.OLD / 'data' / 'FINAL' / ds / ('negatives_seed' + str(seed) + '.npy')
            assert frozen_path.is_file(), 'FROZEN_FIVE_EPOCH_SCHEDULE_MISSING ' + str(frozen_path)
            frozen = np.load(frozen_path, allow_pickle=False)
            assert frozen.shape[0] == 5 and frozen.shape[2] == 2, 'FROZEN_SCHEDULE_SHAPE ' + str(frozen.shape)
            negatives_per_epoch = frozen.shape[1]
            pool = frozen.reshape(-1, 2)
            resample_seed = 20261017 + 1000 * DATASETS.index(ds) + seed
            rng = np.random.RandomState(resample_seed)
            plan = np.empty((EPOCHS, negatives_per_epoch, 2), dtype=frozen.dtype)
            plan[:5] = frozen
            for epoch in range(5, EPOCHS):
                plan[epoch] = pool[rng.randint(0, len(pool), size=negatives_per_epoch)]
            assert np.array_equal(plan[:5], frozen), 'FIRST_FIVE_SCHEDULE_MISMATCH ' + ds + ' seed ' + str(seed)
            dest = schedule_path(ds, seed)
            dest.parent.mkdir(parents=True, exist_ok=True)
            np.save(dest, plan)
            summary[ds + '/' + str(seed)] = {
                'plan_sha256': f.ah(plan),
                'first5_sha256': f.ah(plan[:5]),
                'frozen5_sha256': f.ah(frozen),
                'first5_bitwise_equal': True,
                'shape': list(plan.shape),
                'pool_size': int(len(pool)),
                'resample_seed': int(resample_seed),
                'design': DESIGN,
            }
    result = dict(state='COMPLETE', design=DESIGN, datasets=list(DATASETS), seeds=list(SEEDS), epochs=EPOCHS,
                  schedules=summary, test_accessed=False, new_split=False,
                  first5_rule='20-epoch plan[:5] equals the frozen 5-epoch plan bitwise',
                  pool_policy='epochs 6-20 draw uniformly with replacement from the union of the frozen '
                              '5-epoch negatives; every candidate is already in the frozen feature caches; '
                              'this is a fixed-candidate-population budget test, not native 20-epoch resampling')
    f.write(SCHED / 'READY.json', result)
    return result


def prepare_references():
    files = {}
    for ds in DATASETS:
        for seed in SEEDS:
            for arm in ARMS:
                p = reference_path(ds, seed, arm)
                assert p.is_file(), 'REFERENCE_MISSING ' + str(p)
                row = f.read(p)
                assert row.get('state') == 'COMPLETE' and row.get('epochs') == 5, 'REFERENCE_NOT_FIVE_EPOCH ' + str(p)
                files[ds + '/' + str(seed) + '/' + arm] = {
                    'path': str(p.relative_to(ROOT)),
                    'sha256': f.sha(p),
                    'initial_full_model_hash': row['parameter_audit']['initial_full_model_hash'],
                }
    result = dict(state='COMPLETE', files=files, test_accessed=False,
                  note='formal training refs for B0/B3/D_CONTEXT/D_COS/N_CONTEXT; mechanism refs for FIXED/COUNT')
    f.write(REFS / 'REFERENCE_MANIFEST.json', result)
    return result


def prepare_all():
    verify_sources()
    prepare_schedules()
    prepare_references()
    return dict(state='COMPLETE', test_accessed=False, new_split=False)


def _load_reference(ds, seed, arm):
    manifest = f.read(REFS / 'REFERENCE_MANIFEST.json')
    key = ds + '/' + str(seed) + '/' + arm
    row = manifest['files'][key]
    path = ROOT / row['path']
    assert f.sha(path) == row['sha256'], 'REFERENCE_CHANGED ' + str(path)
    return f.read(path), path


def _parameter_count(module):
    return sum(p.numel() for p in module.parameters())


def _sanity(v, pred, stores, arm):
    torch = v.torch
    before = f.statehash(torch, pred)
    cpu = torch.get_rng_state().clone()
    gpu = torch.cuda.get_rng_state().clone()
    store = stores.get('valid')
    with torch.no_grad():
        if store is not None:
            keys = store.keys[:min(32, len(store.keys))]
            pairs = torch.stack((keys // store.n, keys % store.n), 1)
            dsr = pred.base if (hasattr(pred, 'delta') and hasattr(pred, 'base')) else pred
            if hasattr(dsr, 'branches'):
                dsr.set_store(store)
                for branch in dsr.branches:
                    assert torch.allclose(branch(pairs), torch.zeros(len(pairs), device='cuda'), atol=1e-7)
            if callable(getattr(dsr, 'alpha', None)):
                weights = dsr.alpha(pairs)
                assert torch.allclose(weights.sum(1), torch.ones(len(pairs), device='cuda'), atol=1e-6)
                assert torch.allclose(weights, dsr.alpha(pairs.flip(1)), atol=1e-7)
                if arm == 'FIXED_CONTEXT':
                    assert torch.allclose(weights, torch.full_like(weights, 1 / 3))
            if hasattr(pred, 'delta'):
                assert torch.allclose(pred.delta(pairs.T), torch.zeros((len(pairs), 1), device='cuda'), atol=1e-7)
    assert before == f.statehash(torch, pred), 'SANITY_CHANGED_PARAMETERS'
    assert torch.equal(cpu, torch.get_rng_state()) and torch.equal(gpu, torch.cuda.get_rng_state()), 'SANITY_CHANGED_RNG'
    return dict(initial_residuals_zero=True, endpoint_swap=True, state_and_rng_restored=True)


def make(ds, seed, arm, smoke=False):
    assert arm in ARMS
    standard = arm in ('B0', 'B3', 'D_CONTEXT', 'D_COS', 'N_CONTEXT')
    v, model, pred, opt, data, tr, scope, a, stores, audit = f.make(
        ds, seed, arm if standard else 'D_CONTEXT'
    )
    torch, nn = v.torch, v.nn
    if arm == 'FIXED_CONTEXT':
        dsr = pred.base
        del dsr.router
        dsr.arm = 'A4'
        pred.set_store(stores['valid'])
        opt = torch.optim.Adam([
            {'params': model.parameters(), 'lr': v.p.b.NCFG[ds]['gnnlr']},
            {'params': pred.parameters(), 'lr': v.p.b.NCFG[ds]['prelr']},
        ])
    elif arm == 'COUNT_CONTEXT':
        norm = f.read(f.cache(ds, 'train').parent / ('norm_seed' + str(seed) + '.json'))
        mu = np.asarray(norm['mean'])[5:7]
        sd = np.asarray(norm['std'])[5:7]
        values = {}
        for store in stores.values():
            with np.load(f.cache(ds, store.context_split), allow_pickle=False) as z:
                assert np.array_equal(z['keys'], store.keys.cpu().numpy())
                values[id(store)] = torch.as_tensor(
                    ((z['raw'][:, 5:7].astype(np.float64) - mu) / sd).astype(np.float32), device='cuda'
                )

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

        dsr = pred.base
        dsr.branches[0] = CountExpert()
        pred.set_store(stores['valid'])
        opt = torch.optim.Adam([
            {'params': model.parameters(), 'lr': v.p.b.NCFG[ds]['gnnlr']},
            {'params': pred.parameters(), 'lr': v.p.b.NCFG[ds]['prelr']},
        ])
    total = sum(p.numel() for m in (model, pred) for p in m.parameters())
    expected = {'B0': 0, 'B3': 308, 'D_CONTEXT': 341, 'D_COS': 341,
                'N_CONTEXT': 33, 'FIXED_CONTEXT': 258, 'COUNT_CONTEXT': 341}[arm]
    assert total - audit['base_parameters'] == expected, (arm, total, audit['base_parameters'], expected)
    audit = dict(audit)
    audit.update(budget20_arm=arm, added_parameters=expected, total_parameters=total,
                 initial_full_model_hash=f.statehash(torch, model, pred))
    if arm in ('FIXED_CONTEXT', 'COUNT_CONTEXT'):
        dsr = pred.base
        audit['initial_base_model_hash'] = f.statehash(torch, model, dsr)
        audit['slots'] = [dict(kind=b.kind, slot=i, state_sha256=f.statehash(torch, b))
                          for i, b in enumerate(dsr.branches)]
    audit['sanity'] = _sanity(v, pred, stores, arm)
    return v, model, pred, opt, data, tr, scope, a, stores, audit


def _compare_reference(ds, seed, arm, audit, trace, history, curve, plan):
    ref, path = _load_reference(ds, seed, arm)
    trace_match = all(
        all(trace[i][k] == ref['trace'][i][k]
            for k in ('negative_hash', 'permutation_hash', 'cpu_rng_hash', 'cuda_rng_hash'))
        for i in range(5)
    )
    loss_diffs = [abs(history[i]['loss'] - ref['history'][i]['loss']) for i in range(5)]
    keys = ('mrr', 'hits10', 'hits20', 'ce', 'auc', 'ap')
    val_diffs = {k: abs(curve['5'][k] - ref['validation'][k]) for k in keys}
    return dict(
        reference_path=str(path.relative_to(ROOT)),
        initial_hash_match=audit['initial_full_model_hash'] == ref['parameter_audit']['initial_full_model_hash'],
        schedule_first5_match=f.ah(plan[:5]) == ref['schedule_hash'],
        first5_trace_match=trace_match,
        first5_negative_permutation_rng_match=trace_match,
        max_abs_loss_diff_first5=float(max(loss_diffs)),
        validation_epoch5_abs_diff=val_diffs,
        validation_epoch5_allclose=bool(max(val_diffs.values()) < 1e-7),
        reference_validation={k: ref['validation'][k] for k in keys},
    )


def _evaluate(v, model, pred, data, a, stores, arms):
    torch = v.torch
    model_state = {k: t.detach().clone() for k, t in model.state_dict().items()}
    pred_state = {k: t.detach().clone() for k, t in pred.state_dict().items()}
    py_state = random.getstate()
    np_state = np.random.get_state()
    cpu_state = torch.get_rng_state()
    gpu_state = torch.cuda.get_rng_state()
    before_hash = f.statehash(torch, model, pred)
    try:
        if stores and hasattr(pred, 'set_store'):
            pred.set_store(stores['valid'])
        started = time.perf_counter()
        metrics, positive, negative = v.evaluate(model, pred, data, a)
        torch.cuda.synchronize()
        seconds = time.perf_counter() - started
        metrics = f.metric_extras(metrics, positive, negative)
    finally:
        model.load_state_dict(model_state)
        pred.load_state_dict(pred_state)
        model.train()
        pred.train()
        random.setstate(py_state)
        np.random.set_state(np_state)
        torch.set_rng_state(cpu_state)
        torch.cuda.set_rng_state(gpu_state)
    assert before_hash == f.statehash(torch, model, pred), 'EVALUATION_CHANGED_MODEL'
    return metrics, positive, negative, seconds


def train(ds, seed, arm, smoke=False):
    verify_sources()
    dest = train_path(ds, seed, arm, smoke=smoke)
    if (dest / 'result.json').exists():
        return f.read(dest / 'result.json')
    v, model, pred, opt, data, tr, scope, a, stores, audit = make(ds, seed, arm, smoke=smoke)
    torch = v.torch
    torch.cuda.reset_peak_memory_stats()
    plan = np.load(schedule_path(ds, seed), mmap_mode='r')
    assert len(plan) == EPOCHS, 'SCHEDULE_LENGTH ' + str(len(plan))
    frozen = np.load(f.OLD / 'data' / 'FINAL' / ds / ('negatives_seed' + str(seed) + '.npy'), allow_pickle=False)
    assert np.array_equal(plan[:5], frozen), 'FIRST_FIVE_SCHEDULE_MISMATCH_AT_TRAIN'
    ctx = {}
    trace = []
    history = []
    curve = {}
    validation_seconds = {}
    started = time.perf_counter()
    original_iterator = scope['PermIterator']

    def negatives(*args, **kwargs):
        values = np.asarray(plan[ctx['epoch'] - 1])
        ctx['negative_hash'] = f.ah(values)
        return torch.as_tensor(values.T.copy(), dtype=torch.long, device=tr.device)

    def iterator(*args, **kwargs):
        it = original_iterator(*args, **kwargs)
        ctx['permutation_hash'] = f.ah(it.idx.cpu().numpy())
        return it

    scope['negative_sampling'] = negatives
    scope['PermIterator'] = iterator
    try:
        for epoch in range(1, EPOCHS + 1):
            ctx['epoch'] = epoch
            if stores and hasattr(pred, 'set_store'):
                pred.set_store(stores['train'])
            before = time.perf_counter()
            loss = scope['train'](model, pred, data, {'train': {'edge': tr}}, opt,
                                  v.p.b.NCFG[ds]['batch'], True, [], None)
            torch.cuda.synchronize()
            assert np.isfinite(loss), 'NONFINITE_LOSS'
            trace.append(dict(
                epoch=epoch,
                negative_hash=ctx['negative_hash'],
                permutation_hash=ctx['permutation_hash'],
                cpu_rng_hash=f.ah(torch.get_rng_state().numpy()),
                cuda_rng_hash=f.ah(torch.cuda.get_rng_state().cpu().numpy()),
            ))
            history.append(dict(epoch=epoch, loss=float(loss), seconds=time.perf_counter() - before))
            f.write(dest / 'progress.json', dict(
                state='RUNNING', epoch=epoch, epochs=EPOCHS, dataset=ds, seed=seed, arm=arm,
                loss=float(loss), seconds=time.perf_counter() - started, test_accessed=False,
            ))
            print('BUDGET20', ds, seed, arm, epoch, float(loss), flush=True)
            if epoch in EVAL_EPOCHS:
                metrics, positive, negative, seconds = _evaluate(v, model, pred, data, a, stores, arm)
                curve[str(epoch)] = metrics
                validation_seconds[str(epoch)] = seconds
                np.savez_compressed(dest / ('validation_scores_epoch' + str(epoch) + '.npz'),
                                    positive=positive, negative=negative)
                print('BUDGET20_VALIDATION', ds, seed, arm, epoch, metrics, flush=True)
        checkpoint = dest / 'final.pt'
        torch.save(dict(epoch=EPOCHS, model=model.state_dict(), predictor=pred.state_dict(),
                        dataset=ds, seed=seed, arm=arm), checkpoint)
        parity = _compare_reference(ds, seed, arm, audit, trace, history, curve, plan)
        result = dict(
            state='COMPLETE', dataset=ds, seed=seed, arm=arm, host='NCNC', epochs=EPOCHS,
            validation=curve['20'], validation_epoch5=curve['5'],
            history=history, trace=trace,
            parameter_audit=audit,
            train_seconds=float(sum(h['seconds'] for h in history)),
            validation_seconds_epoch5=validation_seconds['5'],
            validation_seconds_epoch20=validation_seconds['20'],
            wall_seconds=time.perf_counter() - started,
            peak_cpu_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
            peak_gpu_mib=torch.cuda.max_memory_allocated() / 2**20,
            checkpoint_sha256=f.sha(checkpoint),
            schedule_hash=f.ah(plan),
            schedule_hash_first5=f.ah(plan[:5]),
            input_hashes={k: f.ah(x) for k, x in a.items()},
            parity=parity,
            smoke_run=smoke,
            test_scored=False,
            test_accessed=False,
            new_split=False,
            fixed_final_checkpoint=True,
        )
        assert parity['initial_hash_match'], 'INITIAL_HASH_MISMATCH ' + arm
        assert parity['schedule_first5_match'], 'SCHEDULE_FIRST5_MISMATCH ' + arm
        assert parity['first5_trace_match'], 'FIRST5_TRACE_MISMATCH ' + arm
        assert parity['validation_epoch5_allclose'], 'EPOCH5_VALIDATION_MISMATCH ' + arm
        f.write(dest / 'result.json', result)
        f.write(dest / 'progress.json', dict(state='COMPLETE', epoch=EPOCHS, test_accessed=False))
        return result
    except BaseException:
        f.write(dest / 'progress.json', dict(state='FAILED', epoch=ctx.get('epoch'), traceback=__import__('traceback').format_exc(),
                                             test_accessed=False))
        raise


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
                p = train_path(ds, seed, arm) / 'result.json'
                assert p.is_file(), 'MISSING_RESULT ' + str(p)
                r = f.read(p)
                assert r['state'] == 'COMPLETE' and r['epochs'] == EPOCHS
                assert not r['test_scored'] and not r['test_accessed']
                assert r['parity']['first5_trace_match']
                assert r['parity']['initial_hash_match'] and r['parity']['schedule_first5_match']
                assert r['parity']['validation_epoch5_allclose']
                records.append(dict(
                    dataset=ds, seed=seed, arm=arm, split='validation', epochs=EPOCHS,
                    mrr5=r['validation_epoch5']['mrr'], ce5=r['validation_epoch5']['ce'],
                    hits10_5=r['validation_epoch5']['hits10'], hits20_5=r['validation_epoch5']['hits20'],
                    auc5=r['validation_epoch5']['auc'], ap5=r['validation_epoch5']['ap'],
                    mrr20=r['validation']['mrr'], ce20=r['validation']['ce'],
                    hits10_20=r['validation']['hits10'], hits20_20=r['validation']['hits20'],
                    auc20=r['validation']['auc'], ap20=r['validation']['ap'],
                    mrr_delta=r['validation']['mrr'] - r['validation_epoch5']['mrr'],
                    ce_delta=r['validation']['ce'] - r['validation_epoch5']['ce'],
                    total_parameters=r['parameter_audit']['total_parameters'],
                    added_parameters=r['parameter_audit']['added_parameters'],
                    source=str(p.relative_to(ROOT)),
                ))
    REPORTS.mkdir(parents=True, exist_ok=True)
    with (REPORTS / 'ALL_PER_SEED_METRICS.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    within = []
    for ds in DATASETS:
        for arm in ARMS:
            rows = [r for r in records if r['dataset'] == ds and r['arm'] == arm]
            stat = _paired([r['mrr_delta'] for r in rows], 20261017 + 10 * DATASETS.index(ds) + ARMS.index(arm))
            within.append(dict(dataset=ds, arm=arm, contrast='MRR20_minus_MRR5', **stat))
    _holm(within)
    main = []
    controls = ('B3', 'D_COS', 'N_CONTEXT', 'FIXED_CONTEXT', 'COUNT_CONTEXT')
    for ds in DATASETS:
        for control in controls:
            rows = [r for r in records if r['dataset'] == ds]
            full = {r['seed']: r for r in rows if r['arm'] == 'D_CONTEXT'}
            ctrl = {r['seed']: r for r in rows if r['arm'] == control}
            diffs = [full[s]['mrr20'] - ctrl[s]['mrr20'] for s in SEEDS]
            stat = _paired(diffs, 20261117 + 10 * DATASETS.index(ds) + controls.index(control))
            main.append(dict(dataset=ds, control=control, contrast='D_CONTEXT20_minus_control20', **stat))
    _holm(main)
    baseline = []
    for ds in DATASETS:
        rows = [r for r in records if r['dataset'] == ds]
        full = {r['seed']: r for r in rows if r['arm'] == 'D_CONTEXT'}
        base = {r['seed']: r for r in rows if r['arm'] == 'B0'}
        diffs = [full[s]['mrr20'] - base[s]['mrr20'] for s in SEEDS]
        baseline.append(dict(dataset=ds, contrast='D_CONTEXT20_minus_NCNC20',
                             **_paired(diffs, 20261217 + 10 * DATASETS.index(ds))))
    result = dict(
        state='COMPLETE', task=HERE.name, training_runs=len(records), epochs=EPOCHS,
        datasets=list(DATASETS), seeds=list(SEEDS), arms=list(ARMS),
        split='existing canonical publication train/validation/test; validation only',
        test_scored=False, test_accessed=False, new_split=False,
        records=records, within_arm=within, main20=main, baseline20=baseline,
        families=dict(A='MRR20 - MRR5 within the same run; Holm over 21 tests',
                      B='D_CONTEXT20 - control20; Holm over 15 tests',
                      baseline='D_CONTEXT20 - NCNC20; descriptive, not in Holm families'),
        interpretation='predeclared in PROTOCOL.md; no test-based selection; all seeds retained',
    )
    f.write(REPORTS / 'RESULTS.json', result)
    lines = ['# 20 epoch 固定预算验证结果', '',
             '现有 canonical 划分；种子0–9；validation only；固定最终20 epoch checkpoint；test未读取。', '',
             '## 5→20 epoch 配对 MRR', '',
             '| 数据集 | Arm | MRR5 | MRR20 | Δ | 胜数 | 95% CI | Holm p |', '|---|---|---:|---:|---:|---:|---|---:|']
    for row in within:
        arm_rows = [r for r in records if r['dataset'] == row['dataset'] and r['arm'] == row['arm']]
        m5 = np.mean([r['mrr5'] for r in arm_rows])
        m20 = np.mean([r['mrr20'] for r in arm_rows])
        lines.append('| {} | {} | {:.6f} | {:.6f} | {:+.6f} | {}/10 | [{:+.6f}, {:+.6f}] | {:.6f} |'.format(
            row['dataset'], row['arm'], m5, m20, row['mean'], row['wins'], row['ci'][0], row['ci'][1], row['holm_p']))
    lines += ['', '## 20 epoch 主对照（完整模型 − 对照）', '',
              '| 数据集 | 对照 | ΔMRR | 胜数 | 95% CI | Holm p |', '|---|---|---:|---:|---|---:|']
    for row in main:
        lines.append('| {} | {} | {:+.6f} | {}/10 | [{:+.6f}, {:+.6f}] | {:.6f} |'.format(
            row['dataset'], row['control'], row['mean'], row['wins'], row['ci'][0], row['ci'][1], row['holm_p']))
    lines += ['', '## 20 epoch 相对 NCNC（描述性）', '']
    for row in baseline:
        lines.append('- {}: ΔMRR {:+.6f}, {}/10 胜出, 95% CI [{:+.6f}, {:+.6f}]'.format(
            row['dataset'], row['mean'], row['wins'], row['ci'][0], row['ci'][1]))
    lines += ['', '## 解释边界', '',
              '- 本实验只检验训练预算敏感性，不替代已冻结的5 epoch test主结果。',
              '- 所有 run 均通过前5 epoch负采样、初始化和trace一致性审计；未通过者不会进入汇总。',
              '- 非显著不等于等价；种子是固定图上的优化重复，不是独立图样本。',
              '- 未读取test、未生成新划分、未修改I1/I2/I3定义、未按结果重采样。']
    (REPORTS / 'FINAL_REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf8')
    (REPORTS / 'C2C_HANDOFF.md').write_text(
        'STATUS: COMPLETE\nTASK: BUDGET20_20261017\nTRAINING: 210/210\nTEST_ACCESSED: NO\n'
        'NEW_SPLIT: NO\nFROZEN_5EPOCH_REFERENCES_REUSED: YES\nNEXT: REVIEW_BUDGET_RESULTS\n',
        encoding='utf8')
    return result
