# Atari 2600 research for SHOP 'N DROP!

## Previous projects

| Project | Source reviewed | Application |
|---|---|---|
| THE CABIN | [Focused Stella branch](https://github.com/Odourman/The-Cabin-Atari2600/tree/ci/mainvi-natural-vine-cut-focused-20261108), [Drive history](https://docs.google.com/document/d/1oOJrM9TgTFcn8dTAjZXwkKB7IlV-tVRnQy9k2fYlrhE/edit) | Separate display regions and process real input. Reuse the idea of a distinct visible-kernel owner and published exact-build evidence. |
| LET ME OUT! | [30 original tricks](https://github.com/Odourman/let-me-out/blob/main/docs/RESEARCH_30_ORIGINAL_ATARI_TRICKS_2026-11-16.md), [R1B ghost experiment](https://github.com/Odourman/let-me-out/tree/research/main-ii-r1b-ghost-fix-20261116), [G5L assessment](https://docs.google.com/document/d/1zbusyasMrLlO4zIp3iq8iplr8cvjvlAvbcgkDATOi38/edit) | Independently owned objects get scheduled raster bands. Clear inactive objects at the band seam. Match real emulator colors and pixel positions. |
| THE SKRAUN | [Riot experiment branch](https://github.com/Odourman/the-skraun/tree/experiment/fullgame1-final-riot-timer-20261127), [30-trick reconsideration](https://github.com/Odourman/the-skraun/blob/main/docs/MAIN_III_SECOND_PASS_ALL_30_ATARI_TRICKS_AND_COMBINATIONS_2026-11-17.md), [PF deadline analysis](https://github.com/Odourman/the-skraun/blob/main/docs/MAIN_III_N4_PF_G1_SOURCE_TIMING_REPORT_2026-11-17.md) | Explicitly bound PF write cycles and reserve RIOT stack bytes. Keep shopper scheduling local to defined vertical zones and test HMOVE with P0 anchored. |
| MELLANRUM | [Source and project status](https://github.com/Odourman/mellanrum/blob/main/docs/CURRENT_PROJECT_STATE.md), [Drive handoff](https://docs.google.com/document/d/1kWJSrDJCvhngC0VbXvl5AEisCu8H0DT6ULIsmE7kQ24/edit) | Use four observable autonomous movement patterns and clear body positions. Avoid timing surprises from large jumps. |
| FISH SLUICE! | [RC5 extended stress branch](https://github.com/Odourman/SLUICE-PANIC/tree/pachinko/rc5-e1-extended-stress), [HEALTH I](https://drive.google.com/file/d/1BD2vL_q5sPwfeb9H_4y4JTK94S5I75XO/view) | Use shared F6 gates, short stack depth, phase-local RAM aliasing and repeated-build byte comparison. |
| WRONG TRACK! | [P5a evidence](https://github.com/Odourman/WRONG-TRACK/tree/production/p5a-evidence-20261130), [Bank correction](https://github.com/Odourman/WRONG-TRACK/tree/production/romdev-iv-critical-bank-graphics-20261130), [Feasibility](https://drive.google.com/file/d/1h0XQEgkF5SoSIBteoHc0NV9DwGvrJHVq/view) | The zoned P1 experiment supports vertical reuse. Fixed copies would couple independent shoppers. Probe actual executed bank and capture emulator pixels and audio over a full game. |

Techniques are transferred at the architecture level. The source, algorithm choices, TIA masks, layout and mechanics were implemented for this project.

## Original 30 techniques evaluated

| # | Technique | Shop-specific judgment |
|---:|---|---|
| 01 | Sprite multiplexing | Implemented. Four independent horizontal shoppers share P1 at distinct heights. |
| 02 | Mid-scanline GRP rewriting | Same-Y independent figures are unnecessary with distinct aisle bands. Avoid between-copy deadline complexity. |
| 03 | Venetian blinds | Aisle partitions give all four shoppers contiguous sprite rows. Interleaving would weaken their silhouettes. |
| 04 | Frame flicker | Avoid flicker for hazards. A player-color hit effect can signal collisions with a fully visible cart. |
| 05 | Dynamic PF sprites | PF is dynamic for HUD, shelves and load meter. Merchandise has a separate missile so shelf occupancy does not change with stock. |
| 06 | Sprite resizing | Keep player/shoppers at single pixel width. Use missile width changes to shape merchandise. |
| 07 | Asymmetric PF | Implemented in HUD for independent digits. Use reflection for shop geometry. |
| 08 | Two-line kernel | Implemented in shop and HUD; use the arena's second line to prepare the next P0/P1 pair. |
| 09 | VDEL | No delayed graphics latch is needed with prepared accumulators and paired rows. |
| 10 | HMOVE | Implemented. Shopper and item move during setup, P0 remains anchored. |
| 11 | Late HMOVE | Early WSYNC-synchronized HMOVE makes the alternative unnecessary. |
| 12 | Raster colors | HUD colors, aisle shades, item/customer hues and the clock warning use raster-specific palettes. |
| 13 | Six-digit sprite score | Implement the six digits with PF glyphs so the minus and dollar share the same line and same metrics. |
| 14 | Multiple kernels | Implement separate text, aisle and footer kernels with fixed budgets. |
| 15 | NUSIZ | Missile width works without multiple coupled P1 bodies. |
| 16 | REFP | Mirror cart and shopper masks to show directions. |
| 17 | Missiles/ball | M1 merchandise, BL checkout and M0 spill effect. Respect their shared color registers. |
| 18 | PF score mode | HUD colors are set directly. Score-mode half colors would conflict with the arena palette. |
| 19 | PF priorities | Standard priority and software occupancy permit readable player silhouettes at edges. |
| 20 | Collision latches | Software resolves the cart, current aisle traffic, shelf and checkout with independent logic. |
| 21 | RIOT scheduling | Implemented with steady timer slots and WSYNC. Validate no missed visible deadline. |
| 22 | RIOT stack/RAM sharing | Phase-local aliasing saves ten bytes. Preserve eight bytes for stack. |
| 23 | Illegal opcodes | Standard documented 6502 instructions suffice. |
| 24 | Precomputed tables | Implemented in font, shelf, price, player poses, lanes and timing-sensitive indexed masks. |
| 25 | Stack/TIA forcing | Avoid aliasing the stack to the TIA. The usable write budget already fits. |
| 26 | Timing-based scrolling | A fixed screen keeps the checkout and all customers simultaneously visible. |
| 27 | SCABS | Use the requested standard F6 read hotspots. |
| 28 | Superchip/extra RAM | The allotted 128 bytes are sufficient. |
| 29 | DPC | The standard F6 target has no such device. |
| 30 | DPC+/CDF/ARM | The bounded aisle architecture fits a standard cartridge. |

## Game reference notes

- **Seaquest** demonstrates how collected passengers create a return decision. **M*A*S*H** reinforces extraction as a transport loop. SHOP 'N DROP! banks a cart voluntarily at different capacities. [Seaquest manual](https://atariage.com/manual_html_page.php?SoftwareLabelID=424), [M*A*S*H manual](https://atariage.com/manual_html_page.php?SoftwareID=1124&SystemID=2600&itemTypeID=HTMLMANUAL)
- **Pressure Cooker** distinguishes accepted pickup, completed delivery and errors through rhythm and feedback. **Fast Food** demonstrates readable high-speed collect/avoid decisions. [Pressure Cooker manual](https://www.atariage.com/manual_html_page.php?SoftwareLabelID=375), [Fast Food manual](https://atariage.com/manual_html_page.php?SoftwareLabelID=173)
- **Keystone Kapers** makes its horizontal tiers and connections readable. **Bank Heist** uses escape routes and active pursuers to place a cost on collecting money. **Tax Avoiders** provides a thematic comparison around accumulation and money scoring. [Keystone Kapers](https://www.atarimania.com/games/atari-2600-games-keystone-kapers-7361), [Bank Heist manual](https://atariage.com/manual_html_page.php?SoftwareID=845&SystemID=2600&itemTypeID=HTMLMANUAL), [Tax Avoiders](https://atariage.com/software_page.php?SoftwareID=1401)
- **Private Eye** uses different destinations and recovered items. **Cosmic Commuter** requires pickups to complete a route. **Game Panic III: Parcel Success** uses deliveries as its arcade loop. Here every checkout returns the player to one fixed location. [Private Eye manual](https://atariage.com/manual_html_page.php?SoftwareLabelID=376), [Cosmic Commuter manual](https://www.atariage.com/2600/manuals_old/cosmic_commuter.html), [Game Panic III](https://swlovinist.itch.io/game-panic-iii-parcel-success)
- **Crystal Castles**, **Pac-Man** and **Ms. Pac-Man** help frame navigational clarity, intersections and dynamic risks. Rows in this game are open lanes with more than one crossing route. [Crystal Castles manual](https://atarionline.org/wp-content/uploads/2021/11/crystal-castles-1984-atari-2600-game-instructions-manual.pdf), [Ms. Pac-Man manual](https://www.atariage.com/2600/manuals_old/ms_pacman.html)
- **Berzerk** is a useful technical comparison for clear object silhouettes and Atari raster resource sharing. [Annotated Atari 2600 disassembly index](https://github.com/GregWagner/6502-Disassembly)
- **Grocery Game** was searched as an Atari 2600 title. The available results did not establish a matching original project or its mechanics. No design claim depends on it.
