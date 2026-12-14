# R14 reproduction
Extract ZIP into isolated directory. The R14 folder contains work/, support/core/core.so and actual smoke log. Verify SHA256SUMS.txt from ZIP root. Approved V1 shared kit (SHA b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b) from https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F, extract under R14/kit/kit. Use original helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view and demand fresh SMOKE_PASS. Core SHA 03ec72db437044f39fafd68e76b21c2a069871207403c8e2a0e0e201a2cd6f3b, separately qualified. Python3, numpy, Pillow, FFmpeg/ffprobe. Commands from R14/work. Work in a new copy to preserve evidence.

```
python build_r14.py
python qualify.py
python model_r14.py
python simulate_r14.py primary
python simulate_r14.py sensitivity
python planned_sensitivity_r14.py
python opportunities_r14.py
python audit_economy_r14.py
python make_comparison_r14.py
for V in R14A_control R14B_distance R14C_moderate; do
  python capture_r14.py "$V" tape_comparison14 2400
  python capture_r14.py "$V" tape_showcase13 3600
  python capture_r14.py "$V" tape_lowmargin14 700
  python score_and_record_r14.py "$V"
  python raster_r11.py "$V/tape_comparison14" 500
done
python native_campaign_r14.py
python timing_r14.py
python match_native_r14.py
python hud_feasibility_r14.py
python score_and_record_r14.py R14_HUD_FONT
python capture_r14.py R14_HUD_FONT tape_hud14 240
python raster_r11.py R14_HUD_FONT/tape_hud14 240
```

Replay generated fixed tapes; no RAM writes during cold replays. Directed and score fixtures use intentional RAM injection, separate evidence. Gopher FIRE mapping not qualified; six timing injections skipped; 500-frame cold prefixes contain no FIRE. Fresh independent process per ROM for matched world hash (rejected sequential same-process harness retained). Simulation search scripts use deterministic seeds and fixed budgets. All previous R13 source and data not duplicated; exact frozen R13 archive remains https://drive.google.com/file/d/1yjCiVblFRxHLvjRdiBgILLVT5eKqT6zR/view. Included R13 bank sources and raw trace/tape files necessary for control/model qualification. Non-primary video copies omitted from archive; raw PCM, hashes, PNGs, and capture script allow regeneration. Primary comparison videos included. No human or physical-console test.
