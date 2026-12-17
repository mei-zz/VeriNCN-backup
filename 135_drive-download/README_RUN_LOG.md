# Run log — server rebuild + two validation experiments (2026-10-21/22)

Server: `10.16.15.66`, `/home/zhoulihui/DCDLP_MAIN` (fresh host; the snapshot's `/home/ubuntu` tree did not exist).
40 CPU cores, 125 GB RAM, 63 GB `/dev/shm`, 1× V100 16 GB. Env `mei_env` (py3.11, torch 2.8.0+cu128, pyg 2.5.3).

## What was rebuilt

- Uploaded collab code + `collab.zip`, citation code tree, and the 3.8 GB frozen runtime
  (`result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32`).
- Regenerated all derived caches from frozen inputs:
  - collab `inputs` (4.64 M candidates) and `features` (165.7 M exact tokens, 18 min, `/dev/shm` 5.9 GB);
  - collab event bank (117.5 M events, 3.76 GB, 125 s); toy exactness `max_error = 0.0`;
  - citation `context_cache/citeseer`, `L2_JOINT_OPTIMIZATION/citeseer` cache, and BUDGET20 20-epoch schedules.
- Vendored `torch_sparse 0.6.18` / `torch_scatter 2.1.2` from the host's `.deps` (no internet on server).
- Two import-only shims, both documented and **not** used by the reported arms:
  - `stubs/datasketch`: BUDDY's `hashing.py` imports it at module load; our arms never instantiate it.
  - `stubs/ogb`: memory-safe OGB rank evaluator (`rank = 1 + #{neg > pos} + 0.5·#{neg == pos}`;
    Hits@K = mean(rank ≤ K)), used by the collab official Hits@50 path because `ogb` is unavailable
    offline. ogbl-collab uses a shared 100k pool (60,084 positives), so ranking is done by sorted
    search rather than an N×K broadcast; the first version OOM'd on a 5.5 PiB broadcast, which killed
    RESP_SET seed0 at its epoch-20 eval. Fixed and unit-tested.

## Experiment A — collab gate (frozen protocol)

`L3_RESP_SET_COLLAB100_20261021`: M0 / RESP_SET / RAW_SET × 3 seeds × 100 epochs, official
ogbl-collab validation, Hits@50 over 100k negatives. Two-slot scheduler (M0 + one bank arm),
memory-gated at 8 GB free. Test never opened. Smoke peak 6,180 MiB; params 32,680 (RESP adds 1,169).

## Experiment B — anchored head (new, pre-registered)

`L3_ANCHOR_SET100_20261021`: M0 / ANCHOR_ONLY / RESP_SET / ANCHOR_SET × 3 seeds × 100 epochs, CiteSeer
fixed-100, same negatives/init/host as the 40/41 runs. Anchor = the old-L3 head design (`[cos,r]→8→1`,
zero-init, 33 p) trained jointly. Decisive question: does the response set encoder add anything **on top
of** the validated matched-contrast head? Kill rule in `PROTOCOL.md`.

Reproduction caveat: regenerated 20-epoch schedules give M0 seed0 MRR 0.90562 vs historical 0.909283;
all four arms share the same schedule, so the internal contrast is valid, exact reproduction is not claimed.

## Status (2026-10-22 01:15 UTC+8)

- A: M0 seed0 at epoch 64 and still training; scheduler marked FAILED after the evaluator OOM and is
  being auto-restarted by the watchdog once the live M0 fit ends. Remaining 8 fits, ETA ≈ 6–8 h.
  Collab epoch-20 diagnostic: ordinary Hits@50 = 0.6278 (M0).
- B: **COMPLETE 12/12**. Results and decision in `RESULTS_ANCHOR_20261022.md`.
  M0/RESP_SET and ANCHOR_ONLY reproduce the historical 40/41 and old-L3 numbers exactly.
- A watchdog (`DCDLP_MAIN/watchdog.sh`) restarts a stopped controller/scheduler; it uses `ps` because
  `pgrep` is absent. An earlier `pgrep`-based version spawned duplicate schedulers; those were killed.
- C: PubMed degree-stratified replication (`L3_ANCHOR_PUBMED_20261022`), pre-registered in
  `PROTOCOL_PUBMED.md`. Origin: on CiteSeer the composite's gain was entirely in `min(deg)<4`
  (+0.0127 MRR, 3/3) and negative at `deg>=4` (see `RESULTS_ANCHOR_20261022.md`). PubMed has 2,216
  queries (~10× power). PubMed context + L2 caches were generated from frozen inputs; event cache
  484 MB. 12 fits, ~10 min each. A derived degree gate (use the composite for `deg<4`, M0 otherwise)
  gave +0.0104 MRR over M0 on CiteSeer with zero new parameters; it is a secondary, clearly labelled
  post-hoc rule tested out-of-sample by C.
- Statistical resolution: at 227 queries the 80%-power MDE is 0.026 MRR / 0.006 AUC, i.e. every head
  effect pursued in batches 25–38 was 3–10× below the detection floor. See
  `ANALYSIS_citeseer_uncertainty.md`; this is a paper-level methodological contribution.


## 2026-10-22 01:50 — collab evaluation bug (invalid runs quarantined)

The collab `Wrapped` response arms added a 1-D response `(N,)` to a 2-D base `(N,1)`, broadcasting to
`(N,N)`. `eval_ncnc` then flattened and scored 61.3 M "positives" against 102.2 M "negatives".
RESP_SET seed0 therefore reported Hits@50 0.191 with AUC 0.984 and AP 0.981 — an impossible
combination that exposed the bug. Verified with `shape_check2.py`: base `(8,1)`, wrapped `(8,1)` after
the fix (`reshape(base.shape)`).

- Invalid results moved to `L3_RESP_SET_COLLAB100_20261021/results_invalid_bug/`; never cite them.
- M0 and ANCHOR_ONLY are unaffected (they return the base tensor directly).
- Remaining jobs re-queued in `collab_final_sched.py`: ANCHOR_ONLY ×3 first (memory-gated, max 3
  concurrent), then RESP_SET/RAW_SET ×3 each, with up to 2 retries. The earlier `pgrep`-based watchdog
  was stopped (it cannot see the new scheduler name).
- ANCHOR_ONLY is the main method's first powered cross-network test: `anchor_runner.py` keeps the
  host's 33p head instead of zeroing it (smoke: 31,544 params, 2,321 MiB peak).
