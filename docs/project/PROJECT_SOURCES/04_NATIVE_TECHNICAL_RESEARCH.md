# SHOP 'N DROP! – NATIVE TECHNICAL RESEARCH
2026-12-14 / NFL III. Teknisk evidens och begränsningar. Läs råkällor och manifest i 03. Äldre negativa resultat får inte förvandlas till generella omöjlighetsteorem.

## Baslinje R17I2
Standard F6, ROM16384, bank tails83/1/55/540=679 icke sammanhängande byte; RAM116+12 stack. R17I2 valdes för riktad timing efter R16F, inte ny spelupplevelse. R17I2 branch4616c5edfce9b63d12da0c2a5d29bf7290f307d0, ROM SHA256 enligt 03. 19500/19500 matchande arkiverade RGB/actions i nio tapes; inte raw PCM-likhet. f538 timing R15E1886, R16F1911, I2 1708 cykler, INTIM3/2/6; 88 riktade fall inkl16 syntetiska, min natural4/synthetic1, worst exercised 2011 cycles under injicerat score, inte universell WCET. 1200 cold prefix262, stack sample SP F9 i fem traces ej universell. Titel H2 endast isolat. 24-line ordered rival handoff; R16F prefetch-reparation undviker stale first lower GRP. Prior R17/R16 sprite/retail/collision-masker är tekniska kontroller, inte godkänd slutgrafik. Se A05/A06 och R17 report/source.

## FGR II geometrisk referens
C17 Loop18/25, 8 independent cycles, 0 bridges, 3 checkout approaches. Browser equal-screen x/y compensation: 9.1/3.1px per unit, C17 60/30 nominellt, 318.68 px/s player och159.34 rival. 0.25s turn window; x-crossing2.17, y1.61 (FGR I1.90/4.15). ±14px x/y offsets ger39.60px centeravstånd vid samma grafpunkt, swept 38px sum radius; ingen fysisk blocking/reservation, delar kan överskrida 66px korridor. C17 är inte en TIA lane-kvalificering. Route-cost penalty och high-value/nearest policies är hypoteser. Slutlig hastighet/AI/geometry inte canon. Se FGR II report.

## NFL I exact scope och faktiskt utfall
Arkiv D16, rapport `NATIVE_LAB_I_REPORT.md`, receipt 3080c9f75c4da0d3ef5e616930b1b1892564da81. Godkänd toolchain + officiell X11 helper; första försök timeout, retry exit0/SMOKE_PASS. 17 fixtures återbyggda byteidentiskt två gånger, 16KiB F6 genom att replikera 4KiB program med distinkta markers, inte faktisk bank-switch-schedule. 25 stock-debugger beam-breakpoints. Inga ny kvalificerad emulator core/hårdvarutester. Följ exakt `README_NATIVE_LAB.md` / `rebuild_exact.py`, kör i scratch, inte över original.

