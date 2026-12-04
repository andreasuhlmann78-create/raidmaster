# Stand 04.12.2026 10:55 · Version 0.65.550 veröffentlicht (MW-WARN1 + SE-KOST1, zur Prüfung); 0.65.549 zur Prüfung; 0.65.548 abgenommen

## Gerade in Arbeit
- 0.65.551 AHS-CREDITS1: Kopie /tmp/claude-0/ahs551 gebaut (UI_Credits.lua, toc, 11 Locale-Schlüssel, Markt-Details kurz, Hilfe-Verweis, README).
  Test s491 + Anpassung s478/s480 vorbereitet (Scratchpad), noch nicht gelaufen.

## Nächste Schritte (Reihenfolge)
1. 0.65.551 testen (s491 12 Sprachen UI_REAL, Gegenprobe 550, s478/s2/smoke_all, FULL), veröffentlichen; Quellenliste im Bericht.
2. TT-LABEL1, MV-KOPF1 (+ MV-GEIST1 messen), dann NIEDRIG: ML-TIP1, TT-DOPPEL1, MV-RENDITE1, MV-LEER1, BK-ZAHL1, VK-TEXT1.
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
