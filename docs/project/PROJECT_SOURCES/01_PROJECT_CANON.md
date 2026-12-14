# SHOP 'N DROP! – PROJECT CANON
Version 2026-12-14 / NFL III. Styrdokument, inte ny implementationstillåtelse.

## Authority
- [MAIN FGR I – nya spelregler](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7711169301)
- [MAIN FGR II – bibehållna regler](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7712044763)
- [MAIN NFL II – historisk avgränsning](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7714227070)
- [MAIN NFL II – PARTIAL och HOLD](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7716457368)
- [Användarbeslut om en rival och MAIN NFL III-order](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7716515535)
- [R17-produktavvisning](https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7710026080)
Dessa beslut ersätter motstridiga tidigare regler om fyra varor, automatisk pickup/pay, pengar på golvet och snabb tidsbaserad progression. Det senare användarbeslutet ersätter kravet på två CPU-rivaler med exakt en; alla övriga accepterade spelregler kvarstår. De ersätter inte tidigare teknisk evidens. Designhypoteser är inte canon. Se 05 för källordning.

## Spelidé
SHOP 'N DROP! är ett shopping- och labyrintspel i ett elektronikvaruhus. Fill your cart. Empty your wallet. Spelaren försöker spendera så mycket som möjligt genom att samla dyra produkter och betala vid kassan, medan en annan kund konkurrerar om samma varor. Spelarens beslut och förflyttning ska kunna förstås utan att hela systemet måste förklaras i en manual. Teknisk stabilitet är nödvändig men inte tillräcklig.

## Accepterade regler
| Regel | Gällande bas |
|---|---|
| Plattform | Atari 2600 NTSC, 16 384 byte standard F6; 128 RIOT-RAM inkl stack, inga specialchip |
| Aktörer | En mänsklig spelare och en autonom CPU-kund (två aktörer totalt), synliga och självständigt rörliga i butiken |
| Produkter | Exakt tre unika: TV $500, stereo $300, VHS $200. Accepterade baspriser; jämförelser får märkas som experiment, inte ändra canon tyst |
| Kapacitet | Två olika produkter per vagn, samma kapacitet för båda |
| Ägarskap | En vara är på ursprungshylla eller ägs av exakt en kund. Ingen dubblering, försvinnande ur systemet eller extra varor |
| Pickup | Avsiktlig FIRE nära giltig, angränsande hylla. Bara passera = ingen handling. Ingen genom-vägg interaktion. Hållen knapp får inte orsaka repetitiva transaktioner; rearm krävs |
| Checkout | FIRE nära kassan betalar all befintlig last, en eller två varor. Tom vagn = ingen transaktion. Ingen automatisk betalning vid passage |
| Varuåterkomst | Omedelbar till ursprunglig hylla vid betalning av vilken kund som helst, eller vid spelarens tappade last |
| CPU | Shoppar, jagar inte spelaren. Eftersträvar full vagn. Vid inga fria varor och last i egen vagn går rival till kassan även delvis lastad. Rerouta när mål tas. Ingen CPU-poäng ändrar spelarpoäng |
| Pengar | Inga pengar på golvet eller motsvarande cash-spawn/penalty |
| Liv | Tre vid ny omgång, ett förloras vid kollision med rival. Kollision före spelartransaktion som basregel |
| Kollision | Alla obetalda varor tappas och återgår direkt; tidigare betald poäng oförändrad. Spelaren fortsätter på kontaktposition med synligt tidsbegränsat skydd och säkert skydd mot upprepade överlappsträffar. Ingen teleport eller godtycklig frysning |
| Poäng | Börjar 0, betalning minskar poängen med verkligt dollarbelopp. Lägst signerad poäng bäst. Negativ mättnadsgräns -999999 bevaras; ingen wrap. Intern representation inte låst |
| Slut | Endast kundvagnen exploderar vid sista livet. Människan kvar, oskadad. SCORE/BEST, sessionsrekord, FIRE ny omgång |
| Tid | Ingen nedräkning avslutar spelet. Ingen obligatorisk nivå-rensning |

## Presentation och kontrollmål
Tydlig titel/start, READY ungefär 2 sekunder som forskningsbas, igenkännbara TV/stereo/VHS på hyllorna (inte golvprickar), kassa som inte kan förväxlas med produkt. Kunder med igenkännbara människor, vagnar, riktning, rörelseanknuten gång och synlig last 0/1/2. Enkel HUD: dollarpoäng, liv, last; tydlig lokal pickup/pay/drop/hit och viktiga, särskiljbara ljudeffekter. Neutralstopp och tidig svänginput är avsedda att undersökas och kvalificeras. Inga osynliga faror. Rörelsegeometri, fysisk grafik, interaktionszoner och kontaktlogik ska stämma överens. Ingen dold andra rival. P0/P1 dedikerade till varsin kund är den prioriterade forskningshypotesen, inte en kvalificerad slutrenderer.

## Inte fastställt
- Full Loop 18/25 förstahandsforskning, LoopLite 16/23 explicit alternativ, inte beslutad degradering. Tidigare Mesh är kontroll, inte automatisk fallback.
- C17 historisk experimentell webbreferens med två rivaler, C15 långsammare kontroll och C16 alternativ; native-traversal mäts med faktiska cc/linjer och NTSC-raster. Ingen slutligt vald rörelsehastighet eller svängbuffer.
- High-value/nearest är alternativa experimentella policyer för den enda rivalen. Balans och progression behöver omvärderas efter ändringen. Browser-offset ±14px är inte en TIA-lösning eller faktiskt reserverade körfält. Slutlig AI och geometriregler öppna.
- Prestationsbaserad progression (testtrösklar $2000/5000/10000/20000) är hypotes, inte fastställt schema. Ingen tvingad full-vagnbonus. Extra liv, grindar, powerups, aktiv jakt eller övriga nya mekaniker kräver beslut.
- BCD-hundratal, glyph-format, färger, sprite-/PF-allokering, titelskärmens exakta text/layout och audioprioritet öppna; ingen webbild är native-bevis.
- Human playtest återstår. Spelbar browserprototyp och isolerade native-fixtures är inte slutlig produkt.

## Produktsuccé
Förståeligt, lugnt nog för att planera, val mellan säkerhet/avstånd/värde, rättvis kontakt, varucirkulation och klart läsbara aktörer. Tekniskt mål med verklig NTSC F6-ROM, reproducerbar build, autentisk långspelning och oberoende verifiering efter separat auktorisation. Se 05 för gates.
