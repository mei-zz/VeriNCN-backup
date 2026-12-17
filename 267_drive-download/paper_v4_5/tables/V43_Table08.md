**Table 8. Complete model minus controls, 20-epoch test MRR. Each cell gives mean difference (positive-seed count; Holm p over 21 tests).**

| Control | Cora | PubMed | CiteSeer |
| --- | --- | --- | --- |
| DSR | +0.017844 (9/10; 0.0547) | +0.009097 (10/10; 0.0410) | +0.026791 (10/10; 0.0410) |
| DSR + cosine | +0.013252 (10/10; 0.0410) | +0.006743 (10/10; 0.0410) | +0.010162 (10/10; 0.0410) |
| NCNC + context | +0.005704 (8/10; 1.0) | +0.009927 (10/10; 0.0410) | +0.014048 (10/10; 0.0410) |
| Fixed fusion + context | +0.001656 (5/10; 1.0) | +0.001169 (8/10; 0.195) | +0.008129 (9/10; 0.0547) |
| Count replacement + context | −0.000229 (4/10; 1.0) | +0.000329 (6/10; 1.0) | +0.001185 (6/10; 1.0) |
| Router shuffle + context | +0.004134 (8/10; 0.734) | +0.000683 (9/10; 0.195) | −0.000172 (5/10; 1.0) |
| Global-cap router + context | +0.000001 (5/10; 1.0) | +0.002233 (9/10; 0.0645) | +0.009778 (9/10; 0.0547) |

