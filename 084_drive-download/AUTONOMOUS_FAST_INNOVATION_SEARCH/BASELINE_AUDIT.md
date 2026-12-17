# Baseline and protocol audit

C2C|BASELINE_VERIFIED

Workspace DCDLP-main verified by user-authorized local Git + remote path + selected source SHA256. Local Git root E:/我的资料库/Documents/Downloads/DCDLP-main; origin https://github.com/mei-zz/z.git; commit 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74. Remote /home/ubuntu/DCDLP-main has no .git; commit equality is not claimed. dcdlp.py, frozen run32.py and sprint01.py hashes match local. Existing dirty files preserved.

Realtime remote preflight: Tesla V100 16GiB, 14MiB used, 0% utilization; two OS Python daemons only; 40 CPU cores, 122GiB available RAM; root disk16GiB free. mei_env used. This is a timestamped sample, not a continuing guarantee.

Baseline is exact frozen M3 architecture: official NCNC + frozen-definition R/G/P experts +6→8→3 softmax router. Architecture definitions remain unchanged; all experiment arms are newly trained from scratch for5epochs, final checkpoint. No historical absolute test scores are used. Original canonical training graph and validation candidates, official PyG uniform negative sampler, same per-seed negative schedules0–2, maskinput=True, original dataset-specific NCFG/Adam/dropout retained. Primary validation MRR; secondary CE, Hits10, Hits20, AUC. Canonical validation has been repeatedly used historically; this screen is exploratory, never fresh confirmation.

Reused immutable caches: result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/{data,features,router_features}/FINAL/{dataset}. Sealed input loader decompresses x/train/valid_pos/valid_neg ONLY, never test members. Feature construction receives only x/train/candidate keys, no validation labels or scores. Endpoint attributes are transductively available; class labels are never loaded. Original backbone batch-positive masking and individual structural-feature target masking are retained and explicitly differ, as in baseline; no favorable protocol change is introduced.

New adapter is2→8→1 ReLU,33 parameters, zero last layer; same initialization and active capacity across CAP/MEAN/MAX/OT/SHUFFLE. M3 itself has no added adapter. Normalization uses actual training-occurrence frequencies for each seed, never validation statistics. Additional branch has no stochastic operations; expected negative schedules and optimization RNG/order are checked.

Screen: Cora/PubMed × seeds0,1,2 × six arms,5epochs. At most4concurrent GPU jobs;2Torch threads/job,24Numba CPU threads for preprocessing. Resource cap:90minutes soft for first round,1800seconds per training job, no new jobs beyond90minutes; running jobs finish. Saves progress/checkpoints/scores; no deletion of historical files.

Promotion to fixed CiteSeer transfer requires OT-M3 positive mean with≥2/3 wins and OT beating every CAP/MEAN/MAX/SHUFFLE mean on at least one screening dataset. Never select on test. Confirmation needs a fresh train-derived holdout and preferably an external source; if unavailable, report at most PROVISIONAL. No automatic historical test evaluation; formal test remains sealed until final lock and audit.