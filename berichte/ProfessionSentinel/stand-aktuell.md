# Stand 17.12.2026 13:43 · Version 0.9.108 (announce), 0.9.101 (download), 0.9.109 in Arbeit

## Gerade in Arbeit
- 0.9.108 veröffentlicht (nur announce/): Release v0.9.108 (PS-Repo f68841f), md5 1815d45d…, addon_check OK, Workflow Addon-Prüfung grün.
  Bericht 2026-12-17-1337-version-0.9.108.txt (Rezeptdaten 10.12., Era-Marge-Detailzeile, PS-PIPE-DEDE1, PS-PERF-T302-Beleg).
- 0.9.109 (PS-Repo main 68d143b, lokal, NOCH NICHT gepusht): BP-2026-12-09-1 Zutaten aus dem Berufsfenster gewinnen bei Gunst-/Ruf-Rezepten
  (Scan.lua: Scan.ApplyClientReagents/LoadClientReagents/QueueReagentCheck, db.clientReagents, Tooltip-Zeile TT_REAGENTS_CLIENT, T318).
  run_offline forever 272/304, era 254/304, retail 249/304, lua51 272/304 – 0 Fehler; yield OK; api_check OK. Smoketest läuft.
- Nächste Aktion: Smoketest fertig -> push main -> Release v0.9.109 -> Asset -> addon_check -> announce/ -> Bericht.

## Nächste Schritte (Reihenfolge)
1. 0.9.109 veröffentlichen (nur announce/), Bericht.
2. BP-2026-12-09-1 Teil Favor.lua (0.9.110): am Händler Ruf-Anforderung und Fertigkeit des Rezepts aus dem Client lesen (Tooltip-Zeilen
   ITEM_REQ_REPUTATION / ITEM_REQ_SKILL), Abweichung -> Client gewinnt + Diag-Zeile; Test mit Gegenprobe. Ob Forever die Zeilen so zeigt: zu messen.
3. Nebenpunkte NIEDRIG: Kisten-Rechner (ns.Crates) nachmessen; Mooncloth Boots Quelle (Hinweis an Rezeptdaten-Aufgabe).
4. Ältere: PS-PERF-NB1 ("TEIL"-Protokoll vom Nutzer), PS-PERF-TSU1 b), PS-TQ1 a) mit echten Daten, MITTEL 2/4.
5. download/ nur nach "ANGENOMMEN" + "PS-DL frei" für genau die Version (gleiche Zip/md5, alte Zip entfernen).

## Offen beim Nutzer (nächster Spieltest)
- Classic Era: Marge-Detailzeile unter den Zutaten (0.9.108). Gunst-Rezept mit geänderten Zutaten: Tooltip "Zutaten wie im Berufsfenster" (0.9.109).
- Marge im Berufsfenster (0.9.104), Preisspitze (0.9.105), AH-Vollscan (0.9.103), Magiestoffballen (0.9.102), "ledger (gebündelt n)"/"TEIL".
- 0.9.106/0.9.107: Lesbarkeit, "Die Liste wird berechnet …", "(−126%)" nicht getrennt. Retail: Interface 120107.

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33/12:35 (über Supervisor): Laptop-Wecker aus, keine neuen Wecker; weiterarbeiten bis zur Übergabe an den Nachfolger am PC;
  stand-aktuell nach jedem Schritt mit Pflicht-Abschnitt "Übergabe an den Nachfolger am PC"; in kleinen Schritten pushen.

## Übergabe an den Nachfolger am PC
- Version: 0.9.108 veröffentlicht; 0.9.109 siehe oben. Liegt 68d143b nicht auf origin/main des PS-Repos, ging der lokale Stand verloren:
  dann BP-2026-12-09-1 nach Bericht 0.9.108 Punkt "Weiter" und dieser Datei neu bauen (Scan.lua-Abschnitt, T318).
- Wecker: PS braucht KEINE Wecker (kein Name, kein Abstand, kein Text).
- Repos/Ordner: andreasuhlmann78-create/ProfessionSentinel (Ordner ProfessionSentinel/, tests/, pipeline/), andreasuhlmann78-create/raidmaster
  (auftraege/ProfessionSentinel/, berichte/ProfessionSentinel/, announce/, download/, addon-check/, shared/), AHAnalyzerPro (nur lesen),
  goldsentinel-daten (echte SavedVariables für Messungen).
- Ablauf "repo": raidmaster/CLAUDE.md und PS-CLAUDE.md; Release-Asset über gh api repos/<owner>/ProfessionSentinel/releases/tags/vX.
- Offen beim Nutzer: Liste oben.

## Wichtig zu wissen
- Tests: pip lupa; run_offline (forever/era/retail/--lua51), check_actions, gen_locale_keys, lesbarkeit_check, yield_check, api_check (neu),
  test_locale_check (neu), Smoketest ~25–30 Min. (T309/T314 Attrappen-Grenzen).
- ns.API: jede benutzte Client-Funktion MUSS in Core.lua API_GLOBALS/API_TABLES stehen (tests/api_check.py), sonst im Spiel nil.
- PS-PERF-T302/T313 nur Testaufbau (belegt im Bericht 0.9.108); T81-Speicherbereinigung: Verdacht, zu messen.
- Jobs: kein pcall um J.Yield/J.Hand in Aufgaben (Lua 5.1); Aufräumen über opts.onFail.
- Rezeptdaten-Entwürfe = Branch entwurf-JJJJ-MM-TT; alte Entwurfs-Branches nur mit OK des Nutzers löschen.
