# L2 support-constrained residual fusion — validation report

Frozen NCNC+L3 host and R/G/P experts from full20. Only post-hoc gates trained. No test accessed.

PhaseA qualification: []

|Dataset|SUPPORT minus control|MRR delta|Wins|95% paired CI|Holm15|

|---|---|---:|---:|---|---:|

|cora|ORIGINAL_FULL|+0.000445|2/3|[-0.001544,+0.001847]|1.000000|

|cora|LM3_BAL|-0.011154|0/3|[-0.017142,-0.007030]|1.000000|

|cora|LM4_NULL|-0.010617|0/3|[-0.013122,-0.007030]|1.000000|

|cora|LM4_SHUFFLE|+0.015583|3/3|[+0.009856,+0.020794]|1.000000|

|cora|LM4_DUP_G|-0.002966|1/3|[-0.006756,+0.003126]|1.000000|

|pubmed|ORIGINAL_FULL|-0.000483|1/3|[-0.002749,+0.001679]|1.000000|

|pubmed|LM3_BAL|-0.001237|0/3|[-0.002775,-0.000365]|1.000000|

|pubmed|LM4_NULL|-0.000307|2/3|[-0.001497,+0.000462]|1.000000|

|pubmed|LM4_SHUFFLE|+0.010792|3/3|[+0.008928,+0.011939]|1.000000|

|pubmed|LM4_DUP_G|+0.007714|3/3|[+0.007153,+0.008394]|1.000000|

|citeseer|ORIGINAL_FULL|-0.022529|0/3|[-0.025656,-0.019409]|1.000000|

|citeseer|LM3_BAL|-0.017668|0/3|[-0.018950,-0.016579]|1.000000|

|citeseer|LM4_NULL|-0.019524|0/3|[-0.021581,-0.017474]|1.000000|

|citeseer|LM4_SHUFFLE|+0.008464|3/3|[+0.002203,+0.011821]|1.000000|

|citeseer|LM4_DUP_G|-0.010998|0/3|[-0.015051,-0.007384]|1.000000|



## Interpretation boundary

Positive results retain an L2 extension lead, not proof of first-ever routing. Null experts and MoE are prior art. A positive null-only result does not support structural-support conditioning.

Gate monitoring reuses the pre-existing training-pool90/10 mask. The frozen host saw those labels; this is not out-of-fold stacking or a fresh blind experiment.

No end-to-end retraining, no new test, no manuscript change. If PhaseA fails, stop this exact candidate; preserve all results rather than automatically generating variants.