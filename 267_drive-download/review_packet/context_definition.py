"""Exploratory context-centering screen. Prior architectures/results are read-only."""
import os
for _name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_name, '2')
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback
import types
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FAST = ROOT / 'PAPER_FAST_TRACK_20261016'
OUT = ROOT / 'result/innovation3/CONTEXT_CONTRAST_20261017'
ARMS = ('COS', 'MEAN', 'CROSS', 'CONTRAST', 'SHUFFLE')
DATASETS = ('cora', 'pubmed', 'citeseer')


def ah(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False), encoding='utf8')
    os.replace(tmp, path)


def input_arrays(ds, train_only=False):
    with np.load(FAST / 'common_inputs' / (ds + '.npz'), allow_pickle=False) as z:
        assert set(z.files) == {'x', 'train', 'valid_pos', 'valid_neg'}
        return {k: z[k].copy() for k in (('x', 'train') if train_only else z.files)}


def contexts(a):
    from scipy.sparse import csr_matrix
    x = a['x'].astype(np.float64)
    x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)
    n = len(x)
    tr = a['train']
    u, v = tr[:, 0], tr[:, 1]
    graph = csr_matrix((np.ones(2*len(tr)), (np.r_[u, v], np.r_[v, u])), shape=(n, n))
    graph.sum_duplicates()
    graph.data[:] = 1
    graph.eliminate_zeros()
    return x, graph @ x, np.diff(graph.indptr), np.sort(u*n+v), graph


def features(keys, x, sums, degrees, edgekeys):
    n = len(x)
    # Training pairs are canonicalized independently of input ordering.
    output = np.empty((len(keys), 5), dtype=np.float32)
    for start in range(0, len(keys), 1024):
        keys_here = keys[start:start+1024]
        u, v = keys_here//n, keys_here % n
        exists = np.isin(keys_here, edgekeys)
        xu, xv = x[u], x[v]
        mu = sums[u] - exists[:, None] * xv
        mv = sums[v] - exists[:, None] * xu
        mu[(degrees[u]-exists) == 0] = 0
        mv[(degrees[v]-exists) == 0] = 0
        mu /= np.maximum(np.linalg.norm(mu, axis=1, keepdims=True), 1e-12)
        mv /= np.maximum(np.linalg.norm(mv, axis=1, keepdims=True), 1e-12)
        cos = np.einsum('ij,ij->i', xu, xv)
        mean = np.einsum('ij,ij->i', mu, mv)
        cross = .5*(np.einsum('ij,ij->i', xu, mv)+np.einsum('ij,ij->i', xv, mu))
        self_match = .5*(np.einsum('ij,ij->i', xu, mu)+np.einsum('ij,ij->i', xv, mv))
        contrast = cross-self_match
        output[start:start+len(u)] = np.column_stack((cos, mean, cross, self_match, contrast))
    assert np.isfinite(output).all()
    return output


def toy_audit():
    a = dict(x=np.array([[1., 0.], [0., 1.], [1., 1.], [1., -1.]]),
             train=np.array([[0, 1], [0, 2], [1, 3]], dtype=np.int64))
    x, sums, degree, edgekeys, graph = contexts(a)
    n = len(x)
    errors = []
    for u in range(n):
        for v in range(u+1, n):
            key = np.array([u*n+v])
            fast = features(key, x, sums, degree, edgekeys)[0]
            neighbors = [set(graph.getrow(w).indices.tolist()) for w in (u, v)]
            neighbors[0].discard(v)
            neighbors[1].discard(u)
            means = []
            for ns in neighbors:
                z = x[list(ns)].sum(0) if ns else np.zeros(x.shape[1])
                means.append(z/max(np.linalg.norm(z), 1e-12))
            mu, mv = means
            direct = x[u] @ x[v]
            rawcross = (x[u]@mv+x[v]@mu)/2
            own = (x[u]@mu+x[v]@mv)/2
            expected = np.array([direct, mu@mv, rawcross, own, rawcross-own])
            assert np.allclose(fast, expected, atol=1e-7)
            # Independent reverse-endpoint evaluation and algebraic identity.
            reverse = ((x[v]@mu+x[u]@mv)-(x[v]@mv+x[u]@mu))/2
            assert abs(reverse-expected[-1]) < 1e-12
            assert abs(expected[-1]+(x[u]-x[v])@(mu-mv)/2) < 1e-12
            if graph[u, v]:
                b = dict(x=a['x'], train=np.asarray([e for e in a['train'] if set(e) != {u, v}], dtype=np.int64).reshape(-1, 2))
                xx, ss, dd, kk, _ = contexts(b)
                masked = features(key, xx, ss, dd, kk)[0]
                assert np.allclose(fast, masked, atol=1e-7), 'TARGET_MASK_ERROR'
            errors.append(float(np.max(np.abs(fast-expected))))
    result = dict(state='PASS', cases=len(errors), max_error=max(errors),
                  target_masking=True, endpoint_swap=True, finite_empty_neighborhood=True,
                  identity='contrast=-0.5*(x_u-x_v) dot (m_u-m_v)')
    write(OUT / 'TOY_SANITY.json', result)
    return result


