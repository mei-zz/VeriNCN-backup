# Innovation 1 — R-HSPE Evidence Status

**Method:** FROZEN. **V34A:** COMPLETE. The local V34A recovery, numerical, completeness, leakage and report-correction audits pass.

## Performance

Historical test MRR (already opened before this research; reference only): Cora NCNC .6713 → R-HSPE .6893; PubMed .8294 → .8593; CiteSeer .8444 → .8253. The negative CiteSeer transfer remains visible and these are not prospective confirmation.

V34A used three train-derived datasets/splits. Discovery selected CiteSeer only: C1−C2 ΔMRR +.018053 (3/3) and C1−C4 +.019501 (2/3). Confirmation seeds 3–7 reversed on CiteSeer: −.001626 vs C2 and −.007733 vs C4. Across confirmation, C1−C4 mean ΔMRR was −.003997 (Cora), −.006303 (PubMed), and −.007733 (CiteSeer); all 15 predeclared Phase-B MRR tests were Holm nonsignificant. Positive means elsewhere are exploratory. At 20 epochs, C1−C4 was mixed: +.003042 Cora (2/3), −.001809 PubMed (0/3), +.001707 CiteSeer (1/3).

**Predictive status: EXPLORATORY** under V34A's decision category; the single-dataset selected discovery signal failed to reproduce against strong controls.

## Representation and mechanism

For raw-star incidence, off-diagonal multiplicity satisfies `m(x,w)=2A[x,w]+A²[x,w]` after candidate masking. Support count S and token count T are exactly recovered from the weighted projection. V34A's source token arrays and independently reconstructed graph-only arrays match byte-for-byte across all 9 train/discovery/confirmation caches (524,802 candidates). The prior false `rank_reconstruction_exact` flag was caused by incorrectly comparing training metrics rather than features; it is corrected with the original report preserved.

R-HSPE is graph-derived, not independent observational information. Although examples distinguish it from the specifically tested low-order summary signature, its Phase-B means are below the weighted projection on all three datasets. **Mechanism beyond weighted projection: NOT ESTABLISHED; review assessment UNSUPPORTED for the tested claim.**

## Novelty / generalization

Set pooling, local candidate structure and graph-derived hypergraph encoders have close prior art. V34A's literature check is targeted, not systematic. Novelty is **NOT ESTABLISHED**. Results are from train-derived citation-graph splits with 1:20 random negatives, not external datasets or hard-negative confirmation.

**Decision:** retain frozen R-HSPE only as an exploratory graph-derived representation in the current model; narrow any paper statement. Do not claim an independent hypergraph signal, robust advantage beyond weighted projection, or validated novelty. Additional I1 training under the same mechanism hypothesis is not justified. V3.1 and R-HSPE source files were not changed.
