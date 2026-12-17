# Positive signal diagnosis — before A/B training

Workspace gate: user approved local Git / remote path / selected source hash verification for this goal because workspace_info is unavailable. Local root is E:/我的资料库/Documents/Downloads/DCDLP-main, commit 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74. Remote root /home/ubuntu/DCDLP-main has no .git, so commit identity cannot be asserted. Frozen dcdlp.py/run32.py/sprint01.py source hashes match. No other connector used.

Read current search.py, SUMMARY.json (54 complete jobs), FINAL_REPORT.md, EXPERIMENT_LEDGER.md, BEST_CANDIDATE.md and C2C_HANDOFF.md. Five epochs and existing canonical validation only. No historical test scores or per-example predictions are used to select features.

OT vs M3 mean validation MRR: Cora +.02091773, PubMed +.01006417, CiteSeer +.02069212. MEAN/MAX and SHUFFLE reproduce much of this gain. This identifies a promising *semantic adapter family*, not an OT mechanism.

Critical implementation fact: every semantic arm sees [endpoint cosine, neighborhood statistic]. Original SHUFFLE keeps endpoint cosine exactly. It permutes only OT inside unordered masked-degree log2 bins, floor(GRAPH[0]), floor(endpoint cosine*20). Conditional marginal distributions, degree/GRAPH strata, endpoint similarity and overall feature distribution are preserved. Validation feature-change rates were .89951/.84914/.79731 for Cora/PubMed/CiteSeer; a changed value alone does not prove all predictive correspondence was broken. The fixed donor is reused every epoch, permitting stochastic-looking covariates to become stable nuisance features. Training donors shuffle unique keys, whereas normalization weights training occurrences; occurrence-weighted distributions need not be preserved.

Open explanations: direct endpoint similarity (not isolated previously), nuisance-bin information, stable random feature interactions, short-horizon optimization and residual head calibration. All semantic arms have 33 parameters, but M3 has none. CAP controls capacity with repeated GRAPH, yet does not isolate endpoint cosine. Paired RNG/samplers match; this rules out one random-schedule explanation but not feature-dependent optimization dynamics. Long convergence and fresh-split evidence are absent.

New diagnostics therefore retain original controls and add COS-only, global OT shuffle, one-way MAX, candidate null/background controls and mechanism ablations. Feature design is label-free. Correlations/distributions are computed on candidate populations without reading candidate label membership. Aggregate validation metrics are used only after definitions are frozen.

Still unproven: whether M3 and MEAN/MAX lack conditional semantic *surprise*, and whether reciprocal, background-exceeding neighborhood coverage predicts edges beyond simple maxima. These are A/B hypotheses, not conclusions.

No frozen method, manuscript or historical result is changed. New artifacts are isolated in POSITIVE_SIGNAL_INNOVATION.
