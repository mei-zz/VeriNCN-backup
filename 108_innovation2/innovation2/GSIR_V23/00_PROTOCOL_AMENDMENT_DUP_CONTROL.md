# Approved V23 DUP amendment

STATUS: APPROVED_TO_CONTINUE

Approved source: user attachment `04e5ba1f-4a0d-47e2-a468-4fd44a7a609c` (V23 PROTOCOL AMENDMENT — DUP CONTROL CORRECTION).

TRAINING_STARTED_BEFORE_AMENDMENT: NO
PRECONDITION_AUDIT_REUSED: YES
COLLISION_AUDIT_REUSED: YES
HISTORICAL_V22_MODIFIED: NO

V22's historical DUP is prospectively called SHARED-DUP: identical shared phi and second decoder slots, 30,529 parameters. Reproduce the exact V22 implementation, initialization, final metrics, score vectors, state weights and every-step training trajectory. Precheck phase metadata differs from V22 Phase A, so compare state tensors rather than falsely requiring differently labelled checkpoint archives to have equal file bytes. Independent duplicate runs must still have identical checkpoint-file hashes. All Phase A SHARED-DUP runs use historical actual arm DUP and phase A so their file hashes can also be compared exactly.

INDEP-DUP uses two independent 48->32->16 canonical symmetric MLPs on the SAME full/full hyperedge latents. It is the principal relation-capacity control (32,625 parameters). WIDE is an additional symmetric 48->36->14 MLP (32,555 total). GSIR uses one ordered 64->29->8 MLP, both global orientations, producing even/odd width8 each; total32,654. EVEN uses ordered64->26->16, even-only width16; total32,651. All are two linear layers with ReLU, no additional depth. Widths are fixed by parameter arithmetic before any training, not selected by validation. GSIR matching error vs INDEP is29/32625=0.0889%; EVEN26/32625=0.0797%; WIDE70/32625=0.2146%. Exact match at the prescribed output width is not possible with integral hidden widths: GSIR extra MLP parameters=73*h+8 versus2096; EVEN=81*h+16 versus2096. No padding parameters or stronger extra layers.

Report GSIR vs SHARED-DUP; primary capacity gates are GSIR vs INDEP-DUP and WIDE. Shared-representation branch diversity is not claimed. Diversity diagnostics apply only to INDEP-DUP. The optional old TIED-DUP arm is removed.
