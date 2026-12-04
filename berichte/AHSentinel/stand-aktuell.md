# Stand 04.12.2026 06:16 · Version 0.65.547 (abgenommen) · Durcharbeiten bis 06:15 beendet; 0.65.523–0.65.547 abgenommen

## Gerade in Arbeit
- nichts Gebautes offen. Arbeitskopie /home/claude/AHSentinel = 0.65.547 (= Zip, = origin/main). Tests auf origin/main (bis s487).

## Nächste Schritte (Reihenfolge)
1. Spieltests des Nutzers heute auswerten (Befunde HOCH gehen vor), Repo alle 15 Min. lesen.
2. B2 (Warnung im Sniper-/Wächter-/Einkauf-Fenster) nur nach Freigabe der SN-Dateien.
3. B11 (Gehirn-Prior aus AHledger) erst nach Beleg L4 (GEHIRN-LEDGER); L2 Paare/Tag belegen (Paare nur innerhalb einer Sitzung).
4. GEHIRN-PLUS: Bau nach Start UP-AUSWERTUNG1 (Plan angenommen 03.12. 21:05: Param.lua lesen + Rückfall, Prior nur Anzeige, Ln:LimitsShown).
5. B5-Schwelle 0,5 endgültig festlegen, sobald die Verteilung "eigene ÷ AHledger-Menge" aus Protokoll/Cloud da ist (normaler Scan 95,3 %).

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen.
- AHledger (0.65.538–547): Alter + Trend im Tooltip; Markt-Details "… weitere Zeile(n)"; Zeile "Plausibilität AHledger" im Protokoll nach Vollscan;
  Verkaufen-Fenster Ø7-Hinweise; Flip-Zeilen "≈"; Expertenmodus: Leiste 9 Knöpfe + "Unter Ø30"; Buchhaltung Details "Ohne eigenen Preis"
  (Fenster passt auf den Bildschirm?); Entzaubern ≈ im Tooltip (grüne Ausrüstung ohne Materialpreise).
- Freigabe SN-Dateien für B2 (nur falls gewünscht).

## Entscheide des Nutzers seit letztem Stand
- 04.12. 04:31 F2: "Dann sammeln wir erstmal Daten." AHledger-Absatz NICHT als Hauptwert; eigene Messung bleibt massgebend.

## Wichtig zu wissen
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND in TestRoutine.lua (Addon) suchen.
- Test-Items ohne eigenen Preis: NACH FillMarket/Scan anlegen. Tooltip-Texte mit Beträgen: Anfang/Ende um den Betrag vergleichen.
- FULL: run_par.sh (PAR=2, Kennzeilen @zeit/@funktion), allein; neue Tests auf Branch ahs-tests-vorab. Container-Neustart möglich -> Lauf neu.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
