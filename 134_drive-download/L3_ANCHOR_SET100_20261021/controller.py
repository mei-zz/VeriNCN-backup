"""Sequential controller for the anchored-head validation experiment."""
import json, os, subprocess, sys, time, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ['M0', 'ANCHOR_ONLY', 'RESP_SET', 'ANCHOR_SET']
SEEDS = [0, 1, 2]


def write(name, obj):
    p = HERE / name
    p.parent.mkdir(exist_ok=True, parents=True)
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, indent=2))
    os.replace(tmp, p)


def done(arm, seed):
    return (HERE / 'results' / arm / ('seed%d' % seed) / 'result.json').is_file()


def run(cmd, log):
    env = dict(os.environ)
    p = subprocess.Popen([sys.executable, '-u', str(HERE / 'runner.py')] + cmd,
                         cwd=str(HERE), env=env,
                         stdout=open(HERE / 'logs' / log, 'ab', buffering=0),
                         stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL)
    return p


def main():
    for d in ['logs', 'results', 'smoke', 'cache', 'reports']:
        (HERE / d).mkdir(exist_ok=True)
    write('STATUS.json', dict(state='RUNNING', stage='SMOKE', test_opened=False))
    for arm in ARMS:
        p = run(['smoke', '--arm', arm, '--seed', '0'], 'smoke_%s.log' % arm)
        code = p.wait()
        sm = HERE / 'smoke' / arm / 'seed0' / 'SMOKE.json'
        if code != 0 or not sm.is_file():
            write('STATUS.json', dict(state='FAILED', stage='SMOKE', arm=arm, exit=code, test_opened=False))
            return
    smokes = {a: json.loads((HERE / 'smoke' / a / 'seed0' / 'SMOKE.json').read_text()) for a in ARMS}
    write('reports/PREFLIGHT.json', dict(state='PASS', smokes=smokes, test_opened=False))
    jobs = [(a, s) for a in ARMS for s in SEEDS]
    done_jobs = []
    for arm, seed in jobs:
        if done(arm, seed):
            done_jobs.append([arm, seed]); continue
        write('STATUS.json', dict(state='RUNNING', stage='TRAIN', arm=arm, seed=seed, completed=len(done_jobs), total=len(jobs), test_opened=False))
        p = run(['train', '--arm', arm, '--seed', str(seed)], 'train_%s_seed%d.log' % (arm, seed))
        if p.wait() != 0:
            write('STATUS.json', dict(state='FAILED', stage='TRAIN', arm=arm, seed=seed, completed=len(done_jobs), total=len(jobs), test_opened=False))
            return
        done_jobs.append([arm, seed])
    write('STATUS.json', dict(state='COMPLETE', completed=len(done_jobs), total=len(jobs), test_opened=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        write('STATUS.json', dict(state='FAILED', error=traceback.format_exc(), test_opened=False))
        raise
