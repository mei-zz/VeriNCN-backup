# Context contrast residual — exploratory practical-module screen

Authorized by the user's 2026-10-17 update: a coherent, practically useful, specifically differentiated method may be retained despite partial prior-art overlap or unresolved mechanism. No claim of zero collision risk is possible from a targeted search. Existing negative results and their old gates remain unchanged; this is a new exploratory screen with its own criteria.

## Method fixed before new metrics

Let x_u be the L2-normalized original node features. For each candidate(u,v), delete the target edge from the inner-training graph if present. Sum the normalized features of the remaining neighbors of each endpoint and L2-normalize each sum to get m_u,m_v; empty/zero neighborhoods give0.

\[
c=x_u^Tx_v,\quad n=m_u^Tm_v,\quad
q=(x_u^Tm_v+x_v^Tm_u)/2,\quad
b=(x_u^Tm_u+x_v^Tm_v)/2,\quad r=q-b.
\]

Candidate r measures opposite-endpoint context compatibility relative to the two endpoints' own context affinity. It is symmetric and equals -(x_u-x_v)^T(m_u-m_v)/2. This is a deterministic cross-context contrast, not a claim of new information beyond all possible GNN representations or a new native-hypergraph source. The hypothesis is that this explicit local centering is a useful inductive bias beyond ordinary endpoint cosine and uncensored cross-context matching.

## Five matched arms

All use the same frozen-definition NCNC+R-HSPE host (M1). Add the same2→8→1 ReLU residual head,33parameters, zero last layer, identical head/base initialization:

- COS:[c,c], ordinary endpoint-cosine baseline.
- MEAN:[c,n], neighbor-mean similarity control; related to the earlier semantic-mean family, now with the same host/head as this candidate.
- CROSS:[c,q], uncentered cross-context control.
- CONTRAST:[c,r], main candidate.
- SHUFFLE:[c,permuted r], correspondence intervention in fixed masked-degree and cosine bins.

Every arm is newly run; do not compare absolute scores to a historical H run with subtly different feature precision. Every head has33trainable coordinates; duplicate COS inputs have lower effective feature rank. No disconnected padding is added to claim active-capacity equality. No hypothetical superiority to an arbitrarily expressive GNN is claimed.

Train-only occurrence-weighted scaling over the same locked20epoch schedule. SHUFFLE uses the unshuffled contrast scaling. Donors preserve unique-key feature marginals and bucket membership, not occurrence-weighted marginals; this is an intervention limitation. Bins: capped floor(log2(masked_min_degree+1)), capped floor(log2(masked_max_degree+1)), floor(4*cosine). Fixed random seed by dataset/split; no label strata. Report feature-change power without a strict coverage rejection gate. A weak shuffle leaves mechanism unresolved.

## Data and evaluation

Cora, PubMed, CiteSeer; optimizer seeds0,1,2;20epochs; final20primary and epoch5secondary. Reuse the existing FAST train-derived discovery inputs/caches and exact per-epoch negatives. This is repeated-use discovery evidence, not blind confirmation. No old final test or reserved confirmation is loaded/scored. No future edges filter training negatives. Inner-training auxiliary features delete each target, while backbone batch masking retains its frozen semantics; the two views are not identical and are disclosed.

Report per-seed CE, tie-averaged MRR, Hits10, Hits20, AUC; all candidate-minus-control differences and paired seed wins; parameter counts, base/full initial-state hashes, sampling/RNG trace hashes and wall times. No best checkpoint selection.

## Relaxed retention rule

Retain as EXPLORATORY_POSITIVE if CONTRAST has positive mean MRR against COS with at least2/3paired seed wins on at least one dataset. No minimum effect threshold or Holm significance is required for this preliminary retention. Show the other datasets and all strong controls, including adverse effects. If COS is beaten but MEAN/CROSS reproduce the benefit, retain only the useful module-level result and mark centering necessity UNRESOLVED/UNSUPPORTED as the data warrant. If shuffled features reproduce gains, do not claim candidate correspondence necessity. No gain vs COS anywhere under this rule => NO_RETAINED_GAIN.

Retention is not established algorithmic originality or three completed innovations. An independent fresh partition and/or independent seeds would be a later confirmation decision, not automatically triggered here. No sweep, feature redesign, altered epochs or dataset substitution follows a negative screen.

## Resources and stopping

Existing mei_env; three CPU feature preparations in parallel and up to4GPU fits concurrently;2CPUthreads per fit,2GiB admission reserve per slot and live free-memory checks. Reuse old caches read-only. At most45fits and one hour; failures stop the controller and preserve logs. All outputs go to new campaign/result directories. Stop foreground after verified stable training, as requested earlier. No frozen method or manuscript edit.
