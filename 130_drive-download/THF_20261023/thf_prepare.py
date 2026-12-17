"""THF preprocessing: year-prefix graph snapshots for THF and THF_SHUF arms.

For each arm, for each batch year y, store the prefix edge list (unique edges with
min-year < y) as eu/ev (int32) plus sorted edge keys (int64) for batch masking.
Run on server CPU; output under /dev/shm/THF_20261023.
"""
import json, os, time
import numpy as np
import torch

M = '/home/zhoulihui/DCDLP_MAIN'
CACHE = f'{M}/PAPER_OGBL_COLLAB_20261019/cache'
OUT = '/dev/shm/THF_20261023'


def build_snapshot_files(tag, occ_year, n, uk, minyear):
    os.makedirs(f'{OUT}/{tag}', exist_ok=True)
    u = uk // n
    v = uk % n
    years = np.unique(occ_year)
    index = {}
    t0 = time.time()
    for i, y in enumerate(years):
        sel = minyear < y
        eu = u[sel].astype(np.int32)
        ev = v[sel].astype(np.int32)
        keys = uk[sel]
        order = np.argsort(keys, kind='stable')
        eu, ev, keys = eu[order], ev[order], keys
        np.save(f'{OUT}/{tag}/y{y}.eu.npy', eu)
        np.save(f'{OUT}/{tag}/y{y}.ev.npy', ev)
        np.save(f'{OUT}/{tag}/y{y}.keys.npy', keys)
        index[str(int(y))] = dict(edges=int(len(keys)))
        if i % 10 == 0:
            print(tag, y, len(keys), round(time.time() - t0, 1), flush=True)
    return index


def main():
    os.makedirs(OUT, exist_ok=True)
    tr = torch.load(f'{M}/PAPER_OGBL_COLLAB_20261019/data/collab/split/time/train.pt',
                    map_location='cpu', weights_only=False)
    edges = np.sort(np.asarray(tr['edge'], np.int64), axis=1)
    year = np.asarray(tr['year'], np.int64)
    n = len(np.load(f'{CACHE}/x.npy', mmap_mode='r'))
    assert len(edges) == len(year) == 1179052
    assert np.array_equal(edges, np.load(f'{CACHE}/train.npy'))

    key = edges[:, 0] * n + edges[:, 1]
    uk, inv = np.unique(key, return_inverse=True)
    minyear = np.full(len(uk), 9999, np.int64)
    np.minimum.at(minyear, inv, year)
    occ_key = uk[inv]
    np.save(f'{OUT}/occ_key.npy', occ_key)
    np.save(f'{OUT}/years.npy', year)

    idx = build_snapshot_files('thf', year, n, uk, minyear)

    yshuf = year[np.random.RandomState(7).permutation(len(year))]
    minshuf = np.full(len(uk), 9999, np.int64)
    np.minimum.at(minshuf, inv, yshuf)
    np.save(f'{OUT}/years_shuf.npy', yshuf)
    idxs = build_snapshot_files('shuf', yshuf, n, uk, minshuf)

    meta = dict(state='COMPLETE', nodes=n, occurrences=len(year), unique_edges=len(uk),
                minyear_counts={str(int(y)): int((minyear == y).sum()) for y in np.unique(minyear)},
                thf=idx, shuf=idxs, seconds=time.time() - 0, test_opened=False,
                definition='prefix(y) = unique undirected train edges with min occurrence year strictly < y')
    with open(f'{OUT}/READY.json', 'w') as f:
        json.dump(meta, f)
    print(json.dumps({k: meta[k] for k in ('state', 'nodes', 'occurrences', 'unique_edges', 'test_opened')}))


if __name__ == '__main__':
    main()
