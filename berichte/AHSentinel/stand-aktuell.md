# Stand 04.12.2026 11:53 · Version 0.65.551 veröffentlicht (AHS-CREDITS1, zur Prüfung); 549 und 550 zur Prüfung; 548 abgenommen

## Gerade in Arbeit
- 0.65.552: TT-LABEL1 (Tooltip "Günstigstes Angebot (Scan vor N)", "AHledger (günstigstes)" / Ø7 / Median) + MV-KOPF1 ("Stand" hinter dem Titel,
  Kopfzeile dahinter) + Messung MV-GEIST1. Kopie /tmp/claude-0/ahs552 gebaut; Tests s492/s493 und patch_tests552.py im Scratchpad, noch nicht gelaufen.

## Nächste Schritte (Reihenfolge)
1. 0.65.552 testen (12 Sprachen, Gegenprobe 551, betroffene Szenarien + TestRoutine T273/T287/T939/T970 schon angepasst, FULL), veröffentlichen.
2. NIEDRIG: ML-TIP1, TT-DOPPEL1, MV-RENDITE1, MV-LEER1, BK-ZAHL1, VK-TEXT1.
3. Vollscan-Speicher/Zeiten (LECK1 b) aus dem nächsten Upload im Bericht nennen.

## Offen beim Nutzer
- Freigabe UI_Watcher.lua (WA-KOPF1), B2.
- Frage im Bericht 550: CostPerPiece wirkt auch in Activity.lua/Learn.lua (Einstand zuerst) – gewünscht?

## Entscheide des Nutzers seit letztem Stand
- keine neuen (09:42 und 09:56 schon im letzten Stand).

## Wichtig zu wissen
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern.
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND TestRoutine.lua suchen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
