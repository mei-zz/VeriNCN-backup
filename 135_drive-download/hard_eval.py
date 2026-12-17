"""Hard-negative evaluation of host vs host+head using frozen collab checkpoints.

Pool per validation positive: CN>=1 non-edges (2-hop), degree-matched; plus a uniform control pool.
Scores: base host score from the frozen NCN predictor; head = 33p MLP on normalized [c, r].
No event bank, no retraining.
"""
import numpy as np, torch, json, importlib.util, sys, statistics
from pathlib import Path
from types import SimpleNamespace

ROOT = '/home/zhoulihui/DCDLP_MAIN'
CACHE = f'{ROOT}/PAPER_OGBL_COLLAB_20261019/cache'
CKPT = f'{ROOT}/L3_COLLAB_ANCHOR_20261022/results/ANCHOR_ONLY'
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 0
K_NEG = 20
RNG = np.random.RandomState(20261022 + SEED)

spec = importlib.util.spec_from_file_location('parent', f'{ROOT}/PAPER_OGBL_COLLAB_20261019/runner.py')
c = importlib.util.module_from_spec(spec); sys.modules['parent'] = c; spec.loader.exec_module(c)

x = np.load(f'{CACHE}/x.npy', mmap_mode='r')
ptr = np.load(f'{CACHE}/ptr.npy'); ix = np.load(f'{CACHE}/ix.npy')
train = np.load(f'{CACHE}/train.npy')
vpos = np.load(f'{CACHE}/valid_pos.npy')
n = len(x)
deg = np.diff(ptr)
train_keys = np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1])
train_keys.sort()
valid_keys = np.minimum(vpos[:, 0], vpos[:, 1]) * n + np.maximum(vpos[:, 0], vpos[:, 1])


def exists(a):
    i = np.clip(np.searchsorted(train_keys, a), 0, len(train_keys) - 1)
    j = np.clip(np.searchsorted(valid_keys, a), 0, len(valid_keys) - 1)
    return (train_keys[i] == a) | (valid_keys[j] == a)


print('building pools...')
hard = np.zeros((len(vpos), K_NEG, 2), np.int64)
uniform = np.zeros_like(hard)
for q, (u, v) in enumerate(vpos):
    cands = []
    for a, b in ((u, v), (v, u)):
        nb = ix[ptr[a]:ptr[a + 1]]
        for w in nb:
            if w == b or w == a:
                continue
            k = min(b, w) * n + max(b, w)
            if not exists(np.array([k]))[0]:
                cands.append((b, w))
    if len(cands) > 4 * K_NEG:
        idx = RNG.choice(len(cands), 4 * K_NEG, replace=False); cands = [cands[i] for i in idx]
    RNG.shuffle(cands)
    cands = cands[:K_NEG]
    while len(cands) < K_NEG:
        cands.append(cands[RNG.randint(len(cands))])
    hard[q] = np.array(cands, np.int64)
    # uniform control: random non-edges
    got = []
    while len(got) < K_NEG:
        p = RNG.randint(n, size=2 * K_NEG)
        p = p[p[:, 0] != p[:, 1]]
        kk = np.minimum(p[:, 0], p[:, 1]) * n + np.maximum(p[:, 0], p[:, 1])
        ok = ~exists(kk)
        got.extend([tuple(z) for z in p[ok]])
    uniform[q] = np.array(got[:K_NEG], np.int64)
print('pools built', hard.shape)

