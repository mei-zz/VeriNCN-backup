**Table 10. Follow-up mechanism controls, validation MRR (mean ± sample SD, ten paired optimizer seeds). All models retain the context head. The full-model validation records are reused; the four controls are newly trained. These values must not be compared directly with test MRR in Table 3.**

| Configuration | Cora | PubMed | CiteSeer |
| --- | ---: | ---: | ---: |
| Complete model | 0.734278 ± 0.023438 | 0.907353 ± 0.008617 | 0.886435 ± 0.014568 |
| Count-replacement + routing + context | 0.736415 ± 0.026317 | 0.910306 ± 0.010956 | 0.895682 ± 0.013216 |
| Fixed fusion + context | 0.735894 ± 0.023877 | 0.907196 ± 0.008942 | 0.890725 ± 0.010065 |
| Global fusion + context | 0.735548 ± 0.023385 | 0.906558 ± 0.009669 | 0.887662 ± 0.012298 |
| Shuffled router context + context | 0.734479 ± 0.023768 | 0.906601 ± 0.009539 | 0.888140 ± 0.015331 |

