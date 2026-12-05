# Stand 05.12.2026 23:05 · Version 0.65.583 veröffentlicht (S2d Maerkte.lua, S2a "?" ausserhalb Forever, SCAN-SPAET1) · 0.65.584 gebaut · DAUERLAUF 24/7

## Gerade in Arbeit
- 0.65.584 in /tmp/claude-0/ahs584 (= 583 + EK-GUENSTIG-ZUERST1 UI_Buy p:StableOrder sortiert+gruppiert; FILTER-BESCHRIFTUNG1 UI_Main EditBox
  SetKeepLabel; Gehirn-Text und Rechnungsfenster auch im Entwicklermodus aus (Fremd/UI_MarketView/Tooltip TT.showCalc); Auflage
  MA-ABBRUCH1-VERKAUFT Seller.lua (ownedQueryN/ownedAnswerN, verkauft -> kein Abbruch); Kopf-Tooltip "liegen"; AHL-STILL1 Kommentare/CHANGELOG).
- Tests: scratchpad s538.lua (s538–s541), Anpassungen patch_scen584.py (s530, s519 c, s526b). Bericht-Entwurf /tmp/claude-0/rel/bericht584_entwurf.txt.
- Nächster Schritt: Tests anhängen, 12 Sprachen, Gegenprobe 583, FULL, Build, Veröffentlichen.

## Nächste Schritte (Reihenfolge)
1. 0.65.584 fertig. 2. AHS-STARTPREISE1: Plan zuerst (wartet auf STARTPREISE1 von RaidMaster). 3. GEHIRN-BESSER1 (c) Fc:Group in SV mit Speicher-Messung.
4. AHS-KLEIN-576. 5. ALLES-TRACKEN (3)+(4). 6. FARM-SITZUNG.

## Offen beim Nutzer
- Freigabe SN-ZAEHLER1 2a–2d (Bericht 1737). Freigabe Einkauf-Liste nach Sniper-Kauf (Ledger.lua, Bericht 1716).

## Entscheide des Nutzers seit letztem Stand
- 22:21 Abmachungen mit AHledger nie im öffentlichen Repo, nur "Nutzung geklärt" (AHL-STILL1 umgesetzt: raidmaster-Commit + Code in 584).

## Wichtig zu wissen
- Bau: vor dem Bauen find <Kopie> -name "*.orig" -o -name "*.rej" (0.65.582 hatte UI_Auctions.lua.orig im GitHub-Release).
- s449_remember1_portionen schwankt (Grenze 8 ms; 582 und 583 messen 6.0–8.7 ms) – Messrauschen, im Bericht 583 vermerkt.
- FULL nie mit &; während FULL keine Lua-Läufe, keine Änderung an scenarios_new.lua.
- Live-Suche im Einkauf ist eine Browse-Abfrage mit Server-Sortierung Preis aufsteigend (Buy.lua Z. 30/463).
