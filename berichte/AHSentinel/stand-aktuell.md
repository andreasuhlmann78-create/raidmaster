# Stand 03.12.2026 23:20 · Version 0.65.541 veröffentlicht (FREMD-MAX B5 Plausibilität + minBuyout-Anzeige, zur Prüfung); 0.65.523–0.65.540 abgenommen

## Gerade in Arbeit
- Kennzeilen @zeit/@funktion für tools/par_plan.py (angenommen 22:40): Kennzeile im Kommentarblock vor S.name; @funktion mit Uhr/Testroutine -> Abbruch;
  ohne Kennzeile grep wie bisher, unbekannt = zeit. Nur Testwerkzeug (kein Addon-Release nötig, Bericht an Supervisor).

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. Kennzeilen: par_plan.py + Test (tools), Fehltreffer prüfen und mit @funktion auszeichnen, Vergleich Plan alt/neu, Bericht.
2. FREMD-MAX B4, B3/B12, B9, B8 (Plan 19:55). F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12.
3. B5-Schwelle 0,5 festlegen, sobald Messung (Daten-Repo/Protokollzeilen) da ist.
4. GEHIRN-PLUS: Bau erst nach Start UP-AUSWERTUNG1 (Plan angenommen 21:05).

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter + Trend-Zeile im Tooltip; Markt-Details "… weitere Zeile(n)"; Protokollzeile "Plausibilität AHledger" nach Vollscan.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL: run_par.sh (Standard PAR=2), Gruppe zeit danach allein. Während des FULL KEINE anderen Lua-Läufe und scenarios_new.lua nicht ändern.
- Neue Tests während eines Laufs auf Branch ahs-tests-vorab; vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab.
- Protokoll (Diag) ist "neueste vorn"; T.scan läuft nicht über VS (für Vollscan-Ende VS:Start nehmen).
- Locale: Platzhalter-Reihenfolge muss dem Schlüssel folgen (Lua kennt kein %1$).
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
