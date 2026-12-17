import numpy as np


class Evaluator:
    """OGB link-property ranking, memory-safe.

    Supports both the official per-query layout (neg shape [N, K]) and the collab
    runner's shared-pool layout (neg shape [K]), ranking each positive against the pool.
    rank = 1 + #{neg > pos} + 0.5 * #{neg == pos}; Hits@K = mean(rank <= K).
    """

    def __init__(self, name='ogbl-collab'):
        self.name = name
        self.K = 50

    def _ranks(self, pos, neg, chunk=4096):
        if neg.ndim == 1:
            ordered = np.sort(neg)
            left = np.searchsorted(ordered, pos, side='left')
            right = np.searchsorted(ordered, pos, side='right')
            return 1.0 + (len(neg) - right) + 0.5 * (right - left)
        assert neg.shape[0] == pos.size, (neg.shape, pos.shape)
        out = np.empty(pos.size, dtype=np.float64)
        for lo in range(0, pos.size, chunk):
            hi = min(lo + chunk, pos.size)
            p = pos[lo:hi, None]
            out[lo:hi] = 1.0 + (neg[lo:hi] > p).sum(1) + 0.5 * (neg[lo:hi] == p).sum(1)
        return out

    def eval(self, input_dict):
        pos = np.asarray(input_dict['y_pred_pos']).reshape(-1).astype(np.float64)
        neg = np.asarray(input_dict['y_pred_neg']).astype(np.float64)
        ranks = self._ranks(pos, neg)
        out = {}
        for k in (10, 20, 50, 100):
            out['hits@%d' % k] = float((ranks <= k).mean())
        out['mrr'] = float((1.0 / ranks).mean())
        return out
