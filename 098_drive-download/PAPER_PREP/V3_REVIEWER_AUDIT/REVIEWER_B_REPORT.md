# Reviewer B — experimental design and fairness

## Strongest contribution

The main M0–M3 comparison uses a frozen NCNC host, one dataset protocol, final five-epoch checkpoints, paired seeds, all three datasets, and transparent negative transfer.

## Three principal weaknesses

1. **P0 — D7 implementation defect invalidates one named mechanism control.** V3 Table 5 and Figure 5 must not report D7 as evidence about constant context. Concrete fix: withdraw the D7 inference and document the invalid arm; any corrected experiment requires a separate approved protocol and must not overwrite this record.
2. **P1 — External comparability is limited.** Table 2 has status labels but no protocol-compatible test results for SEAL, BUDDY, Neo-GNN, or LPFormer; NCN and CN/AA/RA are validation-only. Concrete fix: explicitly limit claims to the internal NCNC comparator and describe missing baselines as a limitation. If broad competitiveness is central, plan a separate predeclared matched reproduction.
3. **P1 — Nominal parameter matching is not full functional matching.** Section 4.3 and Table 5 disclose disconnected pads, constant inputs, and masks. Those change active gradients/optimization. Table 7 also lacks test inference time and isolated preprocessing time. Concrete fix: keep declared counts and unavailable timings explicit, avoid calling these controls capacity-equivalent or system-efficient, and add no unmeasured quantities.

## Recommendation

The main performance comparison is usable as a bounded result; the mechanism-control narrative and any broad baseline/efficiency claims require revision.
