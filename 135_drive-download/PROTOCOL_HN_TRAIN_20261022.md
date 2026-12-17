# Hard-negative training — pre-registered decision rule (written before results)

Question: does training with 50/50 hard (CN>=1) negatives remove the official-pool MRR cost and keep or
improve the top-K gains?

## Setup (fixed before running)

- Training negatives: `negative_hard_seed0.npy` — for a random 50% of training occurrences, replace the
  uniform negative with a CN>=1 non-edge sampled from the opposite endpoint's neighbours; the other 50%
  stay uniform. 0 train-edge collisions, 36% hard acceptance, 1.4% duplicate rate.
- Arms: `M0_HN` (host only) and `RESP_SET_HN` (host + deletion-response head). Seed 0, 100 epochs.
- Evaluation: official 100k validation pool at epoch 100 (pre-registered), then the pool-A hard pool by
  checkpoint scoring.
- Everything else (host, data, optimizer, batch, schedule shape) is unchanged.

## Decision rule

1. **Safe**: `M0_HN` official Hits@50 >= `M0` − 0.002 and official MRR >= `M0` − 0.005.
2. **Pareto (success)**: `RESP_SET_HN` − `M0_HN` > 0 on **both** official Hits@50 and official MRR, and
   `RESP_SET_HN` − `M0` >= 0 on both. This is the only result that upgrades the method to a uniform
   improvement.
3. **Kill**: `M0_HN` MRR < `M0` − 0.01 (hard negatives actively harm the host), or
   `RESP_SET_HN` − `M0_HN` <= 0 on official Hits@50 (the head gains nothing from hard training).
4. Any result is reported; no re-seeding, no epoch changes, no mixture tuning after seeing the outcome.

Single-seed pilot by design: it gates whether a 3-seed confirmatory run is worth ~8 GPU-hours.
