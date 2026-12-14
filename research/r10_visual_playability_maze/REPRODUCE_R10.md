# Reproduce R10 in a separate extracted working directory
Recover approved shared kit from https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F and verify ZIP hash b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b; place kit/ inside R10/kit/ so kit/kit/bin/dasm exists. Use approved X11 helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view and actual SMOKE_PASS. Included prior/R5b_rotating_stock/prototype.asm and support/core/core.so (separate instrumented core), not shared toolchain. Verify SHA256SUMS.txt. Python3, numpy, Pillow, ffmpeg/ffprobe.
```
cd R10/work
V=R10_mesh_color_artC_loadhud_shelfHUD_fixearly_bigitems
python build_r10.py "$V"
sha256sum "$V/prototype.bin"
# 6ee549a1e09003dd86a4a3a5f7a3549725b2062984fce18806db5f84666ee1e4
python capture_r10.py "$V" random 3200
python capture_r10.py "$V" maze 1800
python capture_r10.py "$V" park 1800
python capture_r10.py "$V" custom 378
python raster.py "$V/custom" 378
python raster.py "$V/maze" 600
python raster.py "$V/random" 400
python raster.py "$V/park" 400
```
Fresh process per emulator. FIRE in Gopher mapped to RESET. Historical script used /mnt/data/R9/kit/kit/bin/gopher2600; bundled raster.py uses relative approved kit path. Final custom_tape.bin is actual cold replay, found offline with snapshots and state-guided search, not human or RAM-steered final replay. Negative and unrun variants explicitly labeled; earlier scripts may refer to historical absolute paths. All raw state rows, tape, PNGs, PCM, listings, replay logs, actual MP4 and design included. Do not copy into production branches. No inherited PASS.
