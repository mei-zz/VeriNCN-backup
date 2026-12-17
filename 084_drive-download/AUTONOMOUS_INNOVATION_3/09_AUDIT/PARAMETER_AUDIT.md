# Parameter Audit — V34A (final)

V34A's `03_CONTROLS/ACTIVE_CAPACITY_AUDIT.json` and control source were reconciled. C1 declares 75 added parameters but 51 effective active parameters (24 disconnected input-layer weights); C2/C3/C4/C5 have 75 active parameters; C7 has 203 active parameters. C6 is the same exact 75-parameter R-HSPE slot fed by independent graph reconstruction and has the same 51 active parameters. Nominal parameter parity does not imply equivalent source information or equal optimization trajectory. No capacity field was used to edit the training protocol after results.
