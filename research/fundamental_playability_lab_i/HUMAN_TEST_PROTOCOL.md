# Screen-only produktbedömning – för framtida MAIN-gate

Status: NOT_RUN. Ingen testperson har rekryterats och inga resultatrader får förifyllas. Förslaget är inte en vetenskaplig standard.

1. Slumpa visningsordning mellan kandidater för samma task, dölj ROM-namn och interna states. Separera visuell test från full gameplay där regler skiljer sig. Ange emulator, palette, display, input och version/hash. Ingen designförklaring före spontana identifikationstest.
2. Visa actual gameplay stills. Fråga vad varje objekt är; peka ut spelare, vagn, rivaler, hylla, gång, vara, pengar och kassa. Registrera tid, korrekt/fel och verbatim frivillig motivering. Mål minst 8 av 10 ovana per kärnobjekt; rapportera osäkerhet och hela nämnaren.
3. Visa korsningar och välj en faktisk tillgänglig riktning. Testa även återvändsgränd och central passage. Mål ≥90% korrekt över fördefinierade tasks, inga systematiska falska passager. Använd inte RAM-overlay.
4. Testa controller 4 riktningar, reversal, sidvänd vagn, vertikal rörelse. Kontrollera respons och väggkontakt. Screen-only observatör loggar misslyckade avsikter, inte bara inputfrekvens.
5. Visa föregående bilder av kontakt, rivalidentitet, grace och eventutfall. Fråga vilken rival är farlig och om kollision väntas. Räkna tidiga/separerade träffar, oklar cue, felaktig säkerhet. Testa tom/full last, samtidig rival, grace, centralpassage, corners. Ingen osynlig fara får vara skadegörande.
6. Efter kort faktisk regelintroduktion: samla minst 2 och försök full 4. Betala partiell/full; följ återkommen vara. Identifiera pengars plus och negativa köp, lives, load, level. Fråga vilken strategi och varför. Mät ej framgång enbart via score. Kollision skall tydligt kommunicera tappad last och kvarvarande liv.
7. Spela 3–5 minuter med joystick, inte agent. Minst två olika sessionsinitialiseringar om genomförbart; dokumentera alla avbrott, död, ruttval, progression, replay-intent. Alla råa observationer bevaras; inget optimalt mänskligt beteende antas.
8. Ljud on/off i separata uppgifter, ordningen randomiserad. Lyssna på pickup/pay/money/collision/grace/fatal; notera om cue identifieras och om ljudet blir störande. Rå PCM numerisk analys får inte ersätta lyssning.
9. Fatal cart-only burst: visa faktisk frame strip, fråga vad förstördes; människa skall vara intakt i maskoracle, och upplevelsen tydlig. Resultat och normal restart. Kontrollera riktig physical Atari separat om tillgänglig; dokumentera device/NTSC/TIA revision.
10. Beslut före test: definiera exakt vilka kriterier som är hard fail, vilka som är subjektiva och hur oenighet hanteras. Sammanställ per-person, per-task nämnare, medianer och variationsbredd; inget efterhandsval av enbart positiva tasks. User/MAIN produktbeslut separat, därefter oberoende verification av exakt SHA.

## Tom resultatschema

`participant_id,prior_Atari_experience,variant_sha,task_id,trial_order,correct,elapsed_seconds,controller_trace_ref,frame_ref,observation,observer,device,limitations`

Ingen medicinsk eller annan känslig information behövs. Använd anonyma deltagar-ID. Fördefiniera vilka ROM:ar som är riktiga spel och vilka som endast får användas för renderings-/ikonuppgifter. R4c är inte kvalificerad för full gameplay task.
