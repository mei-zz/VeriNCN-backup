# Within-candidate factor shuffle

| Dataset | FCI vs | Mean DeltaCE | Median DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|---:|
| cora | FCI_vs_Z | 0.003637990866 | 0.005108051628 | 2/3 | -0.004832102319 |
| cora | FCI_vs_RAW | 0.001320659189 | 0.002823750347 | 2/3 | -0.004973404123 |
| cora | FCI_vs_DIRECT | 0.001113688562 | 0.0009987298259 | 3/3 | -0.0004118364385 |
| cora | FCI_vs_SHUFFLE | 0.0002647209876 | 0.0002614130631 | 3/3 | -0.0001348672451 |
| cora | FCI_vs_FCI_U | 0.0002051092187 | 0.0002147917178 | 3/3 | -6.337135615e-05 |
| cora | FCI_vs_FCI_V | -6.415244689e-05 | 5.991757516e-05 | 2/3 | -0.0004939715966 |
| pubmed | FCI_vs_Z | 0.00319015253 | -0.0004075569486 | 1/3 | 0.003742303708 |
| pubmed | FCI_vs_RAW | -0.00188485246 | -0.002315529095 | 1/3 | 0.0007605582177 |
| pubmed | FCI_vs_DIRECT | -0.001517937034 | -0.0004811798023 | 1/3 | 0.0001880715554 |
| pubmed | FCI_vs_SHUFFLE | -0.0008891780432 | -0.0005362826191 | 1/3 | -0.001556361016 |
| pubmed | FCI_vs_FCI_U | -0.001376541156 | -0.0006664925308 | 1/3 | -0.0004455983247 |
| pubmed | FCI_vs_FCI_V | -0.001228704542 | -0.0005816649684 | 1/3 | 0.000327589328 |

Permutation preserves the raw multiset and RAW branch. Norm/cosine/MAD diagnostics are aligned by inverse permutation. See 09_FCI_DIAGNOSTICS.json. Factor identity attribution requires positive FCI-vs-SHUFFLE CE on both datasets.
