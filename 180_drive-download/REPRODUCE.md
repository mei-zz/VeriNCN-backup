# Reproduce

Required environment: existing mei_env with numpy/scipy/scikit-learn. No torch/GPU needed. Full executed build source is BUILD_EXECUTED_SOURCE.py; current analysis source is residual59.py; unchanged source58 feature functions are frozen58.py.

Preserve this folder. For replay, copy its artifacts to a NEW sibling folder under DCDLP-main, not on top of historical58 or59. From that new folder execute the existing mei_env Python with `residual59.py stats`, `residual59.py overlap`, or `residual59.py validation`. These read only saved OOF_DIAGNOSTIC_SCORES.npz / OOF_CANDIDATE_FEATURES.npz / FIXED_VALIDATION_DIAGNOSTIC.npz and regenerate CPU summaries in that copy. No fitting or test access in these three modes.

CPU fitting replay (`BUILD_EXECUTED_SOURCE.py build`) additionally requires sibling COSI_STRUCTURAL_INTERACTION_AUDIT_20261024 and the original repository's safe four-array FINAL input, stored training schedule lineage, and NO_SOC100 validation scores. The exact protocol is PROTOCOL.md. No new folds/candidates/seeds or parameter search. Do not point output at original historical folders.

Models are deterministic. Repeating optimizer random_state values does not create meaningful seed replication. Full-host three fixed score seeds are descriptive and separate from one deterministic structure fit. No full-host OOF fusion can be reconstructed from these validation scores.
