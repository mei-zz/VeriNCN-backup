"""Bounded, resumable four-worker screen. Never evaluates test or starts a new variant."""
import os
os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
import csv
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import numpy as np

HERE = Path(__file__).resolve().parent
DATASETS = ('cora', 'pubmed', 'citeseer')
METRICS = ('mrr', 'ce', 'hits10', 'hits20', 'auc', 'ap')
CONTROLS = ('ORIGINAL_FULL', 'G_RICH', 'G_CROSS', 'G_SUM', 'G_SHUFFLE', 'G_DUP_GRAPH')


def write(path, obj):
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False), encoding='utf8')
    os.replace(tmp, path)


def finished(ds, seed):
    path = HERE / 'results' / ds / ('seed_' + str(seed)) / 'result.json'
    return path.is_file() and json.loads(path.read_text()).get('state') == 'COMPLETE'


def phase(seeds, name):
    queue = [(ds, seed) for seed in seeds for ds in DATASETS if not finished(ds, seed)]
    active = []
    while queue or active:
        # At most four processes; frozen-feature extraction and gate training overlap.
        while queue and len(active) < 4:
            free_gpu=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free',
                '--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
            if free_gpu < 3072:
                if not active:
                    raise RuntimeError('GPU_MEMORY: less than3GiB before worker admission')
                break
            free = shutil.disk_usage(HERE).free
            if free < 2 * 2**30 + 25 * 2**20:
                raise RuntimeError('DISK_RESERVE: refuse more work below 2GiB+25MiB')
            ds, seed = queue.pop(0)
            log = open(HERE / 'logs' / (ds + '_' + str(seed) + '.log'), 'a')
            p = subprocess.Popen([sys.executable, '-u', str(HERE/'runner.py'), 'run',
                                   '--dataset', ds, '--seed', str(seed)], stdout=log, stderr=subprocess.STDOUT)
            active.append((p, ds, seed, log))
        for item in tuple(active):
            p, ds, seed, log = item
            code = p.poll()
            if code is not None:
                log.close()
                active.remove(item)
                if code != 0 or not finished(ds, seed):
                    for other, _, _, _ in active:
                        other.terminate()
                    for other, _, _, handle in active:
                        other.wait(timeout=30)
                        handle.close()
                    raise RuntimeError('WORKER_FAILED %s seed%s exit%s; see its log' % (ds, seed, code))
        write(HERE/'STATUS.json', dict(state='RUNNING', phase=name, pending=len(queue),
              active=[dict(dataset=d, seed=s, pid=p.pid) for p,d,s,_ in active],
              completed=sum(finished(d,s) for d in DATASETS for s in range(10)), test_opened=False))
        if active or queue:
            time.sleep(3)


def collect(seeds, label):
    records = {}
    rows = []
    for ds in DATASETS:
        records[ds] = []
        for seed in seeds:
            row = json.loads((HERE/'results'/ds/('seed_'+str(seed))/'result.json').read_text())
            records[ds].append(row)
            for name, item in row['arms'].items():
                rows.append(dict(dataset=ds, seed=seed, arm=name, **item['metrics']))
    with (HERE/'reports'/('ALL_PER_SEED_'+label+'.csv')).open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['dataset', 'seed', 'arm'] + list(METRICS))
        writer.writeheader()
        writer.writerows(rows)
    contrasts = []
    for ds in DATASETS:
        for control in CONTROLS:
            dsrecords = records[ds]
            mrr = np.array([r['arms']['G_CONTRAST']['metrics']['mrr'] - r['arms'][control]['metrics']['mrr'] for r in dsrecords])
            signs = np.array(list(itertools.product((-1,1), repeat=len(mrr))))
            p = float((np.abs((signs*mrr).mean(1)) >= abs(mrr.mean())-1e-14).mean())
            rng = np.random.RandomState(20261019)
            boot = mrr[rng.randint(0, len(mrr), size=(10000,len(mrr)))].mean(1)
            differences={k:float(np.mean([r['arms']['G_CONTRAST']['metrics'][k]-r['arms'][control]['metrics'][k] for r in dsrecords])) for k in METRICS}
            contrasts.append(dict(dataset=ds, control=control, mean=float(mrr.mean()),
                per_seed=mrr.tolist(), wins=int((mrr>0).sum()), n=len(mrr), exact_p=p,
                ci95=np.quantile(boot,[.025,.975]).tolist(), metric_mean_differences=differences))
    order = sorted(range(len(contrasts)), key=lambda i: contrasts[i]['exact_p'])
    adjusted=0.0
    for rank, i in enumerate(order):
        adjusted=max(adjusted,min(1.0,(len(order)-rank)*contrasts[i]['exact_p']))
        contrasts[i]['holm_p_18'] = adjusted
    out = dict(label=label, seeds=list(seeds), comparison_family='6 contrasts x 3 datasets = 18; current adaptive screening, not blind replication',
               contrasts=contrasts, metrics={d:{arm:{k:dict(mean=float(np.mean([r['arms'][arm]['metrics'][k] for r in records[d]])),
               sd=float(np.std([r['arms'][arm]['metrics'][k] for r in records[d]],ddof=1))) for k in METRICS}
               for arm in records[d][0]['arms']} for d in DATASETS}, test_opened=False)
    write(HERE/'reports'/('RESULTS_'+label+'.json'),out)
    return out


