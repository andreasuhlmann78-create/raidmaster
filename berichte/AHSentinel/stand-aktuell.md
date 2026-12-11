# Stand 11.12.2026 21:31 · Version 0.65.639 veröffentlicht (EK-LIVE1 Messversion, FULL 909/2 [s647/s648 = FARM], Zip eeb114fb)

## Gerade in Arbeit
- EK-LIVE1 (HOCH, Vorrang, Entscheid Nutzer 20:51; Freigabe Buy.lua + UI_Buy.lua; Sniper/Wächter NICHT anfassen).
- 0.65.640 Umbau (a) nur Live-Zeilen, (b) kein stilles Ausblenden nach Sniper-Kauf, (c) Zwischenspeicher 30 s: Patch gb/pek2.py vorbereitet, noch nicht gebaut/getestet.

## Nächste Schritte (Reihenfolge)
1. 0.65.640 (pek2.py auf Kopie 639): betroffene Tests (Scan-Zeilen, SNIPER-WEG1, Cache 180 s) an den Entscheid anpassen, neue Tests (14s40 -> 17s live; Sniper-Kauf bleibt sichtbar;
   alter Scan ohne Live-Treffer -> kein Preis), Sniper-/Wächter-Szenarien vorher/nachher gleich, FULL, veröffentlichen.
2. Messwerte EINKAUF-ZEIT aus dem Upload (Spiel: iLvl 46–50 grün, 31–35 grün, Rüstung ohne Filter, Name) -> Plan (d) Sortierung/Vorfilter an Supervisor, dann bauen; (e) Name exakt.
3. Danach FARM: am 08.12. gebaute FARM-AFK1/FARM-EP1 (Arbeitsordner ahsFARM_a/_b, gb/p639a.py, p640a.py, loc639/640.json, Tests s647/s648) neu auf die dann neueste Version.
4. Danach TT-PROZENT1, FEHLBESTAND-DE1, SALVAGER1, VERKAUFSZEIT1, BP-Punkte, GOLDBILANZ1, Händlerpreis-Widerspruch (offen-ahsentinel.txt).

## Offen beim Nutzer
- CurseForge 0.65.638: Lauf 20:42 von dieser Sitzung abgebrochen (Nutzer "nicht den psuh sondern den auftrag"). Zip liegt in download/. Neustart nur mit Ja im Chat (gefragt).
- Spiel: 4 Einkauf-Suchen mit 0.65.639 für die Messung. Spieltest 6–12 offen.

## Entscheide des Nutzers seit letztem Stand
- 11.12. 20:16 CF 0.65.638 sofort; 20:37/20:38/20:40 EK-LIVE1 (nur Live-Preise, schnellster Weg, günstigstes zuerst, breite Suche gleich schnell); 20:42 "nicht den push sondern den Auftrag";
  20:51 Suche Vorrang, Freigabe Buy.lua/UI_Buy.lua, Sniper/Wächter unberührt; 21:20/21:23 TT-PROZENT1.

## Wichtig zu wissen
- FULL nur mit run_in_background + timeout 7200000; vorher /tmp/tmp.* löschen; danach Läufe = PLAN und "No space" = 0 prüfen.
- Altes AH (Forever): Seiten nicht nach Preis (Verdacht, Messung läuft), Sperre ~3 s je Seite, Einkauf holt höchstens 20 Seiten.
- Startdatei unverändert (md5 7594111d). Seller.lua unverändert.
