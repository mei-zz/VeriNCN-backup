# Test authorization — CN / AA / RA (2026-10-18)

The user explicitly requested: “补充 cn，aa，ra 的 test”.

Scope:

- One deterministic test-scoring pass for **CN, AA, RA only** on the canonical test candidates.
- Features are computed from the training adjacency only; test labels are used only in the metric step.
- No model training, no tuning, no calibration fit, no threshold selection, no new split, no new candidates.
- All three methods are reported on all three datasets; no method or dataset is dropped after seeing results.
- This is a reuse of the already-opened canonical test candidates; the original 5-epoch and 20-epoch model test results remain unchanged.
- This authorization does not cover NCN, SEAL/BUDDY/ELPH/Neo-GNN, or any additional method.
