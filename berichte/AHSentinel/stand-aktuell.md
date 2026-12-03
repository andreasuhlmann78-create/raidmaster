# Stand 03.12.2026 21:34 · Version 0.65.538 veröffentlicht (FREMD-MAX Punkt 1 Nennung/Alter, zur Prüfung); 0.65.523–0.65.537 abgenommen

## Gerade in Arbeit
- 0.65.539 FREMD-TREND (B1/B7): F:Trend/F:TrendText (Fremd.lua), Tooltip-Zeile "Trend: Ø7 · Ø30, fallend · jetzt −20 % zu Ø7 · Lage 20 %",
  Markt-Details Kurzform ohne eigenen Verlauf + ganzer Text im Detail-Tooltip; Aufräumen 2 alte Locale-Schlüssel. Kopie /tmp/claude-0/ahs539,
  Test s479_fremd_trend (Branch ahs-tests-vorab). Offen: Breite frFR/esES/esMX Kurzform (kürzere Richtungswörter eingebaut, neu messen).

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 0.65.539 Trends: s479 in 12 Sprachen (UI_REAL), Gegenprobe 538, FULL geteilt allein, veröffentlichen. Dazu (Supervisor 21:35): PAR=2 Standard in
   run_par.sh mit Kommentar; Vorschlag Zeit-Szenarien sauber auszeichnen statt grep (Fehltreffer wie s477 "81 ms").
2. Befund 9-Zeilen Markt-Details (DetailLines kann 10 liefern, letzte fällt weg) – in einem Szenario belegen, Lösung vorschlagen.
3. FREMD-MAX B5 Scan-Plausibilität, dann B4, B3/B12, B9, B8. F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12.
4. GEHIRN-PLUS: Plan angenommen 21:05 (F1 ja, F2 Sniper-Kaufgrenze verboten, Ln:LimitsShown getrennt); Bau erst nach Start UP-AUSWERTUNG1.

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter in Markt-Details/Tooltip/Hilfe/Einkaufsliste ansehen.

## Entscheide des Nutzers seit letztem Stand
- (Supervisor 21:35) PAR=2 auf 2 Kernen erlaubt, run_par.sh für jeden FULL.
- (über Supervisor 21:05) GEHIRN-PLUS F1 ja: Hilfe-Fusszeile nennt "Parameter aus AHledger + eigenen Scans (Cloud)"; F2 Prior/Parameter für die
  Sniper-Kaufgrenze VERBOTEN.

## Wichtig zu wissen
- Stichprobe 13758: eigene Leiter belegt 11–16c Stückpreise (über 2'000 Stück) – kein Fehler bei uns; AHledger minBuyout 914c ≈ 25× med7 (Verdacht, zu messen).
- FULL geteilt (run_par.sh, PAR=2): während des Laufs KEINE anderen Lua-Läufe (21:08–21:11 am 03.12. passiert -> Zeit-Rote einzeln allein wiederholen).
- Neue Tests während eines Laufs auf Branch ahs-tests-vorab; vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab.
- run_all.sh/run_lib.sh/run_par.sh nie ändern, während ein Lauf läuft. Vor dem FULL ALLE Szenarien suchen, die betroffene Felder lesen.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
