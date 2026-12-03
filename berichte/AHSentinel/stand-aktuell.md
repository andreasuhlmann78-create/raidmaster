# Stand 03.12.2026 22:12 · Version 0.65.539 veröffentlicht (FREMD-TREND B1/B7, zur Prüfung); 0.65.523–0.65.538 abgenommen

## Gerade in Arbeit
- Befund Markt-Details 9 Zeilen: DetailLines kann 10 liefern (Preis, Menge, Trend, Preisleiter 2, Du, Einkauf Ø, Gelernt 2, Warteschlange) –
  Warteschlange fällt still weg. Szenario bauen, dann Lösung (überzählige Zeilen in den Tooltip wie ladderMore, "…" in Zeile 9).

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 0.65.540 Befund 9 Zeilen (Szenario, Gegenprobe 539, FULL: SHAPE_CHECK=1 FULL=1 bash run_par.sh <Kopie>, PAR=2 ist Standard).
2. FREMD-MAX B5 Scan-Plausibilität + Anzeige minBuyout nur wenn ≤ 3 × med7, sonst med7 (angenommen 22:05, gekennzeichnet).
3. Dann B4, B3/B12, B9, B8. F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12.
4. Vorschlag Zeit-Szenarien auszeichnen (@zeit/@funktion) – nach Annahme.
5. GEHIRN-PLUS: Plan angenommen 21:05 (F1 ja, F2 Sniper-Kaufgrenze verboten, Ln:LimitsShown getrennt); Bau erst nach Start UP-AUSWERTUNG1.

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter (Markt-Details/Tooltip/Hilfe/Einkaufsliste) und Trend-Zeile im Tooltip ansehen.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 22:05: B5-Vorschlag minBuyout angenommen; Regel FULL allein bekräftigt).

## Wichtig zu wissen
- FULL: run_par.sh (Standard PAR=2), Gruppe zeit danach allein. Während des FULL KEINE anderen Lua-Läufe.
- Neue Tests während eines Laufs auf Branch ahs-tests-vorab; vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab.
- run_all.sh/run_lib.sh/run_par.sh nie ändern, während ein Lauf läuft. Vor dem FULL ALLE Szenarien suchen, die betroffene Felder lesen.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
