# Independent scientific review — native information audit

## Review scope and verdict

This review uses only the completed 70% history-prefix audit, its aggregate result files, and the completed Actor conditional closeout. It does not inspect the reserved suffix members, score any sealed data, access historical test scores, or run training.

**Audit status: complete, diagnostic only. Do not launch a GPU prediction experiment for J under the current specification.** The real-history search found projection-preserving witnesses, but the changed-pair counts are small lower bounds from a highly bounded, nonuniform proposal search. More decisively, J is algebraically the old V16 NHMC overlap-token sum, so it is not an independent candidate mechanism. The full-time reconstruction result also narrows the useful information claim: most inspected interaction events can be recovered when exact timestamp and native event-size/count side information is supplied.

## What the real-data trade search establishes

The fixed-seed Pasch-trade search reports two distinct modes:

| Mode | Verified trades | Missing root pairs examined | Pairs with J changed | Changed / all 8,323 missing roots | Interpretation |
|---|---:|---:|---:|---:|---|
| Event multiset | 7 of 100 trade cap | 1,885 (22.65%) | 153 | **1.84% witnessed lower bound** | Aggregate pair projection and the specified size summaries can coexist with different J values for these witnessed roots. Event chronology is not preserved. |
| Unique simple | 1 of 100 trade cap | 636 (7.64%) | 39 | **0.47% witnessed lower bound** | Same kind of aggregate-projection distinction under the stricter no-duplicate simple-event mode. |

The 8.12% and 6.13% fractions among examined roots are conditional on roots touched by the proposals. Proposals are incident-triple based, only 7 and 1 trades were found, and root coverage was incomplete. Those conditional rates are **not** estimates for the full candidate population. Conversely, 1.84% and 0.47% are constructive witnessed lower bounds on the full missing-root population under the recorded search, not prevalence estimates or statistical confidence bounds. Failure to find more trades does not imply that additional trades do not exist.

The witness supports a narrow statement: **J is not determined by the tested aggregate pair-projection summaries** (binary/weighted pair counts, pair-by-hyperedge-size incidence and associated node/size summaries). It does not show that J varies broadly in the data, predicts future first appearances, improves any LP model, or contains a novel mechanism. Trades deliberately do not preserve timestamps; this result cannot be used to claim loss under timestamp-preserving inputs.

## Timestamp plus event-size/count side information

The separate collision reconstruction used full timestamp-indexed weighted pair counts **plus the original native event count/size multiset at each timestamp**. It reports 8,903 inspected interaction events, all reconstructed uniquely under that stronger operator; equivalently, 8,725 of 8,903 are in singleton timestamps whose event endpoint set is directly read from the clique projection, and the remaining timestamp groups are solved using their size/count constraints. Across all 9,251 inspected events, the report gives 8,818 unique timestamp groups and 339 groups containing only singleton-node events. Overall, 8,725 / 8,903 = 98.00% of interaction events have direct singleton-timestamp reconstruction; the exact-cover result covers the remaining interaction events given side information.

This refutes a broad claim that **the native event partition is irrecoverable when exact timestamps and native event-size/count metadata are available** on this inspected prefix. It does not refute the narrower, standard information-loss claim for a static aggregate projection: event grouping, multiplicity, chronology, and singleton-node events are absent from that operator. Nor does it prove injectivity of timestamped pair records alone. The event-size/count metadata is side information; without it, one triple and three dyadic events at the same timestamp can yield the same pair records. The report itself leaves collision uniqueness from pairs alone unresolved.

Therefore, any future Enron claim must name its observation operator exactly. “Hypergraph information is absent from the graph” is too broad here. A defensible question would compare a **specified static aggregate pair representation** against native event history, with timestamp-and-size metadata treated as a stronger reconstruction baseline.

## J and V16 NHMC are mathematically equivalent

For a candidate pair (u,v) that never co-occurs in a history event, define c(u,w,z) as the number of native event occurrences containing the triple {u,w,z}, retaining event multiplicity. Then

\[
J(u,v)=\sum_{w<z}c(u,w,z)c(v,w,z)
      =\sum_{e\ni u,\ f\ni v}\binom{|e\cap f|}{2}.
\]

The old V16 NHMC overlap channel counts, for each shared support w and event pair (e,f), the additional common support nodes beyond w. Each shared support pair {w,z} is counted twice, once from each choice of w. Thus

\[
2J(u,v)=\sum_{w,e\ni u,f\ni v}
\left|(e\setminus\{u,v,w\})\cap(f\setminus\{u,v,w\})\right|.
\]

This is exact for the stated no-root-co-occurrence condition and the multiset semantics in the audit. It means J is a reparameterization/second factorial moment of the previous overlap channel, not independent information beyond NHMC. Any model test would need an exact pointwise NHMC-overlap-sum control; a J gain over a weaker NHMC variant would not isolate a new mechanism. The Pasch toy proves a distinction from the chosen projection summaries while preserving the same old overlap-channel information.

## Prior-art and mechanism risk

