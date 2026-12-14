# R17 reproduction
Extract complete evidence in fresh scratch, verify SHA256SUMS.txt. Relative root R16/work retained for compatibility; approved kit separately extract under R16/kit/kit. Use approved shared toolchain https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F SHA b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b, original X11 helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view, actual fresh SMOKE_PASS. Core support/core/core.so SHA 03ec72db437044f39fafd68e76b21c2a069871207403c8e2a0e0e201a2cd6f3b. Python3, numpy, Pillow, FFmpeg/ffprobe. Do not overwrite frozen evidence. From R16/work:
```
python match_light_r17.py R16F_prefetch tape_lowmargin14 400 R16F_prefetch
python build_r17.py R17I2_repeat mirror cache digits pointers glyphalign prefix bothcargo terminalskip smallcache fullhud highspeed payfast
cmp R17I2_repeat/prototype.bin R17I2_headroom/prototype.bin
bash run17final.sh
python match_r17.py
python directed_I2_r17.py
python score_and_record_r16.py R17I2_headroom
python extended_glyphs_r17.py R17I2_headroom
python direct_contact_r15.py R17I2_headroom
python cue_fixtures_r17.py R17I2_headroom
python extra_fixtures_r17.py R17I2_headroom
python beam_I2_r17.py
bash run17trace.sh
bash raster17.sh
python audio_r15.py R17I2_headroom
```
Historical old/new plans and exact R16F preceding state CSVs retained; no need to regenerate controller tapes. `adversarial_r17.py` documents offline state-aware generation; playback has no injected state. Directed and synthetic fixtures intentionally inject prior RAM; do not treat as natural play. `directed_H_r17.py --synthetic` and `final_directed_r17.py` preserve failing control cases; no replay success expected for all. Original R16 archive separately frozen, compact R17 source not full test archive. Actual logs contain original absolute paths; regenerate with scripts. Gopher prefixes do not use FIRE; actual FIRE through Stella. No human/physical/independent verification. Title H2 exact archived, not integrated.
