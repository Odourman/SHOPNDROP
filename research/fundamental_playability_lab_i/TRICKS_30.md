# 30/30 programmeringstrick: ny bedömning

## 01. Sprite multiplexing

**Prioritet:** Hög, villkorad

**Användning:** P1 dynamisk Y-handoff med 20-line clearance; båda rivalerna kan använda gemensam passage.

**Kostnad/evidens:** R4c 71 handoffrader, 950/950 262, 949/949 pixelmasker; 2 repositionrader, 12-line sprite. Same-Y fria aktörer ej löst.

**Kombination/gate:** K1 med 08/10/14/24, dynamisk AI-arbitrering och synlig parkering; inga låsta gångar utan MAIN.

## 02. Mid-scanline GRP rewriting

**Prioritet:** Villkorad

**Användning:** Endast fasta copy-positioner eller separat text/HUD; inte fri fyra-rival.

**Kostnad/evidens:** Tidigare GRP/VDEL visade skilda masker i fasta NUSIZ-kopior; 76c deadline.

**Kombination/gate:** K2 med 09/15. Bevisa varje GRP-write, avstå om 4 fria X krävs.

## 03. Venetian Blinds

**Prioritet:** Reserv, ej grund

**Användning:** Radrandning för liten dekor/stock eller två samtidiga masker om läsbar.

**Kostnad/evidens:** Tidigare SHOP 326-line och 262 dotted inferior; 1/4 vertikal maskdel. X01 negativa androidtest.

**Kombination/gate:** K2/05/08 endast ny mätbar hypotes, inga dolda faror.

## 04. Sprite flicker

**Prioritet:** Avråds för fara

**Användning:** Kan användas på icke-kolliderande presentationseffekt, inte sole hazard.

**Kostnad/evidens:** Tidigare 1/6 frame NPC i LET ME OUT negativt; 4 ghosts historiskt flicker.

**Kombination/gate:** K6 med 19/14 för dekor; testa CRT/human, ingen full-frame hazard omission.

## 05. Dynamic PF sprites

**Prioritet:** Begränsad nyttig

**Användning:** Stock, checkout, HUD, inte alla rivalers kroppar.

**Kostnad/evidens:** R3 18B maskbuffer, 3×256B data, PF 4 CC; Stage A mergeproblem.

**Kombination/gate:** K3 med 07/12/24; pixelmatch stock/solid vägg.

## 06. Mid-frame resizing

**Prioritet:** Låg

**Användning:** NUSIZ först i separat zone/presentation; burst scale endast kontrakt.

**Kostnad/evidens:** NUSIZ påverkar kopior/missile width; 1 registerwrite 3c + setup.

**Kombination/gate:** K6 med 17; kontrollera footprint och beam.

## 07. Asymmetric PF

**Prioritet:** Hög i separat HUD

**Användning:** Fast karta där reflektion otillräcklig; 6-write HUD.

**Kostnad/evidens:** Tre extra PF writes minst 9c + reads; Stage A 74/76; R3 HUD fel.

**Kombination/gate:** K3/14; faktisk pixeldeadline, inga gamla slackantaganden.

## 08. Two-line kernel

**Prioritet:** Hög nästa steg

**Användning:** Dela vägg/actor-prep och beam; vertikalupplösning explicit.

**Kostnad/evidens:** 152c per par men 76 per fysisk rad; R2b single-line 262 under tape.

**Kombination/gate:** K1 med 01/09/24; bevara varje artrow, jämför R2b.

## 09. VDEL

**Prioritet:** Villkorad

**Användning:** Förberedda GRP-latchar i 48px HUD/two-line, ej tredje sprite.

**Kostnad/evidens:** Tidigare latch-försök fragment; 1 latch per player, kostar writes.

**Kombination/gate:** K2/08/13; registertrace och actual mask.

## 10. HMOVE

**Prioritet:** Hög, nödvändig

**Användning:** World X position P0/P1 och P1 zonehandoff.

**Kostnad/evidens:** R4 +27 CC lower offset trots 950/950 raster; R4c korrigerat lowerPos=r2x−27, x36..124 verifierat 949/949. HMOVE påverkar vänster 8 CC.

**Kombination/gate:** K1/24; position oracle alla X, midzone P0 stability; x<27 ej kvalificerat.

## 11. Late HMOVE

**Prioritet:** Avråds nu

**Användning:** Endast vid godkänd stabil renderer för vänsterkant.

**Kostnad/evidens:** Revision- och beamkänslig; ingen extra budget.

**Kombination/gate:** K1 efter hardware tests, ingen tidig optimering.

## 12. Raster color changes

**Prioritet:** Använd begränsat

**Användning:** Distinkta P1-zonfärger, stock och money; PF colorspill känd.

**Kostnad/evidens:** STA COLUPx 3c + load, PF/BL delar domän; R3 väggband får stockfärg.

**Kombination/gate:** K3 med 05/14; gråskala och färgtest, solid vägg kvar.

## 13. 48-pixel / six-digit score

**Prioritet:** Hög separat

**Användning:** Hela signerade summan, mindre typografi; dedikerad toppkernel.

**Kostnad/evidens:** Båda players + latch, exakt writes; R3 PF HUD för svag.

**Kombination/gate:** K4 med 09/14/24; all digit/sign oracle, positionsreset efter HUD.

## 14. Multiple display kernels

**Prioritet:** Hög

**Användning:** Titel, HUD, playfield, zonehandoff, result; F6 bankning före rad.

**Kostnad/evidens:** R3 fyra fysiska banker; mode transition först 261/288, korrigerat kort men lång fail.

