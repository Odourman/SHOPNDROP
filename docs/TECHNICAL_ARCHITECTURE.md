# NTSC engine

## Memory and cartridge

Standard Atari F6 hotspots $1FF6–$1FF9 select four 4 KiB banks. All four contain identical reset and bank-return gates at mirrored CPU addresses $FFB0 and $FFC0–$FFDB. Reset selects bank 0 before loading code. The render bank owns the frame and receives all three cross-bank returns.

| Bank | Role |
|---:|---|
| 0 | Reset, joystick and console switches, movement, collision, stock, BCD checkout, score and record |
| 1 | Glyph construction and both HUD buffers |
| 2 | Frame scheduler, horizontal positioning, two HUD bands, four shop bands, footer |
| 3 | Event-triggered two-channel TIA sound |

HUD writes 60 PF masks at $B6–$F1. Its ten character offsets alias $A8–$B1, outside the lifespan of the overscan input and visible-kernel work variables that share those bytes. The event byte survives this aliasing. RIOT RAM below the stack reserve holds 118 allocated bytes. The stack reserve at $F8–$FF is eight bytes. No live state extends into that reserve.

## Rendering

Bank 2 draws a dedicated asymmetric 40-cell HUD with six PF register writes per physical glyph line. A 3×5 alphabet and 2× height keep allocations small. The masks are composed into separate left/right register orderings in VBLANK. The arena uses a reflected PF, two physical scanlines per logical row, and four per-aisle setup lines. P0 depicts the player and cart, and the same P1 hardware channel depicts all four independent customer states across distinct raster bands. M1 changes shape for each stocked item. BL draws the checkout, and M0 draws the collision particle. Fine positioning uses ordinary HMOVE with zeroed motion on objects that stay anchored.

The RESTOCK delay, the level and the effect lifetime only update in the logic bank. The render path reads that latched state. Customer collisions are software AABB-style checks across an aisle’s traffic strip. The player moves at most one logical unit per active frame along each axis. A single frame’s combined relative X motion is at most two clocks, smaller than the collision region.

## Timing

The Gopher2600 test verifies raster counts, bank transitions, stack and decimal-mode boundaries. Native DASM listings expose the per-line register schedule. The arena writes P0 and P1 immediately after WSYNC. It updates M1 enable at cycle 16, NUSIZ1 at cycle 23, PF1 at cycle 30 and PF2 at cycle 37. The first active shelf bits start at X=36. The item and shelf timing tables are page-aligned. RIOT TIM64T schedules VBLANK and overscan against WSYNC. The timers are loaded at 43 and 34 respectively. An early frame occasionally showed 263 lines after expanding the HUD. Generating fixed zero-page destinations for both sets of HUD masks removed about 460 cycles of address stepping and restored the measured 262 lines.

The first development build exposed a wrong hotspot base in actual emulation. Correct F6 uses $FFF6–$FFF9 at the CPU mirror. The build check rejects altered gates and Gopher measures the actual executing bank identities.
