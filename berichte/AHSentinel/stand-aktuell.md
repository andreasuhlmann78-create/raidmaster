# Stand 11.12.2026 22:11 · Version 0.65.640 veröffentlicht (EK-LIVE1 Umbau a/b/c, FULL 910/2 [s647/s648 = FARM], Zip db5cb7b8)

## Gerade in Arbeit
- EK-LIVE1 (HOCH, Vorrang, Entscheid Nutzer 20:51; Freigabe Buy.lua + UI_Buy.lua; Sniper/Wächter NICHT anfassen).
- 0.65.641 EK-LIVE1 Punkt 13 (Verfügbar = Stück zum Preis, grau Gesamtmenge): Patch gb/pek3.py + loc641.json vorbereitet.

## Nächste Schritte (Reihenfolge)
1. 0.65.641 Punkt 13 bauen, Test (Liste "31 zu 7s99" = erste Detailzeile) + Gegenprobe, FULL, veröffentlichen.
2. Messwerte EINKAUF-ZEIT aus dem Upload (Spiel: iLvl 46–50 grün, 31–35 grün, Rüstung ohne Filter, Name) -> Plan (d) Sortierung/Vorfilter an Supervisor, dann bauen; (e) Name exakt.
3. Danach (Reihenfolge Nutzer 21:36): DE-UEBERSICHT1 (Plan zuerst) -> TT-PROZENT1 -> FEHLBESTAND-DE1 -> FARM (am 08.12. gebaut: ahsFARM_a/_b, gb/p639a.py, p640a.py, loc639/640.json, Tests s647/s648; neu auf die dann neueste Version).
4. Danach SALVAGER1, VERKAUFSZEIT1, BP-Punkte, GOLDBILANZ1, Händlerpreis-Widerspruch (offen-ahsentinel.txt).

## Offen beim Nutzer
- CurseForge: 0.65.638 NICHT hochgeladen; Entscheid 21:37 "nein, sicher nicht" -> revert a6a3895b, download/ wieder 0.65.486 (md5 a19a8750), CF-Lauf "nichts zu tun".
- Spiel: 4 Einkauf-Suchen mit 0.65.639 für die Messung. Spieltest 6–12 offen.

## Entscheide des Nutzers seit letztem Stand
- 11.12. 20:16 CF 0.65.638 sofort; 20:37/20:38/20:40 EK-LIVE1 (nur Live-Preise, schnellster Weg, günstigstes zuerst, breite Suche gleich schnell); 20:42 "nicht den push sondern den Auftrag";
  20:51 Suche Vorrang, Freigabe Buy.lua/UI_Buy.lua, Sniper/Wächter unberührt; 21:20/21:23 TT-PROZENT1; 21:33/21:34 DE-UEBERSICHT1 (ab 20 Stück); 21:35 Punkt 13 Menge zum Preis; 21:36 Reihenfolge; 21:37 kein CF-Upload.

## Wichtig zu wissen
- FULL nur mit run_in_background + timeout 7200000; vorher /tmp/tmp.* löschen; danach Läufe = PLAN und "No space" = 0 prüfen.
- Altes AH (Forever): Seiten nicht nach Preis (Verdacht, Messung läuft), Sperre ~3 s je Seite, Einkauf holt höchstens 20 Seiten.
- Startdatei unverändert (md5 7594111d). Seller.lua unverändert.