def prepare(ds):
    started = time.time()
    a = input_arrays(ds, train_only=True)
    # Ensure any training-array ordering is immaterial to target deletion.
    a['train'] = np.sort(a['train'], axis=1)
    x, sums, degree, edgekeys, graph = contexts(a)
    summaries = {}
    for split in ('train', 'valid'):
        cached = FAST / 'host_cache/data' / ds / (split + '_features.npz')
        with np.load(cached, allow_pickle=False) as z:
            keys = z['keys'].copy()
            freq = z['frequency'].copy()
        # Validation candidates occur once and the frozen cache uses one column;
        # training stores have one schedule-frequency column per optimizer seed.
        if split == 'valid':
            assert freq.shape == (len(keys), 1)
            freq = np.repeat(freq, 3, axis=1)
        else:
            assert freq.shape == (len(keys), 3)
        raw = features(keys, x, sums, degree, edgekeys)
        u, v = keys//len(x), keys % len(x)
        isedge = np.isin(keys, edgekeys)
        lo = np.minimum(degree[u]-isedge, degree[v]-isedge)
        hi = np.maximum(degree[u]-isedge, degree[v]-isedge)
        # Fixed buckets, with no use of labels. All donor features keep endpoint COS.
        cos_bucket = np.floor(np.clip(raw[:, 0], -1, 1)*4).astype(np.int64)
        buckets = np.column_stack((np.minimum(np.floor(np.log2(lo+1)), 6),
                                   np.minimum(np.floor(np.log2(hi+1)), 6), cos_bucket)).astype(np.int64)
        _, group = np.unique(buckets, axis=0, return_inverse=True)
        order = np.argsort(group, kind='stable')
        bounds = np.r_[0, 1+np.flatnonzero(np.diff(group[order])), len(order)]
        rng = np.random.RandomState(20261017+DATASETS.index(ds)*10+(split == 'valid'))
        donor = np.arange(len(keys))
        for l, r in zip(bounds[:-1], bounds[1:]):
            idx = order[l:r]
            donor[idx] = rng.permutation(idx)
        assert np.array_equal(np.sort(donor), np.arange(len(keys)))
        assert np.array_equal(buckets, buckets[donor])
        changed = np.abs(raw[:, 4]-raw[donor, 4]) > 1e-7
        dest = HERE / 'cache' / ds / (split + '.npz')
        dest.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(dest, keys=keys, raw=raw, donor=donor)
        summaries[split] = dict(keys=len(keys), raw_sha256=ah(raw), keys_sha256=ah(keys),
                               donor_sha256=ah(donor), shuffle_changed_fraction=float(changed.mean()),
                               contrast_std=float(raw[:, 4].std()),
                               quantiles=np.quantile(raw, [0, .25, .5, .75, 1], axis=0).tolist(),
                               same_degree_cosine_bins=True, label_used_for_buckets=False,
                               frequency_preserved_by_donor=False,
                               weighted_change_rate=[float(np.dot(freq[:, seed], changed)/freq[:, seed].sum())
                                                     for seed in range(3)])
    result = dict(state='COMPLETE', dataset=ds, seconds=time.time()-started,
                  input_hashes={k: ah(v) for k, v in a.items()}, summaries=summaries,
                  columns=['cos', 'neighbor_mean', 'cross', 'self', 'contrast'],
                  graph='inner_train_only_candidate_target_removed', old_test_accessed=False)
    write(HERE / 'cache' / ds / 'READY.json', result)
    return result


