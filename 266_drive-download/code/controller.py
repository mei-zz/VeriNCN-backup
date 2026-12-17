"""Controller for the validation-only SEAL baseline (3 datasets x 10 seeds)."""
import json
import os
import shutil
import subprocess
import sys
import time
import traceback

import seal_baseline as b

MAX_SECONDS = 8 * 3600
RESERVE_BYTES = 2 * 2**30
MIN_FREE_MIB = 2200
PER_JOB_MIB = 300
PLANNED = len(b.DATASETS) * len(b.SEEDS)
STARTED = time.time()


def write_status(state, **extra):
    payload = dict(state=state, pid=os.getpid(), planned=PLANNED, updated=time.time(),
                   test_accessed=False, validation_only=True, seconds=time.time() - STARTED)
    payload.update(extra)
    b.write(b.HERE / 'STATUS.json', payload)


def gpu_free():
    return int(subprocess.check_output(
        ['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], text=True
    ).strip().splitlines()[0])


def compute_apps():
    return subprocess.check_output(
        ['nvidia-smi', '--query-compute-apps=pid,process_name', '--format=csv,noheader'], text=True
    ).strip()


def run_logged(args, log_path):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open('ab') as stream:
        proc = subprocess.run(args, cwd=str(b.ROOT), stdout=stream, stderr=subprocess.STDOUT,
                              stdin=subprocess.DEVNULL)
    return proc.returncode


def preflight():
    b.verify()
    if compute_apps():
        raise RuntimeError('GPU_COMPUTE_APP_ACTIVE_BEFORE_LAUNCH')
    if gpu_free() < 4000:
        raise RuntimeError('INSUFFICIENT_GPU_MEMORY')
    if shutil.disk_usage(b.ROOT).free < RESERVE_BYTES:
        raise RuntimeError('INSUFFICIENT_DISK')
    write_status('PREPARING', stage='smoke_cora_1epoch')
    code = run_logged([sys.executable, '-u', str(b.HERE / 'seal_baseline.py'), 'smoke',
                       '--dataset', 'cora', '--seed', '0'],
                      b.HERE / 'logs' / 'smoke_cora_seed0.log')
    if code:
        raise RuntimeError('SMOKE_FAILED')
    row = b.read(b.HERE / 'smoke' / 'cora' / 'seed_0' / 'result.json')
    assert row['state'] == 'COMPLETE' and row['epochs'] == 1 and not row['test_accessed']
    return dict(smoke_state=row['state'], smoke_epochs=row['epochs'])


def main():
    global STARTED
    STARTED = time.time()
    (b.HERE / 'logs').mkdir(parents=True, exist_ok=True)
    write_status('PREPARING', stage='verify')
    try:
        smoke = preflight()
    except BaseException:
        write_status('FAILED', stage='preflight', traceback=traceback.format_exc())
        raise
    jobs = [dict(dataset=ds, seed=seed, state='QUEUED') for ds in b.DATASETS for seed in b.SEEDS]
    for job in jobs:
        if (b.HERE / 'training' / job['dataset'] / ('seed_' + str(job['seed'])) / 'result.json').exists():
            job['state'] = 'COMPLETE'
            job['finished'] = True
    active = []
    write_status('RUNNING', jobs=jobs, completed=sum(j['state'] == 'COMPLETE' for j in jobs), smoke=smoke)
    try:
        while any(j['state'] in ('QUEUED', 'RUNNING') for j in jobs):
            for item in list(active):
                proc, stream, job = item
                code = proc.poll()
                if code is not None:
                    stream.close()
                    active.remove(item)
                    job.update(state='COMPLETE' if code == 0 else 'FAILED', returncode=code, finished=time.time())
                    if code:
                        raise RuntimeError('SEAL_TRAIN_FAILED ' + json.dumps(
                            {k: job.get(k) for k in ('dataset', 'seed', 'log')}))
            if shutil.disk_usage(b.ROOT).free < RESERVE_BYTES:
                raise RuntimeError('DISK_RESERVE_REACHED')
            free = gpu_free()
            while len(active) < b.MAX_WORKERS and free > MIN_FREE_MIB:
                job = next((j for j in jobs if j['state'] == 'QUEUED'), None)
                if job is None:
                    break
                log = b.HERE / 'logs' / (job['dataset'] + '_s' + str(job['seed']) + '.log')
                stream = log.open('ab')
                cmd = [sys.executable, '-u', str(b.HERE / 'seal_baseline.py'), 'train',
                       '--dataset', job['dataset'], '--seed', str(job['seed']), '--epochs', '20']
                proc = subprocess.Popen(cmd, cwd=str(b.ROOT), stdin=subprocess.DEVNULL,
                                        stdout=stream, stderr=subprocess.STDOUT,
                                        start_new_session=True)
                job.update(state='RUNNING', pid=proc.pid, started=time.time(), log=str(log))
                active.append((proc, stream, job))
                free -= PER_JOB_MIB
            write_status('RUNNING', jobs=jobs, active=len(active),
                         completed=sum(j['state'] == 'COMPLETE' for j in jobs), smoke=smoke)
            if time.time() - STARTED > MAX_SECONDS:
                raise RuntimeError('EIGHT_HOUR_BUDGET_REACHED_NO_AUTO_EXTENSION')
            time.sleep(5)
        write_status('SUMMARIZING', jobs=jobs, completed=sum(j['state'] == 'COMPLETE' for j in jobs))
        result = b.summarize()
        write_status('COMPLETE', jobs=jobs, completed=len(result['records']), smoke=smoke,
                     result=str(b.HERE / 'reports' / 'RESULTS.json'))
    except BaseException:
        for proc, stream, job in active:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            stream.close()
        write_status('FAILED', jobs=jobs, traceback=traceback.format_exc(),
                     completed=sum(j['state'] == 'COMPLETE' for j in jobs))
        raise


if __name__ == '__main__':
    main()