### Arkitekturer
- A_wide_copy: P0 en aktör, P1 NUSIZ4 två kopior64cc isär med midline GRP1/COLUP1 rewrite. Fixed subcase: 1584 röd/1686 grön/1596 gul färgpixlar. A_close_negative NUSIZ1 16cc: 3270 röda/0 gröna. Färgantal scenberoende, inte ren masköverlevnad. 180/180 steady262 i båda, korrekt raster betyder inte korrekt grafik. A utelämnar PF0 för cykler; ingen fri independent X.
- B_hybrid: P0/P1 + tredje grov PF-mask, shared wall color, 6 register writes. B_overlap_negative skymning; PF totals116112→115260 inte ren aktörsmask. B_orientation begränsad spegling/orientering, inte full gånganimation. 180/180 per variant.
- C_dynamic_hybrid: precomputed PF mask OR right PF2; två true sprite X, tredje endast128/132/136cc, gemensamt skriptat Y. C wall negative, raster negative 135×262/45×263, final explicit WSYNC phase/blank loop180/180 262. Inte oberoende fria shoppingrutter. B/C tredje silhuett svår att skilja från hylla; inte godkänd slutgrafik.
- M rörelse: separat diagnostisk graf med T/S/V/C-markörer, inte A/B/T retail. Native C15 H176/V181 frames (2.93/3.02 s), 30cc/s/50 lines/s. C17 H132/V128 (2.20/2.13 s),40cc/s/70 lines/s; 25/25 vardera faktisk SWCHA/position/zone, 180/180 raster. Neutralstop, reversals, tidig input ~0.25s, reversal före första delsteget. LoopLite alternativ även180/180. Faktiska geometrimått skiljer sig från R17 och browser.
- T inventory/HUD: diagnostisk FIRE+direction selection, inte full butik. 61 legal ownership distributions. Riktade native snapshot groups:61 goal,244 player,488 CPU arrival,488 simultaneous CPU,61 contact,84 score,8 record,8 special =1442/1442 logic/HUD/raster. Ankomst/kollision injicerade, inga full CPU-rutter/swept contact. Stock debugger FIRE port error; explicit injection separerat från fysisk Stella INPT4. Real keyboard sequence empty→TV, held unchanged, rearm second, held till no pay, rearm -800, empty no change. T static shelf art ej ägarskapskopplad. Initial T raster negative204/1442 raster-only failures, slutlig +WSYNC 262. MinINTIM1, guard SP=$f3 ej träffad, inte exakt universell SP/WCET.
- T score: två packed BCD bytes i hundratal, derived negative sign (0 no minus), suffix 00 för normal; 5/3/2 internt, alla6 köpbelopp. A0/00 sentinel för -999999, checked before SED. Best två bytes + valid flag. 3x5 PF glyphs, 10 chars, 30 byte five-row six-register HUD buffer +10 char bytes. Önskad displayläsbarhet ej kvalificerad. Testa saturation, tie, zero, sign och max glyph cost vid ändring.
- T audio: native TIA channel0 pickup/pay/hit/fatal8/15/18/30 frames; senare event kan skriva över tidigare, ingen queue/prioritetsclosure. Faktisk pickup/pay SDL disk float32 stereo44100, peak0.25521, no clipping; separata klockor, mux approx; hit/fatal event codes syntetiska. Tre autentiska wall-clock klipp, capture drops möjliga, ej deterministic60fps native frame tape. Ingen ny title/fatal cart-only effekt.

### Geometri
| Topologi | Noder | Edges | Independent loops | Bridges | Checkout degree | Node+neighbor tables |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mesh |14|19|6|2|1|84 B|
| Loop |18|25|8|0|3|108 B|
| LoopLite |16|23|8|1|3|96 B|
Loop och LoopLite faktiska M ROM:ar. Full Loop förstahandsförsök; Lite ett alternativ inte automatiskt godkänt. Tydliga gångar, flera checkout-approaches och same-layout wall/graph/actor/interaction. No silent downgrade.

### Resurser
| Fixture | Code bytes | Code/data span incl padding | App RAM | Begränsning |
|---|---:|---:|---:|---|
| A |207|1985|1|fixed copies |
| B |203|2241|1|coarse PF |
| C |398|2816|17|restricted |
| M Loop |785|2944|19|diagnostic movement |
| M LoopLite |773|2944|19|alternative |
| T |1131|3264|75|40 HUD +35 state/scratch/diagnostic; 12 stack reserve |
Gross R17 bank0 source ablation168 bytes (148+14+6 fixed-region movement), RAM layout3 (cashRng alias/moneyTaken/fourth owner), original loops ej runtime-redesign, ORG holes inte automatiskt free tail; ingen mätt cykelbesparing. 2×184 PF cash variants inte säkert extra fri ROM. BCD/record/sign kanske 3 ytterligare bytes teoretiskt, ingen additiv proof. Ny FIRE latch, phases, turn buffer, path tables, event hold och HUD kostar. Ingen integrerad resursbudget. Summera inte replikerade 4K banktails; full bank-gate kostnad måste mätas där faktisk runtime utövas.

