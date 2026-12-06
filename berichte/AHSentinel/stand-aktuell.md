# Stand 06.12.2026 04:40 · Version 0.65.588 veröffentlicht (WANN-VERKAUFEN1) · 0.65.589 (KLEIN-576) und 0.65.590 (ALLES-TRACKEN 3A+4) gebaut · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.589 /tmp/claude-0/ahs589 (= 588 + KLEIN-576: UI_Main AddCutCells bei onHover anhängen statt löschen; SellOutlook-Stempel mit Ln.factorCache.key
  und lastCorr; UI_MarketView feste zweite Sortierschlüssel itemID). Test scratchpad s548.lua – noch nicht gelaufen.
- 0.65.590 /tmp/claude-0/ahs590 (= 589 + BK:GoldParts Kupfer genau, Details-Zeile "Dein Gold" statt "Gold aus dem Spiel", Lager "ohne Einkauf"
  BK.stockFarm, 4 Locale-Texte). Tests scratchpad s549.lua + patch_scen590.py (s523 n). Plan B (Farmen je Gebiet) wartet auf Freigabe.

## Nächste Schritte (Reihenfolge VORRANG JETZT 01:40)
1. 0.65.589, dann 0.65.590 testen/veröffentlichen. Plan B ALLES-TRACKEN nach Freigabe.
2. STARTPREISE1 (Plan im Repo; Datei fehlt noch). 3. FARM-SITZUNG.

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
