# V34A pretraining protocol amendment

**Recorded:** 2026-10-09 UTC  
**State:** frozen before V34A feature preflight and model fitting  
**Scope:** clarification and capacity-fairness correction only

## Why the amendment was needed

Code review found two documentation errors and one control-capacity mismatch before V34A training began:

1. The protocol described C2 as a 43-parameter `2→8→18→1` branch, while the V34A capacity-fairness requirement calls for a nominally matched adapter as well as a capacity-sufficient count-only alternative. C1 has 75 declared parameters and 51 active paths; a 43-parameter C2 would be smaller than both.
2. The protocol listed C7 as 187 parameters. Its implemented `2→16→8→18→1` branch has `48 + 136 + 19 = 203` trainable parameters.
3. The plotting routine emitted a placeholder instead of a self-contained figure-generation entry point.
4. The frozen Stage0 module imports its original V7.1 loader and three frozen helper modules, but the runner neither added the V7.1 directory to `sys.path` nor included those imported sources in its source hash gate.
5. The first Cora feature worker unpacked six items from a five-item multiprocessing context, so feature construction stopped after the deterministic split file was written. The retry path now verifies an existing split byte-array-by-array and preserves it instead of rewriting it.
6. The exact-source cross-check compared two NumPy arrays with scalar `!=`, which is ambiguous when there is more than one shared support. It now uses `numpy.array_equal`, preserving exact comparison semantics.

No V34A feature preflight, validation metric, or training result had been observed when these discrepancies were found. No labels were used to make the changes.

## Frozen corrections

- C2 remains a count-only arm and still includes `log1p(token_count)` and `log1p(support_count)`. It now feeds a fixed six-coordinate basis `[z_T, z_S, z_T², z_S², z_T z_S, |z_T-z_S|]` to the same `Linear(6,8)+ReLU` plus zero-initialized `Linear(18,1)` residual topology used by C3–C5. Here `z_T,z_S` are standardized with inner-training candidates only. Each basis coordinate receives its own inner-training-only normalization. The two normalized raw counts are also appended to the output summary. C2 has 75 declared parameters, with the per-dataset audit reporting any constant basis channels and resulting active paths. No unused parameter padding is introduced.
- C7 remains the larger active nonlinear count-only control `Linear(2,16)+ReLU`, `Linear(16,8)+ReLU`, duplicated hidden state plus two counts, and `Linear(18,1)`, totaling 203 parameters.
- The standalone plot launcher will invoke the exact copied plotting implementation and consume only V34A result CSV/JSON outputs.
- The runtime gate hashes the actual Stage0 import dependency files against their locally verified SHA256 values and adds only the existing `QTHS_V7_1` source directory to Python's import path. It does not copy or modify those files. The absent remote DSR V32 runner remains documented as a deployment difference and is not a V34A dependency.
- The feature worker now reads candidate pairs from its function argument and only unpacks the five shared context objects. This repairs the multiprocessing call interface without changing the feature definitions.
- The source-versus-graph support-set comparison now uses exact array equality; no tolerance or approximation was introduced.

These changes preserve the original C0–C8 arm set, datasets, seeds, epochs, checkpoints, metrics, promotion rule, confirmation family, 20-epoch budget analysis, NCNC implementation, frozen R-HSPE, and sealed historical test. The revised definitions are in `PREDECLARED_PROTOCOL.md` and in the hashed V34A runner. This amendment is immutable once feature preflight starts.

## Integrity

- Historical test opened or reevaluated: **NO**
- Discovery/confirmation labels observed before amendment: **NO**
- V34A model fits started before amendment: **NO**
- V34A pretraining technical attempts: **5**. Attempts 1–3 failed before feature construction. Attempt 4 created and froze the deterministic Cora split IDs, then stopped in the feature worker before any feature cache, label-based metric, or model fit. Attempt 5 is archived before retry. Failure logs/status are preserved per attempt under remote `logs/failed_preflight_attempt_01..05/`; the Cora split file is retained and verified unchanged on retry.
- Frozen R-HSPE, DSR, or V3.1 changed: **NO**
- Credentials written into this artifact: **NO**