def train(ds, seed, arm):
    sys.path.insert(0, str(FAST))
    import host_reference as host
    v = host.runtime()
    torch, nn = v.torch, v.nn
    torch.set_num_threads(2)
    target_root = HERE / 'runtime' / arm
    assert not (target_root / 'host_reference/training' / ds / f'seed_{seed}/H/result.json').exists()
    assert (host.CACHE / ds / 'READY.json').exists(), 'FROZEN_CACHE_REQUIRED'

    def factory(base, stores, runtime, runseed, a):
        features_by_split = {}
        raw = {}
        for split, store in stores.items():
            with np.load(HERE / 'cache' / ds / (split + '.npz'), allow_pickle=False) as z:
                assert np.array_equal(z['keys'], store.keys.cpu().numpy())
                values = z['raw'].astype(np.float64)
                donor = z['donor']
                column = {'COS': 0, 'MEAN': 1, 'CROSS': 2, 'CONTRAST': 4, 'SHUFFLE': 4}[arm]
                c = values[donor, column] if arm == 'SHUFFLE' else values[:, column]
                raw[split] = np.column_stack((values[:, 0], c))
        with np.load(v.common('FAST', ds) / 'train_features.npz', allow_pickle=False) as z:
            weights = z['frequency'][:, seed].astype(np.float64)
        # SHUFFLE shares the unshuffled contrast scaling to isolate correspondence.
        fit = raw['train']
        if arm == 'SHUFFLE':
            with np.load(HERE / 'cache' / ds / 'train.npz', allow_pickle=False) as z:
                fit = z['raw'][:, [0, 4]].astype(np.float64)
        mean = (fit*weights[:, None]).sum(0)/weights.sum()
        std = np.maximum(np.sqrt(((fit-mean)**2*weights[:, None]).sum(0)/weights.sum()), 1e-6)
        for split, values in raw.items():
            features_by_split[split] = torch.as_tensor(((values-mean)/std).astype(np.float32), device='cuda')
        audit = dict(arm=arm, mean=mean.tolist(), std=std.tolist(), parameters=33,
                     feature_hashes={k: ah(z) for k, z in raw.items()},
                     fitting='training occurrences across same locked20epoch schedule',
                     shuffle_frequency_stratified=False, test_opened=False)

        class Residual(nn.Module):
            def __init__(self):
                super().__init__()
                self.base = base
                self.cos_audit = audit
                with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                    torch.manual_seed(350100+seed)
                    self.head = nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 1)).cuda()
                nn.init.zeros_(self.head[2].weight)
                nn.init.zeros_(self.head[2].bias)
                self.set_store(stores['valid'])
                assert sum(p.numel() for p in self.head.parameters()) == 33

            def setalpha(self, alpha):
                return self.base.setalpha(alpha)

            def set_store(self, store):
                self.store = store
                split = next(k for k, st in stores.items() if st is store)
                self.values = features_by_split[split]
                self.base.set_store(store)

            def correction(self, edge):
                return self.head(self.values[self.store.lookup(edge.T)])

            def forward(self, x, adj, edge, *args, **kwargs):
                answer = self.base(x, adj, edge, *args, **kwargs)
                return answer+self.correction(edge).reshape(answer.shape)

            def multidomainforward(self, x, adj, edge, *args, **kwargs):
                answer = self.base.multidomainforward(x, adj, edge, *args, **kwargs)
                return answer+self.correction(edge).reshape(answer.shape)

        return Residual()

    # Redirect only this in-memory training function's output target.
    # Frozen Store paths and all sampler/cache functions retain their old globals.
    env = dict(host.__dict__)
    env['TASK'] = target_root
    run = types.FunctionType(host.train.__code__, env, 'train')
    result = run(ds, seed, 'H', pred_factory=factory)
    result['screen_arm'] = arm
    result['experiment'] = HERE.name
    result['parameter_match'] = result['total_parameters']-result['base_total_parameters'] == 33
    result['exploratory_reused_discovery'] = True
    result['confirmation_opened'] = False
    write(target_root / 'host_reference/training' / ds / f'seed_{seed}' / 'H/result.json', result)
    return result


