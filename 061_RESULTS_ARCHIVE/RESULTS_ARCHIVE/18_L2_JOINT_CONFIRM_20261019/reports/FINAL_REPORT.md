# L2 joint metric optimization — validation results

All84 new-seed end-to-end20epoch fits completed; all120 including original36 reported. Initial weights and candidate/RNG traces paired. No test. Primary final epoch20, epoch5 secondary. Ten optimizer seeds on the same graph/split; not independent graph replication.

|Dataset|Epoch|CONTRAST minus control|MRR delta|Wins|
|---|---:|---|---:|---:|
|cora|5|ORIGINAL_FULL|+0.001129|8/10|
|cora|5|RICH_JOINT|-0.000141|3/10|
|cora|5|SUM_JOINT|+0.000018|3/10|
|cora|5|SHUFFLE_JOINT|+0.000194|2/10|
|pubmed|5|ORIGINAL_FULL|+0.006793|10/10|
|pubmed|5|RICH_JOINT|+0.001862|8/10|
|pubmed|5|SUM_JOINT|+0.001982|9/10|
|pubmed|5|SHUFFLE_JOINT|+0.001257|9/10|
|citeseer|5|ORIGINAL_FULL|-0.003971|3/10|
|citeseer|5|RICH_JOINT|-0.000394|5/10|
|citeseer|5|SUM_JOINT|+0.001797|6/10|
|citeseer|5|SHUFFLE_JOINT|+0.001322|3/10|
|cora|20|ORIGINAL_FULL|+0.008494|9/10|
|cora|20|RICH_JOINT|+0.001190|7/10|
|cora|20|SUM_JOINT|+0.001417|8/10|
|cora|20|SHUFFLE_JOINT|+0.000931|6/10|
|pubmed|20|ORIGINAL_FULL|+0.003042|8/10|
|pubmed|20|RICH_JOINT|+0.000401|8/10|
|pubmed|20|SUM_JOINT|-0.000295|5/10|
|pubmed|20|SHUFFLE_JOINT|-0.000289|4/10|
|citeseer|20|ORIGINAL_FULL|-0.003214|2/10|
|citeseer|20|RICH_JOINT|+0.001871|5/10|
|citeseer|20|SUM_JOINT|+0.000902|6/10|
|citeseer|20|SHUFFLE_JOINT|-0.000622|5/10|

Retain useful conditional performance signals; all adverse results remain. Strong L2 mechanism needs matched-rich/sum/shuffle controls, not only historical original. No automatic new variant, further seed expansion, external baseline or test. Original3seeds were used for continuation selection; all10 conclusions disclose that history.