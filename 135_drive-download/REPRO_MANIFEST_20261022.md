# Reproducibility manifest — experiments of 2026-10-21/22

Server: `/home/zhoulihui/DCDLP_MAIN` (V100 16 GB, 40 cores, 125 GB RAM).
Env: `source /home/zhoulihui/DCDLP_MAIN/env.sh` (conda `mei_env`, py3.11, torch 2.8.0+cu128, pyg 2.5.3)
plus `PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs`.
No internet on the server. Test splits were never opened or deserialized.

## Code (sha256 prefix, full hash on server)

| File | sha256[:16] | Role |
|---|---|---|
| `L3_ANCHOR_SET100_20261021/runner.py` | f1ac3733bebc7939 | CiteSeer 4-arm anchored head |
| `L3_ANCHOR_PUBMED_20261022/runner.py` | 198237a0a3e8afad | PubMed replication (`ANCHOR_DS=pubmed`) |
| `L3_COLLAB_ANCHOR_20261022/anchor_runner.py` | 0bd1af6994dfe082 | Collab ANCHOR_ONLY (keeps 33p head) |
| `L3_RESP_SET_COLLAB100_20261021/runner.py` | c33bfc049da3612f | Collab M0/RESP_SET/RAW_SET (fixed broadcast) |
| `L3_ANCHOR_SET100_20261021/PROTOCOL.md` | 6231f41301f6a560 | Pre-registration, CiteSeer |
| `L3_ANCHOR_PUBMED_20261022/PROTOCOL_PUBMED.md` | 08874d205ed0d323 | Pre-registration, PubMed |

## Data and caches (regenerated from frozen inputs)

| Artifact | Size | Command |
|---|---|---|
| collab inputs (`cache/{x,train,valid_pos,valid_neg,keys,ptr,ix,negative_seed*}`) | 242 MiB | `python PAPER_OGBL_COLLAB_20261019/runner.py inputs` |
| collab exact features (`/dev/shm/DCDLP_COLLAB_20261019`) | 5.9 GB shm | `NUMBA_NUM_THREADS=32 python PAPER_OGBL_COLLAB_20261019/runner.py features` |
| collab event bank (`/dev/shm/RESP_SET_COLLAB_20261021`) | 3.76 GB shm | `python L3_RESP_SET_COLLAB100_20261021/runner.py prepare` |
| CiteSeer context cache | 8 MB | `python run.py prepare --dataset citeseer` (PAPER_THREE tree) |
| CiteSeer L2 joint cache | 4 MB | `python L2_JOINT_OPTIMIZATION_20261019/runner.py prepare --dataset citeseer` |
| PubMed context + L2 caches | 90 MB | same two commands with `--dataset pubmed` |
| BUDGET20 20-epoch schedules | 3 datasets | `budget20_common.prepare_schedules()` (FROZEN_POOL_RESAMPLE_V1) |
| CiteSeer event caches for anchors | 24 MB | copied from `40_L3_RESPONSE_GRAPH100_20261021/cache` |
| PubMed anchor event cache | 484 MB | `python L3_ANCHOR_PUBMED_20261022/runner.py prepare` |

## Runs

| Experiment | Command | Fits | Results |
|---|---|---|---|
| CiteSeer anchored head | `python controller.py` in `L3_ANCHOR_SET100_20261021` | 12 | `results/{M0,ANCHOR_ONLY,RESP_SET,ANCHOR_SET}/seed{0,1,2}` |
| PubMed replication | `ANCHOR_DS=pubmed python controller.py` in `L3_ANCHOR_PUBMED_20261022` | 12 | same layout |
| Collab M0/RESP/RAW | `python scheduler.py` (two-slot, memory-gated) | 9 | `L3_RESP_SET_COLLAB100_20261021/results` |
| Collab ANCHOR_ONLY | `python anchor_runner.py train --arm ANCHOR_ONLY --seed {0,1,2}` | 3 | `L3_COLLAB_ANCHOR_20261022/results` |

All runs are idempotent per `(arm, seed)` via `result.json` + `fcntl` locks.

## Analysis scripts (local, `experiments/`)

| Script | Purpose | Output |
|---|---|---|
| `bootstrap_citeseer.py` | query-level paired bootstrap, CiteSeer 40/41 scores | `logs/bootstrap_citeseer.txt` |
| `power_analysis.py` | MDE at 80% power | `logs/power_analysis.txt` |
| `analyze.py` | paired arm table, anchor experiment | `logs/anchor_analysis.txt` |
| `degree_gate.py` | degree stratification + gate, CiteSeer/PubMed | console |
| `collab_analysis.py` / `collab_degree.py` | collab paired/degree analysis | console |
| `resp_table.py` | collab response-arm table from result.json | console |

## Known deviations and fixes (disclose)

1. 20-epoch negative schedules were regenerated with `FROZEN_POOL_RESAMPLE_V1` (first five epochs
   bitwise identical). Citation reproduction was exact anyway (M0 seed0 MRR 0.905620, old-L3 0.914547).
2. `torch_sparse`/`torch_scatter` vendored from the host's `.deps` (0.6.18 / 2.1.2).
3. `datasketch` shim: import-time only, used nowhere in the reported arms (BUDDY only).
4. `ogb` shim: rank `1 + #{neg > pos} + 0.5·#{neg == pos}` over the shared 100k pool; verified against
   the runner's own `global_pool_mrr` formula.
5. Collab response broadcast bug: `(N,1)+(N,)→(N,N)`; fixed with `reshape(base.shape)`. Invalid results
   quarantined in `results_invalid_bug/`. M0/ANCHOR_ONLY were unaffected.
6. `prepare` is not invoked by `smoke`/`train`; PubMed required an explicit prepare.
