# Stand 04.12.2026 18:03 · Version 0.65.557 veröffentlicht (AHS-WA-KOPF1, zur Prüfung); 555/556 abgenommen; Selbstlauf bis 19:00

## Gerade in Arbeit
- Nichts gebaut. 557 = Knopf Wächter tiefer (Freigabe 16:54). Plan MARKT-OHNE-UPLOADER abgelegt (berichte/AHSentinel/2026-12-04-1756-…). Repo alle 15 Min. bis 19:00.

## Nächste Schritte (Reihenfolge)
1. Abnahme 557 lesen; Befunde zuerst. MARKT-ALLE + MARKT-OHNE-UPLOADER: nur Pläne, warten auf Entscheid – nichts umbauen.
2. Um 19:00 stand-aktuell.md neu schreiben und anhalten (Selbstlauf-Ende).
3. Gesperrt/wartet: B2, F2, B11, GEHIRN-PLUS (AUSWERTUNG1 Teil 2), LECK1 b (Upload). s448 einmal rot im FULL 557 (Zeitmessung, Wiederholungen grün) – beobachten.

## Offen beim Nutzer
- B2. Entscheide zum Plan MARKT-OHNE-UPLOADER: (a) AHledgerAPI nutzen? (b) eigene Forever-Scans mitliefern? (c) W4 Blizzard-Daten ins Zip?

## Entscheide des Nutzers seit letztem Stand
- 16:54 Freigabe UI_Watcher.lua nur WA-KOPF1 (umgesetzt in 557). 16:57 MARKT-ALLE (Prüfbericht abgelegt). 17:40 MARKT-OHNE-UPLOADER (Plan abgelegt).

## Wichtig zu wissen
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern.
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND TestRoutine.lua suchen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
