# Project Reconstruction — Autonomous I3 Search

**Date:** 2026-10-12  
**Workspace:** DCDLP-main  
**Verification:** local Git identity PASS; remote source identity PASS by hashes; remote Git commit unavailable.

## Workspace identity and provenance

- Local root: `E:\我的资料库\Documents\Downloads\DCDLP-main`
- Local Git remote: `https://github.com/mei-zz/z.git`
- Local branch/commit: `main` / `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`
- Local project markers: Python `pyproject.toml`, `src/dcdlp`, and tests present.
- The requested `workspace_info` capability is not exposed in this runtime. The previously authorized local Git verification was therefore used.
- Approved SSH settings from the project `.env` were used without printing credential values. Remote experiment root selected for future work: `/home/ubuntu/DCDLP-main`.
- Remote `.git` metadata is absent, so remote commit equality cannot be established. The seven core DCDLP source files, `pyproject.toml`, and frozen `DSR_V32/scripts/run32.py` have exact SHA-256 matches between local and remote; hashes are recorded in `SOURCE_HASH_MANIFEST.json`.
- `/home/ubuntu/lchr_v2` is a legacy/copied project directory and is not the selected execution root. It lacks the project marker expected for the current package. It was not modified.

## Frozen paper and method state

- V3.1 manuscript remains the current paper baseline; it has a DOCX-render QA blocker, and it already reports historical test aggregates. Those aggregate reports were not used to choose an I3 candidate.
- Innovation 1 is frozen R-HSPE. Its raw-star inputs are reconstructible from the candidate-masked weighted graph projection. V34A did not establish a stable advantage over weighted-projection controls; CiteSeer transfer reversed the discovery signal.
- Innovation 2 is frozen DSR. The fresh-split confirmation completed 1,800/1,800 fits on 12 train-derived splits × 10 paired seeds × 3 datasets. The overall all-control gate failed: PubMed improved over fixed/global/repeated-GRAPH controls, but did not meet its shuffled-context criterion; Cora was near zero and CiteSeer had severe negative transfer. These estimates are conditional on the three source graphs, not independent graph-level replications.
- V35A SCLR is closed as exploratory with unresolved structure mechanism and is not a third innovation.

## Search frontier already examined

1. V17–V29 and V30A–V32 cover hyperedge-pair encoding, conditional/statistical graph features, path depth/dispersion/collision, branch-pair motifs, repeated-feature controls, structural fusion, and adaptive routing. None established a third mechanism beyond the strongest controls.
2. V34A tested R-HSPE structural necessity. It is complete but did not replicate beyond weighted graph projection.
3. V35A tested structure-conditioned ranking. Its PubMed signal was seed-sensitive and shuffled structural weights reproduced it on most confirmation seeds; SCLR is not promoted.
4. Prior I3 prechecks found support partitioning effectively absent in discovery/confirmation; exclusive length-3 witness matching sparse and not identifiable; cross-support incidence concordance without exact-control variation in validation.
5. Prior bounded review covers enclosing-subgraph encoders, motifs/graphlets, cores/communities, spectral perturbations, persistent topology, paths, and candidate-conditioned expert routing. These are not available as acronym-only retries.
6. A fresh DSR routing confirmation has since completed. Update stale Oct-09 state to record it as closed and non-promoted; it does not justify another DSR mechanism variant.

## Data and test boundary

- No historical final-test arrays, labels, predictions, checkpoints chosen by test, or per-example test outputs have been opened for this task.
- The requested historical manuscripts and final reports may contain already-published aggregate test metrics; those aggregates are not being re-evaluated or used for I3 selection.
- Any new experiment must create a train-derived discovery/confirmation protocol and must never load historical test artifacts. Candidate features, controls, normalization, splits, negative schedules, and selection must use training-visible information only.
- Do not change R-HSPE, DSR, their historic outputs, V3.1, or existing result packages.

## Current repository condition

The Git working tree already has user/history modifications and many untracked historical experiment bundles. They are preserved. This task writes only beneath `AUTONOMOUS_I3_FINAL_SEARCH/` until a separately audited candidate implementation is required.
