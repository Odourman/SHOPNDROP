# R16 reproduction

Extract complete evidence ZIP in fresh scratch. Verify SHA256SUMS.txt. The R16/work directory contains exact minimal R15E/R13E6 frozen inputs, actual traces and builds, source/scripts and negative variants. Shared kit separate: https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F approved archive SHA b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b; extract to R16/kit/kit. Use original helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view; demand actual fresh SMOKE_PASS. Core at support/core/core.so exact SHA 03ec72db437044f39fafd68e76b21c2a069871207403c8e2a0e0e201a2cd6f3b. Python3, numpy, Pillow, scipy MILP, FFmpeg/ffprobe. Do not overwrite evidence; use scratch. Paths in historical logs refer to original working directory.

From R16/work:
```
python build_r16.py R16F_rebuild D gait palette retail prefetch status
cmp R16F_rebuild/prototype.bin R16F_prefetch/prototype.bin
python geometry_r16.py R16F_rebuild
python capture_r16.py R16F_rebuild tape_comparison14 2400
python capture_r16.py R16F_rebuild tape_showcase13 3600
python capture_r16.py R16F_rebuild tape_lowmargin14 700
python capture_r16.py R16F_rebuild seed_13731 1600
python capture_r16.py R16F_rebuild seed_921347 1600
python direct_contact_r15.py R16F_rebuild
python score_and_record_r16.py R16F_rebuild
python timing_r16.py R16F_rebuild
python raster_r16.py R16F_rebuild/tape_comparison14 500
python raster_r16.py R16F_rebuild/tape_lowmargin14 500
python audio_r15.py R16F_rebuild
```
Scripts `cue_fixtures_r16.py`, `extra_fixtures_r16.py`, `match_r16.py`, `make_graphics_r16.py` explicitly refer to named selected F; use a scratch copy. `title_isolate_r16.py` separate non-startup native title. `mask_design.py`, `overlap_design.py`, `refine_design.py`, `retail_plan_22_rejected.py`, `retail_plan.py` preserve mathematical research. Fixed `DESIGNS_R16.json` and both allocation JSON files allow deterministic assembly without rerunning solver. MILP result is bounded to actual model, not global optimality over all sprite architectures. `RETAIL_PLAN_22_REJECTED.json` name reflects first failing implementation; F corrects prefetch and uses that schedule. G uses strict21 plan. Original R15 full evidence separately frozen in Drive folder 17uy91gQXoYk5EMxQjjQjsotlfGPMhcuI. Historical trace inputs copied exactly. Direct fixture results are synthetic, distinct from cold controller replay. Gopher FIRE mapping not qualified; actual Stella FIRE. No human/physical/independent qualification. Register updater uses prior CSVs at /mnt/data, copy exact included prior files if needed.
