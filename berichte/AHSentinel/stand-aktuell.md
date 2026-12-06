# Stand 06.12.2026 03:56 · Version 0.65.587 veröffentlicht (VERKAUFSDAUER1) · 0.65.588 gebaut (WANN-VERKAUFEN1) · DAUERLAUF 24/7, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.588 in /tmp/claude-0/ahs588 = 587 + WANN-VERKAUFEN1: Param.lua P:Prognose/BandKey/PrognoseSicher/SellTiming/SellTimingText, Messung WannNote
  (beim Einstellen, UI_Sell Post) / WannEval (nach SCAN_FINISHED) / WannReport (Fc:Report), db.wannLog (DB_SHAPE); Hinweis Rang 4 im Verkaufen und
  Tooltip Meine Auktionen; 2 Locale-Texte; CHANGELOG. Test scratchpad s547.lua – noch nicht gelaufen. Bericht-Entwurf fehlt.

## Nächste Schritte (Reihenfolge VORRANG JETZT 01:40)
1. 0.65.588 testen/veröffentlichen (WANN-VERKAUFEN1, Anzeige erst mit prognose aus Modell 3 am 07.12.).
2. STARTPREISE1 (Plan im Repo; Datei fehlt noch). 3. AHS-KLEIN-576, ALLES-TRACKEN (3)+(4), FARM-SITZUNG.

## Offen beim Nutzer
- Nichts.

## Entscheide des Nutzers seit letztem Stand
- 01:37/01:40 Vorrang AHS, Dauerlauf, Selbst-Wecker alle 15 Min. (Supervisor-Einträge).

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft (01:30 passiert, FULL neu gestartet).
- Fc.GROUP_NAMES = Anzeigenamen (nicht überschreiben!), Schlüsselliste heisst Fc.GROUP_KEYS.
- Bau: vor dem Bauen find <Kopie> -name "*.orig" -o -name "*.rej". FULL nie mit &; während FULL keine Lua-Läufe, keine Änderung an scenarios_new.lua.
- B1: nur e.m1 (1:1) zählt; Protokoll B1-MESSUNG ohne Entwicklermodus. Sniper-Kauf -> A.sniperBought, UI_Buy p:DropSniperBought.
- Entscheid 23:08: Gehirn-Text und Rechnungsfenster im Entwicklermodus sichtbar.
