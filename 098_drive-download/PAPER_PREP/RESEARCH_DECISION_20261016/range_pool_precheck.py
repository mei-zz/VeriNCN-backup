"""Synthetic forward-only feasibility check; no data, model fitting or test access.

This is a proposal prototype, not a production implementation or novelty proof.
It checks implicit Cartesian sum/max for one support, not full max backward.
"""
from pathlib import Path
import json
import numpy as np


def implicit(a, b, weights):
    a = np.asarray(a, dtype=np.float64)
    b = np.sort(np.asarray(b, dtype=np.float64))
    h = len(weights)
    total = np.zeros(h)
    maximum = np.zeros(h)
    if not len(a) or not len(b):
        return total, maximum
    prefix = np.r_[0.0, np.cumsum(b)]
    for x in a:
        split = int(np.searchsorted(b, x, side="right"))
        for j, (w1, w2, w3, bias) in enumerate(weights):
            for left, right, alpha, beta in (
                (0, split, w1-w2+w3*x, (w1+w2)*x+bias),
                (split, len(b), w1+w2+w3*x, (w1-w2)*x+bias),
            ):
                if left == right:
                    continue
                maximum[j] = max(maximum[j], alpha*b[left]+beta,
                                 alpha*b[right-1]+beta)
                lo, hi = left, right
                # Search on the affine activation itself, avoiding division
                # by a small slope. ReLU=0 contributes zero.
                if alpha > 0:
                    while lo < hi:
                        mid = (lo+hi)//2
                        if alpha*b[mid]+beta > 0:
                            hi = mid
                        else:
                            lo = mid+1
                    start, end = lo, right
                elif alpha < 0:
                    while lo < hi:
                        mid = (lo+hi)//2
                        if alpha*b[mid]+beta > 0:
                            lo = mid+1
                        else:
                            hi = mid
                    start, end = left, lo
                elif beta > 0:
                    start, end = left, right
                else:
                    start = end = left
                total[j] += alpha*(prefix[end]-prefix[start])+beta*(end-start)
    return total/(len(a)*len(b)), maximum


def explicit(a, b, weights):
    if not len(a) or not len(b):
        return np.zeros(len(weights)), np.zeros(len(weights))
    aa, bb = np.meshgrid(a, b, indexing="ij")
    token = np.stack([aa+bb, np.abs(aa-bb), aa*bb,
                      np.ones_like(aa)], axis=-1).reshape(-1, 4)
    z = np.maximum(token @ weights.T, 0)
    return z.mean(0), z.max(0)


def main():
    rng = np.random.RandomState(20261016)
    max_error = 0.0
    cases = 0
    # Duplicate ranks, empty supports, endpoint swapping, zero/constant
    # neurons, the absolute-difference kink and ordinary random weights.
    for mode in range(4):
        for _ in range(250):
            a = rng.randint(0, 17, rng.randint(0, 33))/16.0
            b = rng.randint(0, 17, rng.randint(0, 33))/16.0
            w = rng.normal(size=(8, 4))
            if mode == 1:
                w[:] = 0
            elif mode == 2:
                w[:, :3] = 0
            elif mode == 3:
                w[:, [0, 2, 3]] = 0
            expected = explicit(a, b, w)
            actual = implicit(a, b, w)
            swapped = implicit(b, a, w)
            err = max(np.max(np.abs(x-y)) for x, y in
                      zip(expected+actual, actual+swapped))
            max_error = max(max_error, float(err))
            assert err < 1e-10, (mode, err)
            cases += 1
    result = {
        "status": "SYNTHETIC_FORWARD_PRECHECK_PASS", "cases": cases,
        "dtype": "float64", "max_absolute_error": max_error,
        "threshold": 1e-10, "new_training": False,
        "real_graphs_accessed": False, "test_accessed": False,
        "full_backward_verified": False,
        "float32_verified": False, "gpu_speedup_verified": False,
        "novelty_established": False,
        "limitation": "One-support mean/max only; no target-mask integration, "
                      "real profiling, max tie backward, or gradient audit."
    }
    target = Path(__file__).with_name("RANGE_POOL_SYNTHETIC_PRECHECK.json")
    target.write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
