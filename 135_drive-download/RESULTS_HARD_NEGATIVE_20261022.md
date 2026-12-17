# ⚠️ RETRACTED HEADLINE — hard-negative evaluation (2026-10-22)

> **CORRECTION (2026-10-22, after a third-party integrity audit):** the pools described below are **not**
> CN>=1 pools. Direct measurement of pool A on the training graph gives **46.6% CN=0, 34.0% CN=1,
> 19.4% CN>=2**. Root cause: the builder anchored on an endpoint `a` of the *validation positive* `(u,v)`
> and paired the other endpoint with `a`'s neighbours; because `(u,v)` is held out, `a` is not a neighbour
> of the other endpoint in the training graph, so the intended 2-hop path does not exist for unseen
> positives. All numbers in this file measured on pools A/B are therefore **mixed-hardness**, not
> "structurally plausible", and the 3.9x/3.93x headlines below must not be cited. The specificity
> control (pool C) is also confounded: pool C is far easier (AUC 0.923 vs 0.722), so it does not isolate
> hardness from plausibility.
>
> Additional audit findings to fix before any re-use: 28,072 / 60,084 validation positives also occur in
> the training graph (repeated collaborations), so evaluation mixes seen and unseen positives
> (H@50 ~0.997 seen vs ~0.316 unseen); pool-size/duplication bookkeeping is inconsistent across runs;
> and the "3/3 seeds" statements have seed-level p>=0.17 for the official-pool contrasts.
>
> A corrected protocol is required: (1) build pairs via a **training-graph common neighbour**
> `x in N_train(u) cap N_train(v)`, then `w in N_train(x)`, pair `(u,w)`, verifying CN>=1 on the training
> graph; (2) evaluate only on the **32,012 unseen positives** (separately report seen positives);
> (3) stratify by CN and by seen/unseen; (4) score ANCHOR_ONLY on the same pools; (5) seed-level CIs.
> Everything below is retained only as a record of the invalid run.

---

# Hard-negative evaluation — the Q2-strength result (2026-10-22)

Question: on the official collab pool the head effects are marginal and partly a reshuffle. Is that
because the pool is trivial? Census: **99,940 / 100,000 negatives have CN = 0** (43 with CN=1, 17 with
CN>=2). A random non-edge is structurally implausible, so the benchmark cannot test discrimination.

## Design

- Hard pool: for each of the 60,084 validation positives, sample 2-hop non-edges (CN>=1) from the
  training graph; take the union -> **490,776 unique hard negatives**, used as a shared pool
  (the same semantics as the official shared pool, but structurally plausible).
- Frozen epoch-100 checkpoints, no retraining: M0, RESP_SET, RAW_SET (collab L3 runs) and ANCHOR_ONLY.
- Scoring path: isolated workspace `HARD_EVAL/` with an extended key set (5,127,245), rebuilt exact
  features (217 M tokens) and event bank; the official cache is untouched.
- Test data never opened.

## Results (3 seeds, epoch 100)

| Arm | Hits@10 | Hits@50 | MRR | AUC | AP |
|---|---:|---:|---:|---:|---:|
| M0 | 0.00232 | 0.00907 | 0.00176 | 0.7223 | 0.4818 |
| RESP_SET | **0.01120** | **0.03519** | **0.00492** | **0.7278** | **0.5237** |
| RAW_SET | 0.00269 | 0.02595 | 0.00269 | 0.7315 | 0.5192 |

Paired deltas, per seed:

| Contrast | Hits@50 | Hits@10 | MRR | AUC |
|---|---|---|---|---|
| RESP − M0 | **+0.02612** [0.0213, 0.0184, 0.0386] **3/3** (3.9× relative) | +0.00888 **3/3** | +0.00316 **3/3** | +0.0055 **3/3** |
| RESP − RAW | +0.00924 **2/3** | +0.00851 **3/3** | +0.00223 **3/3** | −0.0037 **0/3** |

Pool split-half (same scores, disjoint negative halves): RESP − M0 Hits@50 = **+0.0391** on half A and
**+0.0517** on half B, both 3/3. Query-level pooled CI ±0.00089 (optimistic; the binding uncertainty is
between seeds, SD of the deltas 0.011).

## Reading

1. **The method's value appears exactly where the official benchmark is blind.** On 99.94%-trivial
   negatives RESP_SET is worth +0.0038 Hits@50; on CN>=1 negatives it is worth +0.0261 (3.9×). The
   absolute numbers collapse (AUC 0.72), which is the point: the hard pool is not saturated.
2. **It is not just a set encoder.** Against the same-capacity RAW control, RESP wins Hits@10 (3/3),
   MRR (3/3) and Hits@50 (2/3). It loses AUC to RAW (0/3), so the response-specific claim is scoped to
   top-K/listwise metrics, not pair discrimination.
3. **The easy-pool "reshuffle" is explained.** With no structurally plausible negatives there is nothing
   to discriminate; the head can only reshuffle. Providing hard negatives turns the same features into a
   large top-K gain.

