# BUDDY external baseline results

Official author-source BUDDY with candidate-target-deleted sketches and one-hop features. Same existing split and ten seeds. Epochs1–20 share the host negative schedule;21–100 extend the fixed pool. No parameter or checkpoint selection.

|Dataset|BUDDY epochs|MRR mean ± SD|CE|Hits@10|Hits@20|AUC|AP|
|---|---:|---:|---:|---:|---:|---:|---:|
|cora|20|0.835791 ± 0.006544|0.119961|0.970398|0.996964|0.951760|0.748249|
|cora|100|0.819520 ± 0.005566|0.181105|0.963188|0.996395|0.944035|0.736011|
|pubmed|20|0.908982 ± 0.001550|0.116782|0.997631|0.999932|0.985691|0.828414|
|pubmed|100|0.893747 ± 0.002179|0.144550|0.986372|0.998488|0.974504|0.805474|
|citeseer|20|0.878824 ± 0.006593|0.076394|0.981538|0.997802|0.966813|0.832237|
|citeseer|100|0.876624 ± 0.006457|0.109136|0.978022|0.998462|0.963384|0.825597|

## Complete20 minus BUDDY test MRR

|Dataset|BUDDY epochs|Mean difference|Wins|95% paired bootstrap CI|Holm p (6)|
|---|---:|---:|---:|---|---:|
|cora|20|-0.020637|1/10|[-0.03100383777806816, -0.011114293751443372]|0.011719|
|cora|100|-0.004366|2/10|[-0.012657757667659269, 0.0037419980331249232]|0.320312|
|pubmed|20|+0.032392|10/10|[0.03136265244391842, 0.033355104394382946]|0.011719|
|pubmed|100|+0.047627|10/10|[0.04617137611892942, 0.0492754774225123]|0.011719|
|citeseer|20|+0.033216|10/10|[0.029614905879115066, 0.03724728781452936]|0.011719|
|citeseer|100|+0.035416|10/10|[0.030767030384084355, 0.04034666052259349]|0.011719|

## Boundaries

The20-vs20 comparison matches epoch count, not architecture, optimizer, minibatch compute or preprocessing. BUDDY100 is a longer-budget reference. The fixed test set is reused under explicit authorization. Seeds repeat optimization on fixed graphs. Target-local deletion is an adaptation to the upstream global-precomputation method; these scores do not reproduce the original public benchmark. All60 declared checkpoints are reported.
