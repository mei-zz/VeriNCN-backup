import json, glob, subprocess, os, time

A = '/home/zhoulihui/DCDLP_MAIN/L3_ANCHOR_SET100_20261021'
C = '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021'
print('TIME', time.strftime('%H:%M:%S'))
print('--- ANCHOR status ---')
try:
    print(json.load(open(A + '/STATUS.json')))
except Exception as e:
    print(e)
rows = {}
for p in sorted(glob.glob(A + '/results/*/seed*/result.json')):
    d = json.load(open(p)); v = d['validation']['100']; arm = p.split('/')[-3]; seed = p.split('/')[-2]
    rows.setdefault(arm, {})[seed] = {k: round(v[k], 5) for k in ('mrr', 'ap', 'auc', 'ce') if k in v}
for arm in rows:
    print('ANCHOR', arm, rows[arm])
print('--- COLLAB ---')
try:
    s = json.load(open(C + '/STATUS.json'))
    print({k: s[k] for k in s if k in ('state', 'completed', 'running', 'pending_m0', 'pending_bank')})
except Exception as e:
    print(e)
for p in sorted(glob.glob(C + '/results/*/seed*/progress.json')):
    d = json.load(open(p))
    print('COLLAB', p.split('/')[-3], p.split('/')[-2], 'epoch', d.get('epoch'), 'loss', round(d.get('loss', 0), 5), 'val', list(d.get('validation', {}).keys())[-1:] )
print('--- GPU ---')
print(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used,memory.free,utilization.gpu', '--format=csv,noheader']).decode().strip())
