# V18.1C deterministic canonical rebaseline

**FINAL_STATUS: `CANONICAL_SIGNAL_PRESENT`**

## Protocol and integrity

The canonical path uses the exact V18.1R-verified segment-reduction implementation (`torch.segment_reduce`, SHA-256 `831570b9a4b9ebbb1d52096d832d99033d17c2853dfe812d4738d9e7a5e6adc1`). PyTorch deterministic algorithms and deterministic cuDNN were enabled; TF32 was disabled. The frozen NCNC backbones, V18 feature caches/splits/candidate and negative schedules, model definitions, optimizer, learning rates, batch sizes, and five-epoch validation evaluator were held fixed. The underlying V18 implementation arm mapping is recorded in `01_CANONICAL_IMPLEMENTATION.json`.

The duplicate gate **PASS**: 24 dataset/seed/arm cells, 48 independent executions. Checkpoint-file SHA-256 and final validation score-vector SHA-256 matched within every pair. Paired arms also share the same cached training traces and initialization streams. Test remained sealed; no residualization, gating, CRIB, architecture or hyperparameter change was run. Innovation 1 remains FINAL_FROZEN. A report-only `finalize.py` path reference was corrected after training; it was not used by training, and its before/after hashes are recorded in `02_DUPLICATE_REPRODUCIBILITY.json`.

## Deterministic Phase-A signal

Sign convention: `DeltaCE = CE(comparator) - CE(RAW)` and `DeltaMRR = MRR(RAW) - MRR(comparator)`; positive values favor RAW. The full per-seed metrics are in `03_CORA_RESULTS.json`, `04_PUBMED_RESULTS.json`, and `05_PAIRED_CONTRASTS.json`.

| Dataset | Signal class | RAW vs Z: mean ΔCE; CE wins | RAW vs SHUFFLE: mean ΔCE; CE wins | RAW vs NULL: mean ΔCE; CE wins |
|---|---|---:|---:|---:|
| Cora | STRONG_SIGNAL | 0.002317; 3/3 | 0.001562; 3/3 | 0.001838; 3/3 |
| PubMed | STRONG_SIGNAL | 0.005075; 3/3 | 0.003960; 3/3 | 0.002916; 2/3 |

RAW-vs-Z paired DeltaMRR means are Cora 0.000141 and PubMed 0.002982. RAW-vs-SHUFFLE paired DeltaMRR means are Cora -0.000716 and PubMed 0.002359. RAW-vs-NULL paired DeltaMRR means are Cora 0.001430 and PubMed 0.002826.

## Historical context and next step

V18 remains `CHRI_KILL / CHRI_TRANSFER_WEAK`; V18.1 remains `V18_1_REPRODUCTION_MISMATCH` and did not run its Phase-A optimization variants. Their metrics are shown descriptively beside V18.1C in `06_HISTORICAL_COMPARISON.md`. V18 and V18.1 used the old atomic-reduction numerical path; those trajectories remain historical evidence and are not claimed to be reproduced numerically by V18.1C.

**Should V18.1 residualization resume?** Yes, as a separately authorized next task and only under `CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1`. It is not started here.

**Test opened:** NO. **Innovation 1 modified:** NO. **Final C2C handoff status:** CANONICAL_SIGNAL_PRESENT.
