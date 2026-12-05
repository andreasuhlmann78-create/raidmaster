# Stand 05.12.2026 04:30 · Version 0.65.567 veröffentlicht (R2 Ausreisser, zur Prüfung); bis 566 abgenommen · DAUERLAUF 24/7

## Gerade in Arbeit
- 0.65.568 R1 Absturz-Sperre (/tmp/claude-0/ahs568, Test s510 im Scratchpad) – 12 Sprachen, Gegenprobe, FULL.
- 0.65.569 R4 Angebotsdruck gebaut (/tmp/claude-0/ahs569, Test s512 im Scratchpad, Bericht-Entwurf fertig) – nach 568.

## Nächste Schritte (Reihenfolge Abnahme Plan 00:50, DIAG-DEV2 eingeschoben)
1. R1 (568) -> R4 (569). R7 Rendite: FRAGE an den Supervisor 03:52 (berichte 2026-12-05-0352-frage-r7-rendite.txt) – erst nach Antwort.
2. MARKT-ALLE wartet auf abgestimmte Kennung; W4 Entwurf auf Zweig ahs-entwurf-w4; GEHIRN Stufe 2 nach erster Parameterdatei.
3. NIEDRIG: Vollscan-Ruckeln T458/T459 (Messung im Spiel), s272/T310 beobachten.

## Offen beim Nutzer
- Messung 05.12. mit /ahs messen (Anleitung im Bericht 558; ab 566 Messzeilen auch ohne Entwicklermodus in /ahs diag). B2.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- Sicherheits-Wecker: bisher nie eingreifen nötig.
- Release-Zip auf GitHub enthält zusätzlich Ordner-Einträge (Workflow) – Inhalt der Dateien byte-gleich prüfen, nicht cmp des Zips.
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern; keine Lua-Läufe.
- Paare mit gemeinsamem SIM_TMP: run_all.sh UND tools/par_plan.py (FOLLOW) eintragen.
- 566: Diag NODEV_KINDS getrennt in A.db.diagNoDev (je 10). 565: Job kern:band30 niedrige Stufe (A.LOW_JOBS).
- R4: nur vollständige Scans (A:FullScanTimes), Tages-Mittel, ANGEBOT_MIN 10 = Annahme.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
