# Stand 06.12.2026 16:22 · Version 0.65.600 veröffentlicht (Klickkauf in der Einkaufsliste) · SCHLÄFT (Entscheid Nutzer 16:13) bis "repo"

## Gerade in Arbeit
- Nichts. Sitzung schläft (Nutzung knapp). Keine Wecker. Weiter erst, wenn der Nutzer "repo" schreibt.

## Nächste Schritte (Reihenfolge)
1. Beim Aufwachen: git pull, auftraege/AHSentinel/offen-ahsentinel.txt lesen (Abnahmen 599/600, Antwort s478-Umstellung).
2. Startdatei (raidmaster/startpreise, ~21:40 CH) einbinden: toc vor Fremd.lua, Zip-Liste, Zip-Grösse messen.
3. Nach Uploads des Nutzers: HANDEL-Zeilen (596), ROH-1C (597), FCGROUPS (598), LISTE-KAUF (600) auswerten.

## Offen beim Nutzer
- Spieltest; CurseForge 18:00 nur nach seinem OK (download/ bleibt sonst wie es ist).
- 1 Verkauf + 1 Einkauf per Handelsfenster, Vollscan, Kaufen-Knopf einer Liste (Ware und Ausrüstung), dann Upload.

## Entscheide des Nutzers seit letztem Stand
- 16:11/16:12 CurseForge heute nur nach OK aus dem Spieltest. 16:13 AHS beendet die Arbeit und schläft bis "repo".
- 15:26 Supervisor: "nicht vor HANDEL1-Beleg" galt nur für den Bau -> 599 veröffentlicht.

## Wichtig zu wissen
- Kopien /tmp/claude-0/ahs599, ahs600 (= veröffentlicht). Neue Arbeit nur in neuer Kopie; während FULL keine Lua-Läufe.
- "ohne UI_REAL" = Variable ungesetzt. pub.sh: Tests vorher committen; läuft ein FULL in der Arbeitskopie -> pubwt.sh mit REPO=<Worktree>.
- Kauf im Sim nur mit Sim.hardware = true. Ware (Stapel > 1) = Commodity: Preis holen, dann bestätigen. Ledger-Quelle "buy", Herkunft Liste = via.
- Zeit-Tests (s264, s261, s272 T647) schwanken unter Last: allein nachmessen.