def main():
    (HERE/'logs').mkdir(exist_ok=True)
    (HERE/'reports').mkdir(exist_ok=True)
    for ds in DATASETS:
        subprocess.run([sys.executable,str(HERE/'runner.py'),'precheck','--dataset',ds],check=True)
    phase(range(3), 'A_SEEDS_0_2')
    first=collect(range(3),'PHASE_A')
    qualifying=[]
    for ds in DATASETS:
        delta={x['control']:x for x in first['contrasts'] if x['dataset']==ds}
        if (delta['G_RICH']['mean'] >= .001 and delta['G_RICH']['wins'] >= 2
            and delta['G_CROSS']['mean'] > 0 and delta['G_CROSS']['wins'] >= 2
            and delta['G_SUM']['mean'] > 0 and delta['G_SUM']['wins'] >= 2
            and delta['G_SHUFFLE']['mean'] > 0 and delta['ORIGINAL_FULL']['mean'] > 0):
            qualifying.append(ds)
    write(HERE/'reports/PROMOTION.json',dict(qualifying_datasets=qualifying,
          rule='same frozen candidate, no tuning; at least one qualifying dataset triggers seeds3-9 on all three',
          new_split=False, test_opened=False))
    if qualifying:
        phase(range(3,10),'B_SEEDS_3_9')
        final=collect(range(10),'ALL_10')
        collect(range(3,10),'NEW_SEEDS_3_9')
    else:
        final=first
    lines=['# L2 neighborhood-semantic-conditioned fusion — validation report',
           'Frozen NCNC+L3 host and R/G/P experts from full20. Only post-hoc gates trained. No test accessed.',
           'PhaseA qualification: '+str(qualifying),
           '|Dataset|CONTRAST-gate minus control|MRR delta|Wins|95% paired CI|Holm18|',
           '|---|---|---:|---:|---|---:|']
    for x in final['contrasts']:
        lines.append('|%s|%s|%+.6f|%s/%s|[%+.6f,%+.6f]|%.6f|'%(x['dataset'],x['control'],x['mean'],x['wins'],x['n'],*x['ci95'],x['holm_p_18']))
    lines += ['', '## Interpretation boundary',
        'Positive results retain an L2 extension lead, not proof of first-ever semantic gating. Require comparison with rich-input, cross, sum, shuffled and G/G/P controls. No null or support mask is used.',
        'Gate monitoring reuses the pre-existing training-pool90/10 mask. The frozen host saw those labels; this is not out-of-fold stacking or a fresh blind experiment.',
        'No end-to-end retraining, no new test, no manuscript change. If PhaseA fails, stop this exact candidate; preserve all results rather than automatically generating variants.']
    (HERE/'reports/FINAL_REPORT.md').write_text('\n\n'.join(lines),encoding='utf8')
    write(HERE/'STATUS.json',dict(state='COMPLETE',phase_b_run=bool(qualifying),
          qualifying_datasets=qualifying, completed=sum(finished(d,s) for d in DATASETS for s in range(10)),
          final_seed_count=10 if qualifying else 3,test_opened=False, next_step='USER_RESEARCH_REVIEW'))


if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        write(HERE/'STATUS.json',dict(state='FAILED',error=str(exc),test_opened=False))
        raise
