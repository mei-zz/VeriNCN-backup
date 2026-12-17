# Stage55: frozen COALITION/J coverage

Authorized 2026-10-23: user selected COALITION/J, add CiteSeer and ogbl-collab.

Method is the stage46 signed two-channel response-sign-quadrant coalition remainder; same proper-group/singleton/full-group rules, six response/context columns plus two coalition columns, same 1201-parameter head and initialization. No dataset-specific method selection.

New fits: 2 datasets × 3 seeds × COALITION/ROLE_RANDOM/FULL_EVENT = 18. New controls use the same software stack, schedule, host and head initialization, candidate population and target masking. Fixed epoch100 is the endpoint. CiteSeer primary MRR with AP/AUC/Hits/CE; collab primary official Hits50 with all existing eight metrics. Do not average cross-protocol MRR.

Reused historical RESP_SET/RAW_SET/M0/NCNC/BUDDY are context references, not silently claimed to be software-identical: server4 uses PyTorch2.5.1+cu124 for P100 compatibility, historical main experiments used PyTorch2.8.0+cu128. Input/schedule/initialization checks remain required. The three new matched arms provide the direct mechanism comparison under the new stack.

No new split, no test scoring, no figures, no manuscript edits. Preserve all seeds and adverse outcomes. Record preprocessing, RAM/cache and training/inference cost separately. GPU arithmetic/sparse, nonzero head, shape, symmetry and gradient checks precede training. Reuse completed fits; only bounded infrastructure recovery is allowed.

New stage-local artifacts only. Historical source and outcomes are retained.
