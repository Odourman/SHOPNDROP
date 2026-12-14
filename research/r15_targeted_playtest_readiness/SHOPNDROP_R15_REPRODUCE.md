# R15 reproduction
Extract archive in isolated folder; verify SHA256SUMS.txt. The R15 directory has work/, prior/ minimal frozen inputs and support/core. Work symlinks are reconstructed as below. Approved shared V1 ZIP from https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F SHA b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b. Extract kit under R15/kit/kit; use shared X11 helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view and demand actual SMOKE_PASS. Core SHA 03ec72db437044f39fafd68e76b21c2a069871207403c8e2a0e0e201a2cd6f3b. Python3, numpy, Pillow, FFmpeg/ffprobe. Use fresh scratch copy; do not overwrite original evidence.

From R15/work:
```
ln -s ../prior/R14/work/R13E6_record R13E6_record
ln -s ../prior/R14/work/R14A_control R14A_control
python qualify.py
python build_r15.py R15E_fast tall font art cue fast
python build_r15.py R15E_repeat tall font art cue fast
cmp R15E_fast/prototype.bin R15E_repeat/prototype.bin
python capture_r15.py R15E_fast tape_comparison14 2400
python capture_r15.py R15E_fast tape_showcase13 3600
python capture_r15.py R15E_fast tape_lowmargin14 700
python capture_r15.py R15E_fast seed_13731 1600
python capture_r15.py R15E_fast seed_921347 1600
python score_and_record_r15.py R15E_fast
python cue_fixtures_r15.py R15E_fast
python timing_r15.py R15E_fast
python direct_contact_r15.py R15E_fast
python raster_r11.py R15E_fast/tape_comparison14 500
python raster_r11.py R15E_fast/tape_lowmargin14 500
python audio_r15.py R14A_control
python audio_r15.py R15E_fast
python visual_audit_r15.py R14A_control
python visual_audit_r15.py R15E_fast
python priority_experiment_r15.py
python priority_audit_r15.py R15E_fast
python priority_audit_r15.py R15F_priority_experiment
python match_audit_r15.py
python make_graphics_r15.py
```
Scripts use actual fixed native controller inputs; synthetic fixtures explicitly inject state. Gopher FIRE mapping not qualified, separate actual Stella FIRE replays. Negative D showcase incomplete raw RGB and PCM omitted; partial state/log retained, not counted. Prior full R13/R14 archives are frozen separately, only necessary exact inputs copied here. No hardware/human/independent qualification.
