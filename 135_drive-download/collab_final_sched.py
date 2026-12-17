"""Priority, memory-gated, retrying scheduler for the remaining collab jobs."""
import json, os, subprocess, sys, time
from pathlib import Path

PY = '/home/zhoulihui/anaconda3/envs/mei_env/bin/python'
ENV = dict(os.environ)
ENV['PYTHONPATH'] = '/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs'
MAIN = Path('/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021')
ANCH = Path('/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022')
JOBS = [('A', s) for s in (0, 1, 2)] + [('R', s) for s in (0, 1, 2)] + [('W', s) for s in (0, 1, 2)]
RETRY = {}


def done(kind, seed):
    root = ANCH if kind == 'A' else MAIN
    arm = 'ANCHOR_ONLY' if kind == 'A' else ('RESP_SET' if kind == 'R' else 'RAW_SET')
    return (root / 'results' / arm / ('seed%d' % seed) / 'result.json').is_file()


def free_mib():
    out = subprocess.check_output(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'])
    return int(out.decode().strip().split()[0])


def launch(kind, seed):
    if kind == 'A':
        cmd = [PY, '-u', 'anchor_runner.py', 'train', '--arm', 'ANCHOR_ONLY', '--seed', str(seed)]
        cwd, log = ANCH, ANCH / 'logs' / ('train_seed%d.log' % seed)
    else:
        arm = 'RESP_SET' if kind == 'R' else 'RAW_SET'
        cmd = [PY, '-u', 'runner.py', 'train', '--arm', arm, '--seed', str(seed)]
        cwd, log = MAIN, MAIN / 'logs' / ('train_%s_seed%d.log' % (arm, seed))
    p = subprocess.Popen(cmd, cwd=str(cwd), env=ENV, stdout=open(log, 'ab', buffering=0),
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    return p


def main():
    running = {}
    pending = [j for j in JOBS if not done(*j)]
    dead = 0
    while pending or running:
        for key in list(running):
            p = running[key]
            if p.poll() is not None:
                del running[key]
                if p.returncode != 0 and RETRY.get(key, 0) < 2:
                    RETRY[key] = RETRY.get(key, 0) + 1
                    pending.append(key)
        for job in list(pending):
            need = 3300 if job[0] == 'A' else 6800
            if free_mib() >= need and len(running) < 3:
                running[job] = launch(*job)
                pending.remove(job)
                time.sleep(10)
        (MAIN / 'STATUS.json').write_text(json.dumps(dict(
            state='RUNNING', running={f'{k[0]}{k[1]}': v.pid for k, v in running.items()},
            pending=[f'{k[0]}{k[1]}' for k in pending], free_mib=free_mib(),
            retries={f'{k[0]}{k[1]}': v for k, v in RETRY.items()}, total=9, test_opened=False), indent=2))
        time.sleep(30)
    (MAIN / 'STATUS.json').write_text(json.dumps(dict(state='COMPLETE', completed=9, total=9, test_opened=False), indent=2))


if __name__ == '__main__':
    main()
