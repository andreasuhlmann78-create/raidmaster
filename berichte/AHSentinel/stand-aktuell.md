# Stand 04.12.2026 16:17 · Version 0.65.555 veröffentlicht (AHS-AUTOTEST1, zur Prüfung); bis 554 abgenommen; Selbstlauf bis 19:00

## Gerade in Arbeit
- 0.65.556 AHS-I18N-NACH1 (NIEDRIG): englische Werte in 9 Übersetzungen nachziehen (Skript i18n_tr.py im Scratchpad, ~60 Schlüssel).

## Nächste Schritte (Reihenfolge)
1. 556 testen (12 Sprachen Breiten, Platzhalter-Reihenfolge), FULL, veröffentlichen; Liste im Bericht.
2. Um 19:00 stand-aktuell.md neu schreiben und anhalten (Selbstlauf-Ende).
3. Wartet: WA-KOPF1 (Freigabe UI_Watcher.lua; SA8 misst -8 px), MV-GEIST1 Spiel-Bestätigung (Ursache belegt, behoben in 555), LECK1 b (Upload).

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
