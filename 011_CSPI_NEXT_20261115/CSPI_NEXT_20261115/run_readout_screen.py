"""Sequential seed0 readout screen on frozen hosts. No test."""
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path('/home/zhoulihui/cspi_next_20261115')
PY = '/home/zhoulihui/anaconda3/envs/mei_env/bin/python'
HOSTS = ['e20', 'e200']
DATASETS = ['Cora', 'Citeseer', 'Pubmed']
KINDS = ['none', 'summary', 'mlp', 'unary', 'real', 'shuffled']
status = {}
for host in HOSTS:
    for ds in DATASETS:
        for kind in KINDS:
            key = f'{host}/{ds}/{kind}'
            out = ROOT / 'runs' / 'screen' / host / f'{ds}_{kind}'
            if (out / 'summary.json').exists():
                status[key] = 'SKIP'
                continue
            cmd = [PY, str(ROOT / 'fit_rtcre.py'), '--cache', str(ROOT / 'cache' / host / f'{ds}_s0'),
                   '--kind', kind, '--epochs', '20', '--run', str(out)]
            t = time.time()
            with (ROOT / 'screen.log').open('a') as log:
                log.write('RUN ' + key + '\n'); log.flush()
                r = subprocess.run(cmd, stdout=log, stderr=log)
            status[key] = dict(exit=r.returncode, seconds=time.time() - t)
            (ROOT / 'SCREEN_STATUS.json').write_text(json.dumps(status, indent=2))
            if r.returncode != 0:
                print('FAIL', key, flush=True)
            else:
                print('OK', key, round(time.time() - t, 2), flush=True)
print('SCREEN_DONE', flush=True)
