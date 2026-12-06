# Stand 06.12.2026 09:17 · Version 0.65.594 veröffentlicht (Farm-Sitzung C) · 0.65.595 in Arbeit · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.595 /tmp/claude-0/ahs595: STARTPREISE1-Leser (Fremd F:StartDB/StartValue, MarketValueBlend(id,{start=true}) nur Tooltip/Markt-Details, Credits),
  FS:CostOwner (Reparatur genau einer Sitzung), SICHT-593a (p:FitInfo/InfoRoom), 593b (bg Alpha 1), 593d (TipHas), 593f (Absatz ohne "?", "98%").
  Tests scratchpad s556 s557 s558 s559 – noch nicht gelaufen. Bericht bericht595_entwurf.txt. list595 = list594.

## Nächste Schritte
1. 0.65.595 testen (mit UND ohne UI_REAL), 12 Sprachen, Gegenprobe 594, FULL, veröffentlichen.
2. SICHT-593c belegen (Spieldaten pc0612: sale-Einträge mit dev, qty, Stapel), 593e belegen (1c-Angebote: Gebot/Sofortkauf), FCGROUPS-ALLE1 Plan.
3. STARTPREISE1-Datei einbinden, sobald im Repo.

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
