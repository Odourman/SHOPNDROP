# Reproduktion – kör i separat extraherad kopia

Linux amd64, Python 3, NumPy, Pillow, FFmpeg/FFprobe, Xvfb och den godkända gemensamma Atari toolchain. Original toolchain återfinns i `fundamental/toolchain/kit` och referenspaketet; kontrollera SHA256SUMS.txt innan körning. Ingen ny installation om den befintliga miljön fungerar. `atari2600-x11-bootstrap.sh` är originalet från gemensamma Drive. Katalogen `analysis/smoke` innehåller föregående nya resultat, använd ny tom destination för ny smoke.

```
cd fundamental
bash ../atari2600-x11-bootstrap.sh toolchain/kit analysis/smoke-new
# Måste sluta SMOKE_PASS. Om det inte gör det, stoppa native jämförelser.
cd baseline/run/maze
python maze.py
../../../toolchain/kit/bin/dasm maze.asm -f3 -o../../../../stageA-new.bin -l../../../../stageA-new.lst -s../../../../stageA-new.sym
cd ../../..
sha256sum ../stageA-new.bin analysis/stageA-rebuild.bin
# båda 4418aa4b3a3d1ce7affefeccd8540187c4c31d1585a06d61fdbac9ea946447d8
python analysis/analyze_video.py
python analysis/replay_baseline.py
python analysis/payment_ledger.py
python analysis/balance.py
python analysis/collision_math.py
python analysis/shared_shop_scheduler.py
python report/make_register.py
```

`analyze_video.py` förutsätter exact video i samma överkatalog som fundamental; rå verification core/media finns på sina ursprungliga sökvägar. `replay_baseline.py` kan ta längre tid än små test; den återanvänder exact 40 001-byte tape och läser den pinade libretro-core från verifieringsarkivet. Använd ny process per ROM; inga automatiska claims om att libretro-core är samma som officiell Stella. Gopher0.55.0 script replays används separat och FIRE mappas till RESET där uttryckligen redovisat. All prior source/references ligger i arkivet med originalnamn, historiska resultat är inte ny kvalificering.

```
cd experiments
python build_fixed_position.py             # R1b/R2b
python build_R4.py                        # negativ x-offset proof
python build_R4b.py                       # kalibrerad handoff
python build_R4c.py                       # starkaste isolerade komponent
python capture_prototypes.py R4c_common_route
python raster_replay.py R4c_common_route 950
python verify_R4_pixels.py R4c_common_route
sha256sum R4c_common_route/prototype.bin
# c7957794a43497c64c2a0b009fe968ad250fd71b43b6ba102ca02a8d1ce53a2f
# R3 fullgame research, expected fail for product/timing; no Stage A modification:
python build_R3.py
python capture_R3.py
python raster_replay.py R3_shop_reconstruction 1200
python build_R3b.py
python build_R3c.py
python build_R3d.py
python build_R3e.py
```

De separata R3b–e mapparna innehåller sina egna tapes; kör `raster_replay.py <directory> 1200` för respektive. Ändra inte gamla mätresultat i originalarkivet. Om återkörningen görs i annan miljö, skilj ROM identity från emulator-resultat. PNG rådata har 160×228 RGB; encodade klipp 640×480 H264/AAC är presentation, inte pixeloracle. R4c förväntad mask: x−2/y+16 i denna core, korrekt P0-occlusion, vänster 8 HMOVE-pixlar undantagna för separat väggmått. Förväntad raster 950/950, RGB all actors 949/949. Fysiska hardware och human tests NOT_RUN. `pixel_audit.csv` är faktisk ny raw-frame-analys, inte codec-baserad.

R3 collision_math.py är en analytisk oracle plus R3 faktisk trace; kör den efter capture_R3 om resultatet ska återskapas. Den kvalificerar inte R4c:s contact (saknas). `report/ROM_MANIFEST.csv` har exakta hashes och antal per variant; negativa/duplicerade snapshots ska inte räknas som oberoende framgångar. `SHA256SUMS.txt` i arkivroten täcker alla payload files, kontrollera `sha256sum -c SHA256SUMS.txt` från arkivroten efter extraktion. Inget produktionscommit behöver skrivas eller köras.
