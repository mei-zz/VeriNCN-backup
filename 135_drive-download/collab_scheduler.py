"""Two-slot collab scheduler: one M0 slot + one bank-arm slot, memory-gated."""
import json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE / 'logs'
ARMS_BANK = ['RESP_SET', 'RAW_SET']
SEEDS = [0, 1, 2]


def write(name, obj):
    p = HERE / name
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, indent=2))
    os.replace(tmp, p)


def done(arm, seed):
    return (HERE / 'results' / arm / ('seed%d' % seed) / 'result.json').is_file()


def free_mib():
    out = subprocess.check_output(
        ['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'])
    return int(out.decode().strip().split()[0])


def launch(arm, seed):
    return subprocess.Popen(
        [sys.executable, '-u', 'runner.py', 'train', '--arm', arm, '--seed', str(seed)],
        cwd=str(HERE),
        stdout=open(LOG / ('train_%s_seed%d.log' % (arm, seed)), 'ab', buffering=0),
        stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)


def main():
    LOG.mkdir(exist_ok=True)
    pending_m0 = [s for s in SEEDS if not done('M0', s)]
    pending_bank = [(a, s) for a in ARMS_BANK for s in SEEDS if not done(a, s)]
    running = {}  # slot -> (proc, arm, seed)
    while pending_m0 or pending_bank or running:
        for slot in ('M0', 'BANK'):
            if slot in running:
                p, arm, seed = running[slot]
                if p.poll() is not None:
                    if p.returncode != 0:
                        write('STATUS.json', dict(state='FAILED', arm=arm, seed=seed,
                                                  code=p.returncode, test_opened=False))
                        return
                    del running[slot]
        if 'M0' not in running and pending_m0:
            seed = pending_m0.pop(0)
            running['M0'] = (launch('M0', seed), 'M0', seed)
        if 'BANK' not in running and pending_bank and free_mib() > 8500:
            arm, seed = pending_bank.pop(0)
            running['BANK'] = (launch(arm, seed), arm, seed)
            time.sleep(10)
        write('STATUS.json', dict(state='RUNNING', running={k: [v[1], v[2]] for k, v in running.items()},
                                  pending_m0=pending_m0, pending_bank=pending_bank,
                                  completed=9 - len(pending_m0) - len(pending_bank) - len(running),
                                  total=9, free_mib=free_mib(), test_opened=False))
        time.sleep(30)
    write('STATUS.json', dict(state='COMPLETE', completed=9, total=9, test_opened=False))


if __name__ == '__main__':
    main()