## 30 tekniker – evidensdisciplin
Från NFL I applicability matrix, inte 30 nya hårdvarutester.
| # | Teknik | Lägesbild |
|---|---|---|
|01|Sprite multiplexing|R17 ordered24; adaptivt försök |
|02|Midline GRP rewrite|A64 positivt, A16 negativt |
|03|Venetian Blinds|Tidigare Skraun/LMO negativa begränsningar; separat hypotes |
|04|Frame flicker|Inte godkänd default, mät duty/frame och fairness om undersökt |
|05|Dynamic PF actor|B/C begränsad grov aktör |
|06|Mid-frame resizing|Möjligt bounded experiment |
|07|Asymmetric PF|B/M/T 6 writes, A/C 4; beam/edge costs |
|08|Two-line kernel|Dubbla rader i art ej full alternativ kernel |
|09|VDEL|R17 prefetch/latch; investigera |
|10|HMOVE|Actual positioning, aligned blank |
|11|Late HMOVE|Deferred hardware sensitivity |
|12|Raster color changes|A midline positiv vid 64cc |
|13|48-pixel score|Alternativ HUD, ej nytt prov |
|14|Multiple kernels|T HUD/static field, isolated transitions |
|15|NUSIZ|Fixed copies, inte independent X |
|16|REFP|M mirroring, full cart orientation öppen |
|17|Missile/ball reuse|Potential detail/actor/cue, delad color/width |
|18|PF score mode|Delade color register, conflict risk |
|19|PF priority|B overlap negative, ej full visibility fix |
|20|Hardware collision latches|Supplement, inte ersättning för korrekt swept geometry |
|21|RIOT timer|T/M repairs, actual margins |
|22|Stack/RAM mirroring|Ablation/isolated layouts, joint liveness öppen |
|23|Undocumented opcodes|Ej nödvändigt |
|24|Precomputed tables|Actual masks/streams/glyphs/graph |
|25|Stack-based TIA writes|Ej använt; return risk |
|26|Horizontal scrolling|Ej behövligt |
|27|SCABS/special banking|Ej godkänt; standard F6 |
|28|Superchip|Ej godkänt |
|29|DPC|Ej godkänt |
|30|DPC+/CDF/ARM|Ej godkänt |

## NFL II – common renderer (historisk tre-aktörsdomän)
D18, d4e96cc8c71b4fc3984ce120ab9e308877968e0c, MAIN review A15. 42 byggpar arkiverade, 1956 hashes, actual smoke.exit0 och SMOKE_PASS. A P1 vertical handoff + 30Hz fallback603/720; 0% rivalmask minimum, 208 wall discrepancies. B3 M0/M1/BL 53.8/43% rival minima; C dynamic PF patch 53.8/54.2%, cart region min18.18% i B3/C. B3/C 0 outside-mask wall mismatches i sampled debug images, inte recognition proof. C tredje aktör shared PF wall color; ej slutgrafik.
C17 A/B3/C720/720 vardera262, C15 B3/C180/180 vardera, min overscan4/4/4,5/4. C actual bank0↔1/2 begränsad stock renderer, bank3 stub. A/B3 105 app +12 stack +11 free, C113+12+3. Bank0 code/data A1683/B31692/C1676; bank1 A3287/B33793/C3760. Inte full engine budget. C71/71 directed (61 ownership +10 actions), physical FIRE images, held unchanged; visual stock/pickup/pay, ej swept drop/contact. PF patch 23 cell starts, 6 pose/load classes; raw full comparator0/138 vid boundary, 15/18 match pga HUD reuse; två beam samples18/18. 877 centers/385003 unordered pairs/10524 pose-load model cases, inte exhaustive native. Third scripted x80..124 y26..80; no full native routing/joystick/gait/startup/audio/human. LoopLite not rebuilt. 399 preserved,302 related/97 no directed retest.

## Mätning i NFL III
Användarbeslut: två kunder totalt. Dedikerad P0/P1 primär hypotes, två visual/geometry variants, inga hidden second rivals, tredje-aktörskompromisser historiska. Mät masks per identity/core/cart, occlusion vs wrong color/no draw, legal swept contact/walls, actual input/stock/pay/drop, 25 ägarskapsfördelningar och sex no-stock splits. Full Loop primary/LoopLite explicit alternativ, C15/C17 pace jämförelse. Actual linked budget och bank-gate kostnad, jämför NFL II, inte anta att sparade cycles/RAM räcker. Limited two-shopper model for economy; ingen full AI eller integrated production. 399 originalposter bevaras. Se 06 och A16.
