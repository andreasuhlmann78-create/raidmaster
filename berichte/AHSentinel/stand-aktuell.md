# Stand 05.12.2026 23:53 · Version 0.65.584 veröffentlicht, 583+584 angenommen (00:40) (EK-GUENSTIG-ZUERST1, FILTER-BESCHRIFTUNG1, Auflage MA-ABBRUCH1-VERKAUFT, Kopf "liegen", AHL-STILL1) · DAUERLAUF 24/7

## Gerade in Arbeit
- Nichts offen an 0.65.584. Nächster Punkt aus der Reihenfolge unten.

## Nächste Schritte (Reihenfolge)
1. VERKAUFT1 B1-Messung (freigegeben Abnahme 582): je Rechnung daysLeft roh + arrived protokollieren, B1 nur aus 1:1-Bestätigungen.
1b. Einkauf-Liste blendet vom Sniper gekaufte Angebote aus (Ledger.lua, Bericht 1716) – freigegeben.
2. AHS-STARTPREISE1: Plan zuerst (Nachtrag 22:35: Startdatei darf AHledger-/Gehirn-Werte enthalten; wartet auf STARTPREISE1 von RaidMaster).
3. GEHIRN-BESSER1 (c) Fc:Group in SV mit Speicher-Messung. 4. AHS-KLEIN-576. 5. ALLES-TRACKEN (3)+(4). 6. FARM-SITZUNG.

## Offen beim Nutzer
- Nichts. (Klarstellung Supervisor 00:55: SN-ZAEHLER1 erledigt – keine Sniper-Änderung; Einkauf-Ausblenden nach Sniper-Kauf freigegeben.)

## Entscheide des Nutzers seit letztem Stand
- 23:08 Entwicklermodus: "Marktwert: Gehirn (x %)" und Fenster "Rechnung je Entzauberung" bleiben IM ENTWICKLERMODUS sichtbar (sonst nie).

## Wichtig zu wissen
- Bau: vor dem Bauen find <Kopie> -name "*.orig" -o -name "*.rej". list584.txt = Liste der Zip-Dateien.
- s449_remember1_portionen schwankt um die 8-ms-Grenze (582/583 6.0–8.7 ms) – Messrauschen, im Bericht 583.
- FULL nie mit &; während FULL keine Lua-Läufe, keine Änderung an scenarios_new.lua.
- Einkauf: p:StableOrder sortiert während der Suche jedes Mal und gruppiert je Item; Live-Suche = Browse mit Server-Sortierung Preis aufsteigend.
- Seller: Abbruch-Bestätigung über Liste nur mit ownedAnswerN >= c.listQueryN; verkauft -> "Nicht abgebrochen".
