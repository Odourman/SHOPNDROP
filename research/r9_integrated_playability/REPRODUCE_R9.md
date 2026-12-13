# R9 reproduction in a separate extracted working directory

Archive root `R9/` has `work/` (builders, sources, tests, reports and raw evidence), `prior/R5b_rotating_stock/` (exact reference ASM/ROM/tape/state prefix), `smoke.log`, and `support/core/core.so` (previous project-specific instrumented core; hash 03ec72db437044f39fafd68e76b21c2a069871207403c8e2a0e0e201a2cd6f3b). No approved shared binary toolchain repackaged; recover exact current approved V1 from shared Drive folder https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F and verify ZIP hash b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b. Place its `kit/` inside `R9/kit/` so `R9/kit/kit/bin/dasm` exists. Use shared helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view, actual SMOKE_PASS. Python 3, numpy, Pillow, ffmpeg/ffprobe. `raster.py` historical absolute Gopher path can be replaced with extracted path if not `/mnt/data/R9`; change no production source. Verify `SHA256SUMS.txt` before running. Work only in a new copy. 

```
cd R9/work
python build.py R9k_rebuild_concurrent
python build.py R9k_rebuild_serial
sha256sum R9k_rebuild_*/prototype.bin
# expected concurrent 451b597658e80f7c752d66775d79a17266cfc874be59292490171a68962f0b21
# expected serial     1b7415bc2da03b8f0f2027d0b61b2355e0ad8e72006f609e8fd6824e28a4b46c
python control_r5b.py R5b_control 950
python capture.py R9k_concurrent park 1800
python capture.py R9k_serial park 1800
python capture.py R9k_concurrent park_long 3200
python capture.py R9k_concurrent route 1800
python capture.py R9k_concurrent random 3200
python capture.py R9k_concurrent directed 547
VARIANT=R9k_concurrent python directed_goals.py
python swept_audit.py
python contact_fixtures.py
python geometry_audit.py
python raster.py R9k_concurrent/park 950
python raster.py R9k_concurrent/directed 547
python raster.py R9k_concurrent/route 460
python r9_register.py
```

Run each emulator in a fresh process. R9k prefix and serial selection depend on variant name ending `serial`. Gopher scripts have three warmup frames, and FIRE is mapped to console RESET (not a natural-FIRE proof); separate `fatal_raster_probe.script` uses a 400-frame no-FIRE path and confirms terminal mode. R9k natural FIRE behavior is separately shown in Stella. `contact_fixtures.py` is synthetic direct CPU-routine test, not natural play. `directed_goals.py` sets only initial goals/priority, not positions, stock or score. `full_tape.bin` is a cold replay, found using offline native search and modified on R9i; no live RAM writes or adaptive control in final playback. Do not mix with `search_full.py` exploratory snapshot search. All old failing candidates and builders remain historical evidence, no automatic PASS. Video uses raw RGB and actual PCM, one frame trimmed by -shortest. Prior R5b control prefix archived as 950 rows, original full prior source/archive unchanged. `R9_REPORT.md` records limitations and G0_PARTIAL. Human and hardware tests NOT_RUN.
