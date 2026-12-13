# SHOP 'N DROP! — ROM DEVELOPMENT II: Arcade RC1

Disposition: **DEVELOPER_CANDIDATE_PASS_WITH_LIMITATIONS**. This report does not grant independent verification or commercial release. Binding authority: https://github.com/Odourman/SHOPNDROP/issues/1.

## Identity and provenance
- Development branch `production/rom-development-ii-maze`, implementation commit `8092582c0cf1abfb9244b748a7da9c1aba02fc16`.
- Frozen reference `production/rom-development-i`: `b3a15b576d10ad2a81614772f8782f0066157fa3`.
- Checkpoint 02 preserved: `b8bac0e81b0abe77fab187ccef87948a2c4a8906`.
- ROM: `SHOPNDROP_MAZE_ARCADE_RC1_NTSC.bin`, 16 384 bytes, standard F6, NTSC.
- SHA-256 `22ee0a021854ad39237a19f7bf432acf8ff257a2418938f12972f4b7d6bd02ec`.
- Native DASM rebuild byte identical. Official common toolchain archive SHA-256 `b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b`, actual fresh SMOKE_PASS. Stella libretro core recovered from successful CP02 CI artifact 16661730400; pinned ba52c43b9eda950eb0c0eec69cda9b17dee8c39b with the reference audio patch.

## Work implemented
Replaced the banded player renderer with a regular 21-line tile kernel, continuous sprite coordinates, eight interpolation substeps per player tile, every-frame joystick polling, legal turn buffering and separate contact tile. No teleportation on a collision. Maze revised to 47 walkable tiles and three checkout entries. Four rivals use nearest-self, competition near player, high-value-first and seeded variable targeting; caps 1/2/3/4. Eight shared goods, player cap four, automatic partial/full payment, immediate restock of paid or dropped goods. Three lives and 60-frame grace. Three rival-speed stages at 4/12 player purchases; increased cash frequency late. No round timer.

Score extended to signed six-digit BCD (-999999..+999999), saturation, correct zero/sign, and signed best-session comparison. Title/fire, gameplay, Game Over and restart implemented. Human P0 and cart P1 are separate; fatal burst changes only cart. Life and cart indicators, four stylized stock glyph forms, cash and checkout marker, human walk frames, full/empty cart, two-channel TIA event envelopes.

## Infrastructure and rejected experiments
Original run 49077140592 failed on FFmpeg. Reused actual STRESS LAB I installation and encoder/decode preflight in commit `3f9278847fd01aabe0782b19b918c37d102a81e4`. Recovery run 49078220135 passed 6/6 jobs on old CP02, not RC1. RC1 Actions run 49080757030 passed 6/6 jobs. All four remote stress artifacts were retrieved and contain 250000 active frames each; controller tapes byte-identical to local runs. This is a deterministic reproduction of the same profiles, not an additional million distinct frames. Earlier 302-line kernel, 271-line polish and overscan overrun variants retained as negative evidence. Full-cart worst case revealed timer underflow on an intermediate candidate; rejected that binary and changed receipt to one BCD sum over owned goods before signed application. No claim that intermediate results transfer to RC1.

## Exact RC1 tests
- Native build repeated, identical bytes; F6 common gate/reset-vector comparison across all four banks.
- Directed regression: 29/29 passing (RAM fixtures plus fixture-assisted input; not all natural input). Extra six-digit saturation/borrow/carry, record, mid-edge collision, buffered movement.
- Gopher2600 ordinary scripted raster: 2700 frame samples, 2697 normal 262-line frames after exclusion of one startup frame per seed, 90 RAM samples, zero invariant faults or reported errors. 14 separate directed timing scenarios, 262 lines each, no RIOT underflow, minimum conservative remaining VBLANK 122 cycles and overscan 328 cycles. 120-byte RAM allocation, 8-byte stack reservation; static 6-byte maximum stack use on enumerated calls. Guard SP=f8 not reached in directed fixtures. Straight-line strip audit 72/73 CPU cycles through next consecutive WSYNC. No exhaustive per-cycle bus trace or physical hardware claim. Additional cross-emulator Gopher replay rejected because debugger FIRE commands generated event-data errors; 18150 reported 262-line samples from that run are not counted as qualified gameplay evidence. Corrected modified replay (FIRE mapped to RESET) passed 3600/3600 at 262 lines, with 175/180 sampled states active and zero stack-guard or debugger errors. Total qualified normal raster samples: 6297, plus 14 technical fixtures.
- Maze graph: 47 reachable positions, all 2209 ordered pairs connected, maximum shortest path 15 edges; source graph evidence, not emulator route proof.
- Exact-ROM Stella RAM pixel fixtures: 4 same-height rivals had 100,76,76,108 orange pixels in respective cells. Player X coordinates 32..48 in eight increments. Human white mask 26 pixels unchanged (0 changed) through cart burst; 22 cart ROI pixels changed. Actual ordinary FIRE from title and after burst passed. No patched diagnostic ROMs used.
- Natural pixel replay of recorded controller tape: 17064 active observed frames; all 55869 non-overlapping rival ROI samples visible; 12387 near-player samples excluded from that strict assertion. All 12 four-rival same-height frames had all four visible. No RAM writes. Pixel observer reads state before each frame.

