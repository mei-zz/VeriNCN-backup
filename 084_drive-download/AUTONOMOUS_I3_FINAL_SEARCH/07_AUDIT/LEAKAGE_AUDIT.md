# Data boundary and leakage audit

## New task actions

- No historical test split files, test labels, per-example scores/predictions, test-selected checkpoints or test-derived candidate features were opened or evaluated.
- No new evaluation was run; all task-created claims are based on source/code and existing text reports, not fresh test access.
- No training, validation fitting, feature selection from labels, or confirmation was performed for an I3 in this task.
- No training or test artifact was uploaded, moved, or deleted.

## Transparency note

Some reviewed manuscript and historical audit documents contain already-aggregated historical test metrics. These were encountered as text while reconstructing the paper/history requested by the mission. They were not recalculated, ranked as new evidence, or used to select an I3. During broad ledger extraction, aggregate historical score rows also appeared in tool output; the red-team reviewer disclosed this and omitted the values from its conclusion. No raw test arrays, labels, predictions, or per-example records were opened. Therefore `HISTORICAL_TEST_ACCESSED: NO` in the handoff means no historical test data/evaluation artifacts were accessed; it does not mean historical paper text was never read.

## Prospective safeguards if a candidate is reopened

1. Generate discovery and sealed confirmation keys only from train-visible edges.
2. Make features, candidate correspondence controls, splits, negative schedules and normalization label-blind.
3. Keep historical final-test paths out of training/evaluation code and logs.
4. Freeze source/config hashes before confirmation; no rescue tuning after confirmation.
5. Log exact artifact paths and data hashes before any model fit.
