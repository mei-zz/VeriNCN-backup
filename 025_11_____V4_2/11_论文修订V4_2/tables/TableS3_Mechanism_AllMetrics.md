# Appendix C. Follow-up mechanism controls

## Supplementary Table S3. Validation metric means

All ten seeds are included. CE is lower-is-better; other metrics are higher-is-better. This table contains no new test results.

| Dataset | Configuration | MRR | CE | Hits@10 | Hits@20 | AUC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| cora | Complete model | 0.734278 | 0.663550 | 0.936882 | 0.996198 | 0.908618 | 0.566659 |
| cora | Count-replacement + routing + context | 0.736415 | 0.675633 | 0.931939 | 0.995817 | 0.906556 | 0.582330 |
| cora | Fixed fusion + context | 0.735894 | 0.664765 | 0.937262 | 0.996198 | 0.908537 | 0.569368 |
| cora | Global fusion + context | 0.735548 | 0.664560 | 0.937262 | 0.996198 | 0.908568 | 0.568878 |
| cora | Shuffled router context + context | 0.734479 | 0.663611 | 0.937262 | 0.996198 | 0.908600 | 0.566493 |
| pubmed | Complete model | 0.907353 | 0.178557 | 0.998330 | 1.000000 | 0.985763 | 0.818807 |
| pubmed | Count-replacement + routing + context | 0.910306 | 0.180524 | 0.998375 | 1.000000 | 0.985910 | 0.833014 |
| pubmed | Fixed fusion + context | 0.907196 | 0.181198 | 0.998556 | 1.000000 | 0.985791 | 0.826676 |
| pubmed | Global fusion + context | 0.906558 | 0.179362 | 0.998330 | 1.000000 | 0.985741 | 0.824360 |
| pubmed | Shuffled router context + context | 0.906601 | 0.180368 | 0.998285 | 1.000000 | 0.985713 | 0.817765 |
| citeseer | Complete model | 0.886435 | 0.211635 | 0.991189 | 1.000000 | 0.978038 | 0.801329 |
| citeseer | Count-replacement + routing + context | 0.895682 | 0.220380 | 0.996035 | 1.000000 | 0.980411 | 0.805314 |
| citeseer | Fixed fusion + context | 0.890725 | 0.216393 | 0.993392 | 1.000000 | 0.979156 | 0.810692 |
| citeseer | Global fusion + context | 0.887662 | 0.215983 | 0.992952 | 1.000000 | 0.978660 | 0.807732 |
| citeseer | Shuffled router context + context | 0.888140 | 0.210943 | 0.992511 | 1.000000 | 0.978019 | 0.801074 |
