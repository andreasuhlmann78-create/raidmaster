# Stand 06.12.2026 07:00 · Version 0.65.591 veröffentlicht (Farmen Gold/Std je Gebiet) · 0.65.592 (FARM-SITZUNG A) getestet, FULL folgt · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.592 /tmp/claude-0/ahs592: FarmSession.lua (neu, TOC nach Books.lua), Lose FIFO in Books.lua (LotTake/TrimLots, e.fs), Fenster Farmen
  (UI_Ledger UI:ShowFarm, Knopf neben Details, /ahs farm), Tooltip-Besitzer (Hinweis Abnahme 589). Tests s551 (25) und s552 (7) PASS, 12 Sprachen.
  list592.txt enthält FarmSession.lua. Bericht bericht592_entwurf.txt.

## Nächste Schritte (Reihenfolge VORRANG JETZT 01:40)
1. 0.65.592 FULL, bauen, veröffentlichen.
2. FARM-SITZUNG B (Live-Fenster) und C (Verkaufsplan, Vergleich) – erst Plan.
3. STARTPREISE1 (Plan im Repo; Datei fehlt noch).

## Offen beim Nutzer
- Nichts.

## Entscheide des Nutzers seit letztem Stand
- Keine neuen.

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft.
- Fc.GROUP_NAMES = Anzeigenamen (nicht überschreiben!), Schlüsselliste heisst Fc.GROUP_KEYS.
- Bau: vor dem Bauen find <Kopie> -name "*.orig" -o -name "*.rej". FULL nie mit &; während FULL keine Lua-Läufe, keine Änderung an scenarios_new.lua.
- Neue Addon-Datei -> auch in listNNN.txt (Zip-Liste) eintragen (592: FarmSession.lua).
- BK:Position gibt ZWEI Zahlen zurück (Menge, Kosten), keine Tabelle.
- B1: nur e.m1 (1:1) zählt. Sniper-Kauf -> A.sniperBought, UI_Buy p:DropSniperBought.
- Entscheid 23:08: Gehirn-Text und Rechnungsfenster im Entwicklermodus sichtbar.
