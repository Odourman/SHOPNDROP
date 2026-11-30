# SHOP 'N DROP!

An original NTSC Atari 2600 arcade game. Push your cart, shop across four aisles, dodge the other shoppers, and turn your unpaid haul into a new spending record.

## Controls

Use the left joystick to move. Approach merchandise to pick it up. Press **Fire** beside the checkout at upper left to pay for any nonempty cart. Press **Fire** on the title or Game Over screen to start. Console **Reset** starts a fresh game and retains the current session record.

## Build and test

Install native DASM, Python 3 and Make, then run `make check`. The output is `build/SHOPNDROP_NTSC.bin` (16,384 bytes, standard F6). Open it in Stella, Gopher2600 or an NTSC Atari 2600-compatible system. The build emits a DASM listing, symbols and a bank report.

```sh
make check
cd tests/gopher
go build -o ../../build/gopher-test .
cd ../..
build/gopher-test -rom build/SHOPNDROP_NTSC.bin -profile directed
build/gopher-test -rom build/SHOPNDROP_NTSC.bin -frames 5000 -profile agent -trace -symbols build/SHOPNDROP.sym
```

Stella capture uses the upstream libretro core with Pillow and FFmpeg. See [test commands](tests/README.md), the [manual](docs/SHOPNDROP_MANUAL.md) and [technical architecture](docs/TECHNICAL_ARCHITECTURE.md).
