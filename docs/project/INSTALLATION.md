# Installation – SHOP 'N DROP! (2026-12-14 / NFL III)

1. Packa upp ZIP-filen lokalt.
2. Öppna projektet **Atari 2600 shopping** i ChatGPT. Öppna Project settings → Project instructions (Custom instructions). Ersätt den gamla texten med hela `PROJECT_INSTRUCTIONS.txt` och spara. Texten är 7578 tecken inklusive blanksteg och radbrytningar (7753 UTF-8-byte), under gränsen 8 000.
3. I Project Sources: ersätt tidigare styrande canon-/status-/källregister-/workflow-/arbetsorderfiler med de sex `.md`-filerna i `PROJECT_SOURCES/`. Ladda upp dem separat. Behåll ursprungliga researchrapporter, källkod, manualer, testresultat och negativa experiment som historisk evidens; de är inte nya styrdokument. Om en äldre styrfil måste bevaras, märk den uttryckligen HISTORICAL/SUPERSEDED eller flytta ut den ur aktiva Project Sources. Radera inte originalen från Drive/GitHub.
4. Lägg inte till ZIP, `PROJECT_INSTRUCTIONS.txt`, `INSTALLATION.md` eller `SHA256SUMS.txt` som ytterligare Project Sources. De är installationsmaterial. Exakta råregister och researcharkiv nås via `03_SOURCE_ID_REGISTRY.md`.
5. Starta en ny chatt i rätt roll och be den läsa instruktioner, samtliga sex källfiler, aktuell live issue #1 och relevanta faktiska GitHub/Drive-källor. Be den verifiera aktuellt mandat och frysta versioner innan arbete.

## De sex aktiva källorna
- `01_PROJECT_CANON.md` – accepterade spelregler kontra forskningshypoteser.
- `02_CURRENT_PROJECT_STATE.md` – status, frysta referenser, blockerare och kö.
- `03_SOURCE_ID_REGISTRY.md` – auktoritativa beslut, exakta artefakter, hash/commit, toolchain och researchkällor.
- `04_NATIVE_TECHNICAL_RESEARCH.md` – faktisk tidigare teknisk evidens och begränsningar, 30 tekniker.
- `05_ROLES_WORKFLOW_QUALITY_GATES.md` – roller, källauktoritet, gates, evidenskrav och leveransdisciplin.
- `06_ACTIVE_WORK_ORDER_NFL_III.md` – sammanfattning av bindande aktiv order; originalet måste läsas live.

Detta är en ny samordnad basuppsättning, inte en utförd ändring av ChatGPT:s Project settings. Tidigare fästa styrfiler/instruktionstext kunde inte inventeras direkt. Kontrollera gamla aktiva styrfiler innan du ersätter dem. Versionen är daterad 2026-12-14, NFL III, efter NFL II PARTIAL och användarens beslut om en rival. Byt ut den gamla 06 NFL II-filen också; behåll den historiskt utanför aktiva styrfiler. Ingen senare fas är auktoriserad av dokumentpaketet.

GitHub: https://github.com/Odourman/SHOPNDROP
Arbetsorder: https://github.com/Odourman/SHOPNDROP/issues/1#issuecomment-7716515535
Drive-projekt: https://drive.google.com/drive/folders/1OH_QhrEq2rg3eukSeEGUc2mACSpOsLLb

Verifiera installationens filidentiteter med `sha256sum -c SHA256SUMS.txt` från paketets rot.
