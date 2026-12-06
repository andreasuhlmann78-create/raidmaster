# Stand 06.12.2026 08:30 · Version 0.65.593 veröffentlicht (Live-Anzeige, Karten-ID, Kampf) · 0.65.594 (Teil C) getestet, FULL folgt · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.594 /tmp/claude-0/ahs594: FarmSession FS:AHNet/Ways/SellPlan/PlanSession/Bulk/ZoneCompare, Fold mit d.oldZone; UI_Ledger Ansichten
  Sitzungen/Verkaufsplan/Gebiete (FarmPlanRows/FarmPlanOpen/FarmZoneRows), Fenster 520×596; 14 Texte (loc594.json); CHANGELOG.
  Test s555 (31) PASS mit/ohne UI_REAL, 12 Sprachen, Gegenprobe 593 FAIL; Bericht bericht594_entwurf.txt; list594 = list593.

## Nächste Schritte (Reihenfolge Supervisor 07:28: A, B, C – A/B veröffentlicht)
1. 0.65.594 FULL, bauen, veröffentlichen.
2. STARTPREISE1 (Plan im Repo; Datei fehlt noch); sonst nächster offener Punkt aus offen-ahsentinel.txt.

## Offen beim Nutzer
- Nichts.

## Entscheide des Nutzers seit letztem Stand
- 07:20: Plan Farm-Sitzung A und Farmen je Gebiet bestätigt ("der Rest ist ok"). 07:28 Supervisor: Pläne B/C freigegeben.

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft.
- "ohne UI_REAL" heisst Variable UNGESETZT (unset UI_REAL); "UI_REAL=" (leer) gilt in Lua als gesetzt.
- pub.sh macht git stash/pop: lokale Test-Änderungen VOR pub.sh committen, sonst landen sie im Release-Commit.
- Neue Addon-Datei -> auch in listNNN.txt eintragen. BK:Position gibt ZWEI Zahlen zurück (Menge, Kosten).
- Fc.GROUP_NAMES = Anzeigenamen, Schlüsselliste Fc.GROUP_KEYS. B1: nur e.m1 zählt.
- Entscheid 23:08: Gehirn-Text und Rechnungsfenster im Entwicklermodus sichtbar.
