# External-baseline audit (read-only)

Scope: local archive `E:\Z\论文与实验完整总结_20261017`; no server, no new runs, no test scoring.

## Protocol anchor

Formal test table: 16 NCNC arms + LPFormer = 17 rows per dataset, 51 total (`04_正式实验全量数据/正式test全部51个方法数据集组合_6指标均值标准差.csv`). Canonical split, 1:20 candidates (Cora test 527×20; PubMed 4432×20; CiteSeer 455×20), host 5 epochs, 10 seeds, 510 test scores.

## Inventory

| Method | Archive status | Split | Seeds | Epochs | Protocol note |
| --- | --- | --- | --- | --- | --- |
| CN, AA, RA | `06_.../result/PAPER_FINAL_EXPERIMENTS/02_BASELINES/CLASSICAL_VALIDATION.json`; new test pass in `10_后续实验_20261017/classical_test/results` | test (new; validation also available) | deterministic | n/a | same canonical test 1:20 candidates; training-adjacency only; no seeds |
| NCN (4 arms) | `04.../11_TABLES/HOST_GENERALIZATION_VALIDATION.csv`; `result/PAPER_FINAL_EXPERIMENTS/06_HOST_GENERALIZATION` | validation only | 10 | 5 | 120 runs; `ncn_test:false` |
| LPFormer | `04.../02_BASELINES/*_LPFORMER_PREPARE.json`; code `06_.../PAPER_THREE_INNOVATIONS_FINAL_20261017/lpformer.py` | test + validation 5/20/100 | 10 | 100 | same canonical test candidates; official global PPR, batch-masked propagation, probability CE |
| V17.3 NCN/NCNC/NSLR-HMANN/R-HSPE | `06_.../HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/PAPER_MAIN_TABLE.md` | test | 5 | 100 / 5000 | same candidates, validation-selected checkpoint; not a 5-epoch table row |
| Fast-track screen | `06_.../PAPER_FAST_TRACK_20261016/PER_SEED_METRICS.csv` | new 80/10/10 resplit | 3 | 20 | not canonical |
| Actor transfer | `06_.../PAPER_EXTERNAL_ACTOR_20261017/ALL_PER_SEED_METRICS.csv` | external Actor | 3 | 100 | different graph/candidates |
| SEAL, BUDDY, Neo-GNN, ELPH | only NOT_COMPARABLE rows in `BASELINE_AUDIT.md` | — | — | — | never run |
| GCN, GAE, GraphSAGE, PPR standalone | absent | — | — | — | never run |

## Comparability

- **Protocol-clean external test:** LPFormer (100 epochs) and deterministic CN/AA/RA (training adjacency only).
- **Partially comparable test:** V17.3 100-epoch NCN/NCNC/NSLR-HMANN (5 seeds, validation-selected checkpoint); cannot enter a 5-epoch table.
- **Validation only:** NCN four arms, 120 mechanism controls, 210 budget study, 60 capacity-matched routing controls.
- **Different split/graph:** fast-track resplit, Actor transfer.
- **Missing:** SEAL/BUDDY/ELPH/Neo-GNN/GCN/GAE/GraphSAGE; NCN test.

## Gaps and feasible next steps

1. **CN/AA/RA at test — completed 2026-10-18.** Deterministic, training-adjacency-only; results in `10_后续实验_20261017/classical_test/`. Test values are far below the 20-epoch complete model.
2. **NCN test** — existing 120 checkpoints on the server; `common.test_score` hardcodes NCNC, so a one-argument code change plus explicit authorization is required. No local weights.
3. **Modern external neural baseline** — SEAL/BUDDY/ELPH/Neo-GNN or similar; zero archive coverage; would require implementation, training freeze and a new test pass. Largest reviewer-facing hole.
4. **GCN/GAE/GraphSAGE** — cheap encoder baselines if breadth is demanded, but weak for this 1:20 ranking task.
5. **LPFormer validation budget** — already computed from stored validation scores; useful as a budget-matched external reference, not a test replacement.
6. **Documentation** — state explicitly that V17.3/fast-track/Actor results exist but are excluded for budget/split reasons.

## Bottom line

The archive supports LPFormer plus deterministic CN/AA/RA as protocol-clean external test references, and strong internal controls. A Q2/Q3 submission still needs one modern external neural baseline; NCN test is the cheapest additional strengthening but requires explicit test authorization. No further test scoring was performed beyond the user-authorized 20-epoch pass and CN/AA/RA pass.
