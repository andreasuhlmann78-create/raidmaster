# Stand 03.12.2026 22:47 · Version 0.65.540 veröffentlicht (Markt-Details mehr als 9 Zeilen, zur Prüfung); 0.65.523–0.65.539 abgenommen

## Gerade in Arbeit
- 0.65.541 FREMD-MAX B5: Vollscan-Plausibilität gegen AHledger-Menge (VS:PlausiFremd, Protokoll immer, Hinweis unter 50 % = VORLÄUFIG, zu messen)
  + Anzeige minBuyout nur ≤ 3 × Ø7, sonst "Ø7 X" + "Angebot unplausibel" (F:ShownPrice, angenommen 22:05). Kopie /tmp/claude-0/ahs541,
  Test scratchpad/s481.lua (noch nicht angehängt/ausgeführt).

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 0.65.541 B5: s481 anhängen, 12 Sprachen, Gegenprobe 540, alle Szenarien mit Vollscan-Ende/Fremd-Tooltip, FULL allein (run_par.sh), veröffentlichen.
2. Kennzeilen @zeit/@funktion für par_plan (angenommen 22:40): grep nur Rückfall, unbekannt = zeit, Test gegen Uhr in @funktion.
3. FREMD-MAX B4, B3/B12, B9, B8. F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12.
4. GEHIRN-PLUS: Bau erst nach Start UP-AUSWERTUNG1 (Plan angenommen 21:05).

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter + Trend-Zeile im Tooltip; Markt-Details "… weitere Zeile(n)".

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 22:40: Kennzeilen-Vorschlag und 9-Zeilen-Lösung angenommen).

## Wichtig zu wissen
- FULL: run_par.sh (Standard PAR=2), Gruppe zeit danach allein. Während des FULL KEINE anderen Lua-Läufe und scenarios_new.lua nicht ändern.
- Neue Tests während eines Laufs auf Branch ahs-tests-vorab; vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab.
- Locale: Platzhalter-Reihenfolge muss dem Schlüssel folgen (Lua kennt kein %1$) – bei koKR/zhCN/zhTW prüfen.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
