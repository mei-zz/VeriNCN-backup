"""Hard-negative readout screen on strong host (Cora/Citeseer seeds0-2)."""
import subprocess
from pathlib import Path
ROOT = Path('/home/zhoulihui/cspi_next_20261115')
PY = '/home/zhoulihui/anaconda3/envs/mei_env/bin/python'
for ds in ['Cora', 'Citeseer']:
    for seed in [0, 1, 2]:
        for kind in ['unary', 'real', 'shuffled']:
            out = ROOT / 'runs' / 'hard' / 'e200' / f'{ds}_s{seed}_{kind}'
            if (out / 'summary.json').exists():
                print('SKIP', out, flush=True); continue
            cmd = [PY, str(ROOT / 'fit_rtcre.py'), '--cache', str(ROOT / 'cache' / 'e200' / f'{ds}_s{seed}'),
                   '--kind', kind, '--epochs', '20', '--hard', '--run', str(out)]
            with (ROOT / 'hard.log').open('a') as log:
                log.write('RUN ' + str(out) + '\n'); log.flush()
                r = subprocess.run(cmd, stdout=log, stderr=log)
            print('OK' if r.returncode == 0 else 'FAIL', out, flush=True)
print('HARD_DONE', flush=True)
