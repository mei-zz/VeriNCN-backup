# DSR D7 root-cause audit

## Finding

**D7_STATUS: IMPLEMENTATION_DEFECT**

The final campaign did not supply constant router context to the arm reported as D7. The D7 label maps to arm A10/B10, but the wrapper's monkey-patched DSR.alpha checks only whether CURRENT_VARIANT is exactly the string D7 before creating a zero tensor. The final campaign worker sets CURRENT_VARIANT to the requested final variant label, which the frozen protocol names B10. The B10 execution therefore skips the zero-context branch and indexes the learned candidate-specific context. This is a dispatch mismatch between the protocol's arm alias and the wrapper condition, not an inference from matching rounded means.

## Code path evidence

1. The final lock defines B10=A10 as the constant-router-context arm and D7=B10.
2. campaign.py maps D7 to A10 in variant_arm, and its worker sets CURRENT_VARIANT=variant before invoking the arm.
3. The wrapper replacement for DSR.alpha uses if variant == 'D7' for the zero context. For B10 it instead executes the context lookup and calls the learned router.
4. run32.py by itself has the intended A10 special case in DSR.alpha. That does not rescue the final run because the campaign wrapper replaces DSR.alpha and does not delegate to the original implementation.
5. The exact source fingerprints recorded by result artifacts match the local frozen run32.py and campaign.py. The defect is present in the recorded final runner, not inferred from an unknown binary or unverified source version.

Relevant source locations: result/PAPER_FINAL_EXPERIMENTS/00_FREEZE/FINAL_PROTOCOL_LOCK.md (B10/A10 and D7 alias); HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py (patched alpha, variant_arm, and worker); HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py (standalone A10 implementation).

## Existing artifacts: full-precision and tensor-level comparison

The read-only audit compared 30 paired jobs: Cora, PubMed, and CiteSeer; seeds 0–9; final-validation phase only.

| Evidence | Exact result |
|---|---:|
| Per-seed metric records with identical MRR, CE, Hits@10, Hits@20, AUC, AP | 30/30 |
| Validation score array pairs equal element by element | 30/30 |
| Router alpha array pairs equal element by element | 30/30 |
| Epoch loss vectors equal | 30/30 |
| Per-epoch RNG, negative-sample, and permutation trace equal | 30/30 |
| Checkpoint tensor state dicts bitwise equal | 30/30 |
| Checkpoint files have different SHA-256 | 30/30 |
| Dataset, seed, source, candidate input hashes, initial host state, and expert-slot hashes match | 30/30 |

For Cora seed 0, the validation score file SHA is 2d82112525587b139e1bfb17a8a17ae6ff339359ebb972b200443d625f09a2ab in both arms; the router-array SHA is 7e12120fb72bf67d3476441e66bfbf230df401e4810719eec9e44546b2f19da4 in both arms. The checkpoint file hashes differ (65c278e6544f12e099ab4f81b5a30e0128536a8ef477723a9c9ebdb84a0e92bc for B6 and b30e88976181973bf0f8482f9a548d2d387a7c90b1790daa716dffa435bb525c for B10), while every tensor in model and predictor state dictionaries is bitwise equal. The only differing checkpoint scalar metadata field is the arm label, A6 versus A10. The distinct result/checkpoint files are separately stored and list their own variant, seed, input hashes, and source hashes; this is not a result-path alias or an accidental CSV duplication.

The exact campaign fingerprint in the records is e1cc3a9d576e1e357cbdd220f050084a6698d8134fc485ccd21d3e06fe4dcfe6; the frozen V32 source fingerprint is ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed. The D7 audit did not inspect or load raw test score artifacts.

The accompanying D7_ARTIFACT_AUDIT.json preserves the exact original B6 and B10 validation metric values (MRR, CE, Hits@10, Hits@20, AUC, and AP) for every dataset/seed pair, along with each arm's variant, arm ID, source/input hashes, initialization hashes, result/checkpoint hashes, and equality flags. Thus the conclusion is based on stored per-seed records and arrays, not rounded table means.

## Interpretation and consequences

Possibility C in the task is confirmed: the intended candidate-dependent context was not replaced. The identical metrics are not evidence that a valid constant-context model happened to match D2; the wrapper sent both arms through the same candidate context and deterministic training path. Possibilities A, B, D, and E are not supported as explanations: D7 is not functionally equivalent by intended design, the inputs were not changed, the metrics are not explained by a valid intervention, and the jobs do not point to shared result/checkpoint paths. The arm labels and result records are distinct, but the wrapper behavior made their effective training computation identical.

**Scientific use:** D7 is not a valid control. It must not be cited as evidence that candidate conditioning is unnecessary or that D2 and constant context are equivalent. Its values remain historical records and must not be silently edited or replaced. The D7 rows in manuscript Table 5 and D7 points in Figure 5 are invalid as mechanism evidence until the issue is reviewed. No replacement training or test evaluation was performed here.

This defect is confined to the D7 validation ablation/control. It does not alter the frozen M0–M3 test CSV, its paired test contrasts, or the direct measured M3-versus-M0 performance. It weakens the mechanism claim for candidate-adaptive routing and blocks the current V3 from submission without a targeted revision.
