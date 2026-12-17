# V3.1 affected-output provenance

Historical V3 provenance remains in `PROVENANCE.md`. This addendum records the targeted V3.1 changes.

| V3.1 output/input | Source | SHA-256 / transformation |
|---|---|---|
| `table5_dsr_ablation.csv` | Frozen source `result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_6_DSR_ABLATION.csv` (hash in `PROVENANCE.md`) | Copied values; deterministic exclusion of invalid B10 rows; 36 remaining records; SHA-256 `3fd1f92b16287f7d979b06c05378afadb72a0a144e30c6cf10a8516b6cbadd50` |
| `Figure5_DSR_ablation_source.csv` | V3.1 filtered Table 5 source | Filtered from B10/D7; 36 rows; SHA-256 `80b8f739cfde4f87ac3a324c647e5f5e36a35477994c1f008cce80aa481cef4f` |
| `Figure5_RHspe_ablation_source.csv` | Frozen R-HSPE validation source | Copied without metric changes; 27 rows; SHA-256 `90f9bb10d479cc8378ead95c43b700759d48afe8817d6b0ac98869a5d237d053` |
| `Figure5_ablation_heatmap.py` | V3.1 figure generator | Reads only the two saved source CSVs; maps R0–R8; asserts no D7/B10; outputs PDF/SVG/600-dpi PNG |
| `figures/pdf/Figure5.pdf` | V3.1 generator and source CSVs | SHA-256 `7c5d7c6e5675fa362d90ce698b97315554a179da691c3baf9ce6a3d9b2315b77` |
| `figures/svg/Figure5.svg` | V3.1 generator and source CSVs | SHA-256 `5336bdf791d22b1461d49eb44dfbf832e3e10b1f8089e76c7c1c21e38249ad31` |
| `figures/png/Figure5.png` | V3.1 generator and source CSVs | SHA-256 `1f004a398e61610ed5bcc4d25dcc4cd13f468d8abab2b417e85fbc56beaf0136` |
| `MANUSCRIPT_V3_1.pdf` | Tectonic build from `main.tex`; bibliography resolved from `references.bib` | 17 pages; SHA-256 `1857d722c3b24cce8f6dd5317c5665667816967feaae5c7a8faa32277e26be50` |

All other tables and figures were copied from V3 without metric recomputation. No model forward pass or test data access occurred during this update.
