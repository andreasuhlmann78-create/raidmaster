# Stand 06.12.2026 02:26 · Version 0.65.585 veröffentlicht (EK-SNIPER-WEG1, VERKAUFT1-B1 Messung nur 1:1) · 0.65.586 gebaut (Fc:Group in SV) · DAUERLAUF 24/7, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.586 in /tmp/claude-0/ahs586 = 585 + Forecast.lua Fc:LoadGroups/SaveGroups (AHSentinelDB.fcGroups = { v=1, t, n, s = {gruppe = "id,id,…"} }),
  PLAYER_LOGOUT schreibt, DB_SHAPE fcGroups; CHANGELOG 586. Test s544 in scratchpad s542.lua (noch nicht angehängt/gelaufen).
  Messung (echte IDs 9'224): SV ca. 54 KB, Laden 3,3 ms, Zwischenspeicher +640 KB, Speichern 4,7 ms (Nachbau; im Spiel Verdacht, zu messen).

## Nächste Schritte (Reihenfolge VORRANG JETZT 01:40)
1. 0.65.586 testen/veröffentlichen. 2. VERKAUFSDAUER1 1(a)–(d) als 0.65.587 (Plan im Repo, wartet auf Freigabe; Zeile unter "Verkaufschance" in UI_Sell).
3. WANN-VERKAUFEN1 nach Modell 3 (07.12.) + Antwort Preisband/Dichte. 4. STARTPREISE1 (Plan im Repo; Datei fehlt noch). 5. AHS-KLEIN-576, ALLES-TRACKEN (3)+(4), FARM-SITZUNG.

## Offen beim Nutzer
- Nichts.

## Entscheide des Nutzers seit letztem Stand
- 01:37/01:40 Vorrang AHS, Dauerlauf, Selbst-Wecker alle 15 Min. (Supervisor-Einträge).

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft (01:30 passiert, FULL neu gestartet).
- Bau: vor dem Bauen find <Kopie> -name "*.orig" -o -name "*.rej". FULL nie mit &; während FULL keine Lua-Läufe, keine Änderung an scenarios_new.lua.
- B1: nur e.m1 (1:1) zählt; Protokoll B1-MESSUNG ohne Entwicklermodus. Sniper-Kauf -> A.sniperBought, UI_Buy p:DropSniperBought.
- Entscheid 23:08: Gehirn-Text und Rechnungsfenster im Entwicklermodus sichtbar.
