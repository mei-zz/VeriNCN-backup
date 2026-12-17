"""20-epoch capacity-matched routing controls on the frozen candidate pool.

ROUTER_SHUFFLE_CONTEXT keeps the full 83-parameter router but moves only its
candidate context inside the existing label-free strata. GLOBAL_CAP_CONTEXT
keeps the same 83 parameters but feeds the router a zero context, giving a
candidate-independent learned fusion with equal declared capacity. Validation
only; test access is sealed. The 20-epoch schedules and the full/DSR/semantic/
fixed/count 20-epoch results are read from BUDGET20_20261017.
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
BUDGET = ROOT / 'BUDGET20_20261017'
OUT = HERE / 'training'
SMOKE = HERE / 'smoke'
SCHED = BUDGET / 'schedules'
REFS = HERE / 'references'
REPORTS = HERE / 'reports'

DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = tuple(range(10))
ARMS = ('ROUTER_SHUFFLE_CONTEXT', 'GLOBAL_CAP_CONTEXT')
EPOCHS = 20
EVAL_EPOCHS = (5, 20)
MAX_WORKERS = 6
DESIGN = 'CAP20_ROUTING_V1'
REQUIRE_EPOCH5_VALIDATION = {'ROUTER_SHUFFLE_CONTEXT'}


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
        raise RuntimeError('TEST_ACCESS_FORBIDDEN_CAP20')
    return _original_inputs(phase, ds)


f.inputs = sealed_inputs


def train_path(ds, seed, arm, smoke=False):
    root = SMOKE if smoke else OUT
    return root / ds / ('seed_' + str(seed)) / arm


def schedule_path(ds, seed):
    return SCHED / ds / ('negatives_seed' + str(seed) + '.npy')


def reference_path(ds, seed, arm):
    if arm == 'ROUTER_SHUFFLE_CONTEXT':
        return MECH / 'training' / ds / ('seed_' + str(seed)) / 'ROUTER_SHUFFLE' / 'result.json'
    if arm == 'GLOBAL_CAP_CONTEXT':
        return f.train_path(ds, seed, 'D_CONTEXT') / 'result.json'
    raise KeyError(arm)


def verify_sources():
    lock = f.read(HERE / 'SOURCE_FREEZE.json')
    for rel, digest in lock['files'].items():
        assert f.sha(HERE / rel) == digest, 'BUDGET20_SOURCE_CHANGED ' + rel
    f.verify_lock()
    assert (f.OLD / 'data' / 'FINAL').is_dir(), 'CANONICAL_FINAL_DATA_MISSING'
    return lock


def verify_schedules():
    ready = f.read(BUDGET / 'schedules' / 'READY.json')
    assert ready['state'] == 'COMPLETE' and ready.get('design') == 'FROZEN_POOL_RESAMPLE_V1', 'BUDGET20_SCHEDULE_DESIGN'
    summary = {}
    for ds in DATASETS:
        a = f.inputs('FINAL', ds)
        ref = f.read(f.train_path(ds, 0, 'B0') / 'result.json')
        assert f.ah(a['train']) == ref['input_hashes']['train'], 'CANONICAL_TRAIN_ARRAY_CHANGED ' + ds
        for seed in SEEDS:
            frozen_path = f.OLD / 'data' / 'FINAL' / ds / ('negatives_seed' + str(seed) + '.npy')
            assert frozen_path.is_file(), 'FROZEN_FIVE_EPOCH_SCHEDULE_MISSING ' + str(frozen_path)
            frozen = np.load(frozen_path, allow_pickle=False)
            plan = np.load(schedule_path(ds, seed), allow_pickle=False)
            assert plan.shape == (EPOCHS, frozen.shape[1], 2), 'SCHEDULE_SHAPE ' + str(plan.shape)
            assert np.array_equal(plan[:5], frozen), 'FIRST_FIVE_SCHEDULE_MISMATCH ' + ds + ' seed ' + str(seed)
            key = ds + '/' + str(seed)
            assert ready['schedules'][key]['plan_sha256'] == f.ah(plan), 'BUDGET20_SCHEDULE_CHANGED ' + key
            summary[key] = {
                'plan_sha256': f.ah(plan),
                'first5_sha256': f.ah(plan[:5]),
                'frozen5_sha256': f.ah(frozen),
                'first5_bitwise_equal': True,
                'shape': list(plan.shape),
                'source': str(schedule_path(ds, seed).relative_to(ROOT)),
            }
    result = dict(state='COMPLETE', design=DESIGN, source_design=ready['design'],
                  datasets=list(DATASETS), seeds=list(SEEDS), epochs=EPOCHS,
                  schedules=summary, test_accessed=False, new_split=False,
                  schedule_source='read-only BUDGET20_20261017/schedules',
                  first5_rule='plan[:5] equals the frozen 5-epoch plan bitwise',
                  pool_policy='reuses the fixed-candidate-pool 20-epoch schedules from BUDGET20')
    (HERE / 'schedules').mkdir(parents=True, exist_ok=True)
    f.write(HERE / 'schedules' / 'READY.json', result)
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
                  note='ROUTER_SHUFFLE_CONTEXT uses the 08 ROUTER_SHUFFLE 5-epoch ref; '
                       'GLOBAL_CAP_CONTEXT uses the formal D_CONTEXT 5-epoch ref for initialization/trace only')
    f.write(REFS / 'REFERENCE_MANIFEST.json', result)
    return result


def prepare_all():
    verify_sources()
    verify_schedules()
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
    v, model, pred, opt, data, tr, scope, a, stores, audit = f.make(ds, seed, 'D_CONTEXT')
    torch = v.torch
    dsr = pred.base
    if arm == 'ROUTER_SHUFFLE_CONTEXT':
        dsr.arm = 'A9'
        routing = 'A9 whole-context donor; experts and semantic inputs unchanged'
    elif arm == 'GLOBAL_CAP_CONTEXT':
        dsr.arm = 'A10'
        routing = 'A10 zero router context; same 83-parameter router, candidate-independent output'
    else:
        raise KeyError(arm)
    pred.set_store(stores['valid'])
    total = sum(p.numel() for m in (model, pred) for p in m.parameters())
    assert total - audit['base_parameters'] == 341, (arm, total, audit['base_parameters'])
    audit = dict(audit)
    audit.update(cap20_arm=arm, routing=routing, added_parameters=341, total_parameters=total,
                 initial_full_model_hash=f.statehash(torch, model, pred))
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
        if arm in REQUIRE_EPOCH5_VALIDATION:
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
    new = []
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
                if arm in REQUIRE_EPOCH5_VALIDATION:
                    assert r['parity']['validation_epoch5_allclose']
                reference_arm = ('ROUTER_SHUFFLE_5' if arm == 'ROUTER_SHUFFLE_CONTEXT'
                                 else 'D_CONTEXT_5_INIT_TRACE_ONLY')
                reference_mrr5 = (r['parity']['reference_validation']['mrr']
                                  if arm == 'ROUTER_SHUFFLE_CONTEXT' else None)
                new.append(dict(
                    dataset=ds, seed=seed, arm=arm, split='validation', epochs=EPOCHS,
                    mrr20=r['validation']['mrr'], ce20=r['validation']['ce'],
                    hits10_20=r['validation']['hits10'], hits20_20=r['validation']['hits20'],
                    auc20=r['validation']['auc'], ap20=r['validation']['ap'],
                    total_parameters=r['parameter_audit']['total_parameters'],
                    added_parameters=r['parameter_audit']['added_parameters'],
                    reference_arm=reference_arm, reference_mrr5=reference_mrr5,
                    source=str(p.relative_to(ROOT)),
                ))
    controls = ('D_CONTEXT', 'D_COS', 'B3', 'FIXED_CONTEXT', 'COUNT_CONTEXT')
    budget = {}
    for ds in DATASETS:
        for seed in SEEDS:
            for arm in controls:
                p = BUDGET / 'training' / ds / ('seed_' + str(seed)) / arm / 'result.json'
                assert p.is_file(), 'BUDGET20_RESULT_MISSING ' + str(p)
                r = f.read(p)
                assert r['state'] == 'COMPLETE' and r['epochs'] == EPOCHS and not r['test_accessed']
                budget[(ds, seed, arm)] = r
    for row in new:
        full = budget[(row['dataset'], row['seed'], 'D_CONTEXT')]['validation']['mrr']
        row['full20_mrr'] = full
        row['full_minus_arm'] = full - row['mrr20']
    REPORTS.mkdir(parents=True, exist_ok=True)
    with (REPORTS / 'ALL_PER_SEED_METRICS.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(new[0]))
        writer.writeheader()
        writer.writerows(new)
    within = []
    for ds in DATASETS:
        rows = [r for r in new if r['dataset'] == ds and r['arm'] == 'ROUTER_SHUFFLE_CONTEXT']
        diffs = [r['mrr20'] - r['reference_mrr5'] for r in rows]
        within.append(dict(dataset=ds, arm='ROUTER_SHUFFLE_CONTEXT',
                           contrast='MRR20_minus_ROUTER_SHUFFLE5',
                           **_paired(diffs, 20270117 + 10 * DATASETS.index(ds))))
    _holm(within)
    capacity = []
    for ds in DATASETS:
        full = {s: budget[(ds, s, 'D_CONTEXT')]['validation']['mrr'] for s in SEEDS}
        for arm in ARMS:
            vals = {r['seed']: r['mrr20'] for r in new if r['dataset'] == ds and r['arm'] == arm}
            diffs = [full[s] - vals[s] for s in SEEDS]
            capacity.append(dict(dataset=ds, control=arm,
                                 contrast='D_CONTEXT20_minus_' + arm + '20',
                                 **_paired(diffs, 20270217 + 10 * DATASETS.index(ds) + ARMS.index(arm))))
    _holm(capacity)
    descriptive = []
    for ds in DATASETS:
        full = {s: budget[(ds, s, 'D_CONTEXT')]['validation']['mrr'] for s in SEEDS}
        for control in ('D_COS', 'B3', 'FIXED_CONTEXT', 'COUNT_CONTEXT'):
            vals = {s: budget[(ds, s, control)]['validation']['mrr'] for s in SEEDS}
            diffs = [full[s] - vals[s] for s in SEEDS]
            descriptive.append(dict(dataset=ds, control=control,
                                    contrast='D_CONTEXT20_minus_' + control + '20',
                                    **_paired(diffs, 20270317 + 10 * DATASETS.index(ds)
                                              + ('D_COS', 'B3', 'FIXED_CONTEXT', 'COUNT_CONTEXT').index(control))))
    _holm(descriptive)
    result = dict(
        state='COMPLETE', task=HERE.name, training_runs=len(new), epochs=EPOCHS,
        datasets=list(DATASETS), seeds=list(SEEDS), arms=list(ARMS),
        split='existing canonical publication train/validation/test; validation only',
        test_scored=False, test_accessed=False, new_split=False,
        design=DESIGN, schedule_source='BUDGET20_20261017/schedules',
        reference_full='BUDGET20_20261017/training D_CONTEXT 20-epoch results',
        records=new, within_rsc=within, capacity_contrasts=capacity,
        descriptive_budget20=descriptive,
        families=dict(A='RSC MRR20 - ROUTER_SHUFFLE 5-epoch reference; Holm over 3 tests',
                      B='D_CONTEXT20 - capacity control20; Holm over 6 tests',
                      descriptive='D_CONTEXT20 - BUDGET20 controls; Holm over 12 tests, descriptive'),
        interpretation='full vs ROUTER_SHUFFLE_CONTEXT isolates candidate-specific router context at equal capacity; '
                       'full vs GLOBAL_CAP_CONTEXT isolates candidate-dependent routing from the 83-parameter router capacity',
    )
    f.write(REPORTS / 'RESULTS.json', result)
    lines = ['# 20 epoch 容量匹配路由对照', '',
             '现有 canonical 划分；种子0–9；validation only；20 epoch 固定最终 checkpoint；test未读取。',
             'ROUTER_SHUFFLE_CONTEXT：保留完整 83 参数 router，只移动候选上下文；GLOBAL_CAP_CONTEXT：同一 83 参数 router，输入零上下文。', '',
             '## ROUTER_SHUFFLE_CONTEXT 的 5→20 epoch', '',
             '| 数据集 | MRR5 (ROUTER_SHUFFLE) | MRR20 | Δ | 胜数 | 95% CI | Holm p |',
             '|---|---:|---:|---:|---:|---|---:|']
    for row in within:
        rows = [r for r in new if r['dataset'] == row['dataset'] and r['arm'] == 'ROUTER_SHUFFLE_CONTEXT']
        m5 = np.mean([r['reference_mrr5'] for r in rows])
        m20 = np.mean([r['mrr20'] for r in rows])
        lines.append('| {} | {:.6f} | {:.6f} | {:+.6f} | {}/10 | [{:+.6f}, {:+.6f}] | {:.6f} |'.format(
            row['dataset'], m5, m20, row['mean'], row['wins'], row['ci'][0], row['ci'][1], row['holm_p']))
    lines += ['', '## 20 epoch 完整模型 − 容量匹配对照', '',
              '| 数据集 | 对照 | ΔMRR | 胜数 | 95% CI | Holm p |', '|---|---|---:|---:|---|---:|']
    for row in capacity:
        lines.append('| {} | {} | {:+.6f} | {}/10 | [{:+.6f}, {:+.6f}] | {:.6f} |'.format(
            row['dataset'], row['control'], row['mean'], row['wins'], row['ci'][0], row['ci'][1], row['holm_p']))
    lines += ['', '## 20 epoch 完整模型 − BUDGET20 对照（描述性）', '',
              '| 数据集 | 对照 | ΔMRR | 胜数 | 95% CI | Holm p |', '|---|---|---:|---:|---|---:|']
    for row in descriptive:
        lines.append('| {} | {} | {:+.6f} | {}/10 | [{:+.6f}, {:+.6f}] | {:.6f} |'.format(
            row['dataset'], row['control'], row['mean'], row['wins'], row['ci'][0], row['ci'][1], row['holm_p']))
    lines += ['', '## 解释规则', '',
              '- 若完整模型 > ROUTER_SHUFFLE_CONTEXT，则候选特定的路由上下文在等容量下仍有增量；若不超过，则路由上下文对应性不是必要机制。',
              '- 若完整模型 > GLOBAL_CAP_CONTEXT，则候选相关的路由权重优于等容量的全局融合；若不显著，则 I2 主要是容量/全局融合效应。',
              '- FIXED_CONTEXT 只有 258 参数，GLOBAL_CAP_CONTEXT 是 341 参数的公平容量对照。',
              '- 所有 run 均通过初始化、前5 epoch负采样和trace审计；GLOBAL_CAP_CONTEXT 不要求与5 epoch D_CONTEXT validation一致。',
              '- 未读取test、未生成新划分、未修改I1/I2/I3定义；非显著不等于等价。']
    (REPORTS / 'FINAL_REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf8')
    (REPORTS / 'C2C_HANDOFF.md').write_text(
        'STATUS: COMPLETE\nTASK: CAP20_20261017\nTRAINING: 60/60\nTEST_ACCESSED: NO\n'
        'NEW_SPLIT: NO\nCAPACITY_MATCHED_CONTROLS: ROUTER_SHUFFLE_CONTEXT, GLOBAL_CAP_CONTEXT\n'
        'NEXT: REVIEW_CAPACITY_RESULTS\n', encoding='utf8')
    return result