# ---- scores from frozen checkpoint ----
a = c.inputs()
model, base_pred, *_ = c.make_ncnc(a, SEED, 'Proposed')
sd = torch.load(f'{CKPT}/seed{SEED}/epoch100.pt.gz', map_location='cuda', weights_only=False)
model.load_state_dict(sd['model']); base_pred.load_state_dict(sd['predictor'])
model.eval(); base_pred.eval()
h = model(torch.as_tensor(np.array(a['x']), device='cuda'), torch.as_tensor(np.load(f'{CACHE}/ptr.npy')) if False else None) if False else None
# build adj_t exactly as make_ncnc does
tr = torch.as_tensor(np.array(a['train']), device='cuda')
from torch_sparse import SparseTensor
ei = torch.cat((tr.T, tr.T.flip(0)), 1)
adj = SparseTensor.from_edge_index(ei, sparse_sizes=(n, n)).to_symmetric().coalesce()
with torch.no_grad():
    h = model(torch.as_tensor(np.array(a['x']), device='cuda'), adj)


def base_scores(pairs):
    out = []
    t = torch.as_tensor(pairs, device='cuda')
    with torch.no_grad():
        for i in range(0, len(t), 4096):
            out.append(base_pred(h, adj, t[i:i + 4096].T).flatten().cpu().numpy())
    return np.concatenate(out)


def head_inputs(pairs):
    xn = np.asarray(x, np.float64)
    xn = xn / np.maximum(np.linalg.norm(xn, axis=1, keepdims=True), 1e-12)
    u = pairs[:, 0]; v = pairs[:, 1]
    c_ = (xn[u] * xn[v]).sum(1)
    # target-deleted neighbour means
    def mean_nb(node, other):
        nb = ix[ptr[node]:ptr[node + 1]]
        nb = nb[nb != other]
        if len(nb) == 0:
            return np.zeros((len(node), xn.shape[1]))
        S = np.add.reduceat(xn[nb], np.r_[0, np.cumsum(np.array([len(ix[ptr[z]:ptr[z + 1]]) for z in node])[:-1])])
        return S
    # simpler loop (pools are 1.2M -> chunked)
    mu = np.zeros((len(u), xn.shape[1])); mv = np.zeros_like(mu)
    for i in range(len(u)):
        nb = ix[ptr[u[i]]:ptr[u[i] + 1]]; nb = nb[nb != v[i]]
        if len(nb): mu[i] = xn[nb].mean(0)
        nb = ix[ptr[v[i]]:ptr[v[i] + 1]]; nb = nb[nb != u[i]]
        if len(nb): mv[i] = xn[nb].mean(0)
    r = (xn[u] * mv + xn[v] * mu - xn[u] * mu - xn[v] * mv).sum(1) / 2.0
    norm = json.load(open(f'{CACHE}/norm_seed{SEED}.json'))
    mu27, sd27 = norm['mean'][27], norm['std'][27]
    mu28, sd28 = norm['mean'][28], norm['std'][28]
    return torch.tensor(np.column_stack(((c_ - mu27) / sd27, (r - mu28) / sd28)).astype(np.float32), device='cuda')


def eval_pool(pool, label):
    pos = np.array(vpos)
    s_base = base_scores(pos)
    s_head = s_base + base_pred.head(head_inputs(pos)).flatten().cpu().numpy()
    for name, s in (('M0', s_base), ('HEAD', s_head)):
        metrics = []
        for q in range(len(pos)):
            neg = pool[q]
            ns = base_scores(neg) if name == 'M0' else None
            metrics.append(0)
        # vectorised: score all negatives at once
    # score negatives in one pass
    flat = pool.reshape(-1, 2)
    nb = base_scores(flat).reshape(len(pos), K_NEG)
    nh = nb + base_pred.head(head_inputs(flat)).flatten().cpu().numpy().reshape(len(pos), K_NEG)
    for name, sp, sn in (('M0', s_base, nb), ('HEAD', s_head, nh)):
        r = 1 + (sn >= sp[:, None]).sum(1) + 0.5 * (sn == sp[:, None]).sum(1)
        print(f'{label:8s} {name:5s} Hits@10 {float((r<=10).mean()):.5f}  Hits@50 {float((r<=50).mean()):.5f}  MRR {float((1/r).mean()):.5f}')


eval_pool(hard, 'hard')
eval_pool(uniform, 'uniform')