## Extended local Stella campaign
Four profiles completed exact target and every-frame ownership/cargo/position/score invariant checks, zero assertion failures. Two input streams are independent of RAM (random and rapid); tactical/aggressive input selection reads RAM but writes no game memory. Excludes title, Game Over and startup from active count. Distinct from Gopher timing tests.

| Profile | Seed | Total frames | Active frames | Input classification |
|---|---:|---:|---:|---|
| random | 47 | 297764 | 250000 | RAM-independent |
| rapid | 915 | 302017 | 250000 | RAM-independent |
| tactical | 47 | 259950 | 250000 | RAM-reading agent |
| aggressive | 123 | 264755 | 250000 | RAM-reading agent |
| total | | 1124486 | 1000000 | no RAM writes |

Observed event counts: 8911 rival unload/checkouts, 26860 rival pickups, 6660 player pickups, 2838 partial and 1 full checkout (score-decrease-based observer), 6035 life decreases, 2289 spills, 1896 game over and 1896 restarts, 175 money events including 128 with positive score, 2504 frames with all four rivals in same logical row. Event observer does not claim exact causal event separation in simultaneous score changes. Max natural progression in the four profiles: 6 payments in a round. Additional RAM-reading safe agent reached 8 payments in 20k frames; stage 3 at 12 not reached in ordinary play, exercised in directed technical fixture. Balance not signed off.

## Authentic longplay
302 seconds (18120 encoded video frames, 60fps), H.264 plus AAC from actual Stella TIA PCM; no external soundtrack, no edited gameplay. First 30 initialization frames omitted before recording; controller input tape and event timeline supplied. Capture run: 18150 emulator frames, 17066 active, 158 player pickups, 69 partial and 4 full checkouts, 128 rival checkout and 415 rival pickup observations, 10 money events (4 positive), 102 life decreases, 29 spills, 34 Game Over and 34 restarts, 12 entries to second difficulty stage. Capture agent reads RAM and emits controls only; no RAM writes. Raw PCM peak 21594, 18969762 nonzero samples; decoded AAC peak 29037, 19307938 nonzero samples; decode completed without errors. Visual sheet generated from actual frames. Local exact-ROM 330-frame audio/video preflight also passed.

## Remaining limitations / no final acceptance
All core requested rules have implementations and targeted tests. However, rival artwork remains low-resolution same-color playfield sprites with discrete tile movement; shelf stripes and product/checkout silhouettes are not final arcade presentation quality. Product shapes are four styles for eight slots, not eight individually designed illustrations. The title is an alternating abbreviated SHOPDROP/FIREPLAY HUD, not a bespoke full title screen. Collision is nearest-center tile-based, not pixel-exact physical contact. Natural testing did not reach third difficulty stage; difficulty balance and detailed longplay review are not complete. Physical hardware and independent verification have not been performed. No exhaustive all-frame CPU bus/beam trace. These are actual outstanding production gates, not a request for more authorization. Preserve CP02 and negative evidence. No merge to main or commercial release.

### Longplay navigation (approximate seconds from recorded start)
00:00.27 pickup; 00:00.53 partial checkout; 00:04.60 first hit; 00:07.37 fatal hit and cart burst; 00:07.88 restart; 00:15.62 second difficulty stage; 02:01.75 positive money +100; 02:10.55 full checkout. Timestamp references are RAM-observed transition frames, with display following in the next frame.
