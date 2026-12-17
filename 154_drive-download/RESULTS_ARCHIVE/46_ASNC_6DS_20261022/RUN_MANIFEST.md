# Run manifest

Server: `/home/ubuntu/research/PAPER_INNOVATION_SNAPSHOT-2/`
Python: `/home/ubuntu/research/venv/bin/python` (torch 2.6.0+cu124, PyG 2.5.3)
Data: `/home/ubuntu/research/PAPER_INNOVATION_SNAPSHOT-2/DATASETS/citation/{citeseer,cora,pubmed,amazon_photo,coauthor_cs,amazon_computers}.npz`
Host runs: `experiments/resp_hn_runs/<dataset>/<arm>_mix*/seed<k>/`
External runs: `experiments/external_runs/<dataset>/{ELPH,GCN_DOT}/seed<k>/`
ELPH checkpoints: `/home/ubuntu/research/DCDLP_WORK/ELPH_CKPT/`

## Commands (run from experiments/)

```bash
# pools (A–E) for all datasets
python build_mix_pools_fast.py

# hosts: M0 (5 seeds citation, 3 seeds large), RAW_SET/RESP_SET (citation)
python resp_hn_harness.py --ds <ds> --seed <k> --arm M0 --tag mix
python resp_hn_harness.py --ds <ds> --seed <k> --arm RAW_SET --tag mix
python resp_hn_harness.py --ds <ds> --seed <k> --arm RESP_SET --tag mix

# external GCN-IP (100–200 epochs, 3 seeds)
python external_gcn.py --ds <ds> --seed <k> --hidden 64 --lr 0.01 --epochs 200 \
  --dropout 0.5 --edrop 0.25 --layers 2 --decoder cos

# ELPH (citation, released checkpoints)
python external_elph.py --ds <ds> --seed <k>

# final method (CDF/mean selector + gates)
python asnc_auto.py                  # -> ASNC_AUTO_FINAL.json
python ci_auto.py                    # -> ASNC_CI.json
python asnc_auto_extra.py            # -> ASNC_EXTRA_HOSTS.json (RAW/RESP A,D)

# ablations / diagnostics
python ablate_final_6ds.py           # -> ABLATE_FINAL.json
python heur_all6.py                  # -> HEUR_FINAL.json
python heur_asnc.py                  # -> HEUR_ASNC.json
python diagnose_mechanism.py         # -> MECHANISM.json
python asnc_holdout_refs.py          # -> HOLDOUT_REFS.json (disjoint references)
python asnc_transfer_refs.py         # -> TRANSFER_REFS.json (independent hard bank + budget)
python hits_final.py                 # -> HITS_FINAL.json (Hits@5/10/20; Hits@20 near-saturated)
python gate_sensitivity.py           # -> GATE_SENSITIVITY.json (threshold sensitivity)
python gated_mean_vs_cdf.py          # -> GATED_MEAN_VS_CDF.json
```

## Notes

- `asnc_auto.py` is the final method.  It selects between null-CDF and null-mean;
  LCN is **not** a candidate in the final selector (it is the `LCN` ablation
  column in `ABLATE_FINAL.json`).
- All results are validation-only.  No script loads a test split.
- `ASNC_AUTO_FINAL.json` aggregates per-seed raw/ASNC metrics, applied fraction
  and CDF/mean votes for M0 (all pools), ELPH/GCN (A,D).
- `host_results/` contains the 144 per-run `result.json` files (metrics and
  configs).  Raw score arrays (`.npz`) remain on the server; they are 10s of MB
  per run and were not copied.
- The previous `asnc_auto_lcn.py` experiment (LCN as a third candidate) was
  rejected because fold-wise selection applied LCN on Amazon Photo A and lost
  0.015 MRR; it is not part of the final method.
