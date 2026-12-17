"""Locked LPFormer 100-epoch budget diagnostic, isolated from FAST45.

Reuses the exact FAST45 adapter/configuration/PPR, retrains from scratch, and
reports fixed checkpoints plus explicitly exploratory discovery-selected best.
No historical test or sealed confirmation reader is imported/called.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import inspect
import json
import sys
import types

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'PAPER_FAST_TRACK_20261016' / 'lpformer'
OUTPUT = HERE / 'lpformer_budget'
EPOCHS = 100


def ah(array):
    import numpy as np
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def extend_negatives(ds, a, seed, epochs):
    """Recreate locked generator, verify 20-epoch prefix, add no label filter."""
    import numpy as np
    assert epochs == EPOCHS
    index = ('cora', 'pubmed', 'citeseer').index(ds)
    rng = np.random.RandomState(17000 + seed + 1000 * index)
    n = len(a['x'])
    train = a['train']
    keys = np.sort(np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1]))
    rows = []
    for _ in range(epochs):
        pieces = []
        remaining = len(train)
        while remaining:
            uv = rng.randint(n, size=(max(1024, int(remaining * 1.15)), 2), dtype=np.int64)
            uv.sort(axis=1)
            k = uv[:, 0] * n + uv[:, 1]
            keep = (uv[:, 0] != uv[:, 1]) & ~np.isin(k, keys)
            uv = uv[keep][:remaining]
            pieces.append(uv)
            remaining -= len(uv)
        rows.append(np.concatenate(pieces))
    values = np.stack(rows)
    old = np.load(OLD.parent / 'common_inputs' / f'{ds}_negatives_seed{seed}.npy', allow_pickle=False)
    assert old.shape[0] == 20 and np.array_equal(values[:20], old), 'NEGATIVE_PREFIX_MISMATCH'
    dest = OUTPUT / 'runtime/training' / ds / f'seed_{seed}'
    module.write(dest / 'NEGATIVE_SCHEDULE_AUDIT.json', {
        'first20_exact': True, 'first20_sha256': ah(values[:20]),
        'full100_sha256': ah(values), 'sampler_seed': 17000 + seed + 1000 * index,
        'filter': 'inner_train_edges_and_self_loops_only',
        'historical_test_accessed': False, 'sealed_confirmation_accessed': False,
    })
    return values


def load_adapter():
    sys.path.insert(0, str(OLD))
    spec = importlib.util.spec_from_file_location('fast45_lpformer_locked', OLD / 'run.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    old_globals = dict(mod.__dict__)
    # These functions must retain OLD HERE: cached PPR is reused read-only;
    # prepare's READY verification prevents wrong-source reuse.
    old_prepare = types.FunctionType(mod.prepare.__code__, old_globals, 'prepare')

    def prepared_only(ds):
        cache = OLD / 'runtime/cache' / ds
        assert (cache / 'READY.json').is_file() and (cache / 'ppr.pt').is_file(), 'EXISTING_PPR_REQUIRED_NO_REBUILD'
        return old_prepare(ds)

    mod.prepare = prepared_only
    mod.load_data = types.FunctionType(mod.load_data.__code__, old_globals, 'load_data')
    mod.HERE = OUTPUT
    mod.negatives = extend_negatives
    original_sha = mod.sha

    def sha(path):
        path = Path(path)
        if path == OUTPUT / 'compatibility.py':
            path = OLD / 'compatibility.py'
        return original_sha(path)

    mod.sha = sha
    source = inspect.getsource(mod.train)
    replacements = {
        'ep+1 in (5,20,epochs)': '((ep+1) % 5 == 0 or ep+1 == epochs)',
        "trace.append(dict(epoch=ep+1,negative_sha256=hashlib.sha256(ng[ep].tobytes()).hexdigest()))":
        "trace.append(dict(epoch=ep+1,negative_sha256=hashlib.sha256(ng[ep].tobytes()).hexdigest(),train_loss=float(np.mean(losses)),learning_rate=float(opt.param_groups[0]['lr']),train_seconds=times[-1]))",
        "'official model and HeaRT dataset configs; 20 rather than official 100 epochs'":
        "'official model and locked HeaRT dataset configs; fixed 100 epochs; discovery evaluation every five epochs; exploratory best-discovery also reported'",
        "'validation negatives and pooled CE/tie-averaged rank metrics shared; fixed epochs 5/20, no best-checkpoint selection'":
        "'validation negatives and pooled CE/tie-averaged rank metrics shared; fixed 5/20/100 checkpoints plus exploratory best-discovery selection reported separately'",
        "np.savez_compressed(dest/(f'validation_epoch{ep+1}'+('_smoke' if smoke else '')+'.npz'),positive=ps,negative=ns)":
        "np.savez_compressed(dest/(f'validation_epoch{ep+1}'+('_smoke' if smoke else '')+'.npz'),positive=ps,negative=ns)\n            best_epoch=max(curve,key=lambda e:(curve[e]['mrr'],-int(e)))\n            if best_epoch==str(ep+1):\n                checkpoint_path=dest/'best_discovery_exploratory.pt'\n                torch.save(dict(epoch=ep+1,model=m.state_dict(),predictor=score.state_dict(),optimizer=opt.state_dict(),scheduler=sched.state_dict(),selection_scope='already_observed_discovery_not_blind_confirmation',test_opened=False),checkpoint_path)",
    }
    for before, after in replacements.items():
        assert source.count(before) == 1, f'ADAPTER_SOURCE_CHANGED: {before}'
        source = source.replace(before, after)
    exec(compile(source, str(Path(__file__)), 'exec'), mod.__dict__)
    return mod


def finish(ds, seed, result):
    dest = OUTPUT / 'runtime/training' / ds / f'seed_{seed}'
    prior_path = OLD / 'runtime/training' / ds / f'seed_{seed}' / 'result.json'
    prior = json.loads(prior_path.read_text(encoding='utf8'))
    prefix = {}
    for ep in ('5', '20'):
        prefix[ep] = {metric: result['curve'][ep][metric] - prior['curve'][ep][metric]
                      for metric in result['curve'][ep]}
    assert result['trace'][:20] and all(
        current['negative_sha256'] == old['negative_sha256']
        for current, old in zip(result['trace'][:20], prior['trace'])), 'PREFIX_SCHEDULE_CHANGED'
    best = max(result['curve'], key=lambda e: (result['curve'][e]['mrr'], -int(e)))
    result.update({
        'task': 'LPFORMER_LOCKED_100EPOCH_BUDGET_DIAGNOSTIC',
        'fresh_start': True, 'resumed_from_checkpoint': False,
        'original_adapter_sha256': module.sha(OLD / 'run.py'),
        'budget_wrapper_sha256': module.sha(Path(__file__)),
        'old_result_sha256': module.sha(prior_path),
        'first20_metric_deltas_against_fast45': prefix,
        'first20_negative_schedule_exact': True,
        'exploratory_best_discovery': {'epoch': int(best), 'metrics': result['curve'][best],
            'selection_split': 'already_observed_discovery',
            'fresh_blind_confirmation': False},
        'comparison_warning': 'HeaRT recipe on shared uniform-20-negative discovery; not original official benchmark. Do not compare validation-selected LPFormer to fixed-epoch hosts as if selection rights were equal.',
        'sealed_confirmation_accessed': False,
    })
    module.write(dest / 'result.json', result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', choices=('cora', 'pubmed', 'citeseer'), required=True)
    parser.add_argument('--seed', type=int, choices=(0, 1, 2), required=True)
    args = parser.parse_args()
    module = load_adapter()
    output = finish(args.dataset, args.seed, module.train(args.dataset, args.seed, epochs=EPOCHS))
    print(json.dumps({'dataset': args.dataset, 'seed': args.seed, 'state': output['state'],
                      'final100': output['curve']['100'],
                      'best_discovery_exploratory': output['exploratory_best_discovery']}), flush=True)
