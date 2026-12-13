# SHOP 'N DROP! – Arcade RC2 G

Atari 2600, 16 384 byte NTSC standard F6. Utvecklarkandidat, ännu inte slutgodkänd som kommersiell produktion.

## Spela
Använd joysticken i vänster port. Tryck FIRE på titelskärmen. Styr kunden upp, ned, vänster och höger. Du kan buffra nästa riktningsbyte och vända mitt i en gång. RESET startar en ny omgång.

Plocka upp varor genom att köra över deras position. Kundvagnen rymmer fyra varor. Kör till den vita kassan längst ned, med tre ingångar. Betalning sker automatiskt, även med delvis fylld vagn. Varorna kommer direkt tillbaka till butiken. De fyra konkurrerande kunderna använder samma lager, har olika kapacitet och målvalsstrategi och betalar själva. En orange kontaktmarkör visar varje rivals farliga kontaktposition även när dess detaljgrafik överlappar en annan figur.

Målet är lägsta signerade poäng. Inköp minskar poängen; gröna pengar ökar den med 100 och försvinner efter en tid. Poängintervall -999 999 till +999 999 med mättnad och korrekt tecken. Röda symboler visar liv, gula rutor visar vagnens last.

Du börjar med tre liv. Kollision kostar ett liv och obetalda varor tappas tillbaka till sina lagerpositioner. Tidigare poäng påverkas inte. Efter kollisionen fortsätter du från kollisionspositionen och har cirka en sekunds skydd, synligt som färgväxling. Rivalernas tempo ökar efter fyra respektive tolv kassabesök. Vid sista livets förlust exploderar bara vagnen. Game Over-skärmen visar växelvis slutresultat och sessionsrekord. Tryck FIRE efter explosionen för omstart. Lägre signerad slutpoäng är bättre.

## Grafik
Detaljerad rivalfigur när P1 kan tilldelas den i rasterbandet, annars obligatorisk orange playfieldmarkör och förenklad silhuett. Samma rasterhöjd kan begränsa detalj och visuellt mjuk rörelse, trots att samtliga rivaler har individuella rörelsedelssteg i spelmotorn. Ingen helbildsflimmerstrategi används. Hyllor är blå, varor färgade och pengar gröna. Färgmarkörer är en del av spelpresentationen, inte debug-overlay.

G: kunderna väljer ibland en alternativ laglig väg även om den kortaste vägen är ledig. Detta motverkar låsta trafikcykler; det ändrar inte lagerregler eller kollisionsskydd.