def summarize():
    records, contrasts = [], []
    for ds in DATASETS:
        for seed in range(3):
            for arm in ARMS:
                p = HERE / 'runtime' / arm / 'host_reference/training' / ds / f'seed_{seed}' / 'H/result.json'
                if p.exists():
                    r = json.loads(p.read_text())
                    records.append(dict(dataset=ds, seed=seed, arm=arm, metrics=r['validation'],
                                        total_parameters=r['total_parameters'],
                                        initial_base_model_hash=r['initial_base_model_hash'],
                                        initial_full_model_hash=r['initial_full_model_hash'],
                                        trace=r['trace'], wall_seconds=r['wall_seconds'],
                                        source=str(p.relative_to(ROOT))))
    complete = len(records) == 45
    if complete:
        for ds in DATASETS:
            for seed in range(3):
                rows = [r for r in records if r['dataset'] == ds and r['seed'] == seed]
                assert len(set(r['total_parameters'] for r in rows)) == 1
                assert len(set(r['initial_base_model_hash'] for r in rows)) == 1
                assert len(set(r['initial_full_model_hash'] for r in rows)) == 1
                assert len(set(json.dumps(r['trace'], sort_keys=True) for r in rows)) == 1
            for control in ('COS', 'MEAN', 'CROSS', 'SHUFFLE'):
                diffs = [{metric: next(r for r in records if r['dataset']==ds and r['seed']==s and r['arm']=='CONTRAST')['metrics'][metric]
                                  -next(r for r in records if r['dataset']==ds and r['seed']==s and r['arm']==control)['metrics'][metric]
                          for metric in ('mrr', 'ce', 'hits10', 'hits20', 'auc')} for s in range(3)]
                contrasts.append(dict(dataset=ds, control=control, per_seed=diffs,
                                      mean={k: float(np.mean([d[k] for d in diffs])) for k in diffs[0]},
                                      mrr_wins=sum(d['mrr'] > 0 for d in diffs)))
    lead = any(c['control']=='COS' and c['mean']['mrr']>0 and c['mrr_wins']>=2 for c in contrasts)
    result = dict(state='COMPLETE' if complete else 'INCOMPLETE', complete_runs=len(records),
                  expected_runs=45, records=records, paired_contrasts=contrasts,
                  parameter_and_pairing_audit='PASS' if complete else 'NOT_FINAL',
                  relaxed_screen='EXPLORATORY_POSITIVE' if lead else 'NO_RETAINED_GAIN' if complete else 'PENDING',
                  mechanism='UNRESOLVED', novelty='TARGETED_REVIEW_NOT_ESTABLISHED',
                  discovery_reused=True, old_test_opened=False, confirmation_opened=False,
                  historical_methods_modified=False, auto_replication=False)
    write(OUT / 'RESULTS.json', result)
    if complete:
        lines = ['# Context contrast — exploratory final results', '',
                 'All45 fixed20epoch trajectories complete; three optimizer seeds on each existing discovery graph. No test/sealed scoring.', '',
                 '| Dataset | Arm | CE | MRR | Hits10 | Hits20 | AUC |', '|---|---|---:|---:|---:|---:|---:|']
        for ds in DATASETS:
            for arm in ARMS:
                rows = [r for r in records if r['dataset']==ds and r['arm']==arm]
                means = {k: float(np.mean([r['metrics'][k] for r in rows])) for k in rows[0]['metrics']}
                lines.append('| '+ds+' | '+arm+' | '+' | '.join(f'{means[k]:.8f}' for k in ('ce','mrr','hits10','hits20','auc'))+' |')
        lines += ['', 'Screen decision: '+result['relaxed_screen']+'. Mechanism remains unresolved; no originality or independent replication is inferred.', '',
                  'Per-seed values, all paired contrasts and source pointers: RESULTS.json. Negative CE differences favor the candidate. No automatic extension is scheduled.']
        (OUT / 'FINAL_REPORT.md').write_text('\n'.join(lines)+'\n', encoding='utf8')
    return result


