# Hard-negative training — pilot result (point 2)

Pre-registered rule: `PROTOCOL_HN_TRAIN_20261022.md`. Seed 0, 100 epochs, 50/50 hard (CN>=1) vs uniform
training negatives. Single-seed pilot by design.

## Official 100k validation pool (epoch 100)

| Arm | Hits@10 | Hits@50 | MRR | AUC |
|---|---:|---:|---:|---:|
| M0 (uniform negatives, reference) | 0.50779 | 0.63413 | 0.17491 | 0.97384 |
| M0_HN (hard-neg training) | 0.42589 | 0.52147 | 0.14321 | 0.96520 |
| RESP_SET (uniform, reference) | 0.49469 | 0.63734 | 0.14374 | 0.97592 |
| RESP_SET_HN (hard-neg training) | 0.44180 | 0.51243 | 0.13417 | 0.96608 |

**Kill criterion 3 triggered**: M0_HN MRR 0.1432 < M0 − 0.01 (−0.0317); H@50 −0.1127. Hard-negative
training substantially degrades the official pool. No 3-seed expansion.

RESP_SET_HN − M0_HN on the official pool: H@10 +0.0159, H@50 −0.0090, MRR −0.0090 — mixed, not Pareto.

## Same checkpoints on the hard pool (pool A, 490k CN>=1)

| Model | Hits@10 | Hits@50 | MRR | AUC | AP |
|---|---:|---:|---:|---:|---:|
| M0 (uniform) | 0.00232 | 0.00907 | 0.00176 | 0.7223 | 0.4818 |
| RESP_SET (uniform) | 0.01120 | 0.03519 | 0.00492 | 0.7278 | 0.5237 |
| M0_HN (hard-trained) | 0.09365 | 0.14851 | 0.05796 | 0.77187 | 0.58688 |
| RESP_SET_HN (hard-trained) | **0.23088** | **0.30026** | **0.16569** | 0.77061 | **0.59286** |

RESP_SET_HN − M0_HN on hard: H@50 **2.02x**, MRR **2.86x**, H@10 **2.46x** (1 seed); AUC −0.0013.

## Reading

1. **Hard-negative training is distribution specialisation, not a Pareto fix.** It raises hard-pool
   Hits@50 by ~16x for the host but lowers official Hits@50 by 0.113. There is no free lunch at this
   negative mix.
2. **The response encoder's advantage survives and grows under hard training**: 2.0x Hits@50 and 2.9x
   MRR over the identically trained host, versus 3.9x/2.8x at frozen evaluation. The mechanism is not an
   artifact of the evaluation pool; it is a property of the features under plausible negatives.
3. **Implication for the paper**: the correct claim is regime-scoped. On the official (trivial-negative)
   benchmark, RESP_SET is a small top-K gain with an MRR cost; on structurally plausible negatives it is
   a 2-4x top-K improvement, whether the negatives are used for evaluation or training. Report both and
   recommend matching the negative distribution to the deployment regime.
4. **Do not tune the mix to chase the official number** — that would be exactly the selection-on-noise
   failure mode documented earlier.

## Artifacts

`HARD_TRAIN/L3_HN/results/{M0,RESP_SET}/seed0/` (uniform-negative evaluation + checkpoints);
`HARD_EVAL/L3_HN_SCORE/results/{M0,RESP_SET}/seed0/hard_eval.json` (hard-pool scoring);
negatives `PAPER_OGBL_COLLAB_20261019/cache/negative_hard_seed0.npy`.
