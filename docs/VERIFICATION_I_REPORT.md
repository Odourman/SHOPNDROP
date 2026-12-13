# SHOP 'N DROP! – VERIFICATION I
## Oberoende teknisk verifieringsrapport till MAIN
2026-12-13.

**Disposition: HEALTH_II_INDEPENDENT_VERIFICATION_I_PASS_WITH_LIMITATIONS / NO_PROMOTION.**

Mandat: [MAIN:s verifieringsorder](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7676228194). Ingen ändring av HEALTH II eller F4. Ingen AI- eller grafikimplementation. Teknisk baseline, inte produktgodkännande.

## 1. Proveniens och toolchain

- HEALTH II branch `repair/health-ii-collision`, freeze `6171411066c3358b282f39d677f8c96baa119dcb`; source/ROM `302e4d15e9f824b5e819789fac791026196175df`. Diff mellan commits enbart dokumentation/manifest. F4 branch `production/rom-development-ii-arcade-rc4` @ `a5de7b7479af7cc7ccb7b85621e6805ee7f7381d`.
- Kandidat 16384 byte NTSC standard F6, SHA256 `fc60649ac41a0fe0a613ccc87926f5298786f008624dfb2a5d52bc2e8d6c1a5f`. F4 SHA256 `98eadc8767c50f926e29dcfa5936ec5544c2766e51b03ea8e4410c2b0700d45a`. Repair-only `014cfe51ef32e488b6e1473ef72de31e91a265bb873fd8c1e9797652753cb2e3`. Actual Drive binaries, archive bytes and Git blob identities checked. 17 current Git file pins and three archived F4 pins matched; not blanket equivalence of every file in source ZIP and Git tree.
- Source ZIP `f978ceef006ae73d66d7b953400d8d4a6b82846f0b4d19e2c0941eba475993cf`; evidence ZIP `6abf6c3d5186f7f33c1f50a26343c6422455ba9a199fca4273993c69842eb7d0`. All 140 source-manifest entries and 875 historical evidence-manifest entries checked. Historical results not counted as new. Drive source folder https://drive.google.com/drive/folders/1OkWCqGDcqndU6tMnihDzwQGstM8Zy85m.
- Shared approved toolchain V1: archive `b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b`, exact shared X11 helper. Actual fresh `SMOKE_PASS`, 2 Gopher regressions, Stella FIRE RGB change/restoration, repeated native DASM. First timeout preserved; retry success. Native DASM 2.20.14.1, official Stella 6.7.1, Gopher v0.55.0.
- Separate project core from artifact 16671879627 `03ec72db437044f39fafd68e76b21c2a069871207403c8e2a0e0e201a2cd6f3b`, wrapper `957039bf6f1dc5e7ee634a2605c9672e940dcc59c92a7f783fc0a3d33d839e76`. Fresh F4 natural replay exactly matches archived persistent bytes through 4700 frames; core pin and callback contract qualified for this scope. Same-process RGB artifact found; fresh separate processes used to resolve.
- Generator `6e81e409a512189c6d477b61550cfb6c0ad1071aa7ccbc4e76075c0b61d304f3`; regenerated ASM `868987db6e027cb547787d4986834fdb15fe0137b35c18f83f05edfffb15a682`; two native builds byte-identical frozen ROM. Prior CI 49134037248 exact build only; no new CI run claimed.

## 2. H01 – geometry, rules, historical challenge

Independent oracle uses half-open relative position segment (old,new], including central double-width gap, plus original nearest-node contact rule (player no-node phases 3–5 in central gap). 1,847 player transitions × 1,007 rival transitions = 1,859,929 pair checks; 41,183 contacts, 864 swept-only, 35,200 nearest-only, 744 old-only departures without new contact, zero rule-expression disagreements. Schedule-overapproximation of individual legal movements, not multi-rival reachability or emulated frames. Initial enumeration bug (stale phase variable at stationary start) retained, corrected and rerun; erroneous illegal transitions not ROM findings.

50,578 actual ROM directed cases (23,520 same edge/reversal, 1,680 stationary rival, 1,680 stationary player, 480 fatal, 1,440 grace, 720 scheduled, 10,192 arrival and 10,192 departure, 656 disjoint, 2 priority, 16 recovered F4 states); 22,007 expected and actual hits, zero mismatches/illegal motion. Additional 1,664 explicitly synthetic two-rival converging reservation-overlap cases: 832 expected/actual losses, zero discrepancies. Both grace and cargo conditions included. Synthetic overlaps not asserted reachable with normal reservations.

