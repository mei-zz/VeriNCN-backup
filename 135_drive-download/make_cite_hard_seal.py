"""Offer a CN>=1 hard validation pool to the citation pipeline (isolated workspace only)."""
import numpy as np, os, shutil

C = '/home/zhoulihui/DCDLP_MAIN/CITE_HARD'
SEAL = f'{C}/result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/sealed_inputs/citeseer.npz'
BAK = SEAL + '.orig'

if not os.path.exists(BAK):
    shutil.copy2(SEAL, BAK)
z = dict(np.load(BAK))
train = z['train']; vpos = z['valid_pos']; n = len(z['x'])
adj = [set() for _ in range(n)]
for a, b in train:
    adj[a].add(b); adj[b].add(a)

K = 5
rng = np.random.RandomState(20261025)
pool = np.zeros((len(vpos), K, 2), np.int64)
cn_vals = []
for q, (u, v) in enumerate(vpos):
    cands = []
    for a, b in ((u, v), (v, u)):
        for w in adj[a]:
            if w == b or w == a:
                continue
            c = len(adj[b] & adj[w])
            if c >= 1:
                cands.append((b, w, c))
    rng.shuffle(cands)
    if not cands:
        # fall back to a random non-edge (should be rare)
        while True:
            w = int(rng.randint(n))
            if w not in (u, v) and w not in adj[u] and w not in adj[v]:
                cands = [(u, w, 0)]
                break
    while len(cands) < K:
        cands.append(cands[len(cands) % len(cands)])
    pool[q] = np.array([(a, b) for a, b, _ in cands[:K]], np.int64)
    cn_vals.extend([c for _, _, c in cands[:K]])

cn_vals = np.array(cn_vals)
print('hard pool', pool.shape, 'CN=0 fraction', float((cn_vals == 0).mean()),
      'CN>=1 fraction', float((cn_vals >= 1).mean()), 'max CN', int(cn_vals.max()))
z2 = dict(z)
z2['valid_neg'] = pool
np.savez_compressed(SEAL, **z2)
print('sealed written', SEAL, {k: z2[k].shape for k in z2})
