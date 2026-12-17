# Test-open authorization

Authorized by PAPER_EXPERIMENTS_FINAL_01 after the freezes and protocol lock.

Preconditions: FREEZE_I1.json, FREEZE_I2.json, and FINAL_PROTOCOL_LOCK.md are complete; all validation training runs and checkpoint/ledger audits must pass before the scorer starts.

The scorer may read sealed test arrays only from the frozen V17.3 input-cache archives after checking each archive SHA-256 against the canonical manifest. It performs one invocation over the locked primary/ablation test matrix, writes an append-only access/hash log, and never feeds scores back into model selection. No test tuning, rerun, checkpoint change, or experiment rescue is permitted. TEST_USED_FOR_MODEL_SELECTION=NO.
