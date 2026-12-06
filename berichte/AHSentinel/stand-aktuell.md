# Stand 06.12.2026 07:47 · Version 0.65.592 veröffentlicht (Farm-Sitzung A) · 0.65.593 (Teil B Live + Hinweise 591) gebaut, Tests vorbereitet · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.593 /tmp/claude-0/ahs593: UI_FarmLive.lua (neu, TOC nach UI_Ledger.lua -> auch in list593.txt!), FARM_TICK in FS:Activity, Knopf Live-Anzeige
  im Fenster Farmen; BK:Zone = "m<Karten-ID>", BK:ZoneName; Kampfende zählt ganz (combatSince). 13 Texte (loc593.json), CHANGELOG.
  Tests scratchpad s553.lua (Gebiet/Kampf), s554.lua (Live) – noch nicht gelaufen. Bericht bericht593_entwurf.txt.

## Nächste Schritte (Reihenfolge Supervisor 07:28: A, dann B, dann C)
1. 0.65.593 testen (mit UND WIRKLICH ohne UI_REAL – Variable ungesetzt, nicht leer), 12 Sprachen, Gegenprobe 592, FULL, veröffentlichen.
2. 0.65.594 Teil C: Verkaufsplan + Gebietsvergleich, d.oldZone je Karten-ID (freigegeben 07:28).
3. STARTPREISE1 (Plan im Repo; Datei fehlt noch).

## Offen beim Nutzer
- Nichts.

## Entscheide des Nutzers seit letztem Stand
- 07:20: Plan Farm-Sitzung A und Farmen je Gebiet bestätigt ("der Rest ist ok").

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft.
- "ohne UI_REAL" heisst Variable UNGESETZT (unset UI_REAL); "UI_REAL=" (leer) gilt in Lua als gesetzt.
- pub.sh macht git stash/pop: lokale Test-Änderungen VOR pub.sh committen, sonst landen sie im Release-Commit.
- Neue Addon-Datei -> auch in listNNN.txt eintragen. BK:Position gibt ZWEI Zahlen zurück (Menge, Kosten).
- Fc.GROUP_NAMES = Anzeigenamen, Schlüsselliste Fc.GROUP_KEYS. B1: nur e.m1 zählt.
- Entscheid 23:08: Gehirn-Text und Rechnungsfenster im Entwicklermodus sichtbar.