def supervise():
    status = HERE / 'runtime/STATUS.json'
    started = time.time()
    write(status, dict(state='PREPARING', pid=os.getpid(), started=started, jobs=[]))
    try:
        toy_audit()
        with ProcessPoolExecutor(max_workers=3) as pool:
            for ds, result in zip(DATASETS, pool.map(prepare, DATASETS)):
                write(OUT / (ds.upper()+'_FEATURE_SANITY.json'), result)
    except BaseException:
        write(status, dict(state='PREPARATION_FAILED', pid=os.getpid(),
                           traceback=traceback.format_exc(), started=started))
        raise
    jobs = [dict(dataset=ds, seed=s, arm=arm, state='QUEUED')
            for ds in DATASETS for s in range(3) for arm in ARMS]
    running = []
    try:
        while any(j['state'] in ('QUEUED', 'RUNNING') for j in jobs):
            for item in list(running):
                proc, log, job = item
                code = proc.poll()
                if code is not None:
                    log.close()
                    job.update(state='COMPLETE' if code == 0 else 'FAILED', returncode=code, finished=time.time())
                    running.remove(item)
                    if code:
                        raise RuntimeError('WORKER_FAILED_'+str({k: job[k] for k in ('dataset','seed','arm','returncode')}))
            memory = subprocess.check_output(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], text=True).strip().splitlines()[0]
            # Four workers and2GiB reservation each leave ample V100 headroom.
            if len(running) < 4 and int(memory) > 2200:
                job = next((j for j in jobs if j['state']=='QUEUED'), None)
                if job is not None:
                    name = '_'.join(str(job[k]) for k in ('dataset','seed','arm'))
                    log = (HERE / 'runtime' / (name+'.log')).open('w')
                    proc = subprocess.Popen([sys.executable, '-u', str(Path(__file__)), 'train', '--dataset', job['dataset'], '--seed', str(job['seed']), '--arm', job['arm']], stdout=log, stderr=subprocess.STDOUT)
                    job.update(state='RUNNING', pid=proc.pid, started=time.time())
                    running.append((proc, log, job))
            write(status, dict(state='RUNNING', pid=os.getpid(), jobs=jobs, started=started,
                               completed=sum(j['state']=='COMPLETE' for j in jobs)))
            if time.time()-started > 3600:
                raise RuntimeError('ONE_HOUR_BUDGET_REACHED_NO_AUTO_EXTENSION')
            time.sleep(2)
        result = summarize()
        write(status, dict(state=result['state'], pid=os.getpid(), jobs=jobs,
                           completed=result['complete_runs'], seconds=time.time()-started))
    except BaseException:
        for proc, log, job in running:
            if proc.poll() is None:
                proc.terminate()
                try: proc.wait(timeout=10)
                except subprocess.TimeoutExpired: proc.kill(); proc.wait()
            log.close()
        write(status, dict(state='FAILED', jobs=jobs, traceback=traceback.format_exc()))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('supervise', 'train', 'toy', 'summarize'))
    parser.add_argument('--dataset', choices=DATASETS)
    parser.add_argument('--seed', type=int, choices=(0, 1, 2))
    parser.add_argument('--arm', choices=ARMS)
    args = parser.parse_args()
    if args.command == 'supervise': supervise()
    elif args.command == 'train': train(args.dataset, args.seed, args.arm)
    elif args.command == 'toy': print(json.dumps(toy_audit()))
    else: print(json.dumps(summarize()))
