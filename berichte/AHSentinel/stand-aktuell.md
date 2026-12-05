# Stand 05.12.2026 06:12 · Version 0.65.569 veröffentlicht (R4 Angebotsdruck + TOC-RETAIL1, zur Prüfung); bis 568 abgenommen · DAUERLAUF 24/7

## Gerade in Arbeit
- 0.65.570 R7 Rendite-Rang (/tmp/claude-0/ahs570, s513 im Scratchpad, 12 Sprachen grün) – Test anhängen, FULL, veröffentlichen.
- 0.65.571 KENNUNG-FOREVER1 gebaut (/tmp/claude-0/ahs571, s514 im Scratchpad, noch nicht gelaufen).

## Nächste Schritte (Reihenfolge)
1. 570 R7 -> 571 KENNUNG-FOREVER1 (HOCH).
2. ERA-REALM1 (HOCH): Scan-Sperre und letzter Scan je Markt statt db.lastScanTime je Client (44 Stellen); getAll-Sperre des Servers abfragen statt lokal sperren.
3. Hilfe-Fusszeile esES/ruRU (s478, 252 > 210 px) – kürzere Übersetzungen.
4. VS-RUCKEL2 (MITTEL): M2 eigene Rechenzeit je Bild (Portionen-Uhr); Era getAll 123 ms, Forever 70 ms, Retail 90 ms.
5. Prüfstein: 300 offene Fälle nach einem Scan – Auswahl prüfen. RETAIL-MARKT1 (MITTEL, zu MARKT-ALLE): Retail AH fraktionsübergreifend.
6. MARKT-ALLE nach Kennung; W4 Entwurf; GEHIRN Stufe 2 nach erster Parameterdatei.

## Offen beim Nutzer
- Messungen 05.12. geliefert (Feldbelege 3–5). ANN-DURCH1 im Spiel bestätigt.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- Sicherheits-Wecker: bisher nie eingreifen nötig.
- Release-Zip auf GitHub enthält zusätzlich Ordner-Einträge – Inhalt byte-gleich prüfen.
- s444 (Rezept-Index, 8 ms) und s272/T310 (8 ms) streuen um die Grenze – einzeln grün, NIEDRIG.
- MoP-Interface 50504 nicht gemessen (Verdacht, zu messen).
- pub.sh: Tests vorher auf ahs-tests-vorab committen. Während FULL keine Lua-Läufe, scenarios_new.lua nicht ändern.
- Paare mit gemeinsamem SIM_TMP: run_all.sh UND tools/par_plan.py (FOLLOW).
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
