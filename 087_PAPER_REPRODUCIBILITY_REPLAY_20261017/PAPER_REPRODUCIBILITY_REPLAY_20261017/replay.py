"""Two sequential, train-only diagnostic replays; no evaluation or model edits."""
import argparse
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORIGINAL = ROOT / 'PAPER_FAST_TRACK_20261016/lpformer'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2), encoding='utf8')
    os.replace(tmp, path)


def worker(repeat):
    import numpy as np
    import torch
    sys.path.insert(0, str(ORIGINAL))
    spec = importlib.util.spec_from_file_location('original_lpformer', ORIGINAL / 'run.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    output = HERE / 'runtime' / f'replay_{repeat}'
    assert not output.exists(), 'NO_OVERWRITE_EXISTING_REPLAY'
    output.mkdir(parents=True)

    def train_only(ds):
        assert ds == 'cora'
        with np.load(mod.BASE / 'common_inputs' / f'{ds}.npz', allow_pickle=False) as z:
            assert set(z.files) == {'x', 'train', 'valid_pos', 'valid_neg'}
            # Neither discovery array is materialized.
            return {k: z[k].copy() for k in ('x', 'train')}

    old_globals = dict(mod.__dict__)
    old_globals['inputs'] = train_only
    old_prepare = types.FunctionType(mod.prepare.__code__, old_globals, 'prepare')

    def prepared_only(ds):
        cache = ORIGINAL / 'runtime/cache' / ds
        assert (cache / 'READY.json').is_file() and (cache / 'ppr.pt').is_file()
        return old_prepare(ds)

    mod.prepare = prepared_only
    mod.load_data = types.FunctionType(mod.load_data.__code__, old_globals, 'load_data')
    mod.HERE = output
    old_sha = mod.sha
    mod.sha = lambda p: old_sha(ORIGINAL / 'compatibility.py' if Path(p) == output / 'compatibility.py' else p)
    records = []
    orders = []

    def tensor_hash(tensor):
        return hashlib.sha256(tensor.detach().cpu().contiguous().numpy().tobytes()).hexdigest()

    def snapshot(model, scorer, label):
        state = {}
        for prefix, net in (('model', model), ('scorer', scorer)):
            state.update({prefix + '.' + k: v.detach().cpu().contiguous().clone()
                          for k, v in net.state_dict().items()})
        torch.save(state, output / (label + '.pt'))
        records.append(dict(label=label,
                            tensors={k: tensor_hash(v) for k, v in state.items()},
                            cpu_rng=tensor_hash(torch.get_rng_state()),
                            cuda_rng=tensor_hash(torch.cuda.get_rng_state()),
                            numpy_rng=hashlib.sha256(repr(np.random.get_state()).encode()).hexdigest(),
                            python_rng=hashlib.sha256(repr(mod.random.getstate()).encode()).hexdigest()))
        write(output / 'snapshots.json', dict(snapshots=records, orders=orders))

    def order_snapshot(order, epoch):
        orders.append(dict(epoch=epoch, sha256=tensor_hash(order)))

    source = inspect.getsource(mod.train)
    replacements = {
        "    for ep in range(epochs):":
        "    audit_snapshot(m,score,'initial')\n    for ep in range(epochs):",
        "        for bi in range(0,len(tr),c['batch']):":
        "        audit_order(order,ep+1)\n        for bi in range(0,len(tr),c['batch']):",
        "        sched.step();times.append(time.time()-epstart)":
        "            if ep==0 and bi==0:audit_snapshot(m,score,'first_step')\n        sched.step();times.append(time.time()-epstart)\n        audit_snapshot(m,score,'epoch_'+str(ep+1))",
        '        if smoke or ep+1 in (5,20,epochs):': '        if False: # Evaluation deliberately disabled for this diagnostic.',
    }
    for before, after in replacements.items():
        assert source.count(before) == 1, 'ORIGINAL_TRAIN_SOURCE_CHANGED'
        source = source.replace(before, after)
    mod.audit_snapshot = snapshot
    mod.audit_order = order_snapshot
    exec(compile(source, str(Path(__file__)), 'exec'), mod.__dict__)
    result = mod.train('cora', 0, epochs=5)
    assert result['curve'] == {}
    write(output / 'REPLAY_AUDIT.json', dict(
        repeat=repeat, task='TRAINING_TRAJECTORY_DIAGNOSTIC',
        source_train_sha256=hashlib.sha256(inspect.getsource(old_globals['train']).encode()).hexdigest(),
        source_file_sha256=digest(ORIGINAL / 'run.py'),
        instrumentation_sha256=digest(Path(__file__)),
        ppr_sha256=digest(ORIGINAL / 'runtime/cache/cora/ppr.pt'),
        torch_version=torch.__version__, cuda_version=torch.version.cuda,
        deterministic_algorithms=torch.are_deterministic_algorithms_enabled(),
        cudnn_deterministic=torch.backends.cudnn.deterministic,
        snapshots=records, orders=orders, negative_schedule=result['trace'],
        validation_arrays_materialized=False, validation_scored=False,
        historical_test_accessed=False, sealed_accessed=False,
        architecture_modified=False, optimizer_modified=False,
        input_sha256=result['input_sha256'], config=result['config']))


def finish():
    import torch
    audits = [json.loads((HERE / 'runtime' / f'replay_{i}' / 'REPLAY_AUDIT.json').read_text()) for i in (0, 1)]
    matches = {k: audits[0][k] == audits[1][k] for k in
               ('config', 'input_sha256', 'ppr_sha256', 'source_file_sha256', 'orders', 'negative_schedule')}
    rows = []
    for a, b in zip(audits[0]['snapshots'], audits[1]['snapshots']):
        assert a['label'] == b['label']
        label = a['label']
        s0, s1 = [torch.load(HERE / 'runtime' / f'replay_{i}' / (label + '.pt'),
                            map_location='cpu', weights_only=True) for i in (0, 1)]
        assert s0.keys() == s1.keys()
        changed = [k for k in s0 if not torch.equal(s0[k], s1[k])]
        max_abs = max((float((s0[k].double() - s1[k].double()).abs().max())
                       for k in changed), default=0.)
        rows.append(dict(label=label, tensors_exact=not changed, changed_tensors=len(changed),
                         max_absolute_difference=max_abs,
                         rng_states_equal=all(a[k] == b[k] for k in
                                              ('cpu_rng', 'cuda_rng', 'numpy_rng', 'python_rng'))))
    initial = rows[0]['tensors_exact']
    drift = any(not r['tensors_exact'] for r in rows[1:])
    decision = ('SAME_STATE_TRAJECTORY_DRIFT_REPRODUCED' if initial and all(matches.values()) and drift
                else 'NO_TRAJECTORY_DRIFT_REPRODUCED' if initial and all(matches.values())
                else 'INPUT_OR_INITIAL_STATE_MISMATCH')
    result = dict(state='COMPLETE', decision=decision, matches=matches, snapshots=rows,
                  historical_cause_proved=False, historical_test_accessed=False,
                  validation_scored=False, sealed_accessed=False,
                  diagnostic_training_runs=2, epochs_each=5,
                  method_modified=False, novelty_claim=False,
                  interpretation='A current-process replay can demonstrate non-bitwise repeatability, but cannot prove the cause of historical metric drift or validate baseline competitiveness.')
    write(HERE / 'runtime' / 'RESULT.json', result)
    return result


def controller():
    started = time.time()
    status = HERE / 'runtime' / 'STATUS.json'
    write(status, dict(state='RUNNING', pid=os.getpid(), started=started, completed=0))
    try:
        for repeat in (0, 1):
            with (HERE / 'runtime' / f'replay_{repeat}.log').open('w') as log:
                proc = subprocess.Popen([sys.executable, '-u', str(Path(__file__)), '--repeat', str(repeat)], stdout=log, stderr=subprocess.STDOUT)
                write(status, dict(state='RUNNING', pid=os.getpid(), worker_pid=proc.pid,
                                   active_repeat=repeat, completed=repeat, started=started))
                code = proc.wait(timeout=120)
                assert code == 0, f'REPLAY_{repeat}_EXIT_{code}'
        finish()
        write(status, dict(state='COMPLETE', completed=2, elapsed=time.time()-started))
    except Exception as exc:
        if 'proc' in locals() and proc.poll() is None:
            proc.kill()
            proc.wait()
        write(status, dict(state='FAILED', error=str(exc), elapsed=time.time()-started))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repeat', type=int, choices=(0, 1))
    args = parser.parse_args()
    if args.repeat is None:
        controller()
    else:
        worker(args.repeat)
