# SHOP 'N DROP! RC4 build and evidence
Disposition: playable integrated candidate, HOLD / not qualified for release. See REPORT.md.

## Rebuild exact ROM
Obtain shared approved toolchain folder https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F and verify approved ZIP SHA256 b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b. Extract the kit and verify its original SHA256SUMS.txt. The official X11 helper at https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view is used without changing kit. Require actual SMOKE_PASS exit 0. No extra cartridge hardware.

From extracted archive directory (Bash):
```
K=/absolute/path/to/kit
mkdir -p rebuild
for b in 0 1 2 3; do "$K/bin/dasm" "RC4/bank$b.asm" -f3 -o"rebuild/bank$b.bin" -l"rebuild/bank$b.lst" -s"rebuild/bank$b.sym"; done
cat rebuild/bank{0,1,2,3}.bin > rebuild/SHOPNDROP_RC4.bin
sha256sum rebuild/SHOPNDROP_RC4.bin
cmp rebuild/SHOPNDROP_RC4.bin RC4/fixture_F6.bin
```
Expected: 16384 B, SHA256 9ca9b09692fb00aa2cb356cb73c00b974aa6281e7a8b75b26a55c4274f541d92. Repeat in fresh output directory.

## Developer tests
Use a scratch copy. Scripts expect directory `out` (this archive root) and parent `kitpath` containing the absolute kit path, plus parent `base/A3_classic_C15` for optional regeneration from A3 (copy original from authority/ or download frozen A3 archive). `RC4/` contains exact sources, listings, symbols and BIN. Python3, numpy, scipy, Pillow, OpenCV, python-xlib and FFmpeg/Xvfb for visual/audio. `python campaign.py directed`, `python campaign.py active 5000`, `python moving_contact.py`, `python tx_released.py`, `python transactions_clean.py`, `python beam_rc4.py`, `python resource_ledger.py`. Actual command tapes and original logs are in qualification/. Gopher headless joystick FIRE transport had errors; clean injected cases are debugger latch tests, not physical button input. `xvfb-run -a -s '-screen 0 640x480x24' python video_agent.py 320` uses native Stella at speed1, real XTest keyboard input, image-based agent, actual SDL disk audio. Real-time results can vary. `python dynamic_audit.py` measures bounded sampled wall occupancy and identity-colored pixels from screenshots; not per-frame independent RAM masks. The 399-row CSV is an unchanged historical register, not individual closure. Old negative results are retained.
