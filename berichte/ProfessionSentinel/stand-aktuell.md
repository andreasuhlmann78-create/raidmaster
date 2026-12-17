# Stand 17.12.2026 12:55 · Version 0.9.107 (announce), 0.9.101 (download), 0.9.108 in Arbeit

## Gerade in Arbeit
- 0.9.108 (PS-Repo, lokal, noch nicht gepusht): Rezeptdaten-Entwurf 10.12. (Branch entwurf-2026-12-10, e679ab5) per Vorspulen auf main;
  dazu PS-PIPE-DEDE1: neu pipeline/locale_check.py + Aufruf in pipeline/update.sh (Abbruch vor Data_*.lua, wenn deDE < 95 % der enUS-Zeilen),
  Test tests/test_locale_check.py (5 Fälle mit Gegenprobe), CHANGELOG EN/DE ergänzt.
- Tests 0.9.108: run_offline forever 271/302, era 252/302, retail 248/302, lua51 271/302 – je 0 Fehler; check_actions, Locale-Schlüssel,
  Lesbarkeit, yield-Prüfung, test_locale_check OK. Smoketest läuft (ca. 25 Min.).
- Nächste Aktion: nach Smoketest PS main pushen -> Release v0.9.108 -> Asset laden -> addon_check -> announce/ -> Bericht.

## Nächste Schritte (Reihenfolge)
1. 0.9.108 veröffentlichen (nur announce/), Bericht mit PS-PERF-T302-Beleg (siehe "Wichtig zu wissen") und PS-PIPE-DEDE1.
2. BP-2026-12-09-1 (MITTEL): Gunst-Rezepte – Reagenzien/Stufe bei offenem Berufsfenster aus dem Client lesen, mit Daten vergleichen,
   Abweichung -> Client-Werte anzeigen/rechnen + Diag-Zeile; Favor.lua Ruf/Stufe am Händler aus dem Client; Test 5 Gunst-Rezepte.
3. Nebenpunkte NIEDRIG: Kisten-Rechner (ns.Crates) nachmessen; Mooncloth Boots Quelle (Hinweis an Rezeptdaten-Aufgabe).
4. Ältere: PS-PERF-NB1 ("TEIL"-Protokoll vom Nutzer), PS-PERF-TSU1 b), PS-TQ1 a) mit echten Daten, MITTEL 2/4.
5. download/ nur nach "ANGENOMMEN" + "PS-DL frei" für genau die Version (gleiche Zip/md5, alte Zip entfernen).

## Offen beim Nutzer (nächster Spieltest)
- Marge im Berufsfenster (0.9.104), Preisspitze (0.9.105), AH-Vollscan (0.9.103), Magiestoffballen (0.9.102), "ledger (gebündelt n)"/"TEIL".
- 0.9.106/0.9.107: Lesbarkeit (grösserer Hinweis passt?), "Die Liste wird berechnet …", "(−126%)" nicht getrennt.
- Retail-Client: Interface 120107 bestätigen.

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33/12:35 (über Supervisor): Laptop-Wecker aus, keine neuen Wecker; weiterarbeiten bis zur Übergabe an den Nachfolger am PC;
  stand-aktuell nach jedem Schritt mit Pflicht-Abschnitt "Übergabe an den Nachfolger am PC"; in kleinen Schritten pushen.

## Übergabe an den Nachfolger am PC
- Version: 0.9.107 veröffentlicht (announce/), 0.9.108 siehe "Gerade in Arbeit" (liegt es nicht auf origin/main des PS-Repos, ist es nicht
  gemacht: dann entwurf-2026-12-10 per Vorspulen auf main holen und die Schritte oben wiederholen; entwurf-2026-12-09 NICHT zusammenführen).
- Wecker: PS braucht KEINE Wecker (kein Name, kein Abstand, kein Text).
- Repos/Ordner: andreasuhlmann78-create/ProfessionSentinel (Addon, Ordner ProfessionSentinel/, tests/, pipeline/), andreasuhlmann78-create/raidmaster
  (auftraege/ProfessionSentinel/, berichte/ProfessionSentinel/, announce/, download/, addon-check/, shared/), AHAnalyzerPro (nur lesen),
  goldsentinel-daten (echte SavedVariables für Messungen).
- Ablauf "repo": siehe raidmaster/CLAUDE.md und PS-CLAUDE.md; Release-Asset über gh api repos/<owner>/ProfessionSentinel/releases/tags/vX.
- Offen beim Nutzer: Liste oben.

## Wichtig zu wissen
- Tests brauchen pip lupa; Smoketest ~25–30 Min. (T309/T314 Attrappen-Grenzen in EXPECTED_FAIL).
- PS-PERF-T302 belegt nur Testaufbau: T302 ruft J.StepNow in einer Schleife im selben Testbild; im Spiel plant Jobs Step einmal je Bild
  (TimerAfter(0)). T313 53 ms: J.Add läuft nur in der Testroutine synchron (J.Sync -> UI.SyncRefresh), im Spiel als Aufgabe.
  T81: 25 ms mit Speicherbereinigung 16 MB im selben Bild (Gesamt 1472 ms in 2230 Bildern) – ob das im Spiel so vorkommt: Verdacht, zu messen.
- Jobs: kein pcall um J.Yield/J.Hand in Aufgaben (Lua 5.1); Aufräumen über opts.onFail.
- Rezeptdaten-Entwürfe = Branch entwurf-JJJJ-MM-TT; alte Entwurfs-Branches nur mit OK des Nutzers löschen.
