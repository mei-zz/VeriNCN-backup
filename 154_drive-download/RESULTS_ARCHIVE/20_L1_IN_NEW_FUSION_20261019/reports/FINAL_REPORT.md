# Existing count replacement in retained L2+L3 host

Only9new20epoch COUNT fits. Full and NO_R references reused. Same split, no test, no new architecture family.

|Dataset|Epoch|A|B|MRR A-B|Wins|
|---|---:|---|---|---:|---:|
|cora|5|FULL_L1|COUNT_NEW_FUSION|-0.000436|2/3|
|cora|5|COUNT_NEW_FUSION|NO_R|-0.000443|2/3|
|cora|5|FULL_L1|NO_R|-0.000878|1/3|
|cora|20|FULL_L1|COUNT_NEW_FUSION|+0.001121|2/3|
|cora|20|COUNT_NEW_FUSION|NO_R|+0.003791|1/3|
|cora|20|FULL_L1|NO_R|+0.004912|3/3|
|pubmed|5|FULL_L1|COUNT_NEW_FUSION|-0.004761|0/3|
|pubmed|5|COUNT_NEW_FUSION|NO_R|+0.000963|2/3|
|pubmed|5|FULL_L1|NO_R|-0.003798|1/3|
|pubmed|20|FULL_L1|COUNT_NEW_FUSION|+0.000732|1/3|
|pubmed|20|COUNT_NEW_FUSION|NO_R|-0.002195|1/3|
|pubmed|20|FULL_L1|NO_R|-0.001463|0/3|
|citeseer|5|FULL_L1|COUNT_NEW_FUSION|-0.006820|1/3|
|citeseer|5|COUNT_NEW_FUSION|NO_R|-0.002154|1/3|
|citeseer|5|FULL_L1|NO_R|-0.008974|1/3|
|citeseer|20|FULL_L1|COUNT_NEW_FUSION|+0.008971|2/3|
|citeseer|20|COUNT_NEW_FUSION|NO_R|-0.002655|1/3|
|citeseer|20|FULL_L1|NO_R|+0.006315|2/3|

Retain any useful dataset/metric-specific token gain. If count matches or wins, retain R as a representation/component and stop token-rescue variants. No automatic extra training, test or manuscript rewrite.