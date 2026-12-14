# Reproduce R11 in extracted separate working directory

Archive layout `R11/work/` with exact frozen R10 bank asm/bin/sym/design and R11 builder, `R11/support/core/core.so` (pinned project instrumented core), raw evidence. Recover approved shared kit V1 from https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F (ZIP SHA256 b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b) and place kit/ under R11/kit/ (R11/kit/kit/bin/dasm). Official shared helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view and actual SMOKE_PASS. Verify SHA256SUMS at archive root parent; Python3 numpy Pillow FFmpeg/ffprobe. Do not run in frozen folder.

```
cd R11/work
python control_r10.py
V=R11_hud_pack_ram_policy_lut_bank_goalsoft_wall
E=R11_hud_pack_ram_policy_lut_bank
python build_r11.py "$V"
python build_r11.py "$E"
sha256sum "$V/prototype.bin" "$E/prototype.bin"
# f326e458823ff1f2cd49f6b725db01f9dd5537b3e6ee20b2d73fab18c36e28d0
# f9676fe9fa5338284567bfcbbdfa59d59adda53b8e5a8fc6309725fc79dac923
for X in "$V" "$E"; do
 python capture_r10.py "$X" random 3200
 python capture_r10.py "$X" maze 1800
 python capture_r10.py "$X" park 1800
 python capture_r10.py "$X" custom 378
 python raster_r11.py "$X/random" 400
 python raster_r11.py "$X/maze" 300
 python raster_r11.py "$X/park" 300
 python raster_r11.py "$X/custom" 378
done
VARIANT="$V" python directed_goals_r10.py
python direct_contact_r11.py "$V"
python timing_r11.py
python kernel_audit_r11.py
python geometry_audit_r11.py
python comparison_r11.py
python register_r11.py
```

Selected actual park raster400, equivalent300, smaller replay durations above sufficient to rerun samples without original timeout. Run Gopher sequentially if host contention. FIRE mapped RESET for Gopher raster only; action5 timing cases skipped. Direct fixtures synthetic; natural capture independent fixed tapes. `capture_r11.py full_r11` hard variant search playback separate, not selected. Raw redundant clip.rgb not archived; regenerate from exact ROM/tape. R11 source generator modifies copied exact baseline assembler files, not R10 branch. Rebuild variant uses flags in name and repeat identity. No inherited independent PASS.
