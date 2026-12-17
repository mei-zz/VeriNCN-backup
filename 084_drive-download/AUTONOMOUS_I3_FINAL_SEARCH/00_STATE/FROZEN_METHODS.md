# Frozen methods and implementation boundary

**Workspace:** `DCDLP-main`  
**Status:** audit-only summary for the autonomous I3 search  
**Historical methods changed:** no

## M0 / backbone

The repository implementation is the `DCDLP` model assembled from a node encoder and candidate-pair branches. The baseline branch set includes endpoint-degree features, common-neighbor aggregation and a residual node-embedding pair scorer. The additive logit also includes the existing degree–CN interaction unless disabled by the run configuration. Exact experiment configurations must be taken from their immutable manifests; a class default is not evidence of a historical run configuration.

## I1 — R-HSPE

R-HSPE is treated as frozen. Its candidate-specific raw-star support and rank-pair representation is computed from the target-masked graph. Existing audits report that its source is the observed pairwise graph and that its arrays can be reconstructed from the masked weighted projection; it is not an independent observed hyperedge data source. V34A did not establish a stable advantage over weighted-projection controls, and CiteSeer transfer was adverse. Do not edit implementation, configuration, or historical outputs in this search.

## I2 — DSR

DSR is treated as frozen. It combines the existing structural evidence sources through candidate-conditioned routing. Fresh train-derived re-split results support a PubMed full-package increment over several fusion controls, but the preregistered shuffled-context comparison did not pass its effect/significance criterion; Cora was near-zero and CiteSeer showed severe negative transfer. The routing mechanism remains unresolved. Do not change I2 or use another router as an I3 proxy.

## I3 boundary

Any approved I3 must be a separate module or decoder path and must preserve the historical M0–M3 definitions and checkpoints. It must be evaluated prospectively on newly generated training-derived discovery and confirmation splits. It must not use the historical final test for feature design, candidate selection, training, checkpoint selection or confirmation. The frozen M3 is the primary incremental parent; NCNC + I3 and NCNC + R-HSPE + I3 are required compatibility checks after Stage 1 if the candidate survives.

## Source identity

Local commit: `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`. Remote execution root: `/home/ubuntu/DCDLP-main`; remote Git metadata is absent. The source-file hash comparison is recorded in `SOURCE_HASH_MANIFEST.json` and was re-run successfully on 2026-10-12. This summary is not a substitute for per-experiment configuration/source hashes.
