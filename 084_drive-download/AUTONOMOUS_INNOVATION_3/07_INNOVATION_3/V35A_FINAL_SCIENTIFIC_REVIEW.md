# V35A Final Scientific Review

## Decision

V35A is closed as **PERFORMANCE: EXPLORATORY**, **STRUCTURE MECHANISM: UNRESOLVED**, and **THIRD INNOVATION: NOT ESTABLISHED**. The PubMed confirmation mean is a recorded positive result against generic ranking controls, but the shuffle correspondence control is not robustly beaten, the result is seed-sensitive, and it does not transfer across the three datasets. No training was run during closeout.

## Scope, identity, and integrity

Workspace identity: DCDLP-main. Local Git root: E:\我的资料库\Documents\Downloads\DCDLP-main. HEAD: 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74.

Reviewed V35A protocol, runner, all discovery/confirmation run records, phase gate, resume audit, loss/sampling audit, and handoff. There were 168 completed five-epoch final-checkpoint runs: 63 discovery and 105 confirmation; all are recorded validation-only and test=false. Runner SHA-256: 0bf7890504c1f3154b80bc66944a24b9abd7f0323f1460367e7ee081e9c20091. The records do not contain one canonical per-run config hash. Audit used the available source/runner hashes, locked protocol/epoch, train-negative and evaluation-candidate hashes, initialization hashes, parameter counts, checkpoint hashes, and score-file hashes. Remote read-only verification found all 168 checkpoint and score hashes match the records and no paired initialization/candidate/parameter mismatch.

Four early Cora discovery records (A0–A3, seed 0) used earlier runner hash 9b3862b02b7b71344b85dc32ba55f0b39ca5ae458ccba1b69edbb204cd494519. Resume audit verified their train-negative/evaluation hashes and checkpoint/score hashes; subsequent change was an A4 NumPy-to-CUDA derangement-index conversion. A4 was not reused from those runs. This source-version boundary is recorded rather than represented as one identical runner across all runs.

No raw historical test arrays, labels, predictions, or test scores were opened; no test evaluation or training was performed. As explicitly requested, V3.1 manuscript and historic reports were read, which include previously reported aggregate test numbers; they were not re-evaluated or used for V35A selection. V35A evidence reviewed here is validation-only.

## Actual arms and capacity

A0 = M3 DSR with BCE. A1 = M3 ordinary N-pair/listwise. A2 = M3 score-hardness-weighted listwise. A3 = M3 structural-similarity-weighted listwise using R-HSPE, GRAPH, and PBD-derived weights. A4 = A3 weights shuffled within each positive's negative group, preserving per-group weight marginals. A5 = GRAPH-only structural-hardness weights. A6 = M1 NCNC+R-HSPE with A3 objective.

M3 has three 75-parameter R/G/P slots plus an 83-parameter router: 308 added parameters. M1 adds 75. A0–A5 are capacity-matched per dataset; A6 is a smaller, different M1 host and is not a matched M3 mechanism comparison. Total M3/A6 parameters: Cora 830,520/830,287; PubMed 591,672/591,439; CiteSeer 1,477,944/1,477,711. Each run used eight train negatives per positive, 20 eval negatives per positive, five epochs, final checkpoint.

## Paired validation results

Entries are paired mean MRR difference A3 minus control; parentheses show seed wins.

### Discovery, seeds 0–2

| Dataset | vs A1 | vs A2 | vs A4 | vs A5 |
|---|---:|---:|---:|---:|
| Cora | −0.001487 (1/3) | −0.002494 (1/3) | +0.003942 (3/3) | +0.000427 (2/3) |
| PubMed | +0.001609 (3/3) | +0.002399 (3/3) | +0.000670 (2/3) | +0.000634 (3/3) |
| CiteSeer | +0.005277 (2/3) | +0.000302 (2/3) | +0.005776 (2/3) | +0.002859 (1/3) |

The preregistered discovery gate passed on PubMed only and triggered the fixed confirmation. This is not independent replication.

### Confirmation, seeds 3–7

