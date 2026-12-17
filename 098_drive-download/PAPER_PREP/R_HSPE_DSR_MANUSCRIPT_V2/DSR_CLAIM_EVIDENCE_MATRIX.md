# DSR claim–evidence matrix

| Claim | Evidence | Boundary / status |
|---|---|---|
| R-HSPE improves strong NCN/NCNC hosts on Cora and PubMed under frozen V17.4. | Stored paired scalar results: NCNC ΔMRR +0.025853 (Cora, 5/5) and +0.007137 (PubMed, 5/5); NCN results are in the inherited manuscript Table 3. | Historical test summaries reused; no test artifact opened for this writing task. Protocol-specific, not universal. Innovation 1 frozen. |
| DSR has a PubMed validation gain over fixed equal-weight R/G/P. | Phase B A6−A4 +0.00440995 MRR, 4/5 wins; inner PubMed A6−A4 +0.00132432, 2/3. | Replicated against A4 fixed blend, not against repeated GRAPH. Inner split remains exploratory. |
| DSR beats the repeated-GRAPH routed control. | A7 is three independently initialized GRAPH experts with candidate routing. Phase B PubMed A6−A7 = −0.00137762, 2/5; Phase A +0.00172649, 2/3; inner +0.00161579, 3/3. | Not replicated on independent seeds; claim removed. |
| DSR improves Cora. | Phase B A6−A4 +0.00046272 (2/5), A6−A7 +0.00190467 (3/5). | Small, mixed validation evidence. |
| DSR transfers to Citeseer. | A6−NCNC +0.00662853 MRR, SD 0.01509120, 2/3; per-seed −0.01067522, +0.01706349, +0.01349731. | Small transfer signal, not stable replication; other metrics are not uniformly improved. |
| The router operates and does not collapse. | Target masking/symmetry/label-input checks passed; A6 collapse false on Cora/PubMed. A9 changed 77.40% and 71.70% of validation contexts, respectively. | Behavior diagnostics only; not causal specialization. |
| DSR is a novel mixture-of-experts mechanism. | V32 explicitly did not audit novelty; softmax gating and mixture-of-experts have prior art. | Not established. |
| This manuscript contains three new algorithms. | Current methods are R-HSPE and DSR. | False; Innovation 3 is future work, not a contribution. |

## Corrected arm mapping

- **A4:** fixed equal-weight R/G/P mixture; includes 83 disconnected counted parameters.
- **A5:** global three-logit R/G/P mixture; includes 80 disconnected counted parameters.
- **A6:** candidate-routed R/G/P.
- **A7:** candidate-routed G/G/G repeated-GRAPH control.
- **A9:** stratified context-correspondence shuffle.

The executed arm definitions override the task-text label attached to +0.00441. See `DSR_NUMERICAL_AUDIT.json` and `tables/dsr_per_seed_contrasts.csv` for recomputed values and per-seed evidence.
