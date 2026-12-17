# LCN results tables (validation-only, 2026-10-22)

All LCN results use `tau=0.20`; mixed-pool LCN scores are identical to
`tau=0.15` because every mixed pool has `d >= 0.25`.  Random/hard pools are
exactly identity at `tau=0.20`.  M0/RAW_SET: 5 seeds; RESP_SET: 3 seeds;
PubMed: M0 only (the clean response head was unstable on PubMed).

## T1. Main MRR results (raw → LCN)

| dataset | host | pool | raw | LCN | ΔMRR | ΔAP | ΔAUC | wins |
|---|---|---|---:|---:|---:|---:|---:|---:|
| CiteSeer | M0 | A 10/6/4 | 0.2660 | 0.5092 | +0.2432 | +0.205 | +0.149 | 5/5 |
| CiteSeer | M0 | B 5/5/10 | 0.1882 | 0.4538 | +0.2656 | +0.164 | +0.274 | 5/5 |
| CiteSeer | M0 | C 15/3/2 | 0.3723 | 0.4868 | +0.1145 | +0.098 | +0.036 | 5/5 |
| CiteSeer | M0 | D random+2hop | 0.3233 | 0.5328 | +0.2095 | +0.188 | +0.133 | 5/5 |
| CiteSeer | M0 | E 7/7/6 | 0.2315 | 0.5261 | +0.2946 | +0.232 | +0.239 | 5/5 |
| CiteSeer | RAW_SET | A | 0.3237 | 0.5242 | +0.2005 | +0.211 | +0.128 | 5/5 |
| CiteSeer | RAW_SET | B | 0.2303 | 0.4529 | +0.2226 | +0.170 | +0.229 | 5/5 |
| CiteSeer | RAW_SET | C | 0.4280 | 0.5210 | +0.0930 | +0.105 | +0.032 | 5/5 |
| CiteSeer | RAW_SET | D | 0.3820 | 0.5655 | +0.1834 | +0.193 | +0.115 | 5/5 |
| CiteSeer | RAW_SET | E | 0.2716 | 0.5442 | +0.2726 | +0.266 | +0.213 | 5/5 |
| CiteSeer | RESP_SET | A | 0.2767 | 0.5141 | +0.2374 | +0.213 | +0.138 | 3/3 |
| CiteSeer | RESP_SET | B | 0.1920 | 0.4266 | +0.2346 | +0.153 | +0.251 | 3/3 |
| CiteSeer | RESP_SET | C | 0.3964 | 0.5059 | +0.1095 | +0.094 | +0.034 | 3/3 |
| CiteSeer | RESP_SET | D | 0.3250 | 0.5302 | +0.2052 | +0.185 | +0.122 | 3/3 |
| CiteSeer | RESP_SET | E | 0.2384 | 0.5445 | +0.3061 | +0.274 | +0.233 | 3/3 |
| Cora | M0 | A | 0.2753 | 0.4335 | +0.1583 | +0.097 | +0.100 | 5/5 |
| Cora | M0 | B | 0.1820 | 0.3440 | +0.1620 | +0.072 | +0.201 | 5/5 |
| Cora | M0 | C | 0.3906 | 0.4597 | +0.0692 | +0.051 | +0.023 | 5/5 |
| Cora | M0 | D | 0.3980 | 0.5137 | +0.1157 | +0.093 | +0.086 | 5/5 |
| Cora | M0 | E | 0.2265 | 0.4463 | +0.2198 | +0.136 | +0.180 | 5/5 |
| Cora | RAW_SET | A | 0.2852 | 0.4374 | +0.1522 | +0.103 | +0.094 | 5/5 |
| Cora | RAW_SET | B | 0.1909 | 0.3333 | +0.1424 | +0.068 | +0.186 | 5/5 |
| Cora | RAW_SET | C | 0.4149 | 0.4872 | +0.0722 | +0.054 | +0.022 | 5/5 |
| Cora | RAW_SET | D | 0.4205 | 0.5293 | +0.1087 | +0.097 | +0.079 | 5/5 |
| Cora | RAW_SET | E | 0.2430 | 0.4590 | +0.2161 | +0.139 | +0.172 | 5/5 |
| Cora | RESP_SET | A | 0.2841 | 0.4276 | +0.1436 | +0.100 | +0.102 | 3/3 |
| Cora | RESP_SET | B | 0.1849 | 0.3357 | +0.1508 | +0.068 | +0.198 | 3/3 |
| Cora | RESP_SET | C | 0.4046 | 0.4687 | +0.0641 | +0.054 | +0.023 | 3/3 |
| Cora | RESP_SET | D | 0.4143 | 0.5258 | +0.1116 | +0.094 | +0.083 | 3/3 |
| Cora | RESP_SET | E | 0.2307 | 0.4659 | +0.2352 | +0.150 | +0.181 | 3/3 |
| PubMed | M0 | A | 0.3478 | 0.6054 | +0.2576 | +0.260 | +0.111 | 5/5 |
| PubMed | M0 | B | 0.2313 | 0.5180 | +0.2867 | +0.199 | +0.221 | 5/5 |
| PubMed | M0 | C | 0.4681 | 0.5924 | +0.1243 | +0.135 | +0.031 | 5/5 |
| PubMed | M0 | D | 0.4394 | 0.6213 | +0.1819 | +0.222 | +0.076 | 5/5 |
| PubMed | M0 | E | 0.2867 | 0.6281 | +0.3414 | +0.330 | +0.182 | 5/5 |

## T2. No-harm on standard pools (`tau=0.20`)

