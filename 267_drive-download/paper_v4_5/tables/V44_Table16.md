**Table 16. Measured cost. Training time is the mean over ten concurrently executed trajectories; inference is isolated validation median over five trials for seed 0.**

| Dataset | Method | Epochs | Parameters | Train (s) | Val infer (s) | Peak GPU (MiB) |
| --- | --- | --- | --- | --- | --- | --- |
| Cora | NCNC | 5 | 830212 | 1.593 | 0.1355 | 191.0 |
| Cora | DSR | 5 | 830520 | 1.850 | 0.1794 | 234.5 |
| Cora | Complete model | 5 | 830553 | 2.075 | 0.1851 | 238.5 |
| Cora | LPFormer (100 epochs) | 100 | 1664541 | 232.273 | 0.5162 | 479.9 |
| PubMed | NCNC | 5 | 591364 | 15.321 | 1.1108 | 589.0 |
| PubMed | DSR | 5 | 591672 | 23.249 | 1.5345 | 1033.4 |
| PubMed | Complete model | 5 | 591705 | 23.890 | 1.5701 | 1062.6 |
| PubMed | LPFormer (100 epochs) | 100 | 1050373 | 368.263 | 1.4808 | 2024.6 |
| CiteSeer | NCNC | 5 | 1477636 | 4.119 | 0.1129 | 248.3 |
| CiteSeer | DSR | 5 | 1477944 | 4.954 | 0.1527 | 281.2 |
| CiteSeer | Complete model | 5 | 1477977 | 5.711 | 0.1605 | 284.1 |
| CiteSeer | LPFormer (100 epochs) | 100 | 2690821 | 30.310 | 0.1129 | 369.4 |

