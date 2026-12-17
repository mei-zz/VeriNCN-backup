# Protocol Audit — V34A (final)

Frozen protocol: V34A task plus `00_PROTOCOL/PREDECLARED_PROTOCOL.md`; runner hash `0f6aa26c15f62db785964bcf6e0622750d5042228768399350713fe74b4567a5`.

- Phase A: 81/81 C0–C8, Cora/PubMed/CiteSeer, seeds 0–2, 5 epochs, final checkpoint.
- Phase B: predeclared gate passed only on CiteSeer; all fixed arms C0/C1/C2/C4/C5/C7, seeds 3–7, all three datasets; 90/90.
- Robustness: discovery split only, C0/C1/C2/C4/C7, seeds 0–2, 20 epochs, final checkpoint; 45/45.
- No architecture tuning/threshold changes. Original final-test candidates/labels/predictions were not accessed; no test evaluation occurred.
- Outcome remains `FULL_CONTEXT_GAIN_EXPLORATORY`; Phase-B MRR family all Holm nonsignificant.
- Full report output was regenerated from raw per-arm results after label correction; model runs were not repeated.
