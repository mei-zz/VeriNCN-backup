# I3-A Real-Candidate Support-Partition Audit

## Decision

**PRECHECK FAILED - DO NOT TRAIN.** The exact support partition sometimes differs at fixed flat-token summaries, but the only observed real-data collision is two Cora training candidate keys. It is absent from all discovery and confirmation pools, and no candidate in PubMed or CiteSeer exhibits the distinction.

## Locked operator

For each candidate pair, compute candidate-masked graph-only R-HSPE rank-pair tokens from the V34A inner-train graph. Each token is assigned to its shared support vertex. Compare candidates with identical complete flat rank-pair multisets, support counts, masked endpoint-degree pairs, common-neighbor counts (CN), and length-3 path counts (P3). A candidate bucket is informative only when the support-group partitions differ while those summaries match exactly. Duplicate token multiplicity is retained.

Candidate class labels were not loaded or used. Candidate IDs came only from the V34A train, discovery and confirmation `keys.npy` files. The target edge was masked when present in the inner-train graph. No test arrays, labels, predictions or metrics were read.

## Results

| Dataset | Pool | Candidate keys | Nonzero support fraction | Informative exact-summary buckets | Candidate contexts in informative buckets | Fraction |
|---|---|---:|---:|---:|---:|---:|
| Cora | train | 32,310 | 11.82% | 1 | 2 | 0.00619% |
| Cora | discovery | 9,408 | 8.65% | 0 | 0 | 0% |
| Cora | confirmation | 9,450 | 8.22% | 0 | 0 | 0% |
| Cora | pooled unique keys | 51,168 | - | 1 | 2 | 0.00391% |
| PubMed | train | 271,260 | 10.41% | 0 | 0 | 0% |
| PubMed | discovery | 79,107 | 6.97% | 0 | 0 | 0% |
| PubMed | confirmation | 79,149 | 6.94% | 0 | 0 | 0% |
| PubMed | pooled unique keys | 429,516 | - | 0 | 0 | 0% |
| CiteSeer | train | 27,864 | 6.10% | 0 | 0 | 0% |
| CiteSeer | discovery | 8,127 | 3.51% | 0 | 0 | 0% |
| CiteSeer | confirmation | 8,127 | 3.72% | 0 | 0 | 0% |
| CiteSeer | pooled unique keys | 44,118 | - | 0 | 0 | 0% |

The single Cora pair of candidates shared support_count=3, token_count=10, masked degree pair [2,4], CN=1 and P3=1, and had the same flat token multiset but different support groupings. It does not appear in discovery or confirmation, so it cannot support a prospective predictive claim.

## Integrity checks

- Candidate-masked inner-train edge hashes matched the V34A split manifests for Cora (3,590 edges), PubMed (30,140), and CiteSeer (3,096).
- Cached graph-token rows were reconstructed exactly for 32 deterministic candidate samples in each of the 9 dataset/split pools (288 checks total).
- Endpoint-swap invariance passed for the same 288 samples.
- Candidate-key hashes and inner-train/ECDF hashes are recorded in `SUPPORT_PARTITION_REAL_AUDIT.json`.
- Runtime: Cora 17.21 s, PubMed 855.05 s, CiteSeer 16.30 s.

## Reproducibility

Script: `audit_support_partition_real.py`
Raw output: `SUPPORT_PARTITION_REAL_AUDIT.json`
Toy exhaustive audit: `../../07_INNOVATION_3/support_partition_exhaustive_precheck.py` and `../../07_INNOVATION_3/SUPPORT_PARTITION_EXHAUSTIVE_TOY_AUDIT.json`.

No model was trained and no server job was started for I3-A.