| dataset | host | random MRR raw/lcn | hard MRR raw/lcn | touched |
|---|---|---|---|---:|
| CiteSeer | M0 | 0.7963 / 0.7963 | 0.5665 / 0.5665 | 0.00 |
| CiteSeer | RAW_SET | 0.8289 / 0.8289 | 0.6064 / 0.6064 | 0.00 |
| CiteSeer | RESP_SET | 0.8142 / 0.8142 | 0.5803 / 0.5803 | 0.00 |
| Cora | M0 | 0.7759 / 0.7759 | 0.5297 / 0.5297 | 0.00 |
| Cora | RAW_SET | 0.7989 / 0.7989 | 0.5467 / 0.5467 | 0.00 |
| Cora | RESP_SET | 0.7895 / 0.7895 | 0.5340 / 0.5340 | 0.00 |
| PubMed | M0 | 0.8866 / 0.8866 | 0.6905 / 0.6905 | 0.00 |

## T3. Per-query bootstrap CIs (5 seeds, key cells)

| dataset | host | pool | ΔMRR mean | per-seed 95% CIs |
|---|---|---|---:|---|
| CiteSeer | M0 | A | +0.243 | [0.232,0.329], [0.198,0.291], [0.192,0.289], [0.180,0.272], [0.184,0.271] |
| CiteSeer | M0 | D | +0.210 | [0.157,0.260], [0.149,0.251], [0.170,0.266], [0.159,0.257], [0.169,0.264] |
| CiteSeer | RAW_SET | A | +0.201 | [0.173,0.258], [0.172,0.253], [0.141,0.221], [0.158,0.244], [0.157,0.237] |
| CiteSeer | RAW_SET | D | +0.183 | [0.180,0.267], [0.128,0.209], [0.110,0.188], [0.150,0.235], [0.145,0.226] |
| Cora | M0 | A | +0.158 | [0.131,0.203], [0.140,0.206], [0.148,0.214], [0.098,0.154], [0.117,0.178] |
| Cora | M0 | D | +0.116 | [0.086,0.161], [0.092,0.155], [0.074,0.133], [0.079,0.131], [0.095,0.156] |
| Cora | RAW_SET | A | +0.152 | [0.110,0.174], [0.094,0.144], [0.142,0.209], [0.136,0.199], [0.128,0.191] |
| Cora | RAW_SET | D | +0.109 | [0.080,0.142], [0.070,0.123], [0.076,0.138], [0.073,0.133], [0.093,0.162] |
| PubMed | M0 | A | +0.258 | [0.286,0.314], [0.239,0.268], [0.247,0.275], [0.228,0.257], [0.218,0.245] |
| PubMed | M0 | D | +0.182 | [0.208,0.237], [0.174,0.201], [0.167,0.194], [0.162,0.189], [0.131,0.157] |

All listed CIs exclude zero.

## T4. Bucket-permutation control (3 seeds, CiteSeer/Cora)

| dataset | host | pool | raw | LCN | permuted buckets |
|---|---|---|---:|---:|---:|
| CiteSeer | M0 | A | 0.2708 | 0.5257 | 0.2696 |
| CiteSeer | M0 | D | 0.3345 | 0.5433 | 0.3159 |
| CiteSeer | RAW_SET | A | 0.3227 | 0.5254 | 0.3113 |
| CiteSeer | RAW_SET | D | 0.3899 | 0.5696 | 0.3704 |
| Cora | M0 | A | 0.2770 | 0.4497 | 0.2854 |
| Cora | M0 | D | 0.3989 | 0.5151 | 0.3899 |
| Cora | RAW_SET | A | 0.2911 | 0.4359 | 0.2887 |
| Cora | RAW_SET | D | 0.4251 | 0.5294 | 0.4214 |

Permuting bucket labels removes the gain; the structural assignment matters.

## T5. Mixed-negative training baseline (3 seeds, M0 host)

| dataset | arm | random MRR | hard MRR | A MRR | D MRR |
|---|---|---:|---:|---:|---:|
| CiteSeer | M0 (uniform) | 0.790 | 0.585 | 0.266 (+LCN 0.509) | 0.323 (+LCN 0.533) |
| CiteSeer | MIX_HN_M0 | **0.647** | 0.564 | 0.538 | 0.508 |
| Cora | M0 (uniform) | 0.776 | 0.530 | 0.275 (+LCN 0.434) | 0.398 (+LCN 0.514) |
| Cora | MIX_HN_M0 | **0.603** | 0.511 | 0.533 | 0.492 |

Mixed training improves the exact A composition but collapses random MRR and
is worse than LCN on the natural D pool.  LCN is a no-harm alternative, not a
proxy for mixed training.

## T6. Heuristic AA (3 seeds; LCN is model-agnostic)

| dataset | pool | raw MRR | LCN MRR | ΔMRR |
|---|---|---:|---:|---:|
| CiteSeer | A | 0.1738 | 0.1901 | +0.0162 |
| CiteSeer | D | 0.2341 | 0.2399 | +0.0058 |
| Cora | A | 0.1980 | 0.2222 | +0.0241 |
| Cora | D | 0.2945 | 0.2945 | 0.0000 |
| PubMed | A | 0.1607 | 0.1678 | +0.0070 |
| PubMed | D | 0.2052 | 0.2017 | −0.0035 |

Heuristic gains are small and not universal; learned hosts have larger
structural bucket offsets and benefit most.  LCN is not claimed to improve
every scorer.

## T7. Gate threshold sensitivity

At `tau=0.20`, random/hard pools are exactly identity and all five mixed pools
remain on (their `d` is 0.25–0.63).  `tau=0.15` has negligible random changes
(−0.0004 Cora) and the same mixed gains.  `tau=0.05–0.10` can touch a few
random queries and is not recommended.  `tau=0.25` turns off the C pool
(d=0.25, borderline) and is too conservative.
