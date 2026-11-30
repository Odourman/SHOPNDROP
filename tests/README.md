# ROM test and capture commands

Build via `make check`. From `tests/gopher`, build the Go 1.27.4 test executable with `go build -o ../../build/gopher-test .`.

```sh
build/gopher-test -rom build/SHOPNDROP_NTSC.bin -profile directed
build/gopher-test -rom build/SHOPNDROP_NTSC.bin -profile agent -frames 5000 -trace -symbols build/SHOPNDROP.sym
build/gopher-test -rom build/SHOPNDROP_NTSC.bin -profile random -frames 25000
```

If the module proxy cannot retrieve the pinned Gopher revision, clone it and point this test module at your local checkout using `go mod edit -replace github.com/jetsetilly/gopher2600=/path/to/gopher`.

Directed tests start with controller-only checks. Subsequent fixtures write to RIOT RAM and let the assembled ROM execute the interaction. The other modes drive the controller only. The agent observes positions and the cart via RAM reads.

Use the pinned Stella core in the source registry. Apply `tools/stella-audio-drain.patch` to that checkout before compiling. This changes only the host PCM drain, comparing stereo frame counts with the frame budget. It preserves the emulated TIA and avoids dropped audio fragments. Build with `make -C src/os/libretro LTO=`. On the game checkout, install Pillow and FFmpeg and run:

```sh
python3 tools/stella.py --core /path/to/stella2023_libretro.so --frames 18330 \
  --profile capture --images build/frames --video build/SHOPNDROP_NTSC_LONGPLAY.mp4 \
  --replay build/longplay-input.bin > build/longplay.json
```

For stress substitute `random`, `rapid`, `agent`, `aggressive` or `collision` and omit the media arguments. The capture uses real core video and audio callbacks. The controller tape stores one input code per core step (0 neutral, 1 up, 2 down, 3 left, 4 right, 5 fire, 6 reset).
