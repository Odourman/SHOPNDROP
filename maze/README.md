# SHOP 'N DROP! — ROM DEVELOPMENT II, checkpoint 02

Developer checkpoint, not a released or independently verified production candidate. Authority: https://github.com/Odourman/SHOPNDROP/issues/1

Build inside this directory using the approved common ATARI2600 TOOLCHAIN:

```
python3 maze.py
dasm maze.asm -f3 -omaze.bin -lmaze.lst -smaze.sym
sha256sum maze.bin
python3 test_rom.py
python3 stress_rom.py 600
```

Set `GOPHER2600` to the approved executable if not on PATH. The test scripts generate logs in the working directory. Expected ROM size 16384, SHA256 `bd3c6a2a8ad52303bb4ca49ab2f6c7b0ad61dca75d2ff4faac01abae8ee3c29d`. `stella_maze.py` requires the existing repository's `tools/stella.py`, the pinned Stella libretro core and audio patch, Pillow and FFmpeg. `maze-ci.yml` is the proposed/installed CI campaign definition, not an observed passing run.

## Gameplay decisions
8x8 tile maze (48 walkable cells), joystick moves at discrete intervals. Eight distinct price slots share a single owner table. Player capacity 4, rivals 1/2/3/4. Automatic checkout at tile 59, without requiring Fire. Full or partial checkout valid. Purchases lower signed score, cash pickup raises it by 100. BCD range -9999 to +9999; zero canonicalized. More negative is better; best session record is retained across new games. Three lives, 60-frame grace after a collision, cargo respawns immediately and score is preserved. No round timer. Rival speed increases after eight player purchases. Rival pathfinding uses ROM BFS tables with a blocked-route alternative. Four rival glyphs composed simultaneously in playfield, with separate human P0 and cart P1. Final blast modifies cart, not human. Game Over/record and reset/restart logic are implemented; ordinary Fire input and full animation/audio still need end-to-end testing.

## Known limitations
Rivals are coarse same-color PF glyphs and HUD remains basic; not graphical release quality. Color ghost lines, tile-step movement, no full title polish. No 1M active-frame result, no authentic 5-minute audio/video result, no full timer/stack trace or independent validation. No physical hardware test. CI campaign is a continuation artifact only, until its exact results are obtained. Reference production branch must not be changed.
