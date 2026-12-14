# SHOP 'N DROP! – ROLES, WORKFLOW & QUALITY GATES
2026-12-14 / NFL III. Samordnad arbetsordning, inte utökning av aktivt scope.

## Källauktoritet
1. Explicit användarbeslut (regler, estetik, scope, godkännande).
2. Gällande MAIN-arbetsorder inom användarens mandat. Live issue #1, läs exakt order och eventuella bindande tillägg. En nyare rapport som föreslår nästa gate är inte en ny order.
3. Faktiska verifierade bytes, commit, manifest, råloggar och testresultat för tekniska fakta. Vid avvikelse mellan text och artefakt, redovisa, ersätt inte canon eller mandat med mätningen.
4. Aktuella 01–06 Project Sources, dokumentationssnapshot med exakta länkar, inte ersättning för live beslut.
5. Research/handoff, rekommendationer, historiska rapporter och andra projekt. Memory/chathistorik är navigationsstöd, aldrig projektauktoritet.
En källa kan ha högre teknisk bevisstyrka utan högre beslutskraft. Vid konflikt skriv vilket ID, vilken fråga och vilken disposition gäller. Ingen automatisk latest-wins. R17 tekniskt accepterad men produktupplevelsen avvisad; senare elektronikregler ersätter bara gamla designregler.

## Roller och handoff
| Roll | Ansvar | Får inte |
|---|---|---|
| MAIN | Live source recovery, granska leverans/negativa data, välja referens, utfärda en avgränsad order i issue #1, uppdatera styrkällor/Drive/GitHub | Förväxla egen mottagningsgranskning med independent test; godkänna produkt eller ny scope utan mandat |
| RESEARCH/LAB | Avgränsade design-/native-experiment, jämförelse, reproducible artifact, begränsningar, förslag | Implementera full produkt, börja senare lab/gate utan order, göra egen rapport till auktorisation |
| ROM DEVELOPMENT/WORK | Exakt auktoriserad implementation i separat gren, regressionsbevis och handoff | Utöka scope, integrera fryst research implicit, merge/release utan beslut |
| HEALTH | Oberoende problemidentifiering där uppdraget kräver, endast auktoriserad reparation/audit | Använda health för featureutveckling eller tyst byta ROM |
| VERIFICATION | Oberoende verifiera exakt fryst kandidat och reproducerbarhet; rapportera PASS/PARTIAL/FAIL | Reparera eller ändra kandidaten under verifiering; verifiera annan ROM; promovera själv |

Ny chatt läser alla relevanta Project Sources och live order, kontrollerar åtkomst till GitHub/Drive/verktyg, hämtar exakta artefakter och återanvänder tidigare negativa data. Börja från relevant checkpoint, inte om hela projektet. Om användaren endast klistrar in researchrapport, MAIN granskar enligt roll; rapporten själv startar inte nästa fas. Lämna konkret blockerare om normal recovery är uttömd. Ingen väntan/bakgrundslöfte. Svar på svenska om användaren skriver svenska, opersonlig teknisk rapport när lämpligt.

## Verktyg och miljö
Använd current approved ATARI2600 TOOLCHAIN (T01/T02). Verifiera kit-manifest och hash. Vid X11/ImageMagick-problem använd T03, det officiella atari2600-x11-bootstrap.sh; det kvalificerar backend och kör originalbootstrap utan modifiering. Kräv färsk faktiskt SMOKE_PASS, exit0, logg och exakt kitversion. Standard DASM/Stella/Gopher, projektinstrumentering separat kvalificerad; libretro/custom cores inte automatiskt godkända. Local-first, Actions vid behov. Återställ självständigt saknade normala beroenden via tillåtna metoder; installera inte om godkända binärer godtyckligt. Miljöfel != ROM-fel. Gör isolerade experiments i separat scratch, aldrig över frysta ROMs eller source archives.

## Gateordning
- G0 feasibility (nu G0_PARTIAL): design, verklig native-rendering, geometry och resource evidence. NFL III TWO-SHOPPER enda aktiva researchgate efter uttryckligt användarbeslut.
- G1 static visual foundation; G2 common geometry/movement/contact; G3 objects/ownership; G4 AI/balance; G5 HUD/title/result; G6 audio/fatal feedback; G7 product human acceptance/independent verification. Historisk arbetsstruktur från original 117-research, inte automatisk queue. Dependencies G0→G1→G2→G3→G4; G1/G3→G5; G2/G3/G5→G6; all→G7. Anpassning till ny design måste vara uttryckligen auktoriserad. Ingen gate är nu godkänd för implementation.
- NFL II accepterades PARTIAL, därefter godkände användaren en rival. NFL III är separat avgränsat mandat. Vid NFL III slut: MAIN granskar faktiskt material, accepterar/avvisar/partial; ingen automatisk NFL IV/FGR III/R18 eller integrerad ROM. Ingen ytterligare regeländring utan beslut.
- Full native ROM DEVELOPMENT kräver separat användarbeslut efter slutligt designval och MAIN gate. Efter implementation, separat HEALTH och oberoende VERIFICATION på exakt kandidat. Ingen merge/release/promotion utan separat tillstånd.

