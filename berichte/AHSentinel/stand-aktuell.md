# Stand 04.12.2026 12:38 · Version 0.65.552 veröffentlicht (TT-LABEL1 + MV-KOPF1, zur Prüfung); 549/550 abgenommen; 551 zur Prüfung

## Gerade in Arbeit
- 0.65.553 (NIEDRIG): ML-TIP1 (UI:Table t.hoverRow, Tooltip nach Render neu), TT-DOPPEL1 (Tooltip vendorShown), MV-LEER1 (ClearDetail ohne Balken,
  Hinweis), VK-TEXT1 (p:SetDurWhy mit Kürzung + Tooltip). Kopie /tmp/claude-0/ahs553 gebaut; Test s494 + patch_tests553.py im Scratchpad.

## Nächste Schritte (Reihenfolge)
1. 0.65.553 testen (12 Sprachen, Gegenprobe 552, betroffene Szenarien, FULL), veröffentlichen.
2. 0.65.554: MV-RENDITE1 (Satz "Gewinn X aus Y Einsatz (Verkauf ca. N Tage)", Spalte "Zahl" benennen), BK-ZAHL1 (Rendite 26 %/+25 %, Eingesetzt mit/ohne Gebühren).
3. Vollscan-Speicher/Zeiten (LECK1 b) aus dem nächsten Upload im Bericht nennen.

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
