# Focused role nonadditivity ablation

18 missing control fits complete; historical FULL/random/capacity/generic and external100 records reused. No repeat FULL training. Final100 and fixed50–100 tail paired differences in FULL_ROLE_PAIRED_CONTRASTS.csv. Allsix metrics reported, no new test.

|Dataset|Control|AP FULL-minus-control|Wins|AP tail difference|
|---|---|---:|---:|---:|
|cora|ROLE_ADD_ONLY|+0.001992|3/3|+0.002373|
|cora|ROLE_SIZE_ONLY|-0.001088|1/3|-0.000025|
|cora|LOO_INFLUENCE|+0.001532|3/3|+0.002271|
|cora|ROLE_RANDOM|+0.000563|2/3|+0.000660|
|cora|NCNC|+0.052269|3/3|+0.074317|
|cora|BUDDY|+0.067344|3/3|+0.061878|
|pubmed|ROLE_ADD_ONLY|-0.001010|1/3|+0.000424|
|pubmed|ROLE_SIZE_ONLY|+0.001956|2/3|+0.000703|
|pubmed|LOO_INFLUENCE|-0.002445|1/3|-0.001695|
|pubmed|ROLE_RANDOM|-0.001646|1/3|-0.000487|
|pubmed|NCNC|+0.016589|3/3|+0.024550|
|pubmed|BUDDY|+0.084853|3/3|+0.073793|
|citeseer|ROLE_ADD_ONLY|-0.002088|1/3|-0.002013|
|citeseer|ROLE_SIZE_ONLY|-0.006869|0/3|-0.003923|
|citeseer|LOO_INFLUENCE|-0.002467|1/3|+0.001551|
|citeseer|ROLE_RANDOM|-0.003812|0/3|-0.001153|
|citeseer|NCNC|+0.056757|3/3|+0.058136|
|citeseer|BUDDY|+0.032559|3/3|+0.033992|

If ROLE_ADD_ONLY or ROLE_SIZE_ONLY reproduces a gain, retain useful system signal but narrow nonadditivity necessity claim. Fixed validation repeated-selection evidence, not new blind test. No follow-on experiment auto-starts.