## Mät- och evidenskrav
- Ägande: exact ROM SHA256, size16384, F6, källcommit/branch, toolchain version/hash, repeat build byteidentical, manifest. Metadata/handoff räcker inte som egna testresultat. Äldre PASS gäller exakt tidigare ROM.
- Native: actual raster262 normala NTSC, beam phase/register timing, cycle count, INTIM/TIMINT/phase/reserve, ROM per bank/tables/page alignment/vectors, RAM liveness/stack inkl guard. Ingen universal WCET av sampled margin eller ett tick. Skilj faktisk multi-bank runtime från kopierad 4KiB fixture. Skilj modell, synthetic injection, native physical input, instrumented emulator, stock emulator, physical hardware.
- Visual: verkliga emulatorstills och per-frame masks, representativ normal gameplay, extrema överlapp separat. Markera mask definition, pixel space, sampling, duty, identities, min survival, occlusion vs wrong color/no draw. Ingen total färgcount som per-actor mask. Skymning vid exakt co-location != kernel dropout. Ingen osynlig hazard, teleport, arbitrary freeze, begränsat domain som döljer problem. Ingen flicker default utan beslut.
- Controls/transactions: edge/rearm, input priorities, neutral/reversal/turn windows, legal adjacency/walls, simultaneous ownership/action, empty/full/fallback, immediate restock, contact-before-player-action, grace/same position, record/sign/saturation, terminal only-cart. Bounded ownership/AI fixtures är inte universal routing/liveness. Actual human control och fysisk input behöver rätt separering.
- Audio: actual TIA event logs and recordings där native implementerat, ingen postprocessad mockup som native bevis. Queue/priority, overwritten cues, delay/clipping, distinguish measured PCM vs subjective listening. Capture clocks/fps och dropped frames deklareras. Normal tempo, no playback speedup.
- Ekonomi: matched completed vs censored, villkorade medianer, duplicated policies ej independent. Human comprehension/fun/fairness kan inte bevisas med agent score. Ingen påhittad human panel. Testa verkliga deltagare när tillgängliga; annars HUMAN_TEST_REQUIRED. Human test är inte precondition för isolerade researchdeliverables.
- Problemregister: 117 original + V104 + R17V178 = 399 poster; bevara originalkolumner/ID/text/observationer. Separat mappning för browser/native/human/deferred. Rapportera vad som faktiskt fixats och vad som endast berörts; inte 399 lösta buggar. Originalregister via 03 D11/D16/D05.
- Framtida produktkvalificering (ej nu): oberoende native verifiering, human playtest, minst 1 000 000 aktiva frames och minst 5 min autentisk representativ longplay med TIA-ljud, exakt candidate hash och negativa fall; inga påståenden om hårdvarutest utan verkligt test. Historisk Stage A gate räcker inte för ny design.

## Leveransformat
1. Identifiera exakt bindande scope och frysta inputs. Separat research/production/repair/verification branch. Inga flyttade freezes.
2. Leverera faktisk kod, binärer, testharness, raw state/event/beam/stack loggar, reproduktionsinstruktion, jämförelse, negativa resultat, autentiska stills/normalvideo/stressvideo och rapport. Inkludera versionsmanifest och SHA256SUMS.
3. Drive: publicera versionsbundet arkiv i rätt projekt/folder, readback och manifest-check. GitHub: commit/branch och issue #1 handoff med exakta URLs, hash, byte size, disposition, avgränsningar, blockerare och rekommendation. Publicera inte secrets. Bevara historik.
4. MAIN mottagningsgranskar bytes/hashes/råevidens och jämför mot scope; uppdaterar Current State/Source Registry vid nytt beslut. MAIN:s mottagningskontroll är inte automatisk independent VERIFICATION. Om incomplete, acceptera som checkpoint eller PARTIAL, inget falskt PASS.
5. User-facing: länka faktiska filer/ROM/video, märk om diagnostic fixtures och vilka artefakter är research, inte produkt. Redovisa beslut utan explicit guidance, blockers och faktiskt verifierade vs rapporterade fakta. Sandbox-länk endast om filen finns i aktiv runtime.
