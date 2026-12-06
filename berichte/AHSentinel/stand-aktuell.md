# Stand 06.12.2026 03:11 · Version 0.65.586 veröffentlicht (Fc:Group in SV) · 0.65.587 gebaut (VERKAUFSDAUER1) · DAUERLAUF 24/7, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.587 in /tmp/claude-0/ahs587 = 586 + VERKAUFSDAUER1: A:SellDuration/SellDurationText (AHAnalyzerPro.lua), UI_Sell Zeile "Verkauft in" (Hinweise 15 px
  tiefer, WARN_TOP y0-212), UI_Auctions Tooltip Dauer/"läuft vorher ab", Forecast Bericht "Dauer je Gruppe" (BIAS, Diag VERKAUFSDAUER), 6 Locale-Texte,
  CHANGELOG. Tests scratchpad s545.lua (s545/s546) – noch nicht gelaufen. Bericht-Entwurf fehlt noch.

## Nächste Schritte (Reihenfolge VORRANG JETZT 01:40)
1. 0.65.587 testen/veröffentlichen (Plan angenommen 02:35). 2. WANN-VERKAUFEN1 (Preisband/Dichte-Grenzen in Abnahme 02:35).
3. WANN-VERKAUFEN1 nach Modell 3 (07.12.) + Antwort Preisband/Dichte. 4. STARTPREISE1 (Plan im Repo; Datei fehlt noch). 5. AHS-KLEIN-576, ALLES-TRACKEN (3)+(4), FARM-SITZUNG.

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
