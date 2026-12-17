# Stand 17.12.2026 14:25 · Version 0.9.109 (announce), 0.9.101 (download), 0.9.110 in Arbeit

## Gerade in Arbeit
- 0.9.108 und 0.9.109 veröffentlicht (nur announce/), Addon-Prüfung grün. 0.9.109: Release v0.9.109 (PS 68d143b), md5 c7ea96b5…,
  Bericht 2026-12-17-1420-version-0.9.109.txt (BP-2026-12-09-1 Zutaten aus dem Berufsfenster, T318).
- 0.9.110 (PS-Repo main b374213, lokal, NOCH NICHT gepusht): BP-2026-12-09-1 Teil Favor.lua – Fertigkeit/Ruf eines Gunst-Rezepts aus dem
  Händler-Tooltip (ITEM_MIN_SKILL/ITEM_REQ_REPUTATION, FACTION_STANDING_LABELn), Client gewinnt (ri.rs/ri.fr, ri.reqData), db.favor.reqs,
  Diag "GUNST-STUFE", Aufgabe "haendler-stufen", T319. Tests: forever 273/305, era 254/305, retail 249/305, lua51 273/305 – 0 Fehler; yield OK.
  Smoketest läuft.
- Nächste Aktion: Smoketest fertig -> push main -> Release v0.9.110 -> Asset -> addon_check -> announce/ -> Bericht.

## Nächste Schritte (Reihenfolge)
1. 0.9.110 veröffentlichen (nur announce/), Bericht (ob Forever die Tooltip-Zeilen so zeigt: im Spiel zu messen, /ps protokoll "GUNST-STUFE").
2. BP-2026-12-10-2 (NIEDRIG): nur Hinweis, Zutaten beim nächsten Client-Vergleich (deckt 0.9.109 ab).
3. Nebenpunkte NIEDRIG: Kisten-Rechner (ns.Crates) nachmessen; Mooncloth Boots Quelle (Hinweis an Rezeptdaten-Aufgabe).
4. Ältere: PS-PERF-NB1 ("TEIL"-Protokoll vom Nutzer), PS-PERF-TSU1 b), PS-TQ1 a) mit echten Daten, MITTEL 2/4.
5. download/ nur nach "ANGENOMMEN" + "PS-DL frei" für genau die Version (gleiche Zip/md5, alte Zip entfernen).

## Offen beim Nutzer (nächster Spieltest)
- Classic Era: Marge-Detailzeile unter den Zutaten (0.9.108). Je Beruf Berufsfenster öffnen -> /ps protokoll "ZUTATEN" (0.9.109);
  beim Gunst-Händler -> "GUNST-STUFE" (0.9.110).
- Marge im Berufsfenster (0.9.104), Preisspitze (0.9.105), AH-Vollscan (0.9.103), Magiestoffballen (0.9.102), "ledger (gebündelt n)"/"TEIL".
- 0.9.106/0.9.107: Lesbarkeit, "Die Liste wird berechnet …", "(−126%)" nicht getrennt. Retail: Interface 120107.

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33/12:35 (über Supervisor): Laptop-Wecker aus, keine neuen Wecker; weiterarbeiten bis zur Übergabe an den Nachfolger am PC;
  stand-aktuell nach jedem Schritt mit Pflicht-Abschnitt "Übergabe an den Nachfolger am PC"; in kleinen Schritten pushen.

## Übergabe an den Nachfolger am PC
- Version: 0.9.109 veröffentlicht; 0.9.110 siehe oben. Liegt b374213 nicht auf origin/main des PS-Repos, ging der lokale Stand verloren:
  dann den Teil Favor.lua nach Bericht 0.9.109 Punkt "Weiter" und dieser Datei neu bauen (Favor.lua-Abschnitt, T319).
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
