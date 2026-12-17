# Failure Recovery

Five V34A technical preflight attempts are retained remotely under `logs/failed_preflight_attempt_01..05/`. Causes were an unnecessary DSR remote-source requirement, missing QTHS_V7_1 import path, mistyped dependency digest in a manual check, incorrect worker context unpacking, and scalar-array inequality instead of `np.array_equal`. These occurred before Phase A training; one deterministic Cora split was preserved. Fixes and retry boundaries are recorded in V34A audit/protocol artifacts.

Current V34A job was launched detached under `mei_env`; do not start a duplicate. If it fails, preserve status, logs and checkpoints, inspect runner recovery behavior, and retry only the incomplete cell under unchanged configuration. Separate technical retry records from scientific runs.

