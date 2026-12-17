# Learned semantic context calibration — bounded model screen

Predeclared2026-10-20. User authorizes direction change, short-budget verification, no more long trials before useful evidence. This is one new candidate, not a sweep of encoders/ranks/losses. OriginalL3 remains in the retained host; historical L1/L2/L3 definitions and results are unchanged.

## Motivation and limited novelty claim

25–33mostly add fixed raw-attribute statistics to a33parameter head. Extra statistics have often been matched by capacity/FOUR controls, and100/200epochs did not reliably help. Whether task-learned attribute transformations improve background calibration remains a different, untested question. This is a hypothesis, not a diagnosed cause of previous failures.

Use shared phi = Linear(d,16)->ReLU->Linear(16,8), with16d+152parameters. Normalize each learned node vector to unit length, then normalize the training-neighbor sum. Nonlinearity precedes aggregation: this representation is not recoverable from the old raw mean caches. No attention, extra self-supervised loss, adaptive lambda or new sampler.

For candidate(u,v), subtract phi(v) from the neighbor sum foru iff the training edge exists, and likewise forv; empty contexts zero. Define du=zv·mu−zu·mu, dv=zu·mv−zv·mv. New CONTRAST head reads[(du+dv)/2,abs(du−dv)] through the existing2->8->1zero-output33parameter head. This preserves endpoint symmetry. The graph host and oldL3 remain real and candidate masked under their original semantics.

## Controls

All four new arms share the same phi architecture and seed initialization, Adam groups/LRs, host initialization, graph, negatives and budget:

1. LEARNED_CONTRAST: centered directional evidence.
2. LEARNED_RAW: mean and absolute directional difference of cross supports without subtracting own backgrounds; same33parameter head.
3. LEARNED_FOUR: all four cross/own dot products through4->4->2->1(33parameters), output symmetrized over endpoint swap. Layer shapes differ, so do not claim identical head tensors; encoder and host match exactly.
4. LEARNED_SHUFFLE: same centered formula with background node correspondences cyclically permuted within exact training degree and raw self-coherence bins. Query endpoints/raw cosine stay unchanged; graph and original host backgrounds stay real. For donor rows that equalu/v, remove the original target edge exactly. Bins are label-free, fit only training graph and raw attributes. Report donor and actual feature change rates; low change prevents a mechanism claim.

Reuse completed29NO_SOC andCAPACITY fixed20/50records for paired seeds0–2. NO_SOC contains originalL3, only lacks a new supplement. Those references are smaller, not capacity-matched to the new encoder. Attribution relies on the four learned arms. Shuffle bins use pre-mask training degrees and fixed raw coherence, not learned coherence or candidate-masked degrees. Save actual validation-prefix input-change rate; at least50% per seed is required to treat the shuffle as an effective promotion control.

## Budget and decision

Cora/PubMed/CiteSeer×seed0/1/2×4newarms =36trajectories from initialization, fixed20epochs primary. Save5/10/20scores, intermediate checkpoints, gradients, embedding variation and branch probes. Same existing graph split, no fresh holdout and no test.

Only if a dataset's fixed20MRR candidate has positive paired mean and>=2/3wins versus both originalL3 reference and same-encoder FOUR, plus positive mean versus RAW and SHUFFLE, continue all4arms/3seeds for that dataset from the same20Adam/RNG checkpoint to fixed50. This is same-trajectory budget robustness on reused validation, not independent confirmation. No p-value or all-dataset requirement. Other useful metrics are preserved as exploratory rather than deleted, but they do not automatically trigger an expensive expansion.

At most36newtrajectories and36same-trajectory extensions. No automatic100/200epochs, new architecture/rank/LR tuning, test evaluation, figures or manuscript work. If controls explain the gain, stop the mechanistic claim, retain originalL3 and all useful scoped results.

## Correctness and feasibility

Before real screen: target-deletion versus exact neighbor enumeration, endpoint swap with a nonzero head, zero initial added logit, finite losses, encoder nonzero gradient after the second optimizer step, equal learned-arm capacity, same encoder init hash. First-step encoder gradient zero under a zero output head is expected. Check learned embedding variance/collapse. All normalization is per node/vector; no validation-fitted statistics.

Dense X->16 and sparse A*z are computed once per decoder call; no candidate×neighbor×raw-attribute storage. Up to4workers,3BLASthreads each,VRAMadmission and2GiB disk reserve. Use mei_env on10.16.126.245. OldROLE queue stopped on explicit user direction; complete/partial records preserved. Stop foreground after actual stable detached training.

## Independent novelty audit

The audit conditionally approves this small screen, not an established innovation. A linear-only variant is standard low-rank PSD bilinear/metric learning, so was rejected as the chosen direction. Nonlinear phi with neighbor aggregation also uses established Deep Sets/GraphSAGE ingredients. The potentially defensible contribution is the specific shared learned space plus directional background subtraction and its controlled LP evidence; no first-ever encoder, contrastive-learning loss, full distribution matching or native hypergraph information claim.

Primary references checked by the audit agent:
- Deep Sets: https://arxiv.org/abs/1703.06114
- GraphSAGE: https://arxiv.org/abs/1706.02216
- LowFER: https://proceedings.mlr.press/v119/amin20a.html
- LPFormer: https://arxiv.org/abs/2310.11009
- Link Prediction Without Learning: https://github.com/simondelarue/link-prediction-without-learning

No search can guarantee worldwide absence of an equivalent formulation. If FOUR/RAW/SHUFFLE match, do not rename generic semantic encoding as an independently established calibration mechanism.
