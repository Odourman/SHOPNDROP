# Current project state — SHOP 'N DROP!

Authority: issue #1 (ROM DEVELOPMENT II). This document applies to the separate production/rom-development-ii-maze development branch. Original production reference: b3a15b576d10ad2a81614772f8782f0066157fa3, preserved without changes.

## Checkpoint 02
DEVELOPER CHECKPOINT — not a finished production candidate or independent verification. Exact 16384-byte standard F6 NTSC ROM: maze/SHOPNDROP_MAZE_CHECKPOINT_02_NTSC.bin, SHA-256 bd3c6a2a8ad52303bb4ca49ab2f6c7b0ad61dca75d2ff4faac01abae8ee3c29d. Native DASM rebuild byte-identical. Bank 0 logic, bank 2 render, 1/3 common gates. 22/22 directed tests (21 RAM fixtures, one ordinary input), 1797/1797 normal frame samples at 262 scanlines from three controller-only profiles, 60 sampled RAM invariant checks without faults, 432 source routing cases. Diagnostic frozen Stella ROMs show all four rival silhouettes same height and cart-only effect; diagnostics are not gameplay ROM. Source and evidence under maze/. Checkpoint 01 historical commit 9212cb0f0fd848fb299ce6368433d984be7e24e1. Drive checkpoint 02: https://drive.google.com/drive/folders/1GZdRi7zohuSdyL-V9gnSjhuQLtsFW09Z.

Remaining: graphical polish, ghost lines, HUD, title, extended controller-only/agent gameplay and balance, audio/video, 1M active frames, measured timing/stack coverage, ordinary restart input, independent verification. CI definition has preflight plus stress/capture, execution result not yet asserted. No merge or release. Read maze/README.md before work.
