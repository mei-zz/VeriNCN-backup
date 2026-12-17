# Explicit user authorization — 2026-10-19

User answer: “授权这48个固定checkpoint一次统一test评估”。

This answers the explicit scope question: retained main model20epochs,three datasets×10seeds=30checkpoints; ELPH20/100epochs,three datasets×3seeds×two checkpoints=18; total48. All results reported, no test-driven tuning or model/epoch/seed selection. Reuse the existing canonical test candidates once for this immutable batch, with retries only to complete missing jobs after infrastructure errors.

This authorization does not extend to other methods, extra checkpoints, training or a later test batch.
