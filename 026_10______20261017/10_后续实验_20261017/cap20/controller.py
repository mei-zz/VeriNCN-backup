"""Controller for the 20-epoch, validation-only budget study."""
import json
import os
import shutil
import subprocess
import sys
import time
import traceback

import cap20_common as b

MAX_SECONDS = 2 * 3600
RESERVE_BYTES = 2 * 2**30
MIN_FREE_MIB = 2200
PER_JOB_MIB = 1400
PLANNED = len(b.DATASETS) * len(b.SEEDS) * len(b.ARMS)
PRIORITY = {'ROUTER_SHUFFLE_CONTEXT': 0, 'GLOBAL_CAP_CONTEXT': 1}


def write_status(state, **extra):
    payload = dict(state=state, pid=os.getpid(), planned=PLANNED, updated=time.time(),
                   test_accessed=False, new_split=False, seconds=time.time() - STARTED)
    payload.update(extra)
    b.f.write(b.HERE / 'STATUS.json', payload)


def gpu_free():
    text = subprocess.check_output(
        ['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'],
        text=True,
    ).strip().splitlines()[0]
    return int(text)


def compute_apps():
    return subprocess.check_output(
        ['nvidia-smi', '--query-compute-apps=pid,process_name', '--format=csv,noheader'],
        text=True,
    ).strip()


def run_logged(args, log_path):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open('ab') as stream:
        proc = subprocess.run(args, cwd=str(b.ROOT), stdout=stream, stderr=subprocess.STDOUT,
                              stdin=subprocess.DEVNULL)
    return proc.returncode


def smoke(ds, seed, arm):
    code = run_logged([sys.executable, '-u', str(b.HERE / 'runner.py'), 'smoke',
                       '--dataset', ds, '--seed', str(seed), '--arm', arm],
                      b.HERE / 'logs' / ('smoke_' + ds + '_s' + str(seed) + '_' + arm + '.log'))
    if code:
        raise RuntimeError('SMOKE_FAILED ' + ds + ' ' + str(seed) + ' ' + arm)
    row = b.f.read(b.train_path(ds, seed, arm, smoke=True) / 'result.json')
    p = row['parity']
    assert p['initial_hash_match'], 'SMOKE_INITIAL_HASH ' + arm
    assert p['schedule_first5_match'], 'SMOKE_SCHEDULE ' + arm
    assert p['first5_trace_match'], 'SMOKE_TRACE ' + arm
    if arm in b.REQUIRE_EPOCH5_VALIDATION:
        assert p['validation_epoch5_allclose'], 'SMOKE_EPOCH5_VALIDATION ' + arm
    return p


def preflight():
    b.verify_sources()
    b.prepare_references()
    code = run_logged([sys.executable, '-u', str(b.HERE / 'runner.py'), 'prepare'],
                      b.HERE / 'logs' / 'prepare.log')
    if code:
        raise RuntimeError('PREPARE_FAILED')
    ready = b.f.read(b.HERE / 'schedules' / 'READY.json')
    assert ready['state'] == 'COMPLETE'
    write_status('PREPARING', stage='smoke_tests', schedules=len(ready['schedules']))
    smoke_results = {}
    for arm in ('ROUTER_SHUFFLE_CONTEXT', 'GLOBAL_CAP_CONTEXT'):
        smoke_results[arm] = smoke('cora', 0, arm)
        write_status('PREPARING', stage='smoke_tests', smoke=smoke_results)
    assert not compute_apps(), 'GPU_COMPUTE_APP_ACTIVE_BEFORE_LAUNCH'
    if gpu_free() < 4000:
        raise RuntimeError('INSUFFICIENT_GPU_MEMORY')
    if shutil.disk_usage(b.ROOT).free < RESERVE_BYTES:
        raise RuntimeError('INSUFFICIENT_DISK')
    return smoke_results


def main():
    global STARTED
    STARTED = time.time()
    (b.HERE / 'logs').mkdir(parents=True, exist_ok=True)
    write_status('PREPARING', stage='verify_sources')
    try:
        smoke_results = preflight()
    except BaseException:
        write_status('FAILED', stage='preflight', traceback=traceback.format_exc())
        raise

    jobs = [dict(dataset=ds, seed=seed, arm=arm, state='QUEUED')
            for ds in b.DATASETS for seed in b.SEEDS for arm in b.ARMS]
    jobs.sort(key=lambda j: (PRIORITY[j['arm']], b.DATASETS.index(j['dataset']), j['seed']))
    for job in jobs:
        target = b.train_path(job['dataset'], job['seed'], job['arm']) / 'result.json'
        if target.exists():
            job['state'] = 'COMPLETE'
            job['finished'] = True
    active = []
    write_status('RUNNING', jobs=jobs, completed=sum(j['state'] == 'COMPLETE' for j in jobs),
                 smoke=smoke_results)
    try:
        while any(j['state'] in ('QUEUED', 'RUNNING') for j in jobs):
            for item in list(active):
                proc, stream, job = item
                code = proc.poll()
                if code is not None:
                    stream.close()
                    active.remove(item)
                    job.update(state='COMPLETE' if code == 0 else 'FAILED',
                               returncode=code, finished=time.time())
                    if code:
                        raise RuntimeError('TRAINING_FAILED ' + json.dumps(
                            {k: job.get(k) for k in ('dataset', 'seed', 'arm', 'log')}))
            if shutil.disk_usage(b.ROOT).free < RESERVE_BYTES:
                raise RuntimeError('DISK_RESERVE_REACHED')
            free = gpu_free()
            while len(active) < b.MAX_WORKERS and free > MIN_FREE_MIB:
                job = next((j for j in jobs if j['state'] == 'QUEUED'), None)
                if job is None:
                    break
                log = b.HERE / 'logs' / (job['dataset'] + '_s' + str(job['seed']) + '_' + job['arm'] + '.log')
                log.parent.mkdir(parents=True, exist_ok=True)
                stream = log.open('ab')
                cmd = [sys.executable, '-u', str(b.HERE / 'runner.py'), 'train',
                       '--dataset', job['dataset'], '--seed', str(job['seed']), '--arm', job['arm']]
                proc = subprocess.Popen(cmd, cwd=str(b.ROOT), stdin=subprocess.DEVNULL,
                                        stdout=stream, stderr=subprocess.STDOUT,
                                        start_new_session=True)
                job.update(state='RUNNING', pid=proc.pid, started=time.time(), log=str(log))
                active.append((proc, stream, job))
                free -= PER_JOB_MIB
            write_status('RUNNING', jobs=jobs, active=len(active),
                         completed=sum(j['state'] == 'COMPLETE' for j in jobs),
                         smoke=smoke_results)
            if time.time() - STARTED > MAX_SECONDS:
                raise RuntimeError('THREE_HOUR_BUDGET_REACHED_NO_AUTO_EXTENSION')
            time.sleep(2)
        write_status('SUMMARIZING', jobs=jobs, completed=sum(j['state'] == 'COMPLETE' for j in jobs))
        result = b.summarize()
        write_status('COMPLETE', jobs=jobs, completed=len(result['records']),
                     smoke=smoke_results, result=str(b.REPORTS / 'RESULTS.json'))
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
