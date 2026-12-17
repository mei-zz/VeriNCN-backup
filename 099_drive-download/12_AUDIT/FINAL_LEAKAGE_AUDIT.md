# Final leakage audit

- All 891 training/validation rows were completed and marked `test_opened=NO` before the final gate.
- The runner gate requires exactly 891 unique validation ledger rows and validates all expected checkpoints before writing `TEST_OPEN_STARTED.json`.
- The final test pass contains 120 results, each marked test-opened and not used for model selection.
- Feature constructors consume training-visible graph edges; test target candidates are masked, and structural bin cut points are calculated from training candidates only.
- Test scores are not used for architecture, feature, hyperparameter, epoch, dataset, or checkpoint selection.
- Post-pass structural summaries join already saved predictions with frozen candidate metadata; they perform no new model forward pass.
- Result: PASS.