| Dataset | A3 mean MRR | vs A1 | vs A2 | vs A4 | vs A5 |
|---|---:|---:|---:|---:|---:|
| Cora | 0.723012 | −0.001884 (1/5) | −0.002431 (2/5) | +0.000289 (1/5) | −0.001422 (2/5) |
| PubMed | 0.822782 | +0.009168 (4/5) | +0.005316 (4/5) | +0.004106 (2/5) | +0.007813 (4/5) |
| CiteSeer | 0.815403 | −0.005521 (2/5) | −0.001114 (2/5) | −0.001012 (2/5) | −0.003557 (2/5) |

PubMed A3 secondary validation metrics: CE 0.285747, MRR 0.822782, Hits@10 0.996285, Hits@20 1.000000, AUC 0.960566.

## Seed concentration and control interpretation

PubMed A3−A1 by seeds 3–7: −0.001479, +0.026704, +0.002592, +0.013802, +0.004219. Seed 4 accounts for 56.4% of the sum of positive margins; leave-seed-4-out mean remains +0.004784. A3−A2 is +0.001678, +0.009858, +0.003245, +0.012548, −0.000750; without seed 4 mean is +0.003508.

Critical A3−A4 differences: −0.003015, +0.024309, −0.000775, −0.002414, +0.002426, only 2/5 wins. Seed 4 accounts for 90.9% of the positive A3-over-A4 margin; removing it changes the mean to −0.000944. Therefore PubMed's mean advantage over generic losses does not show that correct structure-to-negative correspondence causes the gain: shuffled weights match or exceed A3 on most confirmation seeds. A3 also fails to beat generic controls on Cora and CiteSeer confirmation.

A3 and GRAPH-only A5 weights are highly correlated in precheck (Pearson 0.830–0.868; Spearman 0.890–0.910). A3 has positive PubMed mean versus A5, but this is seed-sensitive and reverses on Cora and CiteSeer. Evidence does not isolate an essential R-HSPE/PBD conditioning effect. Generic ranking may help relative to BCE, but that does not validate SCLR as a distinct mechanism.

## Known-positive sampling collisions

Post-hoc comparison of training-negative draws against known positives in source train arrays found:

| Dataset | Collisions | Training-negative draws | Rate |
|---|---:|---:|---:|
| Cora | 18 | 28,720 | 0.062674% |
| PubMed | 34 | 241,120 | 0.014101% |
| CiteSeer | 4 | 24,768 | 0.016150% |
| Total | 56 | 294,608 | 0.019008% |

No collision overlapped inner-train positives. Evaluation negatives had zero overlap with known source-train positives. These are identifiable false negatives relative to available source labels only; unknown true links cannot be identified from this audit. The check was post-hoc and did not influence training or selection. This low observed rate does not explain the result and no causal effect was tested.

## Confirmation independence

Discovery and confirmation positives were disjoint candidate subsets carved from the same original source-train population using an 80/10/10 partition. They share the inner-train graph; candidate arrays were fixed at setup and confirmation scores withheld until the gate, with no intervening tuning. This is a fixed candidate holdout, not an independent graph split or data-source replication. PubMed was selected by discovery. Since confirmation and diagnostics have now been inspected, the evidence is exploratory rather than fresh blind confirmation; five optimizer seeds are not five independent data splits.

## Interpretation and prior-art boundary

SCLR does not beat ordinary listwise and score-hardness losses across datasets, does not reliably beat within-group shuffled weights, and does not establish that structure conditioning is necessary. Ordinary N-pair/listwise ranking remains a generic objective, not an independent innovation. Broad overlap exists with structural link prediction (SEAL, ELPH/BUDDY), link-ranking objectives (HeaRT), and hard-negative methods (MeBNS). References: [SEAL](https://papers.nips.cc/paper/2018/file/53f0d7c537d99b3824f0f99d62ea2428-Paper.pdf), [ELPH/BUDDY](https://openreview.net/pdf?id=m1oqEOAozQU), [HeaRT](https://arxiv.org/abs/2306.10453), [MeBNS](https://arxiv.org/abs/2312.04815). No novelty claim is supported.

Closeout: V35A performance **EXPLORATORY**; structural mechanism **UNRESOLVED**; third innovation **NOT ESTABLISHED**. I1/I2 and historical results remain unchanged. Next, strengthen the existing paper with fresh-split validation of frozen DSR routing, not another SCLR rescue.
