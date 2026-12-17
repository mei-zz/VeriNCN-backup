# Protocol

## Data and splits

| dataset | nodes | feats | graph type | train / val / test |
|---|---:|---:|---|---|
| CiteSeer | 3,327 | 3,703 | citation | 85 / 5 / 10 |
| Cora | 2,708 | 1,433 | citation | 85 / 5 / 10 |
| PubMed | 19,717 | 500 | citation | 85 / 5 / 10 |
| Amazon Photo | 48,362 | 745 | co-purchase | 85 / 5 / 10 |
| Coauthor CS | 18,333 | 6,805 | co-authorship | 85 / 5 / 10 |
| Amazon Computers | 87,229 | 767 | co-purchase | 85 / 5 / 10 |

All splits are constructed from a 85/5/10 edge partition.  The test 10% is not
loaded by any script in this package; only `valid_pos` (5%) and candidate
non-edges are used.  `test_opened = False` throughout.

## Candidate pools

Each query has one positive and 20 negatives.

| pool | composition |
|---|---|
| random | 20 uniform non-edges |
| hard | CN/degree-matched non-edges (label-blind) |
| A_10_6_4 | 10 random + 6 CN=1 + 4 CN≥2 |
| B_5_5_10 | 5 random + 5 CN=1 + 10 CN≥2 |
| C_15_3_2 | 15 random + 3 CN=1 + 2 CN≥2 |
| D_random2hop | 10 random + 10 two-hop non-edges |
| E_7_7_6 | 7 random + 7 CN=1 + 6 CN≥2 |

Pools are sampled label-blind from the complement of the training graph and the
validation pairs.  The same pools are used for every host and seed.

## Hosts / baselines

- **M0** — NCN-style pairwise host with CN/degree/RA-style pair features, trained
  with random negatives (the internal host used in the previous RESP_SET work).
- **RAW_SET / RESP_SET** — prior response-token hosts (citation datasets).
- **ELPH** — released pretrained checkpoints (CiteSeer/Cora/PubMed only).
- **GCN-IP** — 2-layer GCN encoder, row-normalised features, cosine inner-product
  decoder, 200 epochs, 3 seeds (all 6 datasets).
- **CN / AA / RA** — parameter-free heuristics.

Seeds: 5 for M0 and RAW_SET on citation, 3 for RESP_SET/ELPH/GCN-IP and for the
three large datasets.  Mean over seeds reported; per-seed wins in the JSON.

## Metrics

- MRR over the 20-negative candidate list (per-query AP equals MRR for one
  positive; ties counted as 0.5).
- AUC per query, averaged.
- Hits@10/20: Hits@20 is near-saturated (.987–1.000) with 20 candidates; Hits@10
  is informative and is reported.
- ΔMRR and wins/losses over queries (bootstrap 95% CI, 2,000 resamples) for the
  final method.
- `applied` = fraction of outer folds in which the calibration CV accepted a
  transform; `votes` = selected transform counts.

## Calibration discipline

- 5 outer folds over queries; 4 inner folds inside each outer calibration set.
- References are negatives from calibration queries only.
- Inner CV selects between null-CDF and null-mean (and no-op); LCN is an
  ablation, not a candidate in the final selector.
- The held-out query's positive label is never used to fit or select its
  transform.
- The gate is evaluated before any transform; a rejected pool/query is exactly
  the identity.
- Thresholds are fixed across datasets.

## Reproducibility

Scripts: `experiments/asnc_auto.py` (final method), `ablate_final_6ds.py`
(LCN/SGC/SNC ablations), `heur_all6.py` / `heur_asnc.py` (heuristics),
`external_gcn.py`, `external_elph.py`, `diagnose_mechanism.py`, `ci_auto.py`,
`asnc_holdout_refs.py`.

Run artefacts: `ASNC_AUTO_FINAL.json`, `ABLATE_FINAL.json`,
`HEUR_FINAL.json`, `HEUR_ASNC.json`, `GATED_MEAN_VS_CDF.json`,
`MECHANISM.json`, `ASNC_CI.json`, `HOLDOUT_REFS.json`, `TRANSFER_REFS.json`,
`HITS_FINAL.json`, `GATE_SENSITIVITY.json`, `external_runs/`, `resp_hn_runs/`.

## Status

Validation-only.  Test evaluation is the next step and requires explicit
authorisation; no claim in this package depends on test numbers.
