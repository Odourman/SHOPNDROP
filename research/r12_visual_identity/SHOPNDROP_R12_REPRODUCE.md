# R12G reproduction

Extract the evidence archive to a separate writable directory. `work/R12G_record/bank0.asm` … `bank3.asm` are complete standalone DASM bank sources. Use approved shared toolchain (Drive folder ID `1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F`; V1 zip SHA256 b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b). Install/unpack exact approved kit at `kit/kit`, run actual shared X11 bootstrap smoke. Do not edit frozen source. To repeat build:

```sh
cd work/R12G_record
for i in 0 1 2 3; do ../../kit/kit/bin/dasm bank$i.asm -f3 -obank$i.bin -lbank$i.lst -sbank$i.sym; done
cat bank0.bin bank1.bin bank2.bin bank3.bin > prototype.bin
sha256sum prototype.bin
# 3bbf29fc0a3542d8f86e3e2b2ea1bf0ed46cbbd64be4a045af8f1f27e4b0bab5
```

Generator sequence (use separate extraction; do not overwrite original evidence):

```sh
cd work
python build_r12_art.py R12A_hud_pack_ram_policy_lut_bank_goalsoft_wall A
python build_r12_art.py R12B_hud_pack_ram_policy_lut_bank_goalsoft_wall B
python build_r12_presentation.py R12A_hud_pack_ram_policy_lut_bank_goalsoft_wall R12C_integrated score audio result
python build_r12_motion.py R12C_integrated R12D_motion
python build_r12_terminal.py R12D_motion R12E_terminal
python build_r12_finish_unsafe.py R12E_terminal R12F_presentation
python build_r12_finish.py R12E_terminal R12F2_safe
python build_r12_record.py R12F2_safe R12G_record
```

Use pinned instrumented `support/core/core.so` (included separately qualified binary, SHA256 03ec72db437044f39fafd68e76b21c2a069871207403c8e2a0e0e201a2cd6f3b) and Python numpy/Pillow, ffmpeg/ffprobe. Requalify core against R11 custom replay. Run `python capture_r12.py R12G_record showcase 3600`, `... custom 378`, `... maze 1800`, `... random 3200`, `... park 650`. The fixed `showcase_tape.bin` is the recorded controller tape; `make_showcase.py` documents state-aware selection (after cold custom tape, bounded result holds). No POKE in playback. Run `python audit_r12.py`, `python score_fixtures.py`, `python audio_r12.py`, `python direct_contact_r11.py R12G_record`, `python timing_r12.py`, `python raster_r11.py R12G_record/custom 378`, `python raster_r11.py R12G_record/showcase 750`. Timing/contact/score fixtures explicitly inject RAM; independent replay captures do not. Gopher FIRE mapping to RESET disclosed. Original register R11 included; `register_r12.py` uses original input absolute path (adapt in extracted copy) and preserves original fields. Complete exact selected bank sources, listings, design, resource and evidence included; all variants archived with source, ROM and logs; raw PCM and sampled RGB per final profile included. `SHA256SUMS.txt` covers every archived payload (excluding itself). No claim of production or hardware acceptance.
