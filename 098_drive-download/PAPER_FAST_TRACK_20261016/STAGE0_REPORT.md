# Stage 0: factual early findings

The proposed contributions have been tested rather than counted in advance. No historical test opened and no frozen model definition changed.

## Exact implicit pool

Server V100 correctness: PASS, float64/float32 output and active-weight backward, repeated/empty/ReLU-zero/max-tied cases, endpoint swaps and full candidate aggregation. The controller keeps raw results in `implicit_pool/runtime/RESULTS.json`.

However, on the fixed real sample, median fastest-explicit/range forward+backward time ratios were:

| Dataset | 16 support kernels | 9 full-candidate encoder pools |
|---|---:|---:|
| Cora | 0.10006 | 0.95018 |
| PubMed | 0.10080 | 0.95883 |

Ratios >1 would favor range. These observations do not show practical speedup on the sampled real distribution. This is a kernel/candidate microbenchmark, not an integrated NCNC end-to-end timing. Preserve the mathematically valid algorithm/prototype but **do not promote it as a demonstrated efficiency innovation**. No GPU-kernel rescue tuning or model expansion is triggered.

## Size–semantic binding

Label-free precheck gate was locked as at least5% of sampled train AND discovery candidates having changed joint moments under multiplicity-preserving binding shuffle. Discovery changed fractions: Cora2.6187%, PubMed4.0600%, CiteSeer1.5758%. All fail. JOINT/MARGINAL/ATTR_SUPPORT/BIND_SHUFFLE training is NOT_RUN, with no gate relaxation. See `semantic_binding/SEMANTIC_GATE_REPORT.md`.

This is insufficient powered control coverage under the declared screen, not a proof that no size–semantic information exists. It is also not a performance rejection because these neural candidates were not fitted.

## Remaining launched screen

The highest-value missing evidence is now the common-discovery-population comparison against official LPFormer and the frozen NCNC/M1/M3/H references: three datasets × three seeds × five methods, all fixed20epochs with metrics at5/20. It protects valid conventional COS gains and determines external competitiveness without inventing another acronym. LPFormer official PPR training semantics differ as documented in PROTOCOL; equal epochs are not full convergence or equal compute. All45 jobs are scheduled by the detached controller and completed results are resumable.

No new innovation is declared. These screens help decide which contribution claims remain worth pursuing.
