# SHOP 'N DROP! – CURRENT PROJECT STATE
Snapshot 2026-12-14, NFL III. Kontrollera live [issue #1](https://github.com/Odourman/SHOPNDROP/issues/1) och grenarna vid start; denna snapshot får inte själv auktorisera ny fas.

## Disposition
ONE_RIVAL_DESIGN_APPROVED / TWO_SHOPPERS_TOTAL / NFL_II_FROZEN_PARTIAL / NFL_III_TWO_SHOPPER_ISOLATED_RESEARCH_AUTHORIZED / G0_PARTIAL / HUMAN_TEST_REQUIRED / NO_INTEGRATED_NATIVE_IMPLEMENTATION / NO_PROMOTION.
Aktiv bindande MAIN-order: https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7716515535. NFL II mottagningsgranskades som PARTIAL, ej passerad renderergrind: https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7716457368. Användaren godkände därefter en rival, två kunder totalt. NFL III är separat auktoriserad isolerad forskning, inte produktimplementation. Ingen NFL III-slutleverans observerad vid detta beslut.

## Frysta jämförelsebaser
| Referens | Commit | Funktion |
|---|---|---|
| Stage A | fff5901f513cb62dc78bdb8898177caf83f95470 | Historisk teknisk produktkandidat, produktupplevelse avvisad |
| Verification II | f6da5bf2dd65492902811d90a3166b75f64fb128 | Historisk, gäller Stage A, inte ny elektronikdesign |
| R17I2 | 4616c5edfce9b63d12da0c2a5d29bf7290f307d0 | Teknisk researchreferens; produktupplevelse avvisad |
| FGR I | e6923724fee2c2d0136556995a327cfbe0291a3b | Browser kontroll; partial |
| FGR II | 6d40bef72ef6b1725019492d9556cb1d66561ff6 | C17 primär experimentell webbreferens; partial |
| NFL I | 3080c9f75c4da0d3ef5e616930b1b1892564da81 | 17 isolerade ROM-fixtures inkl negativa kontroller, partial |
| NFL II | d4e96cc8c71b4fc3984ce120ab9e308877968e0c | 42 isolerade F6-byggen; common renderer gate ej passerad |

R17I2 ROM SHA256 5001528128e78afc81fad921da3178f916eb9d891ccddadabd358fc5e7d2d3b2. R17I2:s gamla spelregler är inte längre gällande design. FGR II, NFL I och NFL II innehåller ingen integrerad ny produktions-ROM. NFL I/II:s GitHub-commits är leveranskvitton; exakta källor/binärer/rådata ligger i Drive ZIP. För exakta hash/URL se 03.

## Bakgrund och produktbeslut
- Ursprungligt spel genomgick ROM Dev, maze RC1–RC4, Stage A, Health/Verification och omfattande R-forskning. Teknisk stabilitet för tidigare ROM:ar räcker inte för produktgodkännande.
- R17:s 7 native-videor granskades (16 300 avkodade frames, 271.667 s), per-frame data och utvalda strips, 178 kompletterande observationer, inte manuell inspektion av varje bild eller subjektiv lyssning. Snabb förflyttning (38 frames/0.633 s butikskorsning, närmaste stock-till 0.317 s), maxkadens efter 8.53 s, rörig grafik, sena/överskrivna cues och svårtolkade aktörer. Produktupplevelsen avvisad; teknisk freeze bibehålls. [Beslut](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7710026080).
- Användarbeslut om elektronik, tre produkter, två lastplatser, inga pengar och manuell FIRE: [FGR I order](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7711169301). Ingen senare tillbakagång till gamla mekaniker utan beslut.

## FGR I/II – historisk webbforskning med två rivaler, avslutad bred kampanj
FGR I: 171 agentomgångar (115 avslutade/56 censurerade), 244 avgränsade lagerprov, 18/18 riktade grupper. Loop40/30 experimentell default. [Handoff 7711742341](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7711742341).
FGR II: 252 pilot, 288 slutmatris (165 avslutade/123 censurerade), 1098 avgränsade CPU/lagerförsök, 11/11 grupper, 162 nya replayband + 6 kontrollband. C17 60/30 equal-screen, route+lane, 0.25s early-turn, 24 steg CPU dwell; experimentella parametrar. CPU-close 8.03→1.72%, exakta centra105→0, pay/min8.04→9.56, stockout29.71→24.75%. Regelbundna maskprov >halv skymning15/380→0/365; 11/437 inkl extremprov. Extremprov selekterade, inte frekvens. 9 s stockout i avgränsade belastningsprov. C17 6/12 complete; 11/12 betalade, 9/12 first hit; villkorade medianer3.53s/36.18s. 44 matchade avslutade par31 single/13 double, duplicerade policyresultat och endast två C17-par. Inte bevis på human fun/fairness eller optimal ekonomi. Web-offset inte faktisk lane reservation. C17 snabbare vertikalt än FGR I. Ingen fysisk touchtest eller human test. [Handoff](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7712609137), [MAIN acceptance](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7712796750).

## NFL I – faktisk native research
[Handoff](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7713772694) och [MAIN acceptance/order NFL II](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7714227070). Färsk arkiverad SMOKE_PASS, 17 exakt återbyggda 16KiB fixtures (replicerad 4K-kod med distinct markers, inte kvalificerad bank-switch-runtime). 25 beam-prov. 50/50 rörelseprov, 1442/1442 riktade transaktions/HUD/rasterprov. A64 fungerar fast brett avstånd, A16 negativ färg, B/C PF-hybrid grov tredje aktör/shared wall color, C endast begränsat rörelseområde. T-injicerade ankomst/kollisioner är inte full AI/swept contact. MinINTIM1, ej universell WCET. Gross ablation168 ROM/3 RAM, inte nettobudget. C15/C17 traversals och budgetar i 04. MAIN läste/granskade levererat arkiv 508/508 hashes och bilder/video, inte ny oberoende emulatorkampanj.

## NFL II – accepterad PARTIAL, fryst
[Handoff](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7716236473), [MAIN review](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7716457368). Faktiskt arkiv 1956/1956 hashes, 42 arkiverade repeat-builds jämförda av MAIN, inte nya assembleringar. Tre common Loop-renderers A/B3/C, C17 720/720 raster262 vardera, B3/C C15 180/180 vardera (2520 totalt). Min overscan 4/4/4 respektive5/4. A fallback603/720 och rivalmask 0%, avvisad default; B3/C grov tredje figur, C starkast begränsad teknisk referens men ej vald slutlösning. C113+12 stackreserv+3 ledigt, A/B3 105+12+11; full AI/kollision/audio saknas, ej nettobudget. C71/71 riktade ägarskap/transaktioner, verklig FIRE subset, dynamisk shelf stock. Patch raw 0/138 vid boundary (15/18 match; 3 byte återanvänds av HUD), två live beam18/18. Native swept contact/drop, full input/routing, LoopLite common, startup och slutgrafik öppna. 385003 positionspar/10524 pose-load modellfall, inte native sweep. 399 tidigare poster bevarade, 302 relaterad bounded/97 ej ny riktad mätning. Ingen human test.

## Prioriterade blockerare
1. P0/P1 dedikerade till en spelare/en rival, lika läsbara aktörer, coherent geometry och native contact. Ingen tredje kund, inga dolda faror eller flicker-default.
2. Igenkännbara vagnar, riktning/last, shelf stock och enkel HUD. Mät faktiskt frigjord RAM/ROM/timing; större grafik kan kosta.
3. Native transaktioner och styrning i samma diagnostiska layout, actual swept-contact och drop/return. Ny ägarskapsdomän: 25 lagliga fördelningar (3^3 minus två överfulla); sex tomma-lager-fördelningar.
4. Omvärdera konkurrens, trygghetsstrategi och svårighet med en rival; begränsade jämförelser, ingen ny bred webbkampanj. Human playtest återstår.
5. 399 poster mappade men inte stängda. Alla original-ID och negativa data bevaras.

## Aktiv arbetskö
| Gate | Status |
|---|---|
| NFL III TWO-SHOPPER FEASIBILITY | Auktoriserad avgränsad isolerad research; se 06 och live order |
| Slutligt layout/grafik/tempo/AI/progression | HOLD; forskningshypoteser, MAIN review och separat beslut |
| Full ROM DEVELOPMENT / G1-G7 / R18 | EJ auktoriserat |
| HEALTH, VERIFICATION, promotion, merge/release | EJ auktoriserat |
| NFL IV / FGR III | Ingen automatisk fortsättning |

Dokumentationssnapshot uppdaterad efter användarbeslut; ingen ny ROM eller körning utförd av MAIN i denna synk. Main är dokumentationsnav; alla tidigare freezes bevaras.
