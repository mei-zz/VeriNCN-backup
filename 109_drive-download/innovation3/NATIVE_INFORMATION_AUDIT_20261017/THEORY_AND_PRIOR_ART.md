# Native-information diagnostic: scope and prior-art limits

This package performs no model training and does not propose a new algorithm. It reads only the separately materialized 70% timestamp-history file, not the full future-event package. Historical final tests and sealed future event members are not read.

## Exact distinction witness

Let `H+={123,145,246,356,1247}` and `H-={124,135,236,456,1247}`. The rooted pair is `(1,6)`, which has no historical co-occurrence. A four-triple Pasch trade takes H+ to H-. Both have exactly the same full weighted pair-co-occurrence matrix, pair-co-occurrence matrix separated by hyperedge size, node hyperdegrees, per-node hyperedge-size distribution, and hyperedge-size multiset. For each common support separately, the endpoint hyperedge-size-pair token multiset is the same. Nevertheless,

`J(u,v) = sum_{w<z} c(u,w,z)c(v,w,z)`

is 1 in H+ and 0 in H-. Here c counts native historical hyperedges containing the indicated triple, with event multiplicity retained in the event-multiset analysis. The toy is a constructive information witness only, not evidence of useful real-world coverage or future-label association.

## Exact equivalence to existing overlap information

When no historical hyperedge contains both roots,

`J(u,v) = sum_{e contains u, f contains v} choose(|e intersect f|,2)`.

If one counts the old NHMC token for every shared support w, its native overlap `o=|(e minus {u,v,w}) intersect (f minus {u,v,w})|` satisfies

`2 J(u,v) = sum_{w,e,f} o(e,f,w)`.

Thus J is a second factorial moment of native hyperedge overlap, exactly recoverable from the overlap descriptors already present in V16. Defining `F[u,{w,z}]=c(u,w,z)` also gives `J=(F F^T)[u,v]`: ordinary inner-product/common-neighbor structure after lifting support nodes to support pairs. It is not determined by a pairwise projection, but it is not a new independent source beyond native overlap or triple incidence. An exact overlap-sum control must match J pointwise.

The earlier NHMC experiment constructed raw-star hyperedges from the training graph. That source lacks the freedom demonstrated by these two native hypergraphs with the same projection. Real native data changes the available information, not the mathematical originality of J.

## Real-history search and limitations

`trade_search.py` proposes only four-triple Pasch trades and verifies all preserved aggregate invariants. It simulates each trade in memory; it never rewrites the data. Event-multiset and unique-simple analyses are separate. Unique-simple replacements require all added triples to be absent. Event-multiset replacements remove one occurrence of each existing triple and may add another occurrence of a previously observed triple. This does not preserve event timestamps or the full temporal process.

For a verified trade, all historically absent root pairs involving an altered row of F are checked for a change in J. Missing-root population, examined unique roots, changed unique roots, sampling attempts, and verified trades are reported separately. The changed fraction over the full missing-root population is a witnessed lower bound, not an unbiased coverage estimate. No-trade or no-change results under the bounded proposal search do not establish impossibility.

Ordinary bipartite incidence double-edge swaps preserve some degrees but generally change the weighted pair projection. They are not accepted as projection-matched controls here. No predictive labels are used to choose trades or roots. No neural training follows automatically, even if a witness is found.

## Verified primary-source neighbors

- Benson et al., *Simplicial closure and higher-order link prediction*, PNAS 2018. Native group events and projection-invisible higher-order organization are established topics. Their main evaluated prediction object is triple closure, not exactly first dyadic co-occurrence. [Author-hosted paper](https://www.cs.cornell.edu/~arb/papers/ScHoLP-PNAS-2018.pdf).
- Wang and Kleinberg, *From Graphs to Hypergraphs: Hypergraph Projection and its Reconstruction*, ICLR 2024. Establishes projection information loss and reconstruction limitations; projection non-identifiability is not a new general claim. [Conference record](https://proceedings.iclr.cc/paper_files/paper/2024/hash/e92b8441b702d142435f243806f9ec5a-Abstract-Conference.html).
- Yang et al., *Simplicial motif predictor method for higher-order link prediction*, ESWA 2025, DOI 10.1016/j.eswa.2024.126284. Motif-based higher-order prediction is already studied. [Publisher](https://www.sciencedirect.com/science/article/pii/S0957417424031518).
- *Research on a Link Prediction Algorithm Based on Hypergraph Representation Learning*, Electronics 2023. Uses hyperedge-overlap motifs for node link prediction, making the family-level overlap particularly relevant. [Publisher full text](https://www.mdpi.com/2079-9292/12/23/4842).
- Zhang et al., *HMNE: link prediction using hypergraph motifs and network embedding in social networks*, KAIS 2025, DOI 10.1007/s10115-024-02255-8. Hypermotif-based embeddings for LP are established. [Publisher](https://doi.org/10.1007/s10115-024-02255-8).
- *Hypergraph Motif Representation Learning*, KDD 2025, DOI 10.1145/3690624.3709274. Predicts hypergraph motifs and learns hyperedge correlations; not the same prediction target. [Publisher](https://doi.org/10.1145/3690624.3709274).

The targeted search did not verify a published method with precisely this rooted scalar. Absence of a located exact formula does not establish priority. Current classification: **NOT_CONFIRMED / HIGH_OVERLAP_RISK**. A real-data witness would establish available information beyond the designated controls, not algorithm novelty, predictive gain, or three paper contributions.
