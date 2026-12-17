# Focused component ablations of retained L2

Full reference reused from experiment17 seeds0-2, all ablations trained20epochs from matched common initialization. No fresh split, no test. Removal changes capacity intentionally; no padding or parameter-sweep gate.

|Dataset|Epoch|FULL minus ablation|MRR delta|Wins|
|---|---:|---|---:|---:|
|cora|5|NO_R|-0.000878|1/3|
|cora|5|NO_G|-0.003658|1/3|
|cora|5|NO_P|+0.000864|3/3|
|cora|5|NO_ADDITIVE_L3|+0.031443|3/3|
|cora|20|NO_R|+0.004912|3/3|
|cora|20|NO_G|+0.007453|3/3|
|cora|20|NO_P|+0.002872|3/3|
|cora|20|NO_ADDITIVE_L3|+0.022643|3/3|
|pubmed|5|NO_R|-0.003798|1/3|
|pubmed|5|NO_G|-0.000155|1/3|
|pubmed|5|NO_P|+0.000167|1/3|
|pubmed|5|NO_ADDITIVE_L3|+0.011293|3/3|
|pubmed|20|NO_R|-0.001463|0/3|
|pubmed|20|NO_G|+0.001646|3/3|
|pubmed|20|NO_P|-0.000037|2/3|
|pubmed|20|NO_ADDITIVE_L3|+0.001078|2/3|
|citeseer|5|NO_R|-0.008974|1/3|
|citeseer|5|NO_G|+0.006852|2/3|
|citeseer|5|NO_P|+0.004186|3/3|
|citeseer|5|NO_ADDITIVE_L3|+0.021258|3/3|
|citeseer|20|NO_R|+0.006315|2/3|
|citeseer|20|NO_G|+0.004938|2/3|
|citeseer|20|NO_P|+0.000815|2/3|
|citeseer|20|NO_ADDITIVE_L3|+0.010457|2/3|

Ablations test learned residual-channel and additive-head roles; source statistics remain router inputs. Negative deltas are retained. Useful gains in any relevant metric can support a scoped component claim; all-dataset/significance gates are not imposed. No automatic next experiment or test.