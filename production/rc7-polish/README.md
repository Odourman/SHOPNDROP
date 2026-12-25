# SHOP 'N DROP! — RC7 visual and playability polish
Development candidate only. No merge, product promotion or release.

Frozen source parent: `154f0d4b011fe9daa06c5611979df4961363c67d` (RC6).
Frozen RC6: 16,384 bytes, SHA256 `8a0f3a9399936e88bfe4a5e459fee01e5269384537c2bfffc5aea5bed8f90074`.
RC7: `777d86b7bdeda18f1bfe035fa03ac877e5dcbacb81a77554bed391c0a997c11f`, 16,384 bytes, NTSC F6, no extra RAM.

## Build
Use the approved Atari2600 toolchain: https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F.
Archive SHA256 b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b.
Run the included toolchain smoke before development. This delivery uses its DASM.
From this directory:
```bash
KIT=/absolute/path/to/atari-toolchain/kit
for d in rebuild_a rebuild_b; do
  mkdir -p "$d"
  for b in 0 1 2 3; do
    "$KIT/bin/dasm" "src/bank$b.asm" -f3 -o"$d/bank$b.bin" -l"$d/bank$b.lst" -s"$d/bank$b.sym"
  done
  cat "$d"/bank{0,1,2,3}.bin > "$d/SHOPNDROP_RC7.bin"
done
cmp rebuild_a/SHOPNDROP_RC7.bin rebuild_b/SHOPNDROP_RC7.bin
sha256sum rebuild_*/SHOPNDROP_RC7.bin
```
For the development tests, the internal H13M name identifies exactly RC7. The evidence scripts are preserved as executed and their local path on the original test computer must be adapted. The separate Stella libretro observer was cross-checked against the controller-only Gopher2600 replay and its pixel output against ROM tables and RAM. Its hash is recorded; use the original observer binary or rebuild from its approved source. The upstream Gopher source checkout was commit 1b07252776ad92011bfcc3cb7a3fae524f5e1133; compile the read-only Go replay harness with that module, adjust paths and ensure the ROM checksum. No input/state injection in the natural policy tapes; directed fixtures are separately labelled.
The game starts with FIRE, then READY; move with joystick in four directions, FIRE freshly pressed near available stock or checkout. Two goods fit in a cart. Avoid rival carts; three lives. Paid goods lower the dollar total and best record is the most negative. No countdown.
