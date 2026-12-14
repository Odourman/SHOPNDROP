# SHOP 'N DROP! – CURRENT PROJECT STATE
Snapshot 2026-12-14, NFL II. Kontrollera live [issue #1](https://github.com/Odourman/SHOPNDROP/issues/1) och grenarna vid start; denna snapshot får inte själv auktorisera ny fas.

## Disposition
NFL_I_ACCEPTED_PARTIAL / NFL_I_FROZEN / NFL_II_COMMON_RENDERER_GEOMETRY_ISOLATED_RESEARCH_AUTHORIZED / FREE_THREE_ACTOR_RENDERER_NOT_QUALIFIED / HUMAN_TEST_REQUIRED / G0_PARTIAL / NO_INTEGRATED_NATIVE_IMPLEMENTATION / NO_PROMOTION.
Senaste bindande MAIN-order i live issue vid sammanställningen: [7714227070](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7714227070). Ingen NFL II-slutleverans observerad vid kontrollen. Denna uppdatering gäller endast styrdokument och källpaket; ingen ny forskning, implementation, produktgodkännande eller senare fas initieras.

## Frysta jämförelsebaser
| Referens | Commit | Funktion |
|---|---|---|
| Stage A | fff5901f513cb62dc78bdb8898177caf83f95470 | Historisk teknisk produktkandidat, produktupplevelse avvisad |
| Verification II | f6da5bf2dd65492902811d90a3166b75f64fb128 | Historisk, gäller Stage A, inte ny elektronikdesign |
| R17I2 | 4616c5edfce9b63d12da0c2a5d29bf7290f307d0 | Teknisk researchreferens; produktupplevelse avvisad |
| FGR I | e6923724fee2c2d0136556995a327cfbe0291a3b | Browser kontroll; partial |
| FGR II | 6d40bef72ef6b1725019492d9556cb1d66561ff6 | C17 primär experimentell webbreferens; partial |
| NFL I | 3080c9f75c4da0d3ef5e616930b1b1892564da81 | 17 isolerade ROM-fixtures inkl negativa kontroller, partial |

R17I2 ROM SHA256 5001528128e78afc81fad921da3178f916eb9d891ccddadabd358fc5e7d2d3b2. R17I2:s gamla spelregler är inte längre gällande design. FGR II och NFL I innehåller ingen integrerad ny produktions-ROM. NFL I:s GitHub-commit är leveranskvittot; exakta källor/binärer/rådata ligger i Drive ZIP. För exakta hash/URL se 03.

## Bakgrund och produktbeslut
- Ursprungligt spel genomgick ROM Dev, maze RC1–RC4, Stage A, Health/Verification och omfattande R-forskning. Teknisk stabilitet för tidigare ROM:ar räcker inte för produktgodkännande.
- R17:s 7 native-videor granskades (16 300 avkodade frames, 271.667 s), per-frame data och utvalda strips, 178 kompletterande observationer, inte manuell inspektion av varje bild eller subjektiv lyssning. Snabb förflyttning (38 frames/0.633 s butikskorsning, närmaste stock-till 0.317 s), maxkadens efter 8.53 s, rörig grafik, sena/överskrivna cues och svårtolkade aktörer. Produktupplevelsen avvisad; teknisk freeze bibehålls. [Beslut](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7710026080).
- Användarbeslut om elektronik, tre produkter, två lastplatser, inga pengar och manuell FIRE: [FGR I order](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7711169301). Ingen senare tillbakagång till gamla mekaniker utan beslut.

## FGR I/II – webbforskning, avslutad bred kampanj
FGR I: 171 agentomgångar (115 avslutade/56 censurerade), 244 avgränsade lagerprov, 18/18 riktade grupper. Loop40/30 experimentell default. [Handoff 7711742341](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7711742341).
FGR II: 252 pilot, 288 slutmatris (165 avslutade/123 censurerade), 1098 avgränsade CPU/lagerförsök, 11/11 grupper, 162 nya replayband + 6 kontrollband. C17 60/30 equal-screen, route+lane, 0.25s early-turn, 24 steg CPU dwell; experimentella parametrar. CPU-close 8.03→1.72%, exakta centra105→0, pay/min8.04→9.56, stockout29.71→24.75%. Regelbundna maskprov >halv skymning15/380→0/365; 11/437 inkl extremprov. Extremprov selekterade, inte frekvens. 9 s stockout i avgränsade belastningsprov. C17 6/12 complete; 11/12 betalade, 9/12 first hit; villkorade medianer3.53s/36.18s. 44 matchade avslutade par31 single/13 double, duplicerade policyresultat och endast två C17-par. Inte bevis på human fun/fairness eller optimal ekonomi. Web-offset inte faktisk lane reservation. C17 snabbare vertikalt än FGR I. Ingen fysisk touchtest eller human test. [Handoff](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7712609137), [MAIN acceptance](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7712796750).

## NFL I – faktisk native research
[Handoff](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7713772694) och [MAIN acceptance/order NFL II](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7714227070). Färsk arkiverad SMOKE_PASS, 17 exakt återbyggda 16KiB fixtures (replicerad 4K-kod med distinct markers, inte kvalificerad bank-switch-runtime). 25 beam-prov. 50/50 rörelseprov, 1442/1442 riktade transaktions/HUD/rasterprov. A64 fungerar fast brett avstånd, A16 negativ färg, B/C PF-hybrid grov tredje aktör/shared wall color, C endast begränsat rörelseområde. T-injicerade ankomst/kollisioner är inte full AI/swept contact. MinINTIM1, ej universell WCET. Gross ablation168 ROM/3 RAM, inte nettobudget. C15/C17 traversals och budgetar i 04. MAIN läste/granskade levererat arkiv 508/508 hashes och bilder/video, inte ny oberoende emulatorkampanj.

## Prioriterade blockerare
1. Gemensam native renderer och geometri för tre fritt rörliga, läsbara kunder. Tredje aktören får inte försvinna vid rasterkonflikt. Samma layout som produkter, hyllor, kassa, interaktions- och kollisionsdomän.
2. Igenkännbara vagnar, individuella människor, riktning/last, faktisk shelf stock-presentation, tydlig HUD och enkel lokal återkoppling.
3. Gemensam ROM/RAM/stack/timing inklusive bank-gates; min1 i tidigare R17 syntetprov och T fixture. Ingen kvalificerad gemensam budget eller full CPU-AI.
4. Mänsklig recognition/playability/fairness, C15/C17 tempo och ekonomi, slutlig designval. Ingen mänsklig spelbedömning eller fysisk Atari-testning belagd.
5. 399 poster mappade men inte stängda. Alla original-ID:n/observationer bevaras. NFL I:s kategorier 328 partial/65 ej riktad native-mätning/6 superseded cash ablation, inte 399 lösta problem.

## Aktiv arbetskö
| Gate | Status |
|---|---|
| NFL II COMMON RENDERER & GEOMETRY | Auktoriserad isolerad research; se 06 och exakt live order |
| Human playtest C17/C15/C16 | Krävs för produktbedömning; verkliga deltagare endast om tillgängliga |
| Slutligt designval och integration | HOLD; kräver MAIN review + separat användarauktorisation |
| Full ROM DEVELOPMENT / G1-G7 / R18 | EJ auktoriserat |
| HEALTH, VERIFICATION, promotion, merge/release | EJ auktoriserat för nya designen |
| FGR III, NFL III | Ingen automatisk fortsättning |

## Avgränsning för denna styrdokumentsuppdatering
GitHub main används som dokumentationsnav; inga forsknings- eller produktionsgrenar får flyttas. Äldre manualer, report-arkiv, ROM:ar och negativa experiment bevaras. Styrfilerna är ny samordnad bas eftersom föregående Project Settings-instruktioner och tidigare fästa styrfiler inte kunde läsas direkt från gränssnittet; inga påståenden om att gamla Project Sources faktiskt har tagits bort.
