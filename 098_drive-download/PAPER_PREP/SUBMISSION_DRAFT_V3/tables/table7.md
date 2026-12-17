# Table 7. Efficiency and model size

Frozen-run training time and peak GPU memory are summarized over 10 seeds. Validation inference is the median of five measured seed-0 passes after five warmups. NR means the frozen runner did not persist that measurement. Training-process CPU peak memory and isolated preprocessing/test-inference time remain NR.

### Panel A. Model size and measured runtime

#### Cora

| Method | Parameters | Added | Train s mean ± SD | GPU peak MB | Val. inference s |
| --- | --- | --- | --- | --- | --- |
| M0 | 830218 | 0 | 1.450±0.137 | 232.1 | 0.1325 |
| M1 | 830293 | 75 | 1.252±0.147 | 237.7 | 0.1560 |
| M2 | 830526 | 308 | 1.386±0.140 | 238.0 | 0.1749 |
| M3 | 830526 | 308 | 1.345±0.156 | 238.1 | 0.1807 |

#### PubMed

| Method | Parameters | Added | Train s mean ± SD | GPU peak MB | Val. inference s |
| --- | --- | --- | --- | --- | --- |
| M0 | 591370 | 0 | 10.887±0.874 | 1014.9 | 1.1607 |
| M1 | 591445 | 75 | 11.338±1.045 | 1052.8 | 1.2905 |
| M2 | 591678 | 308 | 10.753±0.724 | 1053.3 | 1.4290 |
| M3 | 591678 | 308 | 10.946±0.522 | 1053.5 | 1.5092 |

#### CiteSeer

| Method | Parameters | Added | Train s mean ± SD | GPU peak MB | Val. inference s |
| --- | --- | --- | --- | --- | --- |
| M0 | 1477642 | 0 | 2.993±0.284 | 280.4 | 0.1163 |
| M1 | 1477717 | 75 | 3.041±0.335 | 283.8 | 0.1355 |
| M2 | 1477950 | 308 | 3.483±0.446 | 283.9 | 0.1506 |
| M3 | 1477950 | 308 | 3.631±0.401 | 283.9 | 0.1564 |

### Panel B. Feature caches and validation-process memory

Cache sizes are shared preprocessing artifacts per dataset. RSS is the peak validation-process resident set for seed 0; it is not the training CPU-memory peak.

| Dataset | R-HSPE cache (MiB) | GRAPH/PBD cache (MiB) | Router-state cache (MiB) | Validation RSS (GiB) |
| --- | --- | --- | --- | --- |
| Cora | 11.95 | 2.23 | 3.99 | 1.43 |
| PubMed | 121.09 | 22.22 | 37.76 | 1.88 |
| CiteSeer | 10.04 | 1.88 | 3.16 | 1.81 |

Per-seed runtimes, individual timing trials, and all original fields: table7_efficiency.csv.
