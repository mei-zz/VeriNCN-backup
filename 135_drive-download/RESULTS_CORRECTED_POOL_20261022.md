# Corrected CN>=1 pool — decisive result (2026-10-22)

## Pool (verified)

Built through a **training-graph** common neighbour: `x in N_train(u) ∩ N_train(v)`, then
`w in N_train(x)`, pair `(u,w)`, verified CN>=1 on the training graph.

- 280,525 unique pairs, **100% CN>=1** (61.1% CN=1, 38.9% CN>=2), covering 36,804 / 60,084 positives.
- Composite positive CN: 7,526 with CN=1; 31,462 with CN>=2.
- Seen/unseen split: **28,072 validation positives are also training edges (seen)**, 32,012 unseen.

## Results (frozen epoch-100 checkpoints, 3 seeds, shared 280k pool)

| Subset | n_pos | M0 H@50 | RESP H@50 | RAW H@50 | RESP − M0 (seed t, p) |
|---|---:|---:|---:|---:|---|
| all | 60,084 | 0.01272 | 0.02520 | 0.03193 | +0.01248 (t=1.47, p=0.28) |
| **unseen** | **32,012** | **0.00009** | **0.00007** | **0.00008** | **−0.00002 (p=0.53)** |
| seen | 28,072 | 0.02712 | 0.05385 | 0.06824 | +0.02673 (p=0.28) |
| positive CN=1 | 7,526 | 0.04575 | 0.00943 | 0.02870 | **−0.03632 (p=0.032, 3/3 negative)** |
| positive CN>=2 | 31,462 | 0.01335 | 0.04386 | 0.05361 | +0.03051 (p=0.19) |

RESP − RAW on all positives: H@50 **−0.00673 (1/3)**, H@10 +0.00309 (2/3), MRR +0.00123 (2/3),
**AUC −0.0110 (0/3)**.

## Reading

1. **The entire apparent gain is on seen positives** (train edges that also appear in validation):
   M0 0.027 → RESP 0.054 → RAW 0.068. This is memorization of training edges, not link prediction.
2. **On the 32,012 genuinely unseen positives every arm is at the floor** (H@50 ≈ 1e-4 against 280k hard
   negatives) and RESP is indistinguishable from, or slightly below, the host.
3. **On the CN=1 stratum RESP is significantly worse than the host** (−0.0363, p=0.032, 3/3 seeds).
4. **RAW_SET matches or beats RESP_SET** on H@50 and AUC in the corrected pool, so even the
   response-specific claim does not survive.

## Verdict

**L3 (RESP_SET) cannot be used in the paper as a method contribution.** The previously reported 3.9x was
an artifact of (a) a pool that was only ~53% CN>=1 and (b) 46.7% of the "held-out" positives being
training edges. Under a verified CN>=1 pool and an unseen-only evaluation, there is no improvement over
the host, and the matched RAW control is equal or better.

What remains publishable is the diagnosis, not the method:
- official ogbl-collab validation pool is 99.94% CN=0;
- 46.7% of its validation positives are also training edges (H@50 0.997 seen vs 0.316 unseen);
- 227-query citation splits have an 80%-power MDE of 0.026 MRR;
- the top-50 "gain" on the official pool is a reshuffle (11-50 -> 51-100);
- composite / degree gate / alpha blend / hard-negative training are null or specialisation.

These support a benchmark-critique / negative-results paper (Q3), not a Q2 method paper.