Three original Gopher probes (horizontal, vertical, central gap) all reproduced F4 3→3 and HEALTH II 3→2, grace 60. Sixteen archived natural pre-transition states each restored and freshly executed on both ROMs: 16/16 F4 misses and 16/16 repaired one-life losses. Separate actual natural prefix replay 4700 frames: F4 matches archived state stream; repaired first intentionally diverges at zero-based frame 4691, 3→2 vs 3→3, no teleport. Other 16 cases are snapshots, not full fresh natural tape reruns. 29/29 inherited rule probes and 5/5 inherited motion probes rerun; covers signed score, cash, full/partial pay, release, saturation, records, ordinary restart and cart-only fatal blast.

Remaining canon/visual boundary: nearest-node contacts need not be exact swept point or pixel overlaps; maximum nearest-only Manhattan separation in enumerated substep geometry is 12 (normal edge=8; central=16). A nearest-node false positive relative to strict point overlap is not an implementation deviation from existing rule, but physical-overlap fairness remains unresolved. No exact visible hitbox sign-off.

## 3. H02/H05 – timing, stack and equivalence

Actual ROM bank checks: 848/567/432/1160 free bytes before gate = 3007 noncontiguous; 120 RAM bytes + 8 reserved stack. 256 adjacency, 423 route, 512 distance entries, 22 visible page-local table bounds verified. 47 walk tiles. Common bank gates and vectors byte-identical across four banks, intended hotspots. Source phase-alias review and 3 JSR nesting / 6-byte return-address high-water bound under intended paths. No full cycle-by-cycle bus/stack or universal WCET proof.

111 fresh Gopher directed timing cases (17 original, 43 extra, 43 no-grace, 8 new synthetic adversarial signed-BCD and contact/receipt combinations). 111/111 pass, 222 subsequent 262-line frames, zero underflow/stackguard failures. Original min 247 VBLANK/207 OS cycles; total min 171/117; new min 397/170. Actual Gopher timer values, conservative remaining-cycle formula, raw debugger logs and scripts included. Original and schedule-overapproximation/synthetic categories explicit; not all joint states proven naturally reachable. Visible Accent templates 68/74/53/72/69/69/74/74 cycles from actual opcode decode; three with 2-cycle slack, no additional visible budget gained from VBLANK. Modified Gopher controller replay: 1800/1800 frames 262, no stackguard/errors, 90 active RAM samples; FIRE→RESET substitution explicitly not equivalent input.

Four exact candidate variants replayed with same historical 6000-frame input. Persistent state hashes identical. Initial sequential process RGB aggregate hash differs for repair-only vs later variants; separate fresh processes with per-frame hashes: repair-only vs combined 6000/6000 exact RGB match. Preserve both logs, identify lifecycle-dependent instrumentation discrepancy; no unconditional same-process RGB claim.

Repair/VBLANK PCM exactly identical; DCE/combined PCM exactly identical to each other but different from repair/VBLANK. 3,143,476 stereo sample frames; 240,972 differing stereo frames (481,944 channel samples), waveform correlation 0.3791909, envelope correlation 0.9981184, RMS 1563.505 vs 1562.524, zero active/silent window mismatches. Actual Gopher TIA event traces for 8 scenarios, 87 writes per variant, identical register/value sequence in all cases; 6/8 scenarios differ in timestamps, max absolute offset 30 color clocks. Raw PCM, matched 12-second WAV excerpts and register traces included. This is measured timing-phase difference, not exact audio equality. No subjective listening test, no hardware audio sign-off. MAIN must decide whether audible-phase residual is acceptable; no repair attempted.

## 4. H04 – fresh natural controller campaign

Four independently chosen input strategies, each 250,000 active target, two RAM-independent joystick policies and two read-only state-driven policies. No RAM writes. First 10 emulator frames per run excluded; active counts exclude title/gameover. Hits classified from observed pre/post motion by independent oracle. Contact counts are frame-level, not individual simultaneous actors. All tapes preserved, seeds demonstrably change input: short alternate-seed checks blind7 4517/4518 and survival 3049/3050 yielded different tape hashes; excluded from million target.

| Profile | Seed | Active | Total frames | Stage 3 | Expected/actual hits | Protected | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| blind7 | 4517 | 250 000 | 307 923 | 0 | 1 445/1 445 | 13 426 | COMPLETE |
| blind3 | 8891 | 250 000 | 310 212 | 0 | 1 509/1 509 | 14 069 | COMPLETE |
| survival | 3049 | 250 000 | 251 983 | 164 376 | 191/191 | 1 468 | COMPLETE |
| cargo | 9157 | 250 000 | 251 921 | 10 463 | 184/184 | 1 432 | COMPLETE |

