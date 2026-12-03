# Stand 03.12.2026 23:23 · Version 0.65.541 veröffentlicht (FREMD-MAX B5 Plausibilität + minBuyout-Anzeige, zur Prüfung); 0.65.523–0.65.540 abgenommen

## Gerade in Arbeit
- FREMD-MAX B4 (nächster Punkt aus Plan 19:55) – Plan lesen, dann bauen. Kennzeilen erledigt (16d046d, Bericht, zur Prüfung).

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. FREMD-MAX B4, B3/B12, B9, B8 (Plan 19:55). F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12.
2. B5-Schwelle 0,5 festlegen, sobald Messung (Daten-Repo/Protokollzeilen) da ist.
3. GEHIRN-PLUS: Bau erst nach Start UP-AUSWERTUNG1 (Plan angenommen 21:05).

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter + Trend-Zeile im Tooltip; Markt-Details "… weitere Zeile(n)"; Protokollzeile "Plausibilität AHledger" nach Vollscan.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL: run_par.sh (Standard PAR=2), Gruppe zeit danach allein. Während des FULL KEINE anderen Lua-Läufe und scenarios_new.lua nicht ändern.
- Neue Tests während eines Laufs auf Branch ahs-tests-vorab; vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab.
- Kennzeilen: -- @zeit: / -- @funktion: <Grund> direkt vor S.name; @funktion mit Uhr -> par_plan Exit 2. Test: python3 tools/test_par_plan.py
- Protokoll (Diag) ist "neueste vorn"; T.scan läuft nicht über VS (für Vollscan-Ende VS:Start nehmen).
- Locale: Platzhalter-Reihenfolge muss dem Schlüssel folgen (Lua kennt kein %1$).
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
