# Cache Replay Reconciliation — first training launch

Date: 2026-10-11 UTC

The 36/36 pretraining gate completed with PASS and `test_opened=false`. The first `train-all 3` launch exited during the cache replay check for `S91001/cora`, before dispatching any fit process. It produced no model result or checkpoint. The original log is retained remotely at `remote_run/train_all.log`.

The mismatch was limited to `runtime/data/S91001/cora/READY.json` (preflight SHA-256 `1ab31337459217cc8cd0cc0ea03e44d6737a2880257e4db4bfd34ffc11cdb94c`; regenerated SHA-256 `7e7f744c524573c1c45fd0be7793112d392cb67f9384cd570440973244a9a256`). All 23 non-READY files matched their frozen preflight hashes exactly; the regenerated READY object's embedded hash map also matched all 23. Its four input hashes matched the task inputs. The frozen PAPER_SPRINT_01 feature audit embeds `construction_seconds` inside `shuffle.*.frozen_feature_metadata`, so byte-identical READY JSON is not expected across rebuilds.

The task-local runner now accepts this one metadata-only replay case only when the READY schema/identity/seeds are exact, `test_opened` is false, all payload files and embedded hashes match, input hashes recompute exactly, both shuffle splits have the frozen audit schema, and the documented finite nonnegative `construction_seconds` field is present. The normalized stable READY fingerprint is recorded alongside both raw READY hashes. Other file/hash/schema/input mismatches remain hard failures. V30B's already documented top-level `seconds` normalization remains unchanged.

This is an execution-wrapper verification correction only. Frozen model/runtime source, feature definitions, training configuration, candidate inputs, seeds, controls and protocol were not changed. The original READY bytes were not retained by preflight; this report does not claim byte identity for that diagnostic metadata. Model-input payload identity is exact. No fit had started when the first launch stopped.

A no-fit single-cache verification then caught and corrected a task-wrapper namespace typo in the input-hash validator (h is exported by the frozen feature module, not the V32 wrapper). This second check also exited before any fit. The corrected validator now calls the frozen .p.ah; the model and data protocol remain unchanged.

The normalized replay audit is restart-safe: repeated runs must match the stable metadata fingerprint and all payload/input hashes; only newly observed raw READY hashes from the documented timer field are appended. Any stable fingerprint drift still fails closed.

During the next isolated launch, the first three fits completed all five epochs and wrote valid checkpoints/scores, but task-side parameter-activity auditing then raised NameError: torch is not defined. The parent therefore refused to retry over existing completed result files. Those three result/checkpoint/score/log sets and the parent log are being archived as attempt 01, excluded from the formal 1,800-row ledger. The wrapper's tensor access now uses the frozen runtime namespace (.torch); the model/runtime source is unchanged. The same three paired fits will be rerun once, and their metrics/checkpoint/score hashes will be compared against the archived completed attempt.