Total: **1 000 000 active actual Stella frames**, 1 122 039 total frames, 999 996 verified active transitions, 33 724 contact frames, 3 329/3 329 expected/actual losses, 30 395 protected, 0 preserved errors. Stage 3 174 839 frames, longest consecutive run 7 755. 1 108 fatal transitions, 1 161 loaded and 2 168 empty hit frames. Observed positive signed score deltas 393, negative deltas with full cargo 124, with partial cargo 1 756; net-delta observations, not exact independent transaction counters (coincident events may net).

### Individual rivals and round exposure

| Profile | Pickups r1/r2/r3/r4 | Checkouts r1/r2/r3/r4 | Max no-checkout gap r1/r2/r3/r4 | Rounds ≥2000 | All four checkout in long rounds |
|---|---|---|---|---:|---:|
| blind7 | 863/1019/1786/1209 | 666/199/351/61 | 1920/2140/2140/2315 | 7 | 5 |
| blind3 | 891/1073/1828/1209 | 665/197/371/48 | 1322/1526/1268/1962 | 4 | 4 |
| survival | 1046/1153/1489/1234 | 1020/619/531/290 | 5595/5379/4597/4519 | 60 | 60 |
| cargo | 1038/785/953/861 | 1011/449/441/345 | 1803/2027/2355/2306 | 37 | 37 |

Combined individual checkout observations [3362, 1464, 1694, 744]; maximum no-checkout gaps [5595, 5379, 4597, 4519] active frames and stationary gaps [56, 72, 56, 141]. Gaps reset at round boundaries. All four rivals have checkouts in each completed profile as observed; no theorem excluding indefinite starvation in untested inputs. Per-round exposure/counters, unfinished rounds and individual checkout observations in natural_summary.json and profile JSONs. Independent cargo-holding duration distribution not measured; no-checkout gap is not a synonym for loaded starvation.

## 5. H03 – visual and product boundary

Fresh natural RGB replays of 18000 survival + 10000 blind7 frames, 26,527 active, 11,642 stage3. Sampled every third active frame and hit: 8,878 samples; 35,512/35,512 rival markers, 1,588/1,588 unprotected near-marker samples, 8,878/8,878 checkout and 5,231/5,231 money detections. 219 crowded same-row active frames, 47 hits observed. Near criterion deliberately conservative, not exact hitbox; marker pixel detection not proof of full rival interpretability. Actual screenshots of title, game over, crowded, grace, money, stage3 and burst saved and selected inspected. Directed fatal art: 56 unchanged human white pixels, 50 changed cart pixels. No graphics implementation. H03 visual limitations not eliminated.

## 6. Risk disposition and decision requested

| Risk | Disposition | Remaining limitation |
|---|---|---|
| H01 collision | PASS_WITH_LIMITATIONS | Rule-based contact passes; exact visible hitboxes/physical overlap not proven. |
| H02 timing | PASS_WITH_LIMITATIONS | 117 OS cycles worst tested; visible 74/76; no universal WCET, physical hardware or expansion approval. |
| H03 visual | PASS_WITH_LIMITATIONS | Selected marker samples and burst pass; overall visual clarity/nearest-row PF constraints remain. |
| H04 natural/progress | PASS_WITH_LIMITATIONS | Finite coverage; no starvation theorem; per-round checkout counts not independent loaded duration. |
| H05 audio/DCE | PASS_WITH_LIMITATIONS | Same TIA values, different timing/PCM; no audible or hardware equivalence sign-off. |
| H06 identity/evidence | PASS_WITH_LIMITATIONS | Provenance and smoke pass; instrument lifecycle RGB difference disclosed and isolated; physical hardware unavailable. |

Complete raw evidence and reproducible scripts in separate verification archive/folder; exact SHA256 manifest. Source/ROM unchanged. No promotion, merge, release or implementation authorized. Recommend MAIN accept technical baseline with limitations only if campaign verdict PASS_WITH_LIMITATIONS and MAIN accepts H01 visual contact interpretation and H05 audio residual. If any target incomplete, do not claim closure. Physical hardware and final product approval remain outstanding.

## 7. Evidence map

`evidence/static.json`, `accent.json`, `phase_stack_review.md`, `smoke_retry.log`, `exhaustive_geometry.json`, `fixtures.json`, `multiple.json`, `snapshot/`, `f4-prefix.json`, `timing/`, `timing-work/technical/`, `rules_work/`, `raster/`, `audio/`, `visual/`, profile logs/tapes and `natural_summary.json`; `evidence/REPRODUCE.md` and full internal SHA256SUMS.txt. Old evidence input copies not counted as new.
