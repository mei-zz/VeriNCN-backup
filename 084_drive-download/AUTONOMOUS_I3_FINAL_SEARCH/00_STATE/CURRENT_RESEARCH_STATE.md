# Current Research State — Autonomous I3 search

**Updated:** 2026-10-12 (local); Stage 0 finished 2026-10-13 UTC.  
**Workspace:** DCDLP-main.  
**Final status:** `NO_DISTINCT_EXECUTABLE_HYPOTHESIS_REMAINING` within the audited static, undirected, pairwise citation-graph setting.  
**I1/I2:** frozen and unchanged. **New training:** none. **Historical raw test data:** not accessed.

## Final state

- The repository identity was verified by local Git root/remote and the authorized remote path. The server deployment has no `.git` metadata; selected source hashes match local.
- Five independent specialist reviews were completed: ideation, novelty, structural theory, red team, and paper integration. Implementation, GPU training, and statistical-review roles were not dispatched because no candidate cleared the pretraining novelty/identifiability gate.
- Historical families were reconstructed in `HISTORICAL_FAILURE_MATRIX.md`. Previously tested path/motif, branch/boundary, role, spectral/community, complement/edge-space, candidate routing, and structure-weighted ranking families remain closed under their prior evidence.
- Fresh ideation considered (i) an independently observed relation source, unavailable in these citation graphs; (ii) temporal endpoint histories, unavailable in static data; (iii) PU/false-negative-aware learning, whose latent-label prevalence is not identified here and has close prior art; and (iv) an attribute/structure cross-decoder, heavily overlapping with NCNC and generic bilinear decoders.
- The strongest formal candidate was a three-term second-order interaction of frozen DSR expert logits: `q=[z_R z_G,z_R z_P,z_G z_P]`. The theory review proves that it can enlarge the additive DSR function class on possible score inputs. The novelty review identifies it as standard second-order/polynomial interaction decoding with high overlap, including factorization-machine interactions and the project’s existing degree×CN bilinear decoder.
- A label-blind, inference-only Stage 0 ran on 427,269 Cora, 3,769,133 PubMed, and 377,857 CiteSeer unique training-feature keys. Endpoint-swap error was exactly zero. Each product was nonconstant, but a fixed degree-2 ridge surrogate of six router-context values plus M3 score achieved OOF R² 0.9717–0.9987; only 0.135%–2.826% remained as residual MSE relative to product variance. This is an in-sample representation-geometry diagnostic, not predictive evidence or a conditional-independence test.
- The Stage 0 result did not justify an Innovation 3 claim: prior-art overlap is high, observed residual geometry is small under the declared surrogate, and no label-based predictive evidence exists. No Stage 1 training, tuning, replication, or confirmation was run.
- No compatible independent event source or temporal dataset is currently available. Independent graph-source transfer would strengthen the existing paper but is a validation direction, not a third innovation.

## Frozen methods and integrity

I1 R-HSPE and I2 DSR code, protocol, checkpoints, historical results, and manuscript were not modified. No validation or test arrays/labels/scores were loaded by the new Stage 0. Existing historical text reports with already-aggregated test metrics were encountered during the requested repository reconstruction; no raw test examples or predictions were accessed or used for this I3 decision. See `07_AUDIT/LEAKAGE_AUDIT.md`.

## Compute

The remote `mei_env` V100 was used only for frozen model inference in Stage 0. The task launched no training. After completion, the remote process exited and GPU returned to its idle preflight state. Full point-in-time resources and disk limitations are recorded in `GPU_RESOURCE_STATUS.json` and `REMOTE_PREFLIGHT_20261012.md`.

## Next

Do not start an I3 training run from this search. If the project continues, prioritize a new independent graph source or a temporal/event dataset with a prospectively defined target; otherwise strengthen the existing two-contribution paper by testing robustness under degree-aware candidate construction and independent graph transfer. Any new method requires fresh ideation and prior-art review rather than renaming a retired family.
