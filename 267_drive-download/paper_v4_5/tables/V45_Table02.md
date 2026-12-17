**Table 2. Comparison scope and budgets.**

| Family | Budget | Shared evaluation | Training difference |
| --- | --- | --- | --- |
| NCNC and residual models | 5 epochs, 10 seeds | Canonical candidates | Original host settings; shared negatives |
| Semantic-head controls | 5 epochs, 10 seeds | Same as complete model | Matched 33-parameter heads |
| COUNT + cosine | 5 epochs, 10 seeds | Same candidates | 236 added parameters; stronger simple reference |
| NCN transfer | 5 epochs, 10 seeds | Validation only | Frozen NCN base predictor |
| LPFormer reference | 100 epochs, 10 seeds | Same canonical test candidates | Official global PPR; adapted negatives/masking |
| BUDDY reference | Fixed 20/100 epochs, 10 seeds | Same canonical test candidates | Author-source network; query-target-deleted precomputation; fixed negative pool |