The mathematical identity is sufficient to reject J as a third independent innovation even before a complete novelty search. The surrounding research family is also populated: hypergraph motif predictors for higher-order link prediction (Benson et al., PNAS 2018); methods that use overlap-aware hypergraph learning for pairwise link prediction (NOH, *Pattern Recognition*, 2024); hypermotif-based link prediction/embeddings (HMRLH, *Electronics*, 2023; HMNE, *Knowledge and Information Systems*, 2025); and work on the empirical structure and modeling of hyperedge overlaps (Lee et al., *Physical Review E*, 2021). The targeted audit did not establish that the exact rooted scalar J had previously appeared verbatim. That absence is not evidence of priority, and the exact equivalence to V16 already creates a direct internal overlap risk.

Primary-source entry points:

- Benson et al., [Simplicial closure and higher-order link prediction](https://www.cs.cornell.edu/~arb/papers/ScHoLP-PNAS-2018.pdf), *PNAS* (2018).
- Wang and Kleinberg, [From Graphs to Hypergraphs: Hypergraph Projection and its Reconstruction](https://proceedings.iclr.cc/paper_files/paper/2024/hash/e92b8441b702d142435f243806f9ec5a-Abstract-Conference.html), ICLR (2024).
- [Neighborhood Overlap-aware Heterogeneous Hypergraph Neural Network for Link Prediction](https://www.sciencedirect.com/science/article/abs/pii/S0031320323005162), *Pattern Recognition* (2024).
- [Research on a Link Prediction Algorithm Based on Hypergraph Representation Learning](https://www.mdpi.com/2079-9292/12/23/4842), *Electronics* (2023).
- Lee et al., [How Do Hyperedges Overlap in Real-World Hypergraphs?](https://arxiv.org/abs/2101.07480) (2021).

The Actor closeout also constrains the paper story: COUNT+COS has a positive custom hard-negative result, but it loses to COUNT on uniform candidates and fails the locked joint gate. It is contextual evidence, not an established general third method. V34A similarly leaves R-HSPE's full-context mechanism exploratory and unsupported beyond weighted-projection controls. DSR has fresh-split gains on PubMed but lacks a robust cross-dataset routing-necessity result. These are material limitations, not reasons to mint additional names.

## Is a GPU prediction test worthwhile?

**No for J in its current form.** A GPU run might show that this scalar correlates with the 70–85% first-appearance labels, but it cannot establish a distinct innovation when the scalar is exactly recoverable from the old NHMC overlap channel. The trade search only proves sparse existence witnesses, while the supervised window has 280 warm-start first-appearance pairs; that is enough to run a small exploratory feasibility study but not enough to justify a wide sweep or robust novelty claim. The predeclared count gate was explicitly a resource screen, not efficacy authorization.

| Criterion | Rating | Reason |
|---|---|---|
| Performance plausibility | **UNCERTAIN** | 153 / 8,323 and 39 / 8,323 witnessed changes are nonzero, but narrow; no association with prospective labels or model gain was tested. |
| Paper question | **PASS, narrow only** | Static aggregate projections versus native group-event organization is a meaningful question if the observation operator and temporal prediction task are explicitly defined. The timestamp+size metadata result must be part of that framing. |
| Novelty distinct from existing methods | **FAIL for J / NHMC overlap** | J equals half the existing V16 NHMC overlap sum. Motif and overlap-aware prediction methods already occupy the neighboring family. |

If the research team later chooses a native-event study, it should ask whether *time-ordered native event histories* add prospective value beyond (i) static weighted projection, (ii) timestamped dyadic records alone, (iii) timestamp plus size/count reconstruction, and (iv) the exact NHMC overlap sum. The first stage should be a preregistered, low-compute feasibility test on the existing train/discovery windows, with no architecture search. It should be treated as a dataset/mechanism paper direction, not as J's third algorithmic innovation.

## Practical route to three persuasive contributions

The current evidence does **not** support three independent algorithmic innovations. The most credible route for a Q2/Q3 journal is to stop forcing a count of three and submit a coherent paper with two method contributions plus a rigorous evaluation/analysis contribution, if the target venue accepts that structure. R-HSPE and DSR need carefully bounded claims and fair strongest controls; the third contribution can be an empirical finding or reproducible protocol, not a falsely independent algorithm. If a venue or advisor requires three algorithmic innovations, the evidence says the project is not ready to claim them. A third direction should be accepted only after a new mathematical mechanism survives an exact internal-equivalence control, relevant external baselines, and an untouched confirmation split.

## Evidence and audit boundary

Source files: `result/innovation3/NATIVE_INFORMATION_AUDIT_20261017/FINAL_AUDIT_REPORT.md`, `TRADE_SEARCH_RESULT.json`, and `AUDIT_INDEX.json`; `NATIVE_INFORMATION_AUDIT_20261017/runtime/DATA_AUDIT_REPORT.md` and `COLLISION_RECONSTRUCTION.json`; `NATIVE_INFORMATION_AUDIT_20261017/THEORY_AND_PRIOR_ART.md`; `result/innovation_strengthening/PAPER_EXTERNAL_ACTOR_20261017/FINAL_RESEARCH_CLOSEOUT.md`; `AUTONOMOUS_INNOVATION_3/07_INNOVATION_3/UPDATED_NEGATIVE_RESULTS.md` and `AUTONOMOUS_INNOVATION_3/02_IDEAS/NEGATIVE_RESULTS.md`.

The native audit completed as `COMPLETE_AUDIT_ONLY`; no training was run, historical test was not opened, and reserved suffix members were not read or scored. Timestamp counts were used for scope accounting only.
