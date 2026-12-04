# Stand 04.12.2026 04:05 · Version 0.65.547 veröffentlicht und abgenommen; 0.65.523–0.65.547 abgenommen

## Gerade in Arbeit
- nichts Gebautes offen. FREMD-MAX umgesetzt bis auf B2 (braucht Freigabe SN-Dateien), B11 (GEHIRN-LEDGER, Beleg L4) und F2 (Entscheid Nutzer 04.12.).

## Nächste Schritte (Reihenfolge)
1. Repo beobachten (Abnahme 547, Aufträge). Bis 06:15 weiterarbeiten an offenen, nicht blockierten Punkten (offen-ahsentinel.txt durchsehen).
2. F2 (AHledger-Absatz Hauptwert) nach Entscheid des Nutzers 04.12. (Zahlen Supervisor: AHledger-Absatz 4,6× / 13× über eigener Messung).
3. GEHIRN-PLUS: Bau nach Start UP-AUSWERTUNG1 (Plan angenommen 21:05; F1 Hilfe-Fusszeile, F2 Sniper-Kaufgrenze verboten).

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger: Alter + Trend im Tooltip, Markt-Details "… weitere Zeile(n)", Plausibilitäts-Zeile nach Vollscan, Verkaufen-Fenster Ø7-Hinweise, Flip "≈",
  Expertenmodus Leiste 9 Knöpfe + "Unter Ø30", Buchhaltung Details "Ohne eigenen Preis", Entzaubern ≈ im Tooltip (grüne Ausrüstung ohne Materialpreise).
- F2-Entscheid; Freigabe SN-Dateien für B2 (Warnung im Sniper/Wächter-Fenster) – nur falls gewünscht.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 04:15: 547 abgenommen, Inventur der Nacht bestätigt – bis zu Entscheiden nichts bauen, was einen Entscheid vorwegnimmt).

## Wichtig zu wissen
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND in TestRoutine.lua (Addon) suchen.
- Test-Items ohne eigenen Preis: NACH FillMarket/Scan anlegen. Tooltip-Texte mit Beträgen: Anfang/Ende um den Betrag vergleichen.
- FULL: run_par.sh (PAR=2), allein; Arbeitsbaum auf ahs-tests-vorab. Container-Neustart möglich -> Lauf neu starten.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
