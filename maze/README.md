# SHOP 'N DROP! — Arcade RC1

Developer release candidate, not independently accepted. Issue #1 remains authoritative. Exact 16384-byte NTSC F6 ROM SHA-256 `22ee0a021854ad39237a19f7bf432acf8ff257a2418938f12972f4b7d6bd02ec`.

New: player eight substeps, input buffer, collision midpoint, revised maze, four rival strategies, three difficulty stages, 6-digit signed BCD, distinct title/game-over, lives/cart HUD, stock silhouettes, separate human/cart, TIA envelopes. Rivals remain coarse discrete PF figures. Native rebuild, 29 directed tests, 14 technical worst cases, exact-ROM pixel fixtures, 2697 normal 262-line samples and 302s local TIA longplay observed. Extended stress results to be recorded separately; no independent acceptance or release.

Build in maze/: `python3 maze.py && dasm maze.asm -f3 -omaze.bin -lmaze.lst -smaze.sym && cmp maze.bin SHOPNDROP_MAZE_ARCADE_RC1_NTSC.bin`. Use approved common toolchain. Tests: test_rom.py, stress_rom.py, technical.py and pixel_exact.py (see scripts for args). Checkpoint 02 preserved in git history and binary. Drive: https://drive.google.com/drive/folders/1nlhR-cdOSwgIEdD-gwi05YTGL3iBYfV1