**Kombination/gate:** K1/04/13/21; mode/raster test varje övergång.

## 15. NUSIZ duplication

**Prioritet:** Begränsad

**Användning:** Dubbelbredd player eller fast kopia i presentation; inga extra fria aktörer.

**Kostnad/evidens:** Tidigare 17/70 static 4-column kombinationer ej täckbara med två fixed groups.

**Kombination/gate:** K2 med 02; mask/positionsproof, ej ny generic repeat.

## 16. REFP reflection

**Prioritet:** Hög

**Användning:** Vänd sidopose efter vx, separat vertikal art.

**Kostnad/evidens:** R3 face 0/8, LDA zp/STA=6c. Ingen extra mask för horisontell.

**Kombination/gate:** K1/24; pixeltest vs actual direction och vagnsida.

## 17. Missile/ball reuse

**Prioritet:** Reserv

**Användning:** Kassa/stock/varning vid fritt band eller tydlig enkel effekt.

**Kostnad/evidens:** M0/P0, M1/P1, BL/PF delar färg; width 1/2/4/8 CC; inga hela figurer.

**Kombination/gate:** K3 med 12/14/19; position/colors och ingen falsk fara.

## 18. PF score mode

**Prioritet:** Låg, HUD

**Användning:** Separat halva scorefärg endast där det hjälper semantik.

**Kostnad/evidens:** P0/P1 colors delas, inte oberoende PF-color; kostnad 1 CTRLPF write.

**Kombination/gate:** K4; jämför med vanlig asym PF.

## 19. PF priority

**Prioritet:** Villkorad

**Användning:** Vägg/actor ownership och burstforeground; ingen hidden damaging actor.

**Kostnad/evidens:** Global priority, inte objekt-ID; P0/P1 overlap fortsatt problem.

**Kombination/gate:** K1/06/17; actual overlap pixel+collision alignment.

## 20. Hardware collision latches

**Prioritet:** Diagnostik

**Användning:** Pixelcontact comparison som instrument, inte enda gameplay hitbox.

**Kostnad/evidens:** Latches identifierar channels, inte individ vid P1 återanvändning.

**Kombination/gate:** K5 med swept volumes; compare identity/TOI, CXCLR phase.

## 21. RIOT timer scheduling

**Prioritet:** Hög

**Användning:** Fast nonvisible budget, explicit underrun/underflow; fail fast.

**Kostnad/evidens:** R3b 509/1200 ej262. R3c/d/e extra OS/WSYNC försök misslyckades; R4c 950/950 stabilt utan full logik.

**Kombination/gate:** K1/14/24; actual INTIM/TIMINT guards och frame totals.

## 22. Stack/RAM mirroring

**Prioritet:** Hög för liveness, ej hack

**Användning:** Faslokal reuse och separat stack; inga extra 128B.

**Kostnad/evidens:** R3 115B app +8 reserved; R3b 116+8; actual stack break F3 sample, ej WCET.

**Kombination/gate:** K4/24; highwater, live ranges, no alias.

## 23. Undocumented 6502 opcodes

**Prioritet:** Avråds

**Användning:** Bara vid dokumenterad isolerad cykelvinst och hardware tests.

**Kostnad/evidens:** Ingen ny registerbandbredd, kompatibilitetsrisk.

**Kombination/gate:** K1 sist, inte i prototyper.

## 24. Precomputed tables/cycle exact

**Prioritet:** Hög

**Användning:** Page-aligned pose, wall row, stockcode; collision interval LUT.

**Kostnad/evidens:** R3 369B axis-LUT, 136161 analytiska jämförelser; R4c 256B handoff-LUT, 71 handoffs, 949/949 masker. 75c source max i enkel rad, inte WCET.

**Kombination/gate:** K1/3/5; actual deadlines, LUT page boundaries, paired samples.

## 25. Stack-based TIA register tricks

**Prioritet:** Avråds

**Användning:** Inga stackwrites till TIA i ny engine.

**Kostnad/evidens:** Risk i stack och mirror; 8B reserv måste förbli verklig.

**Kombination/gate:** K4 sist, endast separat verifierat resursbehov.

## 26. Timing horizontal scrolling

**Prioritet:** Låg

**Användning:** Fast shop maze, inte scroll. Kan användas i presentation efter godkännande.

**Kostnad/evidens:** Ny beamdeadline utan löst läsbarhetsproblem.

**Kombination/gate:** Inte nu; K3 statisk karta.

## 27. SCABS

**Prioritet:** Utanför scope

**Användning:** Historisk automatic bankswitch referens; standard F6 endast.

**Kostnad/evidens:** Special cartridge, inte standard F6.

**Kombination/gate:** Ingen ROM inom scope; normal F6 som K4.

## 28. Extra RAM / Superchip

**Prioritet:** Utanför scope

**Användning:** Kan underlätta caches kontrafaktiskt, ej i standard F6.

**Kostnad/evidens:** 128 extra cartridge bytes skulle bryta canon, inte fler TIA objects.

**Kombination/gate:** Ingen in-scope test.

## 29. DPC

**Prioritet:** Utanför scope

**Användning:** Historisk dataprocessor/ljud, ej i standard F6.

**Kostnad/evidens:** Special cartridge, ingen legitim budgetvinst inom scope.

**Kombination/gate:** Ingen in-scope test.

## 30. DPC+/CDF/ARM

**Prioritet:** Utanför scope

**Användning:** Kontrafaktisk full framebuffer/AI, inte tillåten.

**Kostnad/evidens:** Extra processor bryter 16KiB standard F6 contract.

**Kombination/gate:** Ingen in-scope test.