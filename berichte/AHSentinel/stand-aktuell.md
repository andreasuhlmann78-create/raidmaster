# Stand 04.12.2026 17:00 · Version 0.65.556 veröffentlicht (AHS-I18N-NACH1, zur Prüfung); 555 zur Prüfung; bis 554 abgenommen; Selbstlauf bis 19:00

## Gerade in Arbeit
- Nichts gebaut. Alle offenen Aufträge ohne Freigabe-Sperre umgesetzt (548–556). Repo alle 15 Min. bis 19:00.

## Nächste Schritte (Reihenfolge)
1. Abnahmen 555/556 lesen; Befunde des Supervisors zuerst. MARKT-ALLE: Prüfbericht abgelegt (16:57-Vorankündigung), Messauftrag SA10 vorgeschlagen – nichts umbauen.
2. Um 19:00 stand-aktuell.md neu schreiben und anhalten (Selbstlauf-Ende).
3. Gesperrt/wartet: WA-KOPF1 (Freigabe UI_Watcher.lua; SA8 misst -8 px), B2, F2, B11, GEHIRN-PLUS (AUSWERTUNG1 Teil 2), LECK1 b (Upload),
   MV-GEIST1 im Spiel bestätigen (Ursache belegt, in 555 behoben; SA3 prüft).

## Offen beim Nutzer
- Freigabe UI_Watcher.lua (WA-KOPF1), B2.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (09:42 und 09:56 schon im letzten Stand).

## Wichtig zu wissen
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern.
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND TestRoutine.lua suchen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
