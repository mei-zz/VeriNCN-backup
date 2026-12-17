import json, time
import numpy as np
from numba import njit

CACHE = '/home/zhoulihui/DCDLP_MAIN/PAPER_OGBL_COLLAB_20261019/cache'
OUT = '/home/zhoulihui/DCDLP_MAIN/SPW_20261022'


@njit(cache=False)
def cn_counts(ptr, ix, us, vs):
    out = np.empty(len(us), np.int64)
    for k in range(len(us)):
        u = us[k]; v = vs[k]
        i = ptr[u]; j = ptr[v]; e = ptr[u + 1]; f = ptr[v + 1]; c = 0
        while i < e and j < f:
            a = ix[i]; b = ix[j]
            if a == b:
                c += 1; i += 1; j += 1
            elif a < b:
                i += 1
            else:
                j += 1
        out[k] = c
    return out


def bins(c):
    c = np.asarray(c)
    return np.array([(c == 0).sum(), (c == 1).sum(), (c >= 2).sum()], dtype=np.int64)


def frac(c):
    b = bins(c); return (b / b.sum()).tolist(), b.tolist()


def keys(p, n):
    p = np.asarray(p, dtype=np.int64)
    return np.minimum(p[:, 0], p[:, 1]) * n + np.maximum(p[:, 0], p[:, 1])


t0 = time.time()
x = np.load(CACHE + '/x.npy', mmap_mode='r'); n = len(x)
tr = np.load(CACHE + '/train.npy'); vp = np.load(CACHE + '/valid_pos.npy'); vn = np.load(CACHE + '/valid_neg.npy')
ptr = np.load(CACHE + '/ptr.npy'); ix = np.load(CACHE + '/ix.npy')
print('loaded', n, tr.shape, vp.shape, vn.shape, len(ptr), len(ix), flush=True)

tr_u = np.unique(keys(tr, n))
tr_u_pairs = np.stack((tr_u // n, tr_u % n), 1)
cn_tr = cn_counts(ptr, ix, tr[:, 0], tr[:, 1])
cn_tr_u = cn_counts(ptr, ix, tr_u_pairs[:, 0].copy(), tr_u_pairs[:, 1].copy())
cn_vp = cn_counts(ptr, ix, vp[:, 0].copy(), vp[:, 1].copy())
cn_vn = cn_counts(ptr, ix, vn[:, 0].copy(), vn[:, 1].copy())

tk = np.unique(keys(tr, n)); vk = keys(vp, n)
pos = np.searchsorted(tk, vk); pos_c = np.clip(pos, 0, len(tk) - 1)
seen = (pos < len(tk)) & (tk[pos_c] == vk)
cn_vp_unseen = cn_vp[~seen]; cn_vp_seen = cn_vp[seen]

train_frac, train_n = frac(cn_tr)
train_u_frac, train_u_n = frac(cn_tr_u)
valid_frac, valid_n = frac(cn_vp)
unseen_frac, unseen_n = frac(cn_vp_unseen)
seen_frac, seen_n = frac(cn_vp_seen)
neg_frac, neg_n = frac(cn_vn)

res = dict(nodes=n, train_occurrences=len(tr), train_unique=len(tr_u), valid_positive=len(vp),
           valid_negative=len(vn), seen=int(seen.sum()), unseen=int((~seen).sum()),
           train_cn=train_frac, train_cn_counts=train_n,
           train_unique_cn=train_u_frac, train_unique_cn_counts=train_u_n,
           valid_cn=valid_frac, valid_cn_counts=valid_n,
           unseen_cn=unseen_frac, unseen_cn_counts=unseen_n,
           seen_cn=seen_frac, seen_cn_counts=seen_n,
           valid_neg_cn=neg_frac, valid_neg_cn_counts=neg_n)


def weights(target_frac, source_frac):
    target = np.asarray(target_frac, float); source = np.asarray(source_frac, float)
    w = target / np.maximum(source, 1e-12)
    w = w / (source * w).sum()
    return w.tolist()


wu = weights(unseen_frac, train_frac)
wa = weights(valid_frac, train_frac)
wuu = weights(unseen_frac, train_u_frac)
res['weights_unseen_over_trainocc'] = wu
res['weights_valid_over_trainocc'] = wa
res['weights_unseen_over_trainunique'] = wuu
res['effective_positive_mass_unseen'] = (np.asarray(train_frac) * np.asarray(wu)).tolist()
res['effective_positive_mass_valid'] = (np.asarray(train_frac) * np.asarray(wa)).tolist()

# Per-occurrence weight arrays for the two candidate targets.
binidx = np.where(cn_tr == 0, 0, np.where(cn_tr == 1, 1, 2))
for tag, w in (('unseen', wu), ('valid', wa)):
    arr = np.asarray(w, np.float32)[binidx]
    np.save(f'{OUT}/weights_{tag}.npy', arr)
    res[f'weight_map_{tag}'] = dict(cn0=float(w[0]), cn1=float(w[1]), cn2=float(w[2]),
                                    min=float(arr.min()), max=float(arr.max()), mean=float(arr.mean()),
                                    effective_n=float(arr.sum() ** 2 / (arr * arr).sum()))
res['seconds'] = time.time() - t0
with open(f'{OUT}/PRIOR_CHECK.json', 'w') as f:
    json.dump(res, f, indent=2)
print(json.dumps(res, indent=2))
