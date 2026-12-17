"""Controller for the one-pass 20-epoch test scoring."""
import json
import os
import shutil
import subprocess
import sys
import time
import traceback

import test20_common as b

MAX_SECONDS = 3 * 3600
RESERVE_BYTES = 2 * 2**30
MIN_FREE_MIB = 2200
PER_JOB_MIB = 1400
PLANNED = len(b.DATASETS) * len(b.SEEDS) * len(b.ARMS)
PRIORITY = {arm: i for i, arm in enumerate(b.ARMS)}


def write_status(state, **extra):
    payload = dict(state=state, pid=os.getpid(), planned=PLANNED, updated=time.time(),
                   test_accessed=True, test_reuse=True, no_selection=True,
                   seconds=time.time() - STARTED)
    payload.update(extra)
    b.f.write(b.HERE / 'STATUS.json', payload)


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


def smoke(ds, seed, arm):
    code = run_logged([sys.executable, '-u', str(b.HERE / 'runner.py'), 'smoke',
                       '--dataset', ds, '--seed', str(seed), '--arm', arm],
                      b.HERE / 'logs' / ('smoke_' + ds + '_s' + str(seed) + '_' + arm + '.log'))
    if code:
        raise RuntimeError('SMOKE_FAILED ' + ds + ' ' + str(seed) + ' ' + arm)
    row = b.f.read(b.dest(ds, seed, arm, smoke=True) / 'result.json')
    assert row['test_scored'] and row['test_accessed']
    return {k: row['test'][k] for k in ('mrr', 'ce', 'hits10', 'hits20', 'auc', 'ap')}


def preflight():
    b.verify_sources()
    b.build_manifest()
    assert not compute_apps(), 'GPU_COMPUTE_APP_ACTIVE_BEFORE_LAUNCH'
    if gpu_free() < 4000:
        raise RuntimeError('INSUFFICIENT_GPU_MEMORY')
    if shutil.disk_usage(b.ROOT).free < RESERVE_BYTES:
        raise RuntimeError('INSUFFICIENT_DISK')
    write_status('PREPARING', stage='smoke_tests')
    results = {}
    for arm in ('D_CONTEXT', 'FIXED_CONTEXT', 'COUNT_CONTEXT',
                'ROUTER_SHUFFLE_CONTEXT', 'GLOBAL_CAP_CONTEXT'):
        results[arm] = smoke('cora', 0, arm)
        write_status('PREPARING', stage='smoke_tests', smoke=results)
    return results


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
        if (b.dest(job['dataset'], job['seed'], job['arm']) / 'result.json').exists():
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
                        raise RuntimeError('SCORING_FAILED ' + json.dumps(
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
                cmd = [sys.executable, '-u', str(b.HERE / 'runner.py'), 'score',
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
