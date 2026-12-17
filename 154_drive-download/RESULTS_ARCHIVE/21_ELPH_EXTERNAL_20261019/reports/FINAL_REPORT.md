# Author ELPH — shared-protocol validation comparison

Official model/source and citation configurations; existing project split/candidates, batch-target deletion, fixed20/100checkpoints. Not a reproduction of original published-split scores. All three seeds/datasets retained. No test.

|Dataset|Epoch|MRR mean|SD|
|---|---:|---:|---:|
|cora|5|0.790352|0.009021|
|cora|20|0.831073|0.003280|
|cora|100|0.832905|0.004538|
|pubmed|5|0.897481|0.004080|
|pubmed|20|0.912909|0.001577|
|pubmed|100|0.916441|0.001252|
|citeseer|5|0.842060|0.002192|
|citeseer|20|0.884403|0.004967|
|citeseer|100|0.858860|0.004972|

Report20as primary matched-epoch comparison and100as longer official-default-budget reference; both were declared before training. Same epochs are not equal compute. ELPH n3 cannot be presented as a paired n10comparison without corresponding subset; do not mix validation and test tables. All saved checkpoint pairs require separate bounded authorization before any future test scoring.