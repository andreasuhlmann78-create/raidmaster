# Stand 04.12.2026 13:25 · Version 0.65.553 veröffentlicht (NIEDRIG: ML-TIP1, TT-DOPPEL1, MV-LEER1, VK-TEXT1, zur Prüfung); 549–551 abgenommen; 552 zur Prüfung

## Gerade in Arbeit
- 0.65.554 MV-RENDITE1: Kopie /tmp/claude-0/ahs554 gebaut (RankLine-Satz, Spalte "Zahl" mit Kopf-Tooltip, T819 angepasst); Test s495 im Scratchpad.

## Nächste Schritte (Reihenfolge)
1. 0.65.554 testen (12 Sprachen, Gegenprobe 553, FULL), veröffentlichen.
2. BK-ZAHL1: Activity:BusinessRows ("eingesetzt" inkl. verfallene Einzahlungen) gegen Books d.ways (Rendite je Weg) mit echten Daten belegen, dann angleichen/benennen.
3. WA-KOPF1 nur mit Freigabe UI_Watcher.lua. Vollscan-Speicher/Zeiten (LECK1 b) aus dem nächsten Upload im Bericht nennen.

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
