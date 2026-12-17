# Stand 17.12.2026 15:03 · Version 0.9.110 (announce), 0.9.101 (download)

## Gerade in Arbeit
- Nichts offen im Code. 0.9.108, 0.9.109, 0.9.110 veröffentlicht (nur announce/), Addon-Prüfung je grün, Berichte abgelegt:
  2026-12-17-1337-version-0.9.108.txt (Rezeptdaten 10.12., Era-Marge-Detailzeile, PS-PIPE-DEDE1, PS-PERF-T302-Beleg),
  2026-12-17-1420-version-0.9.109.txt (BP-2026-12-09-1 Zutaten aus dem Berufsfenster, T318),
  2026-12-17-1458-version-0.9.110.txt (BP-2026-12-09-1 Fertigkeit/Ruf vom Händler-Tooltip, T319).
- 0.9.110: Release v0.9.110 (PS-Repo b374213), md5 e912dc1c…; PS-Repo main == origin/main.

## Nächste Schritte (Reihenfolge)
1. Prüfung der Prüf-Sitzung zu 0.9.108–0.9.110 abwarten, Befunde aus offen-professionsentinel.txt umsetzen (währenddessen weiter mit 2.–4.).
2. Nebenpunkte NIEDRIG: Kisten-Rechner (ns.Crates) nach dem Kisten-Stufen-Fix nachmessen (braucht Werte aus dem Spiel).
3. Ältere: PS-TQ1 a) mit echten Daten (goldsentinel-daten), MITTEL 2/4; PS-PERF-NB1 ("TEIL"-Protokoll vom Nutzer); PS-PERF-TSU1 b).
4. download/ nur nach "ANGENOMMEN" + "PS-DL frei" für genau die Version (gleiche Zip/md5, alte Zip entfernen).

## Offen beim Nutzer (nächster Spieltest)
- Classic Era: Marge-Detailzeile unter den Zutaten (0.9.108).
- WoW Forever: je Beruf Berufsfenster öffnen -> /ps protokoll "ZUTATEN" (0.9.109); beim Gunst-Händler -> "GUNST-STUFE" (0.9.110).
- Marge im Berufsfenster (0.9.104), Preisspitze (0.9.105), AH-Vollscan (0.9.103), Magiestoffballen (0.9.102), "ledger (gebündelt n)"/"TEIL".
- 0.9.106/0.9.107: Lesbarkeit, "Die Liste wird berechnet …", "(−126%)" nicht getrennt. Retail: Interface 120107.

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33/12:35 (über Supervisor): Laptop-Wecker aus, keine neuen Wecker; weiterarbeiten bis zur Übergabe an den Nachfolger am PC;
  stand-aktuell nach jedem Schritt mit Pflicht-Abschnitt "Übergabe an den Nachfolger am PC"; in kleinen Schritten pushen.

## Übergabe an den Nachfolger am PC
- Version: 0.9.110 veröffentlicht (announce/), download/ 0.9.101. Kein Code in Arbeit, nichts lokal ungepusht.
- Nächste Aktion: "repo"-Ablauf – raidmaster git pull --rebase, auftraege/ProfessionSentinel/offen-professionsentinel.txt lesen, umsetzen.
- Wecker: PS braucht KEINE Wecker (kein Name, kein Abstand, kein Text).
- Repos/Ordner: andreasuhlmann78-create/ProfessionSentinel (Ordner ProfessionSentinel/, tests/, pipeline/), andreasuhlmann78-create/raidmaster
  (auftraege/ProfessionSentinel/, berichte/ProfessionSentinel/, announce/, download/, addon-check/, shared/), AHAnalyzerPro (nur lesen),
  goldsentinel-daten (echte SavedVariables für Messungen).
- Ablauf "repo": raidmaster/CLAUDE.md und PS-CLAUDE.md; Release-Asset über gh api repos/<owner>/ProfessionSentinel/releases/tags/vX.
- Offen beim Nutzer: Liste oben.

## Wichtig zu wissen
- Tests: pip lupa; run_offline (forever/era/retail/--lua51), check_actions, gen_locale_keys, lesbarkeit_check, yield_check, api_check,
  test_locale_check, Smoketest ~25–30 Min. (T309/T314 Attrappen-Grenzen).
- ns.API: jede benutzte Client-Funktion MUSS in Core.lua API_GLOBALS/API_TABLES stehen (tests/api_check.py), sonst im Spiel nil.
- Testfälle, die eine Aufgabe mit Neuaufbau auslösen, ns.RefreshAll stubben (sonst wächst in T297 der Knoten-Pool).
- Client gewinnt: Zutaten (db.clientReagents, r.reagentsData), Fertigkeit/Ruf (db.favor.reqs, ri.reqData); enden von selbst mit neuen Daten.
- PS-PERF-T302/T313 nur Testaufbau (Bericht 0.9.108); T81-Speicherbereinigung: Verdacht, zu messen.
- Jobs: kein pcall um J.Yield/J.Hand in Aufgaben (Lua 5.1); Aufräumen über opts.onFail.
- Rezeptdaten-Entwürfe = Branch entwurf-JJJJ-MM-TT; alte Entwurfs-Branches nur mit OK des Nutzers löschen.
