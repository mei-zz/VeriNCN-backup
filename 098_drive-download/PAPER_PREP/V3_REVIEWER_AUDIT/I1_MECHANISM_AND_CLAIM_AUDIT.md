# Innovation 1: R-HSPE mechanism and claim audit

## Frozen model

The method definition is the frozen candidate-specific residual described in HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/METHOD_DEFINITION.md. For a target-masked candidate (u,v), it forms a multiset of role-specific pairs of incident hyperedges at each shared support, maps training-fitted effective star-size ranks through a shared Linear(6,8)+ReLU encoder, mean/max pools token embeddings, appends log token and support counts, and predicts a zero-initialized scalar score residual to NCNC. The added head has 75 parameters. The evidence supports the existence and implementation of this recipe; it does not by itself establish that each component is causally responsible for its gains.

## Test evidence for the complete component

In the locked common five-epoch test protocol, M1−M0 mean MRR is +0.018057 on Cora (9/10 paired wins; Holm p=.035156), +0.029924 on PubMed (10/10; Holm p=.023438), and −0.019088 on CiteSeer (2/10; Holm p=.058594). This is evidence of a dataset-dependent predictive gain under this protocol. CiteSeer is a material adverse transfer result and rules out a universal improvement claim.

## Component interventions

The following are ten-seed, fixed-split validation-only diagnostics reused during iterative development. The recorded delta is intervention minus full R0. Wins are intervention wins versus R0. No confidence intervals or confirmatory p-values were declared for this exploratory family.

| Dataset | Arm | Mean ΔMRR vs R0 | Intervention wins | Interpretation |
|---|---|---:|---:|---|
| cora | R1 | 0.000515 | 6/10 | validation-only |
| cora | R2 | -0.003889 | 2/10 | validation-only |
| cora | R3 | -0.001260 | 2/10 | validation-only |
| cora | R4 | 0.000475 | 7/10 | validation-only |
| cora | R5 | -0.003889 | 2/10 | validation-only |
| cora | R6 | 0.000716 | 5/10 | validation-only |
| cora | R7 | 0.000342 | 6/10 | validation-only |
| cora | R8 | -0.016454 | 1/10 | validation-only |
| pubmed | R1 | -0.002277 | 3/10 | validation-only |
| pubmed | R2 | -0.008123 | 1/10 | validation-only |
| pubmed | R3 | 0.000156 | 5/10 | validation-only |
| pubmed | R4 | 0.001187 | 7/10 | validation-only |
| pubmed | R5 | -0.008123 | 1/10 | validation-only |
| pubmed | R6 | -0.000554 | 3/10 | validation-only |
| pubmed | R7 | 0.000495 | 7/10 | validation-only |
| pubmed | R8 | -0.030053 | 0/10 | validation-only |
| citeseer | R1 | 0.005922 | 8/10 | validation-only |
| citeseer | R2 | -0.002367 | 4/10 | validation-only |
| citeseer | R3 | 0.001383 | 6/10 | validation-only |
| citeseer | R4 | 0.000792 | 6/10 | validation-only |
| citeseer | R5 | -0.002367 | 4/10 | validation-only |
| citeseer | R6 | 0.003219 | 7/10 | validation-only |
| citeseer | R7 | 0.000974 | 6/10 | validation-only |
| citeseer | R8 | 0.012601 | 8/10 | validation-only |

## What the controls identify

- **Ranks:** zeroing rank values (R1) is nearly neutral on Cora, slightly harmful on PubMed, and improves CiteSeer. Full minus R1 therefore is not consistently positive. R7 rank shuffling is also close to or above R0 in the recorded validation means. The rank coordinate mechanism is not established.
- **Counts/support:** R2 and R5 set both token count and support count to zero. Source inspection confirms the two labels execute the same transform in campaign.py, and their per-seed results are identical for every dataset. They are one control, not two independent replications. The full model is ahead in average validation MRR, especially on PubMed, but this intervention conflates two channels and comes from reused validation data.
- **Pooling and multiplicity:** R3 mean-only, R4 max-only, and R6 deduplicated-token controls are close to R0 and sometimes outperform it by dataset. These records do not show that both pooling operators or repeated token multiplicity are individually necessary.
- **Candidate-dependent structure versus constant input:** R8 gives a large loss relative to R0 on Cora and PubMed, but it improves CiteSeer. Because the constant-input operation also fixes count inputs and is an exploratory validation intervention, it supports dataset-specific usefulness of candidate-conditioned features on two datasets, not a general causal mechanism.
- **Capacity:** the compact residual head is lightweight. However, an ablation changing feature content can also change activation distributions and optimization; this set is not a full factorial or complete effective-capacity control.

## Strongest defensible contribution

Describe R-HSPE as a precisely specified, lightweight candidate-specific hyperedge-pair multiset residual integrated into a strong NCNC host, with positive final-protocol Cora and PubMed results and a reported negative CiteSeer transfer. Its technical representation is distinguishable as a particular construction. Do not state that rank/cardinality is the cause, that token multiplicity is necessary, or that it is the first such general principle. Present ablations as reused validation diagnostics.

## Claim boundary

**Supported:** definition and implementation of the frozen encoding; test MRR gain over M0 on Cora and PubMed in this fixed protocol; adverse CiteSeer result.

**Not supported:** universal cross-dataset gain; causal attribution to effective cardinality ranks, multiset multiplicity, mean/max pooling, or a single count; independent confirmatory status for R0–R8; any first/priority claim.

Source files: HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/METHOD_DEFINITION.md; HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py; result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_5_RHSPE_ABLATION.csv; result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_3_MAIN_RESULTS.csv; result/PAPER_FINAL_EXPERIMENTS/12_AUDIT/FINAL_PROTOCOL_AUDIT.md.
