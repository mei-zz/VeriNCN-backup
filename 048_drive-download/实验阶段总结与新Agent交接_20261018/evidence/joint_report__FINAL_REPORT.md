# Joint simplification validation results

All10seeds, fixed20epochs, existing split. A=R/routed, B=count/routed, C=R/fixed, D=count/fixed. OnlyD newly trained.

|Dataset|A full|B count/routed|C R/fixed|D count/fixed|A−D|Wins|Holm3 p|
|---|---:|---:|---:|---:|---:|---:|---:|
|cora|0.822200|0.819037|0.817324|0.820093|+0.002108|6/10|0.582031|
|pubmed|0.944141|0.943680|0.941841|0.941557|+0.002584|9/10|0.029297|
|citeseer|0.917796|0.917742|0.909034|0.910088|+0.007708|9/10|0.029297|

No equivalence/non-inferiority margin was declared. Non-significance is not equivalence. A joint loss or interaction does not prove either detailed encoder or routing independently necessary. The legacy feature cache is reused, including dormant token arrays; no end-to-end preprocessing savings are claimed.
