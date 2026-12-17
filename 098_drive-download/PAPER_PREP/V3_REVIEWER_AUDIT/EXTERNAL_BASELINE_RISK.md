# External baseline comparability and risk

| Method | Existing evidence | Status for Table 3 test comparison | Classification |
|---|---|---|---|
| CN | Exact training-graph common-neighbor count on fixed candidates; final bundle contains internal validation anchors. | No final test value in the comparative table. It is a classical sanity anchor, not a learned external SOTA comparator. | ACCEPTABLE_LIMITATION |
| Adamic–Adar | Training graph and fixed candidate validation results. | Validation-only internal anchor. | ACCEPTABLE_LIMITATION |
| Resource Allocation | Training graph and fixed candidate validation results. | Validation-only internal anchor. | ACCEPTABLE_LIMITATION |
| NCN | Vendored NCN, evaluated under frozen V17.4 host-generalization validation protocol. | Validation-only; not a common-protocol final test arm. | ACCEPTABLE_LIMITATION |
| NCNC | Frozen strong host, M0 in the same final protocol. | Fully compatible internal primary comparator; not an external-method comparison. | PRESENT / MATCHED |
| SEAL | No verified protocol-compatible frozen implementation/checkpoint/configuration. | Not comparable; no score inserted. | SUBMISSION_RISK |
| BUDDY | No verified protocol-compatible frozen implementation/checkpoint/configuration. | Not comparable; no score inserted. | SUBMISSION_RISK |
| Neo-GNN | No verified protocol-compatible frozen implementation/checkpoint/configuration. | Not comparable; no score inserted. | SUBMISSION_RISK |
| LPFormer | No compatible locked-stack adapter/configuration verified. | Not comparable; no score inserted. | SUBMISSION_RISK |

## Review

The internal M0 comparison is coherent and supports a carefully scoped same-protocol claim. External Table 2 is a comparability/status table, not evidence that R-HSPE or DSR is state of the art. Do not copy published numbers from different splits, negative-sampling policies, metrics, or training budgets into Table 3.

The lack of one or more reproducible strong external test baselines is a submission risk for a comparative-method paper, but not a critical gap for the narrower claim that the frozen additions improve over NCNC on two of these fixed datasets. If the paper retains broad “competitive” or SOTA positioning, a protocol-matched external reproduction would be needed; this audit did not start one.

Sources: result/PAPER_FINAL_EXPERIMENTS/02_BASELINES/BASELINE_AUDIT.md and .json; result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_2_EXTERNAL_BASELINES.csv; final protocol audit.
