# Evaluation correction — 2026-10-22

The original RESP_SET seed0 `result.json` validation metrics and original `validation_epoch20/50/100.npz` arrays are invalid: inference broadcast a `(B,1)` host score and `(B,)` residual into `(B,B)`. They must not be used in scientific comparisons.

Training used the correctly shaped `multidomainforward`; the final weights are valid and unchanged. Correct per-candidate scores were recovered from the diagonal of each saved batch matrix and verified against a full replay of the same epoch100 checkpoint. Corrected results are in `analysis_20261022/corrected_validation_v1/RESP_SET/seed0/`, with `analysis_20261022/REPLAY_AUDIT.json` recording the replay comparison. M0 output shapes were already valid.

The evaluation `forward` now reshapes the residual to the host score shape and asserts one score per candidate. Seven missing fits resume with `resume_controller_20261022.py`; the controller skips completed fits and uses corrected seed0 results in its consolidated summary.

Original invalid files are preserved in the local verified server-space backup before server removal. No test evaluation or architecture/optimization change was performed to fix this problem.