## Claim this supports

> On a structurally plausible negative pool (CN>=1, 490k pairs), the deletion-response set encoder
> improves Hits@50 by 3.9× relative to the host and 1.36× relative to a same-capacity raw-cosine control,
> with consistent gains in Hits@10 and MRR across 3 seeds and both pool halves.

Boundaries: single host family, novel pool (must be pre-registered for the paper), AUC vs RAW is negative,
absolute AUC 0.72, 3 training seeds.

## Artifacts

- Workspace: `/home/zhoulihui/DCDLP_MAIN/HARD_EVAL/` (isolated cache; official cache untouched).
- Scores: `HARD_EVAL/L3_HARD_EVAL/results/{arm}/seed{0,1,2}/validation_epoch100.npz` + `hard_eval.json`.
- Setup/scoring: `setup_hard_eval.py`, `hard_eval.py`, `score_hard.sh`, `L3_HARD_EVAL/hard_runner.py`.
- Pool: `HARD_EVAL/PAPER_OGBL_COLLAB_20261019/cache/valid_neg.npy` (490,776 x 2).


## Pool-construction robustness (point 1) — PASSED

Pool B uses a different sampler: anchor on the higher-degree endpoint of each positive, degree-match
within 2x, and require CN>=2 for half the queries (RNG 20261023). Union = 270,391 negatives (smaller than
pool A's 490,776, so absolute numbers are not comparable; the contrasts are).

| Arm (pool B, 3 seeds) | Hits@10 | Hits@50 | MRR | AUC | AP |
|---|---:|---:|---:|---:|---:|
| M0 | 0.00833 | 0.02890 | 0.00532 | 0.7444 | 0.5781 |
| RESP_SET | **0.03625** | **0.11351** | **0.01524** | 0.7485 | **0.6063** |
| RAW_SET | 0.01456 | 0.08684 | 0.00772 | 0.7507 | 0.6017 |

RESP − M0: Hits@50 **+0.0846 (3.93x, 3/3)**, Hits@10 +0.0279 (3/3), MRR +0.0099 (3/3), AP +0.0282 (3/3),
AUC +0.0042 (2/3).
RESP − RAW: Hits@10 +0.0217 (3/3), MRR +0.0075 (3/3), Hits@50 +0.0267 (2/3), AP +0.0046 (2/3),
AUC −0.0021 (1/3).

The response advantage replicates under an independent hard-negative construction, with a larger effect,
and keeps the same metric signature (top-K/MRR/AP positive, AUC not). **The result is not an artifact of
one pool.**


## Point 3 feasibility — citation hard-negative evaluation

Census first: the CiteSeer validation pool has **12 / 4,540 negatives with CN>=1** (max CN=2), i.e. the
same trivial-pool construction as collab. A hard-negative evaluation there is therefore meaningful but
cannot reuse the official pools.

Blocker: the citation pipeline fixes the validation candidate set in
`result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/sealed_inputs/{ds}.npz`, and downstream caches
(`context_cache`, L2 `struct/donor`, event cache) plus hash assertions (`ref['input_hashes']`,
`verify_lock`) are built against it. Extending the validation keys in place would break every archived
citation run's reproducibility.

Required (not yet run): a separate citation workspace with its own copy of the runtime, an extended
`valid_neg` (CN>=1 per query), rebuilt context/L2/event caches, and the input-hash assertions relaxed to
the new sealed inputs. Estimated 2-3 h engineering + 15 min compute per dataset; no retraining (frozen
checkpoints). Recommended as the next step after the collab hard-negative training result.


## Specificity control — pool C (degree-matched, CN=0): the effect is structural

Pool C samples non-edges whose endpoint degree matches the positive's endpoint (within 2x) but with
**zero common neighbours**: same degree hardness, no structural plausibility. Union = 580,532 pairs.

| Arm (pool C, 3 seeds) | Hits@10 | Hits@50 | MRR | AUC | AP |
|---|---:|---:|---:|---:|---:|
| M0 | **0.53963** | **0.56122** | **0.52105** | 0.92352 | 0.79831 |
| RESP_SET | 0.51948 | 0.55078 | 0.49695 | **0.92535** | 0.79618 |
| RAW_SET | 0.52449 | 0.55177 | 0.49435 | 0.91667 | 0.78649 |

RESP − M0: Hits@50 **−0.01044 (0/3)**, Hits@10 −0.02015 (0/3), MRR −0.02410 (0/3), AUC +0.00182 (2/3).
RESP − RAW: Hits@50 −0.00099 (1/3), Hits@10 −0.00501 (1/3), MRR +0.00260 (2/3).

**Interpretation.** With CN>=1 negatives the response encoder gains 3.9x Hits@50 over the host; with
degree-matched CN=0 negatives it *loses* 0.010 Hits@50 in all three seeds. The advantage is therefore
specific to **structural plausibility**, not to pool hardness, degree distribution, or pool size. This
closes the main confound a reviewer would raise against the hard-negative claim.
