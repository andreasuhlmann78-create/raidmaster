# Stand 06.12.2026 05:27 · Version 0.65.589 veröffentlicht (KLEIN-576) · 0.65.590 (Gold-Zerlegung, Lager ohne Einkauf) und 0.65.591 (Farmen je Gebiet) gebaut · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.590 /tmp/claude-0/ahs590: BK:GoldParts, Details "Dein Gold", BK.stockFarm; Tests scratchpad s549.lua + patch_scen590.py; Bericht bericht590_entwurf.txt.
- 0.65.591 /tmp/claude-0/ahs591: BK:FarmNote/FarmRates (FARM_IDLE_S 300, FARM_MIN_S 600), db.books.farm, Details-Zeile Farmen + Tooltip (22 Zeilen, 588 hoch),
  7 Locale-Texte; Test scratchpad s550.lua; Bericht bericht591_entwurf.txt.

## Nächste Schritte (Reihenfolge VORRANG JETZT 01:40)
1. 0.65.590, dann 0.65.591 testen/veröffentlichen (B freigegeben 04:45).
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
