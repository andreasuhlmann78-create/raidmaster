# Stand 04.12.2026 00:01 · Version 0.65.542 veröffentlicht (B4a/B3/B12 Verkaufen-Fenster, zur Prüfung); 0.65.523–0.65.541 abgenommen

## Gerade in Arbeit
- 0.65.543 FREMD-MAX B9: API.MaterialCost – Zutat ohne eigenen Preis -> AHledger Ø7 × Menge, source "ahledger" (nur API; Cr:BestUnit unverändert).
  Kopie /tmp/claude-0/ahs543, Test scratchpad/s483.lua (noch nicht angehängt). ProfessionSentinel über neuen Quellwert informieren (Bericht -> Supervisor).

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 0.65.543 B9: s483 anhängen + 12 Sprachen nicht nötig (keine Anzeige), Gegenprobe 542, Szenarien mit MaterialCost (s300, TestRoutine), FULL allein.
2. B8 Markt-Reiter Spalte/Filter "unter Ø30" (UI_MarketView, 12 Sprachen T750).
3. B4b Lagerwert: wartet auf Antwort zur Stelle (Plan im Bericht 542); ohne Antwort Tooltip der Lager-Zahl.
4. F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12. GEHIRN-PLUS: Bau nach Start UP-AUSWERTUNG1.

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter + Trend im Tooltip; Markt-Details "… weitere Zeile(n)"; Plausibilitäts-Zeile nach Vollscan; Verkaufen-Fenster Ø7-Hinweise.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 23:45: B5-Schwelle 50 % vorläufig passend, normaler Scan 95,3 %).

## Wichtig zu wissen
- FULL: run_par.sh (PAR=2), Kennzeilen @zeit/@funktion (tools/par_plan.py, Test tools/test_par_plan.py). Während des FULL KEINE Lua-Läufe.
- FULL mit dem Stand von ahs-tests-vorab im Arbeitsbaum laufen lassen (auf main fehlen neue Tests); vor pub.sh: checkout main, pull, merge --ff-only.
- Protokoll (Diag) "neueste vorn"; T.scan läuft nicht über VS (VS:Start nehmen). Locale-Platzhalter-Reihenfolge = Schlüssel.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
