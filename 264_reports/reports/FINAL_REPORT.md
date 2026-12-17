# L2 neighborhood-semantic-conditioned fusion — validation report

Frozen NCNC+L3 host and R/G/P experts from full20. Only post-hoc gates trained. No test accessed.

PhaseA qualification: ['cora']

|Dataset|CONTRAST-gate minus control|MRR delta|Wins|95% paired CI|Holm18|

|---|---|---:|---:|---|---:|

|cora|ORIGINAL_FULL|+0.017562|9/10|[+0.008150,+0.027571]|0.132812|

|cora|G_RICH|+0.003040|6/10|[+0.000300,+0.005790]|0.937500|

|cora|G_CROSS|+0.002886|9/10|[+0.000893,+0.004628]|0.304688|

|cora|G_SUM|+0.002148|6/10|[-0.000092,+0.004503]|1.000000|

|cora|G_SHUFFLE|+0.001592|6/10|[-0.000522,+0.003710]|1.000000|

|cora|G_DUP_GRAPH|+0.006970|8/10|[+0.003400,+0.010648]|0.132812|

|pubmed|ORIGINAL_FULL|+0.002060|9/10|[+0.000767,+0.003697]|0.146484|

|pubmed|G_RICH|+0.000136|5/10|[-0.000641,+0.000951]|1.000000|

|pubmed|G_CROSS|+0.000137|4/10|[-0.000495,+0.000847]|1.000000|

|pubmed|G_SUM|-0.000002|6/10|[-0.000680,+0.000675]|1.000000|

|pubmed|G_SHUFFLE|+0.000394|5/10|[-0.000192,+0.001133]|1.000000|

|pubmed|G_DUP_GRAPH|+0.006465|9/10|[+0.003693,+0.009416]|0.070312|

|citeseer|ORIGINAL_FULL|-0.006713|1/10|[-0.010802,-0.003004]|0.146484|

|citeseer|G_RICH|+0.000547|7/10|[-0.002147,+0.003058]|1.000000|

|citeseer|G_CROSS|-0.001681|6/10|[-0.005080,+0.001340]|1.000000|

|citeseer|G_SUM|-0.002030|5/10|[-0.005524,+0.000695]|1.000000|

|citeseer|G_SHUFFLE|+0.000017|7/10|[-0.002298,+0.002034]|1.000000|

|citeseer|G_DUP_GRAPH|+0.001009|4/10|[-0.001417,+0.003736]|1.000000|



## Interpretation boundary

Positive results retain an L2 extension lead, not proof of first-ever semantic gating. Require comparison with rich-input, cross, sum, shuffled and G/G/P controls. No null or support mask is used.

Gate monitoring reuses the pre-existing training-pool90/10 mask. The frozen host saw those labels; this is not out-of-fold stacking or a fresh blind experiment.

No end-to-end retraining, no new test, no manuscript change. If PhaseA fails, stop this exact candidate; preserve all results rather than automatically generating variants.