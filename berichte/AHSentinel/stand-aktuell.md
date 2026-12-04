# Stand 04.12.2026 14:14 · Version 0.65.554 veröffentlicht (MV-RENDITE1 + BK-ZAHL1, zur Prüfung); 549–552 abgenommen; 553 zur Prüfung

## Gerade in Arbeit
- Spieltest 04.12.: alle Befunde umgesetzt (548–554). Nichts in Arbeit.

## Nächste Schritte (Reihenfolge)
1. Neue Aufträge abwarten/lesen (Repo alle 15 Min.). GEHIRN-PLUS erst nach Start UP-AUSWERTUNG1 (RaidMaster).
2. Wartet auf Nutzer/Daten: MV-GEIST1 (Bild /fstack), LECK1 b (Upload: Vollscan-Speicher/Zeiten), BK-ZAHL1 (a) am Bild gegenprüfen.
3. Vorschlag im Bericht 554: Auftrag "Übersetzungen nachziehen" (45–70 englische Werte je Übersetzung).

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
