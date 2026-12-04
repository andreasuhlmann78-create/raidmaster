# Stand 04.12.2026 03:01 · Version 0.65.546 veröffentlicht (B4b Lager ohne eigenen Preis im Details-Fenster, zur Prüfung); 0.65.523–0.65.545 abgenommen

## Gerade in Arbeit
- 0.65.547 B10 (angenommen 01:20): D:DealValueShown + graue Tooltip-Zeile "Entzaubern ≈ X (Material aus AHledger, vor N) – nur Schätzung" nur ohne
  eigenen Wert. Kopie /tmp/claude-0/ahs547 (Basis 546 + B10), Test scratchpad/s487.lua.

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 547: Basis auf 546 abgleichen (CHANGELOG 546), s487, Gegenprobe 546, Szenarien + TestRoutine (Tooltip), FULL allein, veröffentlichen.
2. Danach: F2 wartet auf Entscheid 04.12.; GEHIRN-PLUS nach Start UP-AUSWERTUNG1; FREMD-MAX B2 nur mit Freigabe SN-Dateien.

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter + Trend im Tooltip; Markt-Details "… weitere Zeile(n)"; Plausibilitäts-Zeile; Verkaufen-Fenster Ø7; Flip "≈";
  Expertenmodus: Leiste mit 9 Knöpfen + "Unter Ø30"; Buchhaltung Details: Zeilen "Ohne eigenen Preis".

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 03:05: 545 abgenommen, Regel "TestRoutine.lua vor dem FULL durchsuchen" bestätigt).

## Wichtig zu wissen
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND in TestRoutine.lua (Addon) suchen.
- Test-Items, die keinen eigenen Preis haben sollen: NACH FillMarket/Scan anlegen.
- FULL: run_par.sh (PAR=2). Während des FULL KEINE Lua-Läufe; Arbeitsbaum auf ahs-tests-vorab. Container-Neustart möglich -> Lauf neu starten.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
