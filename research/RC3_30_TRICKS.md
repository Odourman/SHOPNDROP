# Arcade RC3 graphics research decision register

Source authority: issue #1, MAIN RC2 G→RC3 work order, RC2 G source and report. Research references (read from GitHub):
- https://github.com/Odourman/let-me-out/blob/main/docs/RESEARCH_30_ORIGINAL_ATARI_TRICKS_2026-11-16.md
- https://github.com/Odourman/the-skraun/blob/main/docs/MAIN_III_SECOND_PASS_ALL_30_ATARI_TRICKS_AND_COMBINATIONS_2026-11-17.md

This is a new application review, not a claim that all 30 tricks were separately implemented. Previous project failures are relevant constraints, not proofs of universal impossibility. Actual experiments A–F12 and the preserved negative evidence are the decision authority.

| # | Technique | RC3 decision / evidence |
|---|---|---|
| 01 | Sprite multiplexing | A and B reuse P1 per row; insufficient same-Y coverage. F moves all four base figures to PF. |
| 02 | Mid-scanline GRP rewriting | Reviewed with NUSIZ and 48-pixel kernels; not a new successful arbitrary-X implementation. Fixed copy spacing remains a limit. |
| 03 | Venetian Blinds | Reviewed prior negative full-mask tests. F uses spatially interleaved colors/prep, not a claim of full independent Venetian sprite multiplexing. |
| 04 | Sprite flicker | Rejected as sole threat display. No full-frame enemy slot flicker in F12. |
| 05 | Dynamic PF sprites | C, D, D2, F–F12 tested. F12 four independent horizontal PF positions, coarse 4-clock pixels. |
| 06 | Mid-frame resizing | Existing double-width player P0 retained. Not used to invent extra sprites. |
| 07 | Asymmetric PF | D/F full-width PF1/PF2 and right PF0 composition; central gap tested. |
| 08 | Two-line kernel | Prep and render split across visible lines; 22 physical lines per arena band. No claim of full 2-line independent-Y actor scheduler. |
| 09 | VDEL | Prior project VDEL failures reviewed. Deferred; latch not extra player resource. |
| 10 | HMOVE | Kept P0 interpolation; P1 money positioned in VBLANK before shared HMOVE. |
| 11 | Late HMOVE | Deferred; no unnecessary TIA-revision-sensitive race. |
| 12 | Raster color changes | F2–F5 compared blue shelves vs warm actor fragments; F12 selected contrast and green P1 money. |
| 13 | 48-pixel score | Reviewed; not adopted hardware 48px HUD. Instead compact direct paired PF digit LUTs, 13 lines for five glyph rows. |
| 14 | Multiple display kernels | Existing banked presentation/score/arena retained; VBLANK arena prep moved into bank3. |
| 15 | NUSIZ duplication | B actual stationary copies; 17/70 static 4-column combinations not coverable even with two optimistic fixed groups. No arbitrary moving coverage. |
| 16 | REFP | Deferred for rivals because PF not player sprites; existing player art unchanged. |
| 17 | Missiles/ball reuse | Reviewed; too narrow for entire independent human/cart figure. P1 freed for money instead. |
| 18 | PF score mode | Reviewed; half colors would share player registers and not separate every wall/actor. Not applied. |
| 19 | PF priority | Mandatory marker stripe retains active PF priority; ordinary silhouettes can be occluded at actual overlap. |
| 20 | Collision latches | Logical collision geometry and identity remain exactly RC2 G; no new latch-based game rule. |
| 21 | RIOT timing | Multiple failures caught in F5/F8/F11; F12 keeps title timer phase and rewrites arena overscan timer. Test actual multi-frame raster, not just timer values. |
| 22 | RAM/stack mirroring | No extra RAM or stack hacks. Explicit dead HUD and logic scratch overlays; 8-byte stack reservation. |
| 23 | Illegal opcodes | Not used; no unsupported 6507 instruction dependency. |
| 24 | Precomputed tables | F12 base-9 pair codes and 81-entry pattern tables packed within pages; 4 row-code arrays; no framebuffer. |
| 25 | Stack TIA hacks | Rejected for this candidate: stack already constrained, hardware risk. |
| 26 | Timing scrolling | Not needed for fixed map. |
| 27 | SCABS | Prohibited special hardware; ordinary standard F6 used instead. |
| 28 | Superchip/extra RAM | Prohibited. 120-byte application RAM plus 8 stack. |
| 29 | DPC | Prohibited. |
| 30 | DPC+/CDF/ARM | Prohibited. |

## Combination selection
- Adapted K1/K4: PF stripes + asymmetric rewrite + precompute + banking + RAM lifetime overlays. Actual D and F family ROMs. F12 retains independent orange contact stripe, blue wall/art stripes, independent green hardware banknote. PF color sharing forces visual compromises.
- Adapted K2: B adaptive stationary NUSIZ groups in same Y band. Actual three copies in crowded fixture; fourth coarse. No forced gameplay geometry or false copies allowed. Reject as complete solution.
- K3: hardware objects for minor items, not as a substitute for human silhouettes. F12 P1 banknote demonstrates resource redistribution.
- K5: avoid full-frame omission. F12 uses full base silhouette every frame for all rivals, but does not prove complete visible detail at player overlap.
- K6: standard F6 banks; no extra RAM. The first 4016 bytes of logic bank (up to shared gates) are byte-identical to G. Bank 3 carries preparation. F12 uses 32 bytes across phase-local overlays after HUD indices prepared; table packing avoids page-crossing on the visible lookup paths. No full bus trace or exhaustive lifetime proof beyond measured regression and static review.

## Remaining technical boundary
Four independent arbitrary-Y silhouettes with 1-clock horizontal detail have not been achieved. F12 has 4-clock PF X quantization, nearest-contact-row Y selection and fixed 11-line basic rival bitmap. The old 8-step logic remains. 5 PF writes + P0 load per art line occupy most of the 76-cycle budget; a 176×5-byte precomputed framebuffer alone would need 880 bytes, larger than 128 RIOT bytes. This rules out a straightforward full-frame buffer, not every possible sparse/event kernel. B proves limitations of fixed-copy coverage, not impossibility of all sprite scheduling. Independent vertical interpolation, walking leg phases and color per rival still require research; do not certify technical impossibility or final visual quality.
