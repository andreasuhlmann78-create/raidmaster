# Stand 04.12.2026 02:28 · Version 0.65.545 veröffentlicht (B8 Ansicht "Unter Ø30", zur Prüfung); 0.65.523–0.65.544 abgenommen

## Gerade in Arbeit
- 0.65.546 B4b (Variante B, angenommen 01:20): Fenster "Buchhaltung – Details" zwei graue Zeilen "Ohne eigenen Preis …" + "AHledger (Schätzung) …",
  Le:NoOwnPriceStock, Fenster 18 Zeilen. Kopie /tmp/claude-0/ahs546 (mit T723-Fix), Test scratchpad/s486.lua (noch nicht angehängt).
- 0.65.547 B10 (angenommen 01:20): D:DealValueShown + graue Tooltip-Zeile nur ohne eigenen Wert. Kopie /tmp/claude-0/ahs547 (auf 546 aufgebaut), Test scratchpad/s487.lua.

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 546: s486 anhängen, 12 Sprachen, Gegenprobe 545, Szenarien + TestRoutine (Details-Fenster), FULL allein, veröffentlichen.
2. 547: s487, Gegenprobe 546, Szenarien + TestRoutine (Tooltip), FULL, veröffentlichen.
3. F2 wartet auf Entscheid 04.12.; GEHIRN-PLUS nach Start UP-AUSWERTUNG1.

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter + Trend im Tooltip; Markt-Details "… weitere Zeile(n)"; Plausibilitäts-Zeile; Verkaufen-Fenster Ø7; Flip "≈"; Ansicht "Unter Ø30".

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 01:20: 544 abgenommen, B4b Variante B, B10 angenommen).

## Wichtig zu wissen
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND im Addon in TestRoutine.lua suchen (545: T723 übersehen, FULL fand es).
- FULL: run_par.sh (PAR=2). Während des FULL KEINE Lua-Läufe; Arbeitsbaum auf ahs-tests-vorab. Container-Neustart möglich -> Lauf neu starten.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
