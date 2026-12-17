# L2 joint metric optimization — validation results

All36 end-to-end20epoch fits completed. Initial weights and candidate/RNG traces paired. No test. Primary final epoch20, epoch5 secondary. n3 screen cannot establish robust statistical significance.

|Dataset|Epoch|CONTRAST minus control|MRR delta|Wins|
|---|---:|---|---:|---:|
|cora|5|ORIGINAL_FULL|+0.000963|2/3|
|cora|5|RICH_JOINT|-0.000589|1/3|
|cora|5|SUM_JOINT|+0.000004|1/3|
|cora|5|SHUFFLE_JOINT|-0.000042|0/3|
|pubmed|5|ORIGINAL_FULL|+0.005393|3/3|
|pubmed|5|RICH_JOINT|+0.001152|2/3|
|pubmed|5|SUM_JOINT|+0.001421|2/3|
|pubmed|5|SHUFFLE_JOINT|+0.000441|2/3|
|citeseer|5|ORIGINAL_FULL|-0.001790|1/3|
|citeseer|5|RICH_JOINT|+0.004829|2/3|
|citeseer|5|SUM_JOINT|+0.007214|2/3|
|citeseer|5|SHUFFLE_JOINT|+0.009486|2/3|
|cora|20|ORIGINAL_FULL|+0.009628|3/3|
|cora|20|RICH_JOINT|+0.002980|3/3|
|cora|20|SUM_JOINT|+0.001641|3/3|
|cora|20|SHUFFLE_JOINT|-0.000760|1/3|
|pubmed|20|ORIGINAL_FULL|+0.003393|3/3|
|pubmed|20|RICH_JOINT|+0.001410|3/3|
|pubmed|20|SUM_JOINT|-0.000084|2/3|
|pubmed|20|SHUFFLE_JOINT|+0.000156|1/3|
|citeseer|20|ORIGINAL_FULL|+0.000027|1/3|
|citeseer|20|RICH_JOINT|+0.007083|2/3|
|citeseer|20|SUM_JOINT|+0.001702|2/3|
|citeseer|20|SHUFFLE_JOINT|-0.001075|2/3|

Retain useful conditional performance signals; all adverse results remain. Strong L2 mechanism needs matched-rich/sum/shuffle controls, not only historical original. No automatic new variant, seed expansion, external baseline or test